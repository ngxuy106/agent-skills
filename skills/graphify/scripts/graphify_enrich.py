#!/usr/bin/env python3
"""Deterministic local post-pass for Graphify --code-only graphs.
Fills three real static-analysis gaps without LLM calls:
  1. C function-pointer / callback registrations (e.g. .callback = sample_input).
  2. Python nested-function calls (e.g. firmware_worker -> progress) via stdlib ast.
  3. Local HTML frontend files calling backend /api/ endpoints (e.g. dashboard/index.html).
"""

from __future__ import annotations

import ast
import json
import re
from pathlib import Path

SKIP_DIRS = {".git", ".ota-venv", ".venv", "venv", "build", "node_modules", "__pycache__", "graphify-out", ".vscode"}


def _line_num(loc: str | None) -> int:
    if not loc:
        return 0
    m = re.search(r"(\d+)", str(loc))
    return int(m.group(1)) if m else 0


def _strip_c_comments_and_strings(text: str) -> str:
    pattern = re.compile(
        r'//[^\n]*|/\*.*?\*/|"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\'',
        re.DOTALL,
    )

    def repl(m: re.Match[str]) -> str:
        s = m.group(0)
        return "\n" * s.count("\n")

    return pattern.sub(repl, text)


def _add_edge(links: list[dict], existing: set[tuple[str, str, str]], src: str, dst: str,
              relation: str, context: str, source_file: str, line: int) -> bool:
    if not src or not dst or src == dst:
        return False
    key = (src, dst, relation)
    if key in existing:
        return False
    # Also avoid duplicating if any calls/indirect_call edge already connects src -> dst
    if (src, dst, "calls") in existing or (src, dst, "indirect_call") in existing:
        return False
    links.append({
        "source": src,
        "target": dst,
        "relation": relation,
        "_origin": "ast",
        "confidence": "EXTRACTED",
        "confidence_score": 1.0,
        "context": context,
        "source_file": source_file,
        "source_location": f"L{line}",
        "weight": 1.0,
    })
    existing.add(key)
    return True


