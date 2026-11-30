# 10 – NotebookLM & MCP Technical Research Workflow

---

## 1. Hybrid Knowledge Architecture
- **NotebookLM via MCP**: Serves as a reference research library for complex PDFs (Datasheets, Reference Manuals, Application Notes, Errata).
- **Antigravity Workspace**: Serves as the sole authoritative source of truth for project source code, KiCad schematics, PCB netlists, and build artifacts.

---

## 2. Evidence Grounding Rules with NotebookLM
1. **Never Accept NLM Summaries as Hardware Truth**: When querying NotebookLM through MCP, extract the underlying document citation (Document Title, Revision, Page Number, Section).
2. **Inspect MCP Tool Schemas**: Never assume MCP tool names. Always read the schema of installed MCP servers before calling tools.
3. **Cross-Check with Workspace**: If NotebookLM suggests a pin mapping or peripheral configuration, cross-check against the local KiCad netlist and project manifest before writing code.
