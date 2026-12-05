---
name: ubuntu
description: >-
  Tu dong hoa giai bai tap va lap trinh C truc tiep tren may ao Ubuntu VirtualBox (Shared Folder).
  Doc de bai tu comment dau tep .c, lap trinh chuan POSIX Linux C kieu sinh vien moi hoc (chen nhan xet
  khong dau ngan gon, toc do go bien thien, khung lai suy nghi, go lech QWERTY bam Backspace sua lai).
  Tuyet doi khong go lai comment de bai dau tep vao nano. Tich hop co che Pause doc code khong lam xao tron hay lap dong. Kich hoat bang lenh /ubuntu <ten_file.c>.
---

# 🐧 Skill: Ubuntu VirtualBox Live C Coder & Ghost Typer (Student Beginner Edition)

Skill này biến Antigravity thành trợ lý lập trình hệ thống Linux và giải bài tập C trực tiếp trên máy ảo **Ubuntu VirtualBox**, kết hợp giữa:
1. **Bộ não giải thuật C chuẩn POSIX**: Lập trình hoàn chỉnh các bài toán Process, Fork, Exec, Wait, Pthread, Mutex, File I/O, IPC và Mô hình song song Foster.
2. **Bộ chuyển đổi phong cách sinh viên (`student_styler.py`)**: Viết code gọn gàng, tự nhiên, không chèn các comment AI vụn vặt thừa thãi, tối ưu phím thụt lề Tab và loại bỏ dấu tiếng Việt tránh lỗi font.
3. **Động cơ gõ phím Ghost Typer sinh học (`typer_engine.py`)**: Bơm mã quét phím scancode vào máy ảo Ubuntu với các đặc tính sinh học chân thực của người mới học (tốc độ biến thiên, khựng lại suy nghĩ khi xuống dòng hoặc mở ngoặc `{`, gõ nhầm phím lân cận QWERTY, gõ chạy trước 1-2 ký tự rồi bấm Backspace xóa sửa lại).
4. **Bộ bảo vệ chống tràn phím & Đồng bộ thời gian thực (`sync_guard.py`)**:
   - **NanoGuard**: Tự động nhận diện cửa sổ `nano` trên màn hình. Nếu bạn thu nhỏ terminal hoặc thoát ra ngoài bash, AI lập tức khóa phím, tuyệt đối **không gõ tràn lệnh ra terminal/bash**.
   - **SmartDiffTracker (`Ctrl + O`)**: Khi bạn lưu file trong `nano` (`Ctrl + O` -> `Enter`), AI lập tức đọc lại file thực tế trên đĩa, so sánh diff với code mẫu, tự động nhận diện bạn đang ở đâu và cần gõ tiếp phần nào, tự động nhảy cóc qua những đoạn bạn đã tự gõ hoặc sửa đổi!
5. **Tấm chắn khóa phím vật lý vào VirtualBox (`keyboard_shield.py`)**: Khi AI đang gõ trên Ubuntu, toàn bộ phím vật lý của bạn gõ vào cửa sổ VirtualBox sẽ được **chặn lại $100\%$**, bạn bấm nhầm hay đè phím cũng hoàn toàn không ảnh hưởng đến AI! Chuột vẫn dùng $100\%$ bình thường để bạn click chuyển đổi chế độ.
6. **Cơ chế Pause đọc code im lặng 100% (`copilot_engine.py`)**: Tạm dừng và tiếp tục tức thì bằng chuột (click icon Desktop / Taskbar) hoặc phím cứng mà không phát ra bất kỳ âm thanh nào. Khi chuyển sang chế độ người dùng, bàn phím vật lý lập tức mở khóa để bạn gõ bình thường!

---

## 🧭 Quy trình thực thi chuẩn (SOP) khi nhận lệnh `/ubuntu <tên_tệp>`

Khi người dùng nhập lệnh `/ubuntu <file>` (ví dụ `/ubuntu bai1.c` hoặc `/ubuntu lab4.c`):

