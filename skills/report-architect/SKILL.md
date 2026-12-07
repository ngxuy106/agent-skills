---
name: report-architect
description: >-
  Soạn, biên tập và định dạng báo cáo lab, đồ án và báo cáo kỹ thuật bằng tiếng Việt hoặc tiếng Anh.
  Dùng khi người dùng cần dàn ý, chỉnh bản thảo, tạo báo cáo Word DOCX hoặc xuất PDF để nộp.
---

# Report Architect

## Chuẩn bị nội dung

1. Đọc đề bài, barem, mẫu trình bày và tài liệu người dùng gửi. Ưu tiên yêu cầu của môn học hoặc cơ quan. Với bản thảo có sẵn, giữ bố cục và nội dung ngoài phạm vi chỉnh sửa.
2. Xác định định dạng bàn giao. Mặc định dùng DOCX cho yêu cầu làm file báo cáo. Nếu người dùng yêu cầu dàn ý hoặc muốn soạn ngay trong chat, trả đúng phần đó. Chỉ xuất PDF khi được yêu cầu, biểu mẫu nộp bài yêu cầu hoặc cần bản render tạm để kiểm tra bố cục.
3. Chọn khung phù hợp từ [mẫu báo cáo](references/templates.md). Dùng giọng `student` cho lab và đồ án, `engineer` cho báo cáo kỹ thuật. Xem [hồ sơ giọng văn](references/voice-profiles.md) và áp dụng `EXTEND.md` nếu người dùng có cấu hình.
4. Dùng số liệu, hình, mã và nguồn đã được cung cấp. Đánh dấu cụ thể dữ liệu thiết yếu còn thiếu, chẳng hạn `[Chờ bổ sung giá trị đo ở lần thử 2]`. Phân biệt kết quả thực nghiệm, kết quả mô phỏng và giá trị dự kiến. Tiếp tục viết phần có căn cứ khi còn thiếu dữ liệu.
5. Biên tập theo [hướng dẫn tiếng Việt và tiếng Anh](references/humanizer-vn.md). Giữ thuật ngữ, số đo, đơn vị, công thức, mã và trích dẫn. Đối chiếu mỗi kết luận với kết quả tương ứng.

## Dựng Word

- Khi có mẫu Word, chỉnh trên mẫu và giữ kiểu đoạn, bìa, lề, mục lục và đánh số hiện có. Với tài liệu mới, dùng [`ReportBuilder`](scripts/docx_builder.py) với `python-docx` hoặc công cụ Word có sẵn trong phiên.
- Mặc định A4, lề trái 3 cm, ba lề còn lại 2 cm, Times New Roman 14 pt, giãn dòng 1.3. Dùng Heading 1–3 của Word, bảng và chú thích thật. Thêm bìa, số trang và mục lục khi mẫu yêu cầu hoặc độ dài báo cáo cần.
- Sau khi lưu, mở lại DOCX bằng trình đọc tài liệu. Kiểm tra phần bắt buộc theo đề, thứ tự tiêu đề, bảng, chú thích, hình và tài liệu tham khảo. Rà số liệu và các chỗ còn thiếu. Có thể dùng `python scripts/slop_checker.py <bao-cao.docx>` từ thư mục skill để tìm các đoạn cần đọc lại. Kết quả bộ dò là gợi ý biên tập.
- Nếu có trình render, xem các trang đại diện có bảng, hình, công thức và ngắt trang. Nếu thiếu trình render, hoàn tất kiểm tra cấu trúc DOCX rồi nói rõ phần bố cục chưa được xác nhận trực quan. Mục lục tự động có thể cần **Update Field** trong Word nếu trường chưa được cập nhật.

## Xuất PDF khi cần

- Dùng [`pdf_exporter.py`](scripts/pdf_exporter.py) với Word hoặc LibreOffice, hoặc dùng trình xuất PDF có sẵn. Với script, chạy `python scripts/pdf_exporter.py <bao-cao.docx> <bao-cao.pdf>` từ thư mục skill.
- Mở PDF, kiểm tra số trang, chữ tiếng Việt, hình/bảng, ngắt trang và mục lục. Có thể dùng [`preview.py`](scripts/preview.py) để tạo ảnh xem trước. Nếu thiếu trình xuất, bàn giao DOCX đã kiểm tra cùng thông tin PDF còn thiếu.
- Bàn giao đúng định dạng yêu cầu và liệt kê ngắn những dữ liệu còn chờ người dùng bổ sung.

## Dữ liệu Excel, Biểu đồ & Slide khi cần

- Khi báo cáo cần đọc bảng số liệu từ `.xlsx`/`.csv` (`openpyxl`), vẽ biểu đồ số liệu học thuật 300 DPI đơn sắc (`matplotlib`) để chèn qua `builder.add_image(...)`, hoặc chuyển báo cáo sang slide `.pptx` (`python-pptx`), đọc và làm theo [`references/data-and-slides.md`](references/data-and-slides.md).
