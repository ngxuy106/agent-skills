---
name: cad3d
description: >-
  Thiết kế mô hình CAD 3D tham số bằng Python (build123d) từ thông số người dùng,
  tự động xuất file cho máy in 3D (.stl, .step) kèm kiểm định lưới kín khối và tạo
  mô hình xem trước (ảnh PNG 4 góc nhìn + file HTML 3D viewer xoay/zoom tương tác).
  Kích hoạt khi gọi /cad3d hoặc khi người dùng gửi kích thước/thông số để vẽ 3D,
  tạo hộp, giá đỡ, khớp nối, phụ kiện hoặc file STL in 3D.
---

# CAD3D — Text-to-CAD cho In 3D & Xem trước Trực quan

Skill biến mô tả & thông số kỹ thuật của người dùng thành **file CAD chuẩn kỹ thuật**, **file sẵn sàng nạp vào máy in 3D (`.stl`, `.step`)**, và **mô hình xem trước** (ảnh PNG đa góc + trình xem 3D tương tác HTML).

> **Nguồn tham khảo & Credit:** Thiết kế dựa trên kiến trúc `build123d` từ [`earthtojake/text-to-cad`](https://github.com/earthtojake/text-to-cad) (MIT License, commit `5b6f37a`) và quy tắc thiết kế in 3D thực chiến từ [`flowful-ai/cad-skill`](https://github.com/flowful-ai/cad-skill) (commit `ebc8049`).

---

## Môi trường thực thi

Skill sử dụng môi trường Python độc lập đã cài sẵn `build123d`, `trimesh`, `matplotlib`:
- **Python:** `C:\Users\PC\.gemini\config\skills\cad3d\.venv\Scripts\python.exe`
- **Script kiểm định & tạo xem trước:** `C:\Users\PC\.gemini\config\skills\cad3d\scripts\export_and_preview.py`

---

## Quy trình 5 bước

### Bước 1: Chốt thông số đầu vào
Đọc yêu cầu của người dùng và xác định:
- **Hình dạng & kích thước chính** (Dài × Rộng × Cao, đường kính, độ dày thành — mặc định đơn vị `mm`).
- **Tính năng kỹ thuật:** lỗ ốc (M2/M3/M4...), rãnh thoát dây, khe cắm, nắp đậy, gờ cài, vát cạnh.
- **Công nghệ in:** mặc định FDM (đầu phun 0.4 mm, dung sai lắp ghép `0.2 mm`, thành tối thiểu `1.6–2.0 mm`).
- Nếu thiếu thông số phụ (như bán kính bo góc, độ dày thành), **tự chọn giá trị chuẩn in 3D** theo `references/3d-printing-rules.md` và ghi rõ giả định; chỉ hỏi lại nếu thiếu kích thước cốt lõi không thể suy luận.

### Bước 2: Viết script CAD tham số (`build123d`)
1. Tham khảo nhanh `references/3d-printing-rules.md` và `references/build123d-patterns.md` khi cần.
2. Lưu toàn bộ sản phẩm vào thư mục gọn trong workspace hiện tại (mặc định `./cad3d_output/<ten_mo_hinh>/`):
   - `<ten_mo_hinh>.py`: mã nguồn `build123d` với toàn bộ thông số khai báo rõ ở đầu file để dễ chỉnh sửa.
   - Xuất đồng thời **`<ten_mo_hinh>.stl`** (cho máy in 3D / slicer) và **`<ten_mo_hinh>.step`** (cho chỉnh sửa CAD về sau).
   - Nếu sản phẩm gồm nhiều chi tiết rời (vd: thân + nắp), xuất từng file `.stl` riêng biệt và đặt tất cả nằm phẳng đáy tại `Z = 0`.

### Bước 3: Chạy dựng hình & Kiểm định + Tạo xem trước
Chạy script CAD bằng Python của skill, sau đó chạy ngay `export_and_preview.py` trên mỗi file `.stl` vừa xuất:
```powershell
$PY = "C:\Users\PC\.gemini\config\skills\cad3d\.venv\Scripts\python.exe"
$PREVIEW = "C:\Users\PC\.gemini\config\skills\cad3d\scripts\export_and_preview.py"

& $PY "<duong_dan_script>.py"
& $PY $PREVIEW "<duong_dan_file>.stl"
```

Script `export_and_preview.py` sẽ tự động sinh ra:
- `<ten_mo_hinh>_preview.png` — ảnh 4 góc nhìn (Isometric, Front, Top, Right) có đổ bóng và kích thước.
- `<ten_mo_hinh>_viewer.html` — file HTML độc lập nhúng sẵn STL, mở trực tiếp bằng trình duyệt để xoay/zoom/bật wireframe.
- `<ten_mo_hinh>_report.json` — báo cáo kích thước thực tế, thể tích, khối lượng nhựa PLA ước tính và trạng thái kín khối (`watertight`).

**Quy tắc bắt buộc khi mô hình có nhiều mảnh (từ 2 chi tiết trở lên, vd: Đáy + Nắp):**
Luôn chạy thêm lệnh `--multi` để gộp chung **Đáy (Bottom), Nắp (Top) và bản Ráp hoàn chỉnh (Assembly)** vào **1 file HTML duy nhất** (`<ten_mo_hinh>_all_viewer.html`) giúp người dùng xem cả 3 phần cùng lúc hoặc chuyển tab từng phần dễ dàng:
```powershell
& $PY $PREVIEW --multi "Khay Đáy (Bottom)=<dir>\bottom_case.stl" "Nắp Trên (Top)=<dir>\top_lid.stl" "Ráp hoàn chỉnh (Assembly)=<dir>\assembly_preview.stl" --name "<ten_mo_hinh>"
```

### Bước 4: Tự kiểm chứng (Validation — BẮT BUỘC)
Trước khi trả lời người dùng:
1. Kiểm tra output JSON từ `export_and_preview.py`:
   - `watertight` phải là `true`.
   - `size_mm` phải khớp chính xác với thông số người dùng yêu cầu.
   - Không còn cảnh báo nghiêm trọng trong `warnings`.
2. **Mở xem trực tiếp file `<ten_mo_hinh>_preview.png` bằng `read_file`** để kiểm tra hình khối bằng mắt (lỗ khoan đúng vị trí không, thành có bị thủng/chồng chéo không, mặt đáy phẳng chưa). Nếu phát hiện sai lệch, sửa code và chạy lại trước khi bàn giao.

### Bước 5: Bàn giao kết quả cho người dùng
Trình bày ngắn gọn, rõ ràng:
1. **Bảng thông số thực tế đã dựng** (kích thước `X × Y × Z mm`, thể tích `cm³`, khối lượng PLA ước tính, trạng thái kín khối, các giả định dung sai đã áp dụng).
2. **Danh sách file đầu ra có link clickable (`file:///...`):**
   - File in 3D: `.stl` (nạp trực tiếp vào Bambu Studio / PrusaSlicer / Cura) & `.step`.
   - Mô hình xem trước: `_preview.png` và `_viewer.html` (nhấn mở trên trình duyệt để xoay 3D).
   - Mã nguồn tham số: `.py` (dễ chỉnh lại bất kỳ kích thước nào nếu cần).
3. Gợi ý thông số slicer ngắn gọn (hướng đặt in, có cần support không, % infill khuyến nghị).
