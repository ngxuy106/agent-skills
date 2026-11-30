# Mẫu Cấu Trúc Khung Báo Cáo Kỹ Thuật (Report Templates)

Tài liệu này cung cấp các khung sườn mẫu chuẩn mực (Ready-to-Fill Skeletons) phục vụ viết báo cáo khoa học, đồ án nhúng, viễn thông và phần mềm.

---

## 1. Khung Báo Cáo Kỹ Thuật / Đồ Án (Technical Capstone Report)

- **Trang Bìa (Cover Page):**
  - Tên trường / Viện / Tổ chức: `[TRƯỜNG ĐẠI HỌC BÁCH KHOA / CÔNG NGHỆ]`
  - Tên Đề tài: `[TÊN ĐỀ TÀI / HỆ THỐNG IN HOA ĐẬM]`
  - Phụ đề: `[Báo cáo đồ án / Đề tài nghiên cứu]`
  - Tác giả: `[Họ và tên sinh viên / Kỹ sư]` - MSSV: `[Mã số]`
  - Người hướng dẫn: `[Chức danh, Họ tên Giảng viên / Tech Lead]`
  - Địa điểm & Thời gian: `[Hà Nội / TP.HCM, Tháng MM/YYYY]`

- **Chương 1: Giới Thiệu & Bài Toán Đặt Ra (Introduction & Problem Statement)**
  - 1.1 Đặt vấn đề & Mục tiêu đề tài
  - 1.2 Yêu cầu chức năng (Functional Requirements) & Phi chức năng
  - 1.3 Phạm vi và đối tượng nghiên cứu

- **Chương 2: Kiến Trúc Hệ Thống & Thiết Kế (System Architecture & Design)**
  - 2.1 Sơ đồ khối tổng thể (Chèn sơ đồ HD từ `workflow-architect`)
  - 2.2 Phân tích phần cứng / Vi điều khiển / Cảm biến (Bảng thông số kỹ thuật)
  - 2.3 Thiết kế thuật toán (Lưu đồ thuật toán, máy trạng thái FSM)

- **Chương 3: Hiện Thực Hóa & Thử Nghiệm (Implementation & Results)**
  - 3.1 Cấu trúc mã nguồn & Các module chính
  - 3.2 Kết quả đo đạc thực tế / Sai số đo
  - 3.3 Bảng so sánh kết quả thực nghiệm với lý thuyết

- **Chương 4: Kết Luận & Hướng Phát Triển (Conclusion & Future Work)**
  - 4.1 Đánh giá mức độ hoàn thành mục tiêu
  - 4.2 Các hạn chế hiện tại
  - 4.3 Đề xuất cải tiến tiếp theo

---

## 2. Khung Báo Cáo Thí Nghiệm (Lab Report)

- **Phần 1: Mục đích thí nghiệm (Lab Objectives)**
- **Phần 2: Trang thiết bị & Dụng cụ thí nghiệm (Apparatus & Tools)**
- **Phần 3: Trình tự thí nghiệm & Sơ đồ nối dây (Experimental Procedures)**
- **Phần 4: Số liệu thực nghiệm & Bảng đo đạc (Data & Measurements)**
- **Phần 5: Phân tích kết quả & Tính toán sai số (Analysis & Error Calculations)**
- **Phần 6: Trả lời câu hỏi củng cố & Kết luận (Questions & Conclusion)**

---

## 3. Khung Báo Cáo Kỹ Thuật / Đánh Giá Hệ Thống (Engineering Design & Trade-off Report — Preset `engineer`)

Phù hợp cho báo cáo thiết kế kiến trúc, chọn MCU/cảm biến, tối ưu firmware, hoặc tổng kết thử nghiệm kỹ thuật:

- **Trang Bìa & Mục Lục (`add_cover_page`, `add_toc`)**
- **1. Tóm Tắt Điều Hành (Executive Summary — BLUF)**
  - Kết luận chính, khuyến nghị phương án chọn, và các chỉ số tác động cốt lõi (độ trễ, RAM/Flash, chi phí).
- **2. Bối Cảnh & Ràng Buộc Kỹ Thuật (Context & Constraints)**
  - Yêu cầu chức năng/phi chức năng, giới hạn phần cứng/ngân sách/thời gian thực.
- **3. So Sánh Phương Án & Đánh Đổi (Alternatives & Trade-offs)**
  - Bảng so sánh định lượng các phương án; giải thích rõ chọn A thay vì B và cái giá phải trả.
- **4. Thiết Kế Chi Tiết & Hiện Thực Hóa (Detailed Design & Implementation)**
  - Sơ đồ kiến trúc/lưu đồ, cấu hình ngoại vi/giao thức, trích đoạn mã lõi (`add_code_block`).
- **5. Kết Quả Benchmark & Sai Số (Measurements & Validation)**
  - Điều kiện đo thực nghiệm, bảng số liệu đối chiếu mục tiêu vs đo thật, phân tích nguyên nhân sai lệch.
- **6. Rủi Ro, Giới Hạn & Bước Tiếp Theo (Risks & Next Steps)**
  - Liệt kê thẳng các trường hợp biên chưa xử lý và kế hoạch khắc phục.
- **Tài Liệu Tham Khảo (`add_references`)**