```mermaid
flowchart TD
    classDef in fill:#1e293b,stroke:#38bdf8,stroke-width:2px,color:#f1f5f9;
    classDef proc fill:#332a15,stroke:#f59e0b,stroke-width:2px,color:#fef3c7;
    classDef dec fill:#3b181e,stroke:#f43f5e,stroke-width:2px,color:#ffe4e6;
    classDef out fill:#143324,stroke:#10b981,stroke-width:2px,color:#d1fae5;

    In["📥 1. TIEP NHAN<br/>Lenh /ubuntu file.c"]:::in --> Read["📖 2. DOC DE BAI<br/>Quet comment dau file"]:::proc
    Read --> Solve["🧠 3. THIET KE CODE<br/>POSIX C + Student Style"]:::proc
    Solve --> Sync["💾 4. GHI DONG BO<br/>Luu file tren dia"]:::proc
    Sync --> Type["⌨️ 5. GHOST TYPER<br/>Mo phong nguoi moi hoc"]:::dec
    Type --> Run["🚀 6. HOAN TAT<br/>Huong dan bien dich gcc"]:::out
```

| Bước | Hành động cụ thể | Công cụ thực hiện |
| :--- | :--- | :--- |
| **1. Tiếp nhận** | Nhận tên file `.c` cần làm bài trong thư mục `Ubuntu/` | Câu lệnh `/ubuntu <tên_file>` |
| **2. Đọc đề bài** | Trích xuất yêu cầu bài toán từ comment đầu file hoặc yêu cầu trong chat | Tool `view_file` |
| **3. Thiết kế code** | Viết code C POSIX Linux, chuyển qua bộ `student_styler.py` để bổ sung nhận xét không dấu | Module `student_styler.py` |
| **4. Ghi đồng bộ** | Lưu bản code hoàn chỉnh xuống file chia sẻ `Ubuntu/<file>.c` trên Windows | Tool `write_to_file` |
| **5. Ghost Typer** | Đếm ngược 5 giây, gõ vào cửa sổ `nano` trên máy ảo Ubuntu với nhịp độ người mới học | `runner.py` / `copilot_engine.py` |
| **6. Hoàn tất** | Cung cấp lệnh `gcc` và phím tắt lưu file (`Ctrl+O`, `Enter`, `Ctrl+X`) cho người dùng | Hướng dẫn cuối turn |

---

## 📋 Chi tiết các bước thực hiện của Agent

### Bước 1: Định vị và đọc nội dung tệp
- Tìm tệp trong thư mục chia sẻ: `C:\New folder\Lập trình nâng cao\Ubuntu\<tên_tệp>`.
- Dùng `view_file` đọc tệp để trích xuất đề bài nằm trong comment `// ...` hoặc `/* ... */`.

### Bước 2: Lập trình mã nguồn C hoàn chỉnh & Định hình phong cách sinh viên
- Viết mã nguồn C đáp ứng đầy đủ yêu cầu:
  - Có đầy đủ các thư viện cần thiết (`<stdio.h>`, `<stdlib.h>`, `<unistd.h>`, `<pthread.h>`, `<sys/wait.h>`...).
  - Kiểm tra giá trị trả về của các hàm hệ thống (`fork()`, `malloc()`, `pthread_create()`).
  - Đảm bảo `return 0` và giải phóng tài nguyên.
- Áp dụng `student_styler.py`:
  - Thêm các dòng chú thích ngắn gọn không dấu: `// tao tien trinh con`, `// kiem tra loi tao tien trinh`, `// tien trinh con thuc hien`, `// tien trinh cha`, `// cho tien trinh con ket thuc`.
  - Giữ chuỗi in `printf` ở dạng không dấu để terminal Linux hiển thị sạch sẽ không vỡ font.
- Dùng `write_to_file` lưu lại tệp trên Windows để Shared Folder đồng bộ ngay vào Ubuntu.

