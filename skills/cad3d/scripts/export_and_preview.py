#!/usr/bin/env python3
"""
cad3d - Script kiểm định lưới in 3D và tạo mô hình xem trước (PNG đa góc + HTML 3D Viewer).
Cách dùng:
    python export_and_preview.py <path_to_stl> [--out-dir <dir>] [--name <prefix>]
"""

import argparse
import base64
import json
import math
import os
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
import numpy as np
import trimesh


def analyze_mesh(mesh: trimesh.Trimesh) -> dict:
    bounds = mesh.bounds  # [[minx, miny, minz], [maxx, maxy, maxz]]
    extents = mesh.extents  # [dx, dy, dz] in mm
    volume_mm3 = float(mesh.volume) if mesh.is_volume else 0.0
    volume_cm3 = volume_mm3 / 1000.0
    # Ước tính khối lượng nhựa PLA (1.24 g/cm3)
    weight_solid_g = volume_cm3 * 1.24
    weight_20pct_g = volume_cm3 * 1.24 * 0.35  # vỏ + 20% infill ước lượng

    warnings = []
    if not mesh.is_watertight:
        warnings.append("Lưới KHÔNG kín khối (not watertight) — cần kiểm tra lại phép hợp/trừ CAD.")
    if not mesh.is_winding_consistent:
        warnings.append("Pháp tuyến mặt (face winding) chưa đồng nhất.")
    if max(extents) > 250.0:
        warnings.append(f"Kích thước lớn nhất ({max(extents):.1f} mm) vượt quá khổ bàn in phổ biến 250 mm.")
    if min(extents) < 0.8:
        warnings.append(f"Chiều mỏng nhất ({min(extents):.2f} mm) quá nhỏ cho đầu phun 0.4 mm.")

    return {
        "watertight": bool(mesh.is_watertight),
        "winding_consistent": bool(mesh.is_winding_consistent),
        "vertices": int(len(mesh.vertices)),
        "faces": int(len(mesh.faces)),
        "size_mm": {
            "x": round(float(extents[0]), 2),
            "y": round(float(extents[1]), 2),
            "z": round(float(extents[2]), 2),
        },
        "bounds_mm": {
            "min": [round(float(v), 2) for v in bounds[0]],
            "max": [round(float(v), 2) for v in bounds[1]],
        },
        "volume_cm3": round(volume_cm3, 2),
        "est_weight_pla_solid_g": round(weight_solid_g, 1),
        "est_weight_pla_20infill_g": round(weight_20pct_g, 1),
        "warnings": warnings,
    }