def _enrich_python_nested_calls(pdir: Path, nodes: list[dict], links: list[dict],
                                existing: set[tuple[str, str, str]]) -> int:
    added = 0
    py_files = sorted({n.get("source_file", "") for n in nodes if str(n.get("source_file", "")).endswith(".py")})
    for rel in py_files:
        fpath = pdir / rel
        if not fpath.is_file():
            continue
        try:
            tree = ast.parse(fpath.read_text(encoding="utf-8", errors="replace"), filename=rel)
        except SyntaxError:
            continue

        # Map (name, lineno) -> node_id and name -> [node_ids] for this file
        by_line: dict[tuple[str, int], str] = {}
        by_name: dict[str, list[tuple[int, str]]] = {}
        for n in nodes:
            if n.get("source_file") != rel:
                continue
            lbl = str(n.get("label") or "")
            if not lbl.endswith("()"):
                continue
            clean = lbl[:-2].lstrip(".")
            ln = _line_num(n.get("source_location"))
            by_line[(clean, ln)] = n["id"]
            by_name.setdefault(clean, []).append((ln, n["id"]))

        def visit_fn(fn_node: ast.AST, parent_id: str | None) -> None:
            nonlocal added
            name = getattr(fn_node, "name", "")
            ln = getattr(fn_node, "lineno", 0)
            my_id = by_line.get((name, ln))
            if not my_id:
                cands = by_name.get(name, [])
                if len(cands) == 1:
                    my_id = cands[0][1]

            # Collect direct nested function defs inside fn_node.body
            nested_map: dict[str, str] = {}
            for stmt in getattr(fn_node, "body", []):
                if isinstance(stmt, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    nid = by_line.get((stmt.name, stmt.lineno))
                    if nid:
                        nested_map[stmt.name] = nid

            # Walk statements in this function (without descending into nested defs' bodies)
            if my_id and nested_map:
                stack = list(getattr(fn_node, "body", []))
                while stack:
                    cur = stack.pop()
                    if isinstance(cur, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                        continue
                    if isinstance(cur, ast.Call) and isinstance(cur.func, ast.Name):
                        target_id = nested_map.get(cur.func.id)
                        if target_id:
                            if _add_edge(links, existing, my_id, target_id, "calls",
                                         "nested_call", rel, getattr(cur, "lineno", ln)):
                                added += 1
                    stack.extend(ast.iter_child_nodes(cur))

            for stmt in getattr(fn_node, "body", []):
                if isinstance(stmt, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    visit_fn(stmt, my_id)

        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                # Only trigger from top-level or class-level defs
                pass

        def walk_scope(body: list[ast.stmt]) -> None:
            for stmt in body:
                if isinstance(stmt, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    visit_fn(stmt, None)
                elif isinstance(stmt, ast.ClassDef):
                    walk_scope(stmt.body)

        walk_scope(tree.body)
    return added


def _enrich_c_callbacks(pdir: Path, nodes: list[dict], links: list[dict],
                        existing: set[tuple[str, str, str]]) -> int:
    added = 0
    # All known C function nodes across the project
    c_funcs: dict[str, tuple[str, str, int]] = {}  # func_name -> (node_id, source_file, def_line)
    file_nodes: dict[str, str] = {}
    funcs_by_file: dict[str, list[tuple[int, str, str]]] = {}

    for n in nodes:
        rel = str(n.get("source_file") or "")
        if not rel.endswith(".c"):
            continue
        lbl = str(n.get("label") or "")
        ln = _line_num(n.get("source_location"))
        if lbl.endswith("()"):
            fname = lbl[:-2]
            c_funcs[fname] = (n["id"], rel, ln)
            funcs_by_file.setdefault(rel, []).append((ln, fname, n["id"]))
        elif lbl == Path(rel).name:
            file_nodes[rel] = n["id"]

    if not c_funcs:
        return 0

    func_names_re = re.compile(r"\b(" + "|".join(re.escape(k) for k in sorted(c_funcs, key=len, reverse=True)) + r")\b")

    for rel, fdefs in funcs_by_file.items():
        fpath = pdir / rel
        if not fpath.is_file():
            continue
        raw = fpath.read_text(encoding="utf-8", errors="replace")
        cleaned = _strip_c_comments_and_strings(raw)
        lines = cleaned.splitlines()
        fdefs_sorted = sorted(fdefs, key=lambda x: x[0])

        # Compute brace depth per line to tell top-level vs inside function body
        depth = 0
        line_owner: list[tuple[str | None, str | None]] = []  # (owner_node_id, owner_name)
        cur_owner_id: str | None = None
        cur_owner_name: str | None = None
        def_line_map = {ln: (nid, fname) for ln, fname, nid in fdefs_sorted}

        for idx, line in enumerate(lines, start=1):
            if depth == 0 and idx in def_line_map:
                cur_owner_id, cur_owner_name = def_line_map[idx]
            owner_id = cur_owner_id if (depth > 0 or idx in def_line_map) else file_nodes.get(rel)
            owner_name = cur_owner_name if (depth > 0 or idx in def_line_map) else None
            line_owner.append((owner_id, owner_name))
            depth += line.count("{") - line.count("}")
            if depth <= 0:
                depth = 0
                if "}" in line:
                    cur_owner_id = None
                    cur_owner_name = None

        for idx, line in enumerate(lines, start=1):
            stripped = line.strip()
            if not stripped or stripped.startswith("#"):
                continue
            owner_id, owner_name = line_owner[idx - 1]
            if not owner_id:
                continue
            for m in func_names_re.finditer(line):
                target_name = m.group(1)
                target_id, target_file, target_def_line = c_funcs[target_name]
                # Skip own definition/declaration line and direct calls foo(...)
                if target_file == rel and abs(idx - target_def_line) <= 1:
                    continue
                after = line[m.end():].lstrip()
                if after.startswith("("):
                    continue
                # Skip forward declarations like `static void advertise(void);`
                if target_name == owner_name:
                    continue
                if _add_edge(links, existing, owner_id, target_id, "indirect_call",
                             "callback", rel, idx):
                    added += 1
    return added


def _enrich_html_api_links(pdir: Path, nodes: list[dict], links: list[dict],
                           existing: set[tuple[str, str, str]]) -> int:
    added = 0
    existing_ids = {n["id"] for n in nodes}
    # Find Python API handler nodes whose files reference "/api/"
    api_handlers: list[tuple[str, str]] = []
    py_files = sorted({n.get("source_file", "") for n in nodes if str(n.get("source_file", "")).endswith(".py")})
    for rel in py_files:
        fpath = pdir / rel
        if not fpath.is_file():
            continue
        text = fpath.read_text(encoding="utf-8", errors="replace")
        if "/api/" not in text:
            continue
        for n in nodes:
            if n.get("source_file") == rel and n.get("label") in (".handle_api()", "handle_api()", "Handler"):
                api_handlers.append((n["id"], rel))
        if not any(r == rel for _, r in api_handlers):
            for n in nodes:
                if n.get("source_file") == rel and n.get("label") == Path(rel).name:
                    api_handlers.append((n["id"], rel))

    if not api_handlers:
        return 0

    for html_path in sorted(pdir.rglob("*.html")):
        if any(part in SKIP_DIRS for part in html_path.relative_to(pdir).parts):
            continue
        text = html_path.read_text(encoding="utf-8", errors="replace")
        m = re.search(r'["\'](/api/[^"\']*)["\']', text)
        if not m:
            continue
        line = text[:m.start()].count("\n") + 1
        rel = html_path.relative_to(pdir).as_posix()
        nid = re.sub(r"[^a-z0-9]+", "_", rel.lower()).strip("_")
        if nid not in existing_ids:
            # Put in same community as first API handler if possible
            comm = next((n.get("community") for n in nodes if n["id"] == api_handlers[0][0]), 0)
            comm_name = next((n.get("community_name") for n in nodes if n["id"] == api_handlers[0][0]), "")
            nodes.append({
                "id": nid,
                "label": html_path.name,
                "_origin": "ast",
                "community": comm,
                "community_name": comm_name,
                "file_type": "code",
                "norm_label": html_path.name.lower(),
                "source_file": rel,
                "source_location": f"L{line}",
            })
            existing_ids.add(nid)
        for handler_id, _ in api_handlers:
            if _add_edge(links, existing, nid, handler_id, "calls", "http_api", rel, line):
                added += 1
    return added


def enrich_graph(project_dir: Path, graph_file: Path) -> dict[str, int]:
    g = json.loads(graph_file.read_text(encoding="utf-8", errors="replace"))
    nodes = g.get("nodes") or []
    links = g.get("links") or []
    existing = {(e.get("source", ""), e.get("target", ""), e.get("relation", "")) for e in links}

    c_cb = _enrich_c_callbacks(project_dir, nodes, links, existing)
    py_nested = _enrich_python_nested_calls(project_dir, nodes, links, existing)
    html_api = _enrich_html_api_links(project_dir, nodes, links, existing)

    total = c_cb + py_nested + html_api
    if total > 0:
        g["nodes"] = nodes
        g["links"] = links
        graph_file.write_text(json.dumps(g, indent=2, ensure_ascii=False), encoding="utf-8")
    return {"c_callbacks": c_cb, "py_nested": py_nested, "html_api": html_api, "total": total}