### Bước 3: Kích hoạt động cơ Ghost Typer
> [!IMPORTANT]
> **KỶ LUẬT BẤT DI BẤT DỊCH: KHÔNG BAO GIỜ GÕ LẠI COMMENT ĐỀ BÀI Ở ĐẦU TỆP (ZERO HEADER DUPLICATION)**  
> Phần comment ở đầu file (`// ...` hoặc `/* ... */`) chính là đề bài do người dùng tự tay nhập sẵn trong `nano`.  
> Khi AI kích hoạt Ghost Typer, **TUYỆT ĐỐI KHÔNG gõ lại khối comment đề bài này vào `nano`**.  
> Module `copilot_engine.py` tự động lọc bỏ toàn bộ các dòng comment đề bài đầu tệp và bắt đầu gõ trực tiếp từ dòng mã nguồn đầu tiên (ví dụ `#include <stdio.h>`...).

- Chạy kịch bản gõ phím giả lập thông qua terminal:
  ```powershell
  python "C:\Users\PC\.gemini\config\skills\ubuntu\scripts\runner.py" "C:\New folder\Lập trình nâng cao\Ubuntu\<tên_tệp>"
  ```
- **Hành vi sinh học người mới học**:
  - Đếm ngược 5 giây thông báo người dùng click chuột vào cửa sổ `nano`.
  - Tốc độ gõ biến thiên tự nhiên: `110ms - 260ms`/ký tự (chậm rãi, chân thực).
  - Ngập ngừng suy nghĩ: `0.9s - 2.2s` ở đầu dòng mới, `0.6s - 1.2s` khi mở ngoặc nhọn `{` hoặc trước khi truyền tham số cho hàm hệ thống.
  - Tỉ lệ gõ sai chân thực `typo_rate = 8.0%`:
    - Gõ lệch vào phím bên cạnh trên bàn phím QWERTY, dừng 0.3s - 0.48s nhận ra, bấm Backspace sửa lại.
    - Gõ chạy trước 1 ký tự (run-ahead typo) rồi lùi lại 2 lần Backspace để sửa.
    - Bấm đúp phím ngẫu nhiên (double-tap) rồi xóa bớt 1 ký tự thừa.

### Bước 4: Hướng dẫn biên dịch và nghiệm thu
- Hướng dẫn người dùng thao tác lưu file trong `nano` (`Ctrl + O` -> `Enter` -> `Ctrl + X`).
- Cung cấp sẵn lệnh biên dịch để copy-paste trên terminal Ubuntu:
  ```bash
  gcc <tên_tệp> -o <tên_chương_trình> -lpthread && ./<tên_chương_trình>
  ```

---

## ⏸️ Cơ chế Tạm Dừng Đọc Code (Non-Destructive Pause)

Biểu tượng phím tắt chuyên dụng mang tên **`Chuyen_Doi_AI_Nguoi`** nằm ngay trên **Màn hình chính Desktop** và **Start Menu** của bạn:

```
C:\Users\PC\OneDrive - vnu.edu.vn\Desktop\Chuyen_Doi_AI_Nguoi.lnk
```

### 🎯 Các cách chuyển đổi TẠM DỪNG / TIẾP TỤC (Áp dụng cho MỌI bài tập & Lưu vĩnh viễn):
1. **Bạn muốn tạm dừng để đọc code:**
   - **Cách 1 (Khuyên dùng):** Nhấn phím cứng **`F8`** (phím đơn cực kỳ nhanh, không bị xung đột với Linux nano hay Windows).
   - **Cách 2:** Nhấn tổ hợp phím toàn cục Windows **`Ctrl + Alt + P`** (Windows Explorer tự động nhận diện toàn hệ thống kể cả khi khởi động lại máy).
   - **Cách 3:** Nhấn phím cứng **`Play/Pause (▶||)`** ngay trên NumLock của bàn phím Lenovo LOQ, hoặc **`PrtSc`**, hoặc **`Pause/Break`**.
   - **Cách 4:** Nhấp chuột vào icon **`Chuyen_Doi_AI_Nguoi`** trên Desktop hoặc Taskbar.
   - 🔇 **Chuyển đổi im lặng (Silent):** Đã tắt hoàn toàn tiếng Beep âm thanh theo yêu cầu, đảm bảo êm ái tuyệt đối trong phòng thi hoặc lớp học.
   - 👉 **Cam kết bảo toàn:** AI lập tức đứng yên ngay tại vị trí hiện tại. AI **không sửa file, không xóa code, không làm xáo trộn** bất kỳ nội dung nào. Bạn thoải mái lăn chuột và đọc mã nguồn trong `nano`.

