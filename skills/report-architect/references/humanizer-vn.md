# Bộ Quy Tắc Khử Văn AI Cho Báo Cáo Kỹ Thuật (Tiếng Việt & Tiếng Anh)

> *Kế thừa hệ thống 26 dấu hiệu văn AI từ [`blader/humanizer`](https://github.com/blader/humanizer) v4.0.0 (MIT, Siqi Chen, commit `a32f2440`) và mô hình phân cấp mức độ S1/S2/S3 từ [`daleseo/korean-skills/humanizer`](https://github.com/daleseo/korean-skills) v1.6.0 (MIT, DaleSeo), bản địa hóa cho báo cáo kỹ thuật & học thuật Tiếng Việt.*

**Nguyên tắc gốc:** Mô hình ngôn ngữ luôn chọn câu chữ trung bình phù hợp với số đông; người viết báo cáo kỹ thuật viết cho một bài toán cụ thể, giữ nguyên số liệu thật, và không vòng vo lấy trọng lượng bằng sáo ngữ.

---

## 1. Quy trình biên tập 3 bước (Thực hiện trên mọi bản nháp)

1. **Đánh dấu dấu hiệu (Mark):** Đọc lướt toàn bài hoặc chạy `scripts/slop_checker.py`, đánh dấu lỗi từ nặng (`S1`) đến nhẹ (`S2`, `S3`).
2. **Viết lại có chủ đích (Rewrite):** Cắt bỏ câu mở màn rỗng, tách hoặc gộp câu để tạo nhịp tự nhiên, thay từ sáo bằng chi tiết kỹ thuật cụ thể (hoặc `[ ]` nếu thiếu số liệu).
3. **Đối chiếu tính toàn vẹn (Fact-check):** Xác nhận 100% con số đo đạc, đơn vị (`ms`, `KB`, `V`, `MHz`), tên thanh ghi/API, trích dẫn `[1]`, khối code và công thức **không bị thay đổi hay làm tròn sai**.

---

## 2. Dấu hiệu S1 — Bắt buộc sửa ngay từ lần xuất hiện đầu

| Nhóm lỗi | Dấu hiệu nhận diện (AI-slop) | Cách sửa chuẩn người thật |
| :--- | :--- | :--- |
| **1. Mở màn sáo rỗng (Staging)** | *"Trong bối cảnh công nghệ phát triển mạnh mẽ..."*, *"Không thể phủ nhận..."*, *"In today's fast-paced world..."* | Xóa thẳng. Bắt đầu ngay bằng mục tiêu, vấn đề phần cứng/phần mềm hoặc kết quả đo. |
| **2. Tương phản giả ("Không chỉ X mà còn Y")** | *"Giải pháp này không chỉ tối ưu hiệu năng mà còn nâng cao độ ổn định..."* | Tách thành 1–2 nhận định có số liệu: *"Thuật toán giảm độ trễ từ 42 ms xuống 14 ms và giữ CPU dưới 35%."* |
| **3. Phóng đại & Từ rỗng (Inflation)** | *"đóng vai trò then chốt/xương sống"*, *"một cách hiệu quả/toàn diện/tối ưu"*, *"mở ra kỷ nguyên"*, *"nền tảng vững chắc"*, *delve, tapestry, seamless, pivotal* | Thay bằng tác dụng cụ thể: làm được gì, tiết kiệm bao nhiêu RAM/chu kỳ, giảm sai số bao nhiêu %. |
| **4. Sót lời thoại Chatbot (Leftovers)** | *"Dưới đây là báo cáo..."*, *"Hy vọng tài liệu này hữu ích..."*, câu kết kiểu *"Tóm lại, hệ thống đã sẵn sàng cho tương lai."* | Xóa sạch phần tự giới thiệu và câu kết tâng bốc; kết bằng giới hạn hiện tại hoặc bước thử nghiệm tiếp theo. |
| **5. Lặp tiêu đề ở câu đầu** | Tiêu đề `2.1 Cấu hình Timer` → Câu đầu: *"Trong phần này, chúng ta sẽ tìm hiểu về cấu hình Timer..."* | Đi thẳng vào cấu hình: *"TIM2 chạy ở xung nhịp 72 MHz với bộ chia PSC = 71 để tạo tick 1 ms."* |
| **6. Nói quá / Mượn uy tín mơ hồ** | *"Nhiều nghiên cứu chỉ ra..."*, *"Các chuyên gia đồng ý..."* (không trích nguồn) | Hoặc dẫn nguồn `[1]` / tên tài liệu chính thức, hoặc bỏ hẳn cụm dẫn chung chung. |

---

## 3. Dấu hiệu S2 — Kiểm soát tần suất & Nhịp điệu

- **Không in đậm nhãn cho mọi gạch đầu dòng:** Nếu một danh sách có 4+ mục đều dạng `- **Tính năng A:** mô tả...`, hãy chuyển về đoạn văn liên kết hoặc chỉ giữ **in đậm** ở bảng tra cứu thông số.
- **Phá vỡ bộ ba ép buộc (Rule of Three):** AI hay ghép đúng 3 tính từ/3 ý song song (*"nhanh chóng, an toàn và hiệu quả"*). Viết đúng số ý thực tế có dữ kiện (2 ý hoặc 4 ý), đừng nhồi cho đủ 3.
- **Hạn chế gạch nối dài (`—`) và dấu hai chấm:** Không nối mọi vế câu bằng `—`; ưu tiên dấu phẩy, ngoặc đơn hoặc tách câu ngắn.
- **Giảm danh từ hóa dịch máy:** Đổi *"tiến hành thực hiện việc đo đạc"* → *"đo"*; *"có khả năng cung cấp sự hỗ trợ"* → *"hỗ trợ"*.
- **Tạo độ biến thiên nhịp câu (Burstiness):** Tránh để 5–6 câu liên tiếp đều dài ~18–22 từ. Xen kẽ câu chốt ngắn (6–10 từ) với câu giải thích nguyên nhân (20–30 từ).

---

## 4. Dấu hiệu S3 — Tinh chỉnh ngữ cảnh

- **Cắt bớt liên từ chuyển đoạn rập khuôn:** Hạn chế mở đầu đoạn liên tiếp bằng *"Hơn nữa,"*, *"Bên cạnh đó,"*, *"Ngoài ra,"*, *"Tóm lại,"* khi mạch logic giữa 2 đoạn đã tự nối nhau.
- **Chủ thể rõ ràng:** Thay *"Việc cấu hình được thực hiện bởi người dùng"* → *"Nhóm cấu hình..."* hoặc *"Firmware khởi tạo..."*.

---

## 5. Ví dụ đối chiếu Trước / Sau (Báo cáo kỹ thuật)

| Bản nháp mùi AI (Trước) | Bản biên tập giống người viết (Sau) |
| :--- | :--- |
| *"Trong bối cảnh hệ thống nhúng ngày càng phát triển, giao tiếp UART đóng vai trò then chốt trong việc truyền dữ liệu. Giải pháp sử dụng DMA không chỉ giảm tải cho CPU một cách hiệu quả mà còn mở ra nền tảng vững chắc cho các ứng dụng thời gian thực."* | *"Khi baudrate đạt 921.600 bps, ngắt nhận từng byte khiến CPU chiếm tới 28% thời gian xử lý. Nhóm chuyển sang dùng DMA vòng (Circular DMA) kết hợp ngắt Idle Line, đưa mức chiếm dụng CPU xuống dưới 3% và không rớt gói tin khi thử truyền liên tục 10 phút."* |
| *"Dưới đây là các kết quả đạt được:<br>- **Hiệu năng:** Cải thiện đáng kể.<br>- **Độ ổn định:** Hoạt động mượt mà.<br>- **Khả năng mở rộng:** Dễ dàng nâng cấp."* | *"Thử nghiệm trên STM32F103C8T6 ghi nhận độ trễ trung bình 1,8 ms (sai số ±0,2 ms trên 500 mẫu). Hệ thống chạy liên tục 2 giờ không treo, nhưng bộ đệm 512 byte vẫn đầy nếu tốc độ gửi vượt 500 bản tin/giây."* |