def render_multiview_png(mesh: trimesh.Trimesh, out_png: Path, info: dict) -> None:
    # Giảm số mặt nếu quá dày để render nhanh mà vẫn sắc nét
    render_mesh = mesh
    if len(mesh.faces) > 35000:
        try:
            render_mesh = mesh.simplify_quadric_decimation(face_count=25000)
        except Exception:
            render_mesh = mesh

    verts = render_mesh.vertices
    faces = render_mesh.faces
    triangles = verts[faces]
    normals = render_mesh.face_normals

    # Nguồn sáng giả lập để tạo chiều sâu khối 3D
    light_dir = np.array([0.45, 0.55, 0.70])
    light_dir = light_dir / np.linalg.norm(light_dir)
    intensity = np.clip(np.dot(normals, light_dir), -1.0, 1.0)
    shade = 0.35 + 0.65 * (intensity * 0.5 + 0.5)

    # Màu xanh thép kỹ thuật dịu mắt
    base_rgb = np.array([0.23, 0.51, 0.78])
    face_colors = np.zeros((len(faces), 4), dtype=float)
    face_colors[:, :3] = np.clip(base_rgb[None, :] * shade[:, None] + 0.08, 0.0, 1.0)
    face_colors[:, 3] = 1.0

    center = render_mesh.bounding_box.centroid
    max_range = float(np.max(render_mesh.extents)) * 0.62
    if max_range <= 0:
        max_range = 10.0

    views = [
        ("Isometric (3D)", 28, -52),
        ("Front (Mặt trước -Y)", 0, -90),
        ("Top (Mặt trên +Z)", 90, -90),
        ("Right (Mặt phải +X)", 0, 0),
    ]

    fig = plt.figure(figsize=(12, 10), dpi=150, facecolor="#0f172a")
    s = info["size_mm"]
    status = "WATERTIGHT OK" if info["watertight"] else "WARNING: NOT WATERTIGHT"
    fig.suptitle(
        f"{out_png.stem.replace('_preview', '')}  |  "
        f"{s['x']} × {s['y']} × {s['z']} mm  |  "
        f"{info['volume_cm3']} cm³ (~{info['est_weight_pla_20infill_g']}g PLA)  |  {status}",
        color="#f8fafc",
        fontsize=12,
        fontweight="bold",
        y=0.97,
    )

    for idx, (title, elev, azim) in enumerate(views, start=1):
        ax = fig.add_subplot(2, 2, idx, projection="3d", facecolor="#1e293b")
        poly = Poly3DCollection(triangles, facecolors=face_colors, linewidths=0.05, edgecolors=(0.08, 0.14, 0.22, 0.25))
        ax.add_collection3d(poly)

        ax.set_xlim(center[0] - max_range, center[0] + max_range)
        ax.set_ylim(center[1] - max_range, center[1] + max_range)
        ax.set_zlim(center[2] - max_range, center[2] + max_range)
        ax.set_box_aspect((1, 1, 1))
        ax.view_init(elev=elev, azim=azim)

        ax.set_title(title, color="#e2e8f0", fontsize=10, pad=6)
        ax.set_xlabel("X (mm)", color="#94a3b8", fontsize=8, labelpad=2)
        ax.set_ylabel("Y (mm)", color="#94a3b8", fontsize=8, labelpad=2)
        ax.set_zlabel("Z (mm)", color="#94a3b8", fontsize=8, labelpad=2)
        ax.tick_params(colors="#94a3b8", labelsize=7)
        for axis in (ax.xaxis, ax.yaxis, ax.zaxis):
            axis.pane.set_facecolor((0.12, 0.16, 0.24, 0.6))
            axis.pane.set_edgecolor((0.28, 0.34, 0.44, 0.4))
        ax.grid(True, color="#334155", linestyle="--", linewidth=0.4)

    plt.tight_layout(rect=[0, 0, 1, 0.94])
    fig.savefig(out_png, facecolor=fig.get_facecolor())
    plt.close(fig)