2. **Bạn muốn AI tiếp tục gõ tiếp:**
   - Nhấn lại **`F8`**, hoặc **`Ctrl + Alt + P`**, hoặc **`Play/Pause`**, hoặc nhấp lại icon `Chuyen_Doi_AI_Nguoi`.
   - 🔇 **Chuyển đổi im lặng (Silent):** Tiếp tục gõ ngay lập tức trong im lặng.
   - 👉 AI tiếp tục gõ ngay từ đúng ký tự tiếp theo một cách mượt mà, **tuyệt đối không bị nhảy dòng hay lặp lại những dòng đã gõ**!

3. **Hủy bỏ hoàn toàn:**
   - Nhấn phím **`F9`** hoặc phím **`Stop (■)`** trên đầu phím `[/]` của bàn phím Lenovo LOQ.

### 🛡️ Cơ chế bền bỉ qua mọi lần khởi động lại máy ("Tắt máy & Bật lại máy"):
- **Cờ trạng thái toàn cục duy nhất:** Đặt cố định tại `C:\New folder\Lập trình nâng cao\Ubuntu\.copilot_pause`. Bất kể bài tập nằm ở thư mục con nào (`ttt1/ontap1/`, `lab4/`, `de_thi/...`), toàn bộ hệ thống đều đồng bộ vào đúng cờ này.
- **Tự động dọn dẹp cờ cũ:** Khi chạy lệnh `/ubuntu <tên_file>`, hệ thống tự động dọn sạch các cờ tồn đọng cũ từ phiên trước (nếu bạn tắt máy khi đang Pause), đảm bảo bài mới luôn bắt đầu gõ bình thường.
- **Shortcut Windows Shell vĩnh viễn:** Hotkey `Ctrl + Alt + P` được lưu trực tiếp vào Windows Shell `.lnk` ở cả Desktop và Start Menu Programs, tự động kích hoạt mỗi khi Windows khởi động.

---

## 🛠️ Cấu trúc thư mục Skill

```
C:\Users\PC\.gemini\config\skills\ubuntu/
├── SKILL.md                  # Tài liệu hướng dẫn quy chuẩn và vận hành
└── scripts/
    ├── typer_config.py       # BẢNG CẤU HÌNH GÕ PHÍM: Tự do chỉnh tốc độ, tỉ lệ gõ nhầm & độ trễ
    ├── student_styler.py     # Bộ chuẩn hóa phong cách C sinh viên & chú thích không dấu
    ├── typer_engine.py       # Lớp điều khiển bàn phím phần cứng & mô phỏng lỗi gõ sinh học
    ├── sync_guard.py         # NanoGuard chống tràn phím & SmartDiffTracker theo dõi Ctrl+O
    ├── keyboard_shield.py    # Tấm chắn khóa phím vật lý vào VirtualBox khi AI đang gõ
    ├── copilot_engine.py     # Động cơ Dual-Mode Co-Pilot & cơ chế Pause bảo toàn code
    ├── runner.py             # Điểm khởi chạy CLI chính
    ├── taskbar_copilot.py    # Thanh điều khiển nổi Windows Always-on-Top
    ├── toggle_copilot.py     # Kịch bản xử lý phím tắt Taskbar / Desktop
    ├── clean_and_complete_c.py # Công cụ tự động khôi phục cú pháp C
    └── test_suite.py         # Bộ kiểm thử tự động toàn diện
```
