# Mẫu Code `build123d` Chuẩn cho Skill `cad3d`

Mọi thông số kích thước phải khai báo thành biến ở đầu file (đơn vị: `mm`) để người dùng dễ sửa nhanh.

## Khung chuẩn một file mô hình `build123d`
```python
from pathlib import Path
from build123d import *

# === THÔNG SỐ (mm) ===
LENGTH = 80.0
WIDTH = 50.0
HEIGHT = 30.0
WALL = 2.4
CORNER_R = 4.0
HOLE_D = 3.4  # Lỗ ốc M3 clearance

# === DỰNG HÌNH ===
with BuildPart() as part:
    with BuildSketch():
        RectangleRounded(LENGTH, WIDTH, radius=CORNER_R)
    extrude(amount=HEIGHT)

    # Khoét rỗng thành hộp từ mặt trên
    top_face = part.faces().sort_by(Axis.Z)[-1]
    offset(amount=-WALL, openings=top_face)

    # Chamfer nhẹ đáy (Z=0) chống elephant foot
    bottom_edges = part.edges().filter_by_position(Axis.Z, -0.01, 0.01)
    chamfer(bottom_edges, length=0.6)

# Đặt đáy chi tiết đúng Z = 0
model = part.part
bb = model.bounding_box()
model = model.moved(Location((0, 0, -bb.min.Z)))

# === XUẤT FILE ===
out_dir = Path("output")
out_dir.mkdir(parents=True, exist_ok=True)
export_stl(model, str(out_dir / "model.stl"), tolerance=0.05, angular_tolerance=0.1)
export_step(model, str(out_dir / "model.step"))
```

## Mẹo tránh lỗi `build123d` thường gặp
1. **Fillet / Chamfer fail (BRep_API error):**
   - Bán kính fillet phải nhỏ hơn nửa độ dày thành hoặc nhỏ hơn cạnh ngắn nhất kề nó.
   - Nên lọc cạnh cụ thể (`edges().filter_by(Axis.Z)`, `filter_by_position(...)`) thay vì fillet toàn bộ `part.edges()`.
2. **Đặt chi tiết nằm phẳng trên bàn in (`Z = 0`):**
   - Luôn dịch chuyển `model = model.moved(Location((0, 0, -model.bounding_box().min.Z)))` trước khi xuất STL.
3. **Chất lượng lưới STL cho in 3D:**
   - Dùng `tolerance=0.05, angular_tolerance=0.1` cho đường cong mượt, không bị răng cưa mà dung lượng file vẫn gọn.
4. **Hợp nhiều khối rời (Multi-body):**
   - Trong `BuildPart()`, các lệnh `extrude` mặc định `mode=Mode.ADD`. Nếu lắp nhiều `Part` rời (ví dụ thân hộp + nắp), xuất thành 2 file STL riêng (`body.stl`, `lid.stl`) hoặc xếp cạnh nhau trên cùng mặt phẳng `Z = 0` để in được ngay.