def generate_html_viewer(stl_path: Path, out_html: Path, info: dict) -> None:
    stl_b64 = base64.b64encode(stl_path.read_bytes()).decode("ascii")
    title = stl_path.stem
    s = info["size_mm"]
    warnings_html = ""
    if info["warnings"]:
        items = "".join(f"<li>{w}</li>" for w in info["warnings"])
        warnings_html = f'<div class="warn"><strong>Cảnh báo:</strong><ul>{items}</ul></div>'

    html = f"""<!DOCTYPE html>
<html lang="vi">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>CAD 3D Viewer — {title}</title>
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{ font-family: system-ui, -apple-system, Segoe UI, Roboto, sans-serif; background: #0f172a; color: #f8fafc; overflow: hidden; }}
  #canvas-wrap {{ width: 100vw; height: 100vh; }}
  #hud {{
    position: fixed; top: 16px; left: 16px; z-index: 10;
    background: rgba(15, 23, 42, 0.86); backdrop-filter: blur(8px);
    border: 1px solid #334155; border-radius: 12px; padding: 14px 16px;
    max-width: 320px; font-size: 13px; line-height: 1.5;
  }}
  #hud h1 {{ font-size: 15px; margin-bottom: 8px; color: #38bdf8; }}
  .kv {{ display: flex; justify-content: space-between; gap: 12px; color: #cbd5e1; }}
  .kv strong {{ color: #f8fafc; }}
  .controls {{ margin-top: 10px; display: flex; flex-wrap: wrap; gap: 6px; }}
  button {{
    background: #1e293b; color: #e2e8f0; border: 1px solid #475569;
    border-radius: 6px; padding: 5px 10px; font-size: 12px; cursor: pointer;
  }}
  button:hover {{ background: #334155; }}
  .badge-ok {{ color: #4ade80; font-weight: 600; }}
  .badge-warn {{ color: #facc15; font-weight: 600; }}
  .warn {{ margin-top: 8px; padding: 8px; background: rgba(250, 204, 21, 0.12); border: 1px solid #ca8a04; border-radius: 6px; font-size: 12px; }}
  .warn ul {{ margin-left: 16px; }}
  #hint {{ position: fixed; bottom: 14px; left: 16px; font-size: 12px; color: #94a3b8; background: rgba(15,23,42,0.7); padding: 6px 10px; border-radius: 6px; }}
</style>
</head>
<body>
<div id="canvas-wrap"></div>
<div id="hud">
  <h1>{title}</h1>
  <div class="kv"><span>Kích thước (X×Y×Z):</span><strong>{s['x']} × {s['y']} × {s['z']} mm</strong></div>
  <div class="kv"><span>Thể tích:</span><strong>{info['volume_cm3']} cm³</strong></div>
  <div class="kv"><span>Ước tính PLA (20%):</span><strong>~{info['est_weight_pla_20infill_g']} g</strong></div>
  <div class="kv"><span>Số tam giác:</span><strong>{info['faces']:,}</strong></div>
  <div class="kv"><span>Kín khối:</span><span class="{'badge-ok' if info['watertight'] else 'badge-warn'}">{'Đạt (Watertight)' if info['watertight'] else 'Cần kiểm tra'}</span></div>
  {warnings_html}
  <div class="controls">
    <button id="btn-wire">Wireframe</button>
    <button id="btn-reset">Reset góc nhìn</button>
    <button id="btn-download">Tải STL</button>
  </div>
</div>
<div id="hint">Chuột trái: Xoay | Cuộn: Zoom | Chuột phải: Di chuyển</div>

<script type="importmap">
{{
  "imports": {{
    "three": "https://unpkg.com/three@0.170.0/build/three.module.js",
    "three/addons/": "https://unpkg.com/three@0.170.0/examples/jsm/"
  }}
}}
</script>
<script type="module">
import * as THREE from 'three';
import {{ OrbitControls }} from 'three/addons/controls/OrbitControls.js';
import {{ STLLoader }} from 'three/addons/loaders/STLLoader.js';

const stlBase64 = "{stl_b64}";
function base64ToArrayBuffer(b64) {{
  const bin = atob(b64);
  const bytes = new Uint8Array(bin.length);
  for (let i = 0; i < bin.length; i++) bytes[i] = bin.charCodeAt(i);
  return bytes.buffer;
}}

const wrap = document.getElementById('canvas-wrap');
const scene = new THREE.Scene();
scene.background = new THREE.Color(0x0f172a);

const camera = new THREE.PerspectiveCamera(45, window.innerWidth / window.innerHeight, 0.1, 5000);
const renderer = new THREE.WebGLRenderer({{ antialias: true }});
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
wrap.appendChild(renderer.domElement);

const controls = new OrbitControls(camera, renderer.domElement);
controls.enableDamping = true;

scene.add(new THREE.AmbientLight(0xffffff, 0.65));
const dir1 = new THREE.DirectionalLight(0xffffff, 0.9);
dir1.position.set(120, 180, 140);
scene.add(dir1);
const dir2 = new THREE.DirectionalLight(0x93c5fd, 0.45);
dir2.position.set(-120, -80, -100);
scene.add(dir2);

const loader = new STLLoader();
const geometry = loader.parse(base64ToArrayBuffer(stlBase64));
geometry.computeVertexNormals();
geometry.computeBoundingBox();

// Đặt đáy mô hình lên mặt phẳng bàn in (Y = 0 trong hệ trục Three.js sau khi xoay Z-up -> Y-up)
const box = geometry.boundingBox;
const center = new THREE.Vector3();
box.getCenter(center);
const size = new THREE.Vector3();
box.getSize(size);

const material = new THREE.MeshStandardMaterial({{
  color: 0x38bdf8,
  metalness: 0.15,
  roughness: 0.42,
}});
const mesh = new THREE.Mesh(geometry, material);
mesh.rotation.x = -Math.PI / 2;
mesh.position.set(-center.x, -box.min.z, center.y);
scene.add(mesh);

// Bàn in 3D tham chiếu (mặc định 220x220mm hoặc lớn hơn nếu vật lớn)
const gridSize = Math.max(220, Math.ceil(Math.max(size.x, size.y) * 1.4 / 10) * 10);
const grid = new THREE.GridHelper(gridSize, Math.round(gridSize / 10), 0x475569, 0x1e293b);
scene.add(grid);
scene.add(new THREE.AxesHelper(Math.max(30, Math.max(size.x, size.y, size.z) * 0.5)));

const maxDim = Math.max(size.x, size.y, size.z, 20);
function resetView() {{
  camera.position.set(maxDim * 1.5, maxDim * 1.2, maxDim * 1.5);
  controls.target.set(0, size.z * 0.45, 0);
  controls.update();
}}
resetView();

document.getElementById('btn-wire').onclick = () => {{ material.wireframe = !material.wireframe; }};
document.getElementById('btn-reset').onclick = resetView;
document.getElementById('btn-download').onclick = () => {{
  const blob = new Blob([base64ToArrayBuffer(stlBase64)], {{ type: 'application/octet-stream' }});
  const a = document.createElement('a');
  a.href = URL.createObjectURL(blob);
  a.download = "{stl_path.name}";
  a.click();
}};

window.addEventListener('resize', () => {{
  camera.aspect = window.innerWidth / window.innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(window.innerWidth, window.innerHeight);
}});

function animate() {{
  requestAnimationFrame(animate);
  controls.update();
  renderer.render(scene, camera);
}}
animate();
</script>
</body>
</html>
"""
    out_html.write_text(html, encoding="utf-8")


