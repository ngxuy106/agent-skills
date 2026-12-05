# Mở Rộng Dữ Liệu, Biểu Đồ & Slide (Excel → Chart → Word → PPTX)

Chỉ đọc tài liệu này khi báo cáo cần: (1) nhập bảng số liệu từ Excel/CSV, (2) vẽ biểu đồ số liệu học thuật chèn vào Word, hoặc (3) chuyển báo cáo sang slide PowerPoint (`.pptx`). Không cần dùng các plugin ngoài cho các tác vụ này.

---

## 1. Đọc Số Liệu Từ Excel / CSV Vào Bảng Word (`openpyxl` / `csv`)

- Luôn mở `.xlsx` với `data_only=True` để lấy giá trị đã tính thay vì chuỗi công thức.
- Không tự làm tròn quá tay hoặc điền bịa ô trống: ô thiếu dữ liệu giữ `"-"` hoặc `"[Chờ bổ sung]"`.
- Nếu bảng quá rộng (> 6 cột), chỉ chọn các cột chính cần phân tích hoặc gộp đơn vị vào tiêu đề cột (`Điện áp (V)`, `Độ trễ (ms)`).

```python
import openpyxl

wb = openpyxl.load_workbook("data.xlsx", data_only=True)
ws = wb.active  # hoặc wb["SheetName"]
raw = [[("" if cell is None else str(cell).strip()) for cell in row] for row in ws.iter_rows(values_only=True)]
raw = [r for r in raw if any(r)]  # bỏ hàng trống

headers, rows = raw[0], raw[1:]
builder.add_table(headers, rows, caption="Bảng 1.1: Tổng hợp số liệu thực nghiệm")
```

---

## 2. Vẽ Biểu Đồ Học Thuật 300 DPI Chuẩn In Ấn (`matplotlib`)

Nguyên tắc khớp với phong cách đơn sắc trang trọng của `report-architect`:
- **Font:** `Times New Roman` (`axes.unicode_minus = False`), nền trắng thuần (`#FFFFFF`).
- **Tông màu dễ đọc cả khi in đen trắng:** Ưu tiên đen (`#111111`), xám đậm (`#4D4D4D`), xám trung (`#888888`) kết hợp **nét khác nhau** (`-`, `--`, `-.`, `:`) và **marker khác nhau** (`o`, `s`, `^`, `d`). Chỉ dùng 1 màu nhấn trầm (ví dụ xanh đậm `#1F4E79`) nếu có từ 4 chuỗi trở lên.
- **Độ phân giải:** Xuất `.png` ở `dpi=300`, `bbox_inches="tight"`, kích thước vừa bề rộng trang A4 (`figsize=(6.2, 3.6)`), ghi rõ nhãn trục kèm đơn vị. Không lặp tiêu đề biểu đồ bên trong ảnh nếu đã có `caption` phía dưới trong Word.

```python
import matplotlib.pyplot as plt

plt.rcParams.update({
    "font.family": "Times New Roman",
    "font.size": 11,
    "axes.unicode_minus": False,
})

fig, ax = plt.subplots(figsize=(6.2, 3.6), dpi=300)
ax.plot(x, y1, color="#111111", linestyle="-", marker="o", markersize=4, linewidth=1.4, label="Thực nghiệm")
ax.plot(x, y2, color="#666666", linestyle="--", marker="s", markersize=4, linewidth=1.4, label="Mô phỏng")

ax.set_xlabel("Thời gian (s)")
ax.set_ylabel("Đáp ứng (V)")
ax.grid(True, linestyle=":", linewidth=0.6, alpha=0.6)
ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)
ax.legend(frameon=False)

fig.tight_layout()
fig.savefig("chart_response.png", dpi=300, bbox_inches="tight", facecolor="white")
plt.close(fig)

builder.add_image("chart_response.png", width_inches=5.8, caption="Hình 2.1: So sánh đáp ứng thực nghiệm và mô phỏng")
```

---

## 3. Chuyển Báo Cáo Sang Slide Thuyết Trình (`.pptx` qua `python-pptx`)

Chỉ tạo `.pptx` khi người dùng yêu cầu làm slide thuyết trình/bảo vệ từ báo cáo:
- **Khổ slide:** 16:9 (`13.333 x 7.5 inches`), nền trắng/xám nhạt tối giản, không màu mè.
- **Quy tắc mật độ chữ (tránh chép nguyên đoạn Word lên slide):**
  - Tối đa **4–5 gạch đầu dòng ngắn** mỗi slide (mỗi ý ≤ 15 từ).
  - Tiêu đề slide ≥ `24 pt` đậm; nội dung ≥ `16–18 pt`; dùng font `Arial` hoặc `Times New Roman` nhất quán.
  - Ưu tiên đưa **bảng số liệu tóm tắt** và **ảnh biểu đồ 300 DPI** đã xuất ở Mục 2 lên slide.
- **Cấu trúc chuẩn slide bảo vệ:** Slide 1 (Bìa đề tài) → Slide 2 (Mục tiêu & Phạm vi) → Các slide theo từng `Heading 1` (Phương pháp, Kết quả + Biểu đồ/Bảng, So sánh) → Slide cuối (Kết luận & Hướng phát triển).

```python
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)

slide = prs.slides.add_slide(prs.slide_layouts[1])
title = slide.shapes.title
title.text = "Kết quả thực nghiệm chính"
title.text_frame.paragraphs[0].font.name = "Arial"
title.text_frame.paragraphs[0].font.size = Pt(26)
title.text_frame.paragraphs[0].font.bold = True
title.text_frame.paragraphs[0].font.color.rgb = RGBColor(0x11, 0x11, 0x11)

tf = slide.placeholders[1].text_frame
tf.text = "Độ trễ trung bình đạt 1.8 ms (giảm 28% so với phương án nền)"
for p in tf.paragraphs:
    p.font.name = "Arial"
    p.font.size = Pt(18)

prs.save("presentation.pptx")
```