def generate_multi_html_viewer(parts: list[tuple[str, Path, dict]], out_html: Path, title: str) -> None:
    """Tạo 1 file HTML duy nhất hiển thị chung nhiều mảnh (Top, Bottom, Assembly...)."""
    parts_payload = []
    colors = ["#38bdf8", "#34d399", "#a78bfa", "#fbbf24", "#f472b6"]
    for idx, (label, stl_path, info) in enumerate(parts):
        parts_payload.append({
            "id": f"part_{idx}",
            "label": label,
            "filename": stl_path.name,
            "b64": base64.b64encode(stl_path.read_bytes()).decode("ascii"),
            "color": colors[idx % len(colors)],
            "metrics": info,
        })

    parts_json = json.dumps(parts_payload, ensure_ascii=False)
    cards_html = ""
    for p in parts_payload:
        s = p["metrics"]["size_mm"]
        wt = "Đạt" if p["metrics"]["watertight"] else "Compound/Kiểm tra"
        cards_html += (
            f'<div class="part-row">'
            f'<span class="dot" style="background:{p["color"]}"></span>'
            f'<div><strong>{p["label"]}</strong><br/>'
            f'<small>{s["x"]}×{s["y"]}×{s["z"]} mm | ~{p["metrics"]["est_weight_pla_20infill_g"]}g PLA | {wt}</small></div>'
            f'</div>'
        )

    html = f"""<!DOCTYPE html>
<html lang="vi">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>CAD 3D Multi-Part Viewer — {title}</title>
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{ font-family: system-ui, -apple-system, Segoe UI, Roboto, sans-serif; background: #0f172a; color: #f8fafc; overflow: hidden; }}
  #canvas-wrap {{ width: 100vw; height: 100vh; }}
  #hud {{
    position: fixed; top: 16px; left: 16px; z-index: 10;
    background: rgba(15, 23, 42, 0.88); backdrop-filter: blur(8px);
    border: 1px solid #334155; border-radius: 12px; padding: 14px 16px;
    max-width: 360px; font-size: 13px; line-height: 1.45;
  }}
  #hud h1 {{ font-size: 15px; margin-bottom: 10px; color: #38bdf8; }}
  .part-row {{ display: flex; align-items: flex-start; gap: 8px; margin-bottom: 6px; color: #cbd5e1; }}
  .part-row strong {{ color: #f8fafc; }}
  .part-row small {{ color: #94a3b8; font-size: 11px; }}
  .dot {{ width: 10px; height: 10px; border-radius: 50%; margin-top: 4px; flex-shrink: 0; }}
  .controls {{ margin-top: 10px; display: flex; flex-wrap: wrap; gap: 6px; }}
  button {{
    background: #1e293b; color: #e2e8f0; border: 1px solid #475569;
    border-radius: 6px; padding: 5px 9px; font-size: 12px; cursor: pointer;
  }}
  button:hover {{ background: #334155; }}
  button.active {{ background: #0284c7; border-color: #38bdf8; color: #fff; }}
  .labels-overlay {{ position: fixed; inset: 0; pointer-events: none; overflow: hidden; }}
  .mesh-label {{
    position: absolute; transform: translate(-50%, 0);
    background: rgba(15, 23, 42, 0.8); border: 1px solid #475569;
    color: #f8fafc; padding: 3px 8px; border-radius: 6px; font-size: 12px; white-space: nowrap;
  }}
  #hint {{ position: fixed; bottom: 14px; left: 16px; font-size: 12px; color: #94a3b8; background: rgba(15,23,42,0.7); padding: 6px 10px; border-radius: 6px; }}
</style>
</head>
<body>
<div id="canvas-wrap"></div>
<div class="labels-overlay" id="labels"></div>
<div id="hud">
  <h1>{title} ({len(parts_payload)} phần)</h1>
  {cards_html}
  <div class="controls" id="mode-btns"></div>
  <div class="controls">
    <button id="btn-wire">Wireframe</button>
    <button id="btn-reset">Reset góc nhìn</button>
  </div>
  <div class="controls" id="dl-btns"></div>
</div>
<div id="hint">Chuột trái: Xoay | Cuộn: Zoom | Chuột phải: Di chuyển</div>

<script type="importmap">
{{
  "imports": {{
    "three": "https://unpkg.com/three@0.170.0/build/three.module.js",
    "three/addons/": "https://unpkg.com/three@0.170.0/examples/jsm/"
  }}
}}
</script>
<script type="module">
import * as THREE from 'three';
import {{ OrbitControls }} from 'three/addons/controls/OrbitControls.js';
import {{ STLLoader }} from 'three/addons/loaders/STLLoader.js';

const PARTS = {parts_json};

function base64ToArrayBuffer(b64) {{
  const bin = atob(b64);
  const bytes = new Uint8Array(bin.length);
  for (let i = 0; i < bin.length; i++) bytes[i] = bin.charCodeAt(i);
  return bytes.buffer;
}}

const wrap = document.getElementById('canvas-wrap');
const labelsWrap = document.getElementById('labels');
const scene = new THREE.Scene();
scene.background = new THREE.Color(0x0f172a);

const camera = new THREE.PerspectiveCamera(45, window.innerWidth / window.innerHeight, 0.1, 8000);
const renderer = new THREE.WebGLRenderer({{ antialias: true }});
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
wrap.appendChild(renderer.domElement);

const controls = new OrbitControls(camera, renderer.domElement);
controls.enableDamping = true;

scene.add(new THREE.AmbientLight(0xffffff, 0.65));
const dir1 = new THREE.DirectionalLight(0xffffff, 0.9);
dir1.position.set(180, 240, 180);
scene.add(dir1);
const dir2 = new THREE.DirectionalLight(0x93c5fd, 0.45);
dir2.position.set(-180, -100, -140);
scene.add(dir2);

const loader = new STLLoader();
const entries = [];

for (const p of PARTS) {{
  const geom = loader.parse(base64ToArrayBuffer(p.b64));
  geom.computeVertexNormals();
  geom.computeBoundingBox();
  const box = geom.boundingBox;
  const center = new THREE.Vector3();
  box.getCenter(center);
  const size = new THREE.Vector3();
  box.getSize(size);

  const mat = new THREE.MeshStandardMaterial({{
    color: new THREE.Color(p.color),
    metalness: 0.15,
    roughness: 0.42,
  }});
  const mesh = new THREE.Mesh(geom, mat);
  mesh.rotation.x = -Math.PI / 2;
  // Căn gốc tại (0, 0, 0) trước khi xếp hàng
  mesh.userData.baseOffset = new THREE.Vector3(-center.x, -box.min.z, center.y);
  mesh.userData.size = size;
  scene.add(mesh);

  const labelEl = document.createElement('div');
  labelEl.className = 'mesh-label';
  labelEl.textContent = p.label;
  labelsWrap.appendChild(labelEl);

  entries.push({{ part: p, mesh, mat, size, labelEl }});
}}

const gap = 25;
let currentMode = 'all';
let gridHelper = null;

function layoutMode(mode) {{
  currentMode = mode;
  document.querySelectorAll('#mode-btns button').forEach(b => {{
    b.classList.toggle('active', b.dataset.mode === mode);
  }});

  if (gridHelper) scene.remove(gridHelper);

  if (mode === 'all') {{
    const totalW = entries.reduce((acc, e) => acc + e.size.x, 0) + gap * (entries.length - 1);
    let cursorX = -totalW / 2;
    let maxD = 0, maxH = 0;
    for (const e of entries) {{
      e.mesh.visible = true;
      e.labelEl.style.display = 'block';
      const xPos = cursorX + e.size.x / 2;
      e.mesh.position.set(
        xPos + e.mesh.userData.baseOffset.x,
        e.mesh.userData.baseOffset.y,
        e.mesh.userData.baseOffset.z
      );
      e.anchor = new THREE.Vector3(xPos, 0, e.size.y / 2 + 10);
      cursorX += e.size.x + gap;
      maxD = Math.max(maxD, e.size.y);
      maxH = Math.max(maxH, e.size.z);
    }}
    const gridSize = Math.max(260, Math.ceil(Math.max(totalW, maxD) * 1.35 / 10) * 10);
    gridHelper = new THREE.GridHelper(gridSize, Math.round(gridSize / 10), 0x475569, 0x1e293b);
    scene.add(gridHelper);
    const maxDim = Math.max(totalW, maxD, maxH);
    camera.position.set(0, maxDim * 0.72, maxDim * 1.15);
    controls.target.set(0, maxH * 0.35, 0);
  }} else {{
    for (const e of entries) {{
      const show = e.part.id === mode;
      e.mesh.visible = show;
      e.labelEl.style.display = show ? 'block' : 'none';
      if (show) {{
        e.mesh.position.copy(e.mesh.userData.baseOffset);
        e.anchor = new THREE.Vector3(0, 0, e.size.y / 2 + 10);
        const gridSize = Math.max(220, Math.ceil(Math.max(e.size.x, e.size.y) * 1.4 / 10) * 10);
        gridHelper = new THREE.GridHelper(gridSize, Math.round(gridSize / 10), 0x475569, 0x1e293b);
        scene.add(gridHelper);
        const maxDim = Math.max(e.size.x, e.size.y, e.size.z, 20);
        camera.position.set(maxDim * 1.45, maxDim * 1.15, maxDim * 1.45);
        controls.target.set(0, e.size.z * 0.45, 0);
      }}
    }}
  }}
  controls.update();
}}

const modeBtns = document.getElementById('mode-btns');
const btnAll = document.createElement('button');
btnAll.textContent = 'Xem tất cả';
btnAll.dataset.mode = 'all';
btnAll.onclick = () => layoutMode('all');
modeBtns.appendChild(btnAll);

const dlBtns = document.getElementById('dl-btns');
for (const e of entries) {{
  const b = document.createElement('button');
  b.textContent = e.part.label;
  b.dataset.mode = e.part.id;
  b.onclick = () => layoutMode(e.part.id);
  modeBtns.appendChild(b);

  const dl = document.createElement('button');
  dl.textContent = 'Tải ' + e.part.filename;
  dl.onclick = () => {{
    const blob = new Blob([base64ToArrayBuffer(e.part.b64)], {{ type: 'application/octet-stream' }});
    const a = document.createElement('a');
    a.href = URL.createObjectURL(blob);
    a.download = e.part.filename;
    a.click();
  }};
  dlBtns.appendChild(dl);
}}

document.getElementById('btn-wire').onclick = () => {{
  entries.forEach(e => {{ e.mat.wireframe = !e.mat.wireframe; }});
}};
document.getElementById('btn-reset').onclick = () => layoutMode(currentMode);

layoutMode('all');

window.addEventListener('resize', () => {{
  camera.aspect = window.innerWidth / window.innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(window.innerWidth, window.innerHeight);
}});

function updateLabels() {{
  for (const e of entries) {{
    if (!e.mesh.visible || !e.anchor) continue;
    const v = e.anchor.clone().project(camera);
    if (v.z > 1) {{
      e.labelEl.style.display = 'none';
    }} else {{
      e.labelEl.style.display = 'block';
      e.labelEl.style.left = ((v.x * 0.5 + 0.5) * window.innerWidth) + 'px';
      e.labelEl.style.top = ((-v.y * 0.5 + 0.5) * window.innerHeight) + 'px';
    }}
  }}
}}

function animate() {{
  requestAnimationFrame(animate);
  controls.update();
  updateLabels();
  renderer.render(scene, camera);
}}
animate();
</script>
</body>
</html>
"""
    out_html.write_text(html, encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate STL and generate PNG + HTML 3D previews.")
    parser.add_argument("stl", nargs="?", help="Đường dẫn file .stl đầu vào (chế độ 1 file)")
    parser.add_argument(
        "--multi",
        nargs="+",
        help="Gộp nhiều mảnh vào 1 HTML theo dạng 'Nhãn=path.stl' (vd: 'Đáy=bottom.stl' 'Nắp=top.stl' 'Ráp=asm.stl')",
    )
    parser.add_argument("--out-dir", help="Thư mục lưu file preview (mặc định cùng thư mục STL)")
    parser.add_argument("--name", help="Tiền tố tên file đầu ra (mặc định lấy tên file STL)")
    args = parser.parse_args()

    if args.multi:
        parsed_parts = []
        for item in args.multi:
            if "=" in item:
                label, path_str = item.split("=", 1)
            else:
                p_tmp = Path(item)
                label, path_str = p_tmp.stem, item
            stl_p = Path(path_str).resolve()
            if not stl_p.exists():
                print(f"ERROR: Không tìm thấy file STL: {stl_p}", file=sys.stderr)
                return 1
            mesh = trimesh.load_mesh(str(stl_p), force="mesh")
            info = analyze_mesh(mesh)
            parsed_parts.append((label.strip(), stl_p, info))

        out_dir = Path(args.out_dir).resolve() if args.out_dir else parsed_parts[0][1].parent
        out_dir.mkdir(parents=True, exist_ok=True)
        prefix = args.name if args.name else "combined"
        out_html = out_dir / f"{prefix}_all_viewer.html"
        generate_multi_html_viewer(parsed_parts, out_html, prefix)
        print(json.dumps({
            "multi_viewer_html": str(out_html),
            "parts": [{"label": l, "stl": str(p), "metrics": i} for l, p, i in parsed_parts],
        }, indent=2, ensure_ascii=False))
        return 0

    if not args.stl:
        parser.error("Cần truyền đường dẫn file .stl hoặc dùng --multi")

    stl_path = Path(args.stl).resolve()
    if not stl_path.exists():
        print(f"ERROR: Không tìm thấy file STL: {stl_path}", file=sys.stderr)
        return 1

    out_dir = Path(args.out_dir).resolve() if args.out_dir else stl_path.parent
    out_dir.mkdir(parents=True, exist_ok=True)
    prefix = args.name if args.name else stl_path.stem

    mesh = trimesh.load_mesh(str(stl_path), force="mesh")
    info = analyze_mesh(mesh)

    out_png = out_dir / f"{prefix}_preview.png"
    out_html = out_dir / f"{prefix}_viewer.html"
    out_json = out_dir / f"{prefix}_report.json"

    render_multiview_png(mesh, out_png, info)
    generate_html_viewer(stl_path, out_html, info)

    report = {
        "stl": str(stl_path),
        "preview_png": str(out_png),
        "viewer_html": str(out_html),
        "metrics": info,
    }
    out_json.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
