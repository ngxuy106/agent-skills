# 🏛️ QUY TẮC QUẢN TRỊ REPO GITHUB & ĐÓNG GÓI TOOL (REPO & TOOL HYGIENE)

Quy tắc này áp dụng bắt buộc cho mọi AI Agent hoạt động trong Workspace để ngăn chặn hoàn toàn tình trạng tạo file bừa bãi, làm rác ổ đĩa hoặc xáo trộn cấu trúc repository.

---

## 🎯 1. NGUYÊN TẮC BẤT DI BẤT DỊCH (CORE PRINCIPLES)

1. **Tuyệt đối cấm tạo file ở Root:** Không tạo bất kỳ file nháp, test tạm (`test.py`, `run.bat`, `temp.txt`) tại thư mục gốc Workspace hoặc Desktop.
2. **Cơ chế Dry-Run Preview:** Trước khi nạp Repo hoặc tạo cụm Tool mới, AI bắt buộc phải hiển thị cấu trúc cây thư mục dự kiến cho người dùng duyệt trước.
3. **Phân vùng cách ly 3 tầng:**
   - **Tầng nháp:** `.workspace/scratch/` (Chạy thử 1 lần, test tool, tự động xóa sau khi xong).
   - **Tầng công cụ chính quy:** `tools/<tool_name>/` (Đóng gói module chuẩn, có tài liệu hướng dẫn).
   - **Tầng mã nguồn ngoài:** `**/external/<repo_name>/` (Được bảo vệ bởi `.gitignore`, chỉ shallow clone `--depth 1`).

---

## 🔍 2. QUY TRÌNH NẠP REPO TỪ GITHUB (SAFE INGESTION PROTOCOL)

Khi người dùng yêu cầu tìm kiếm hoặc nạp repository từ GitHub, AI phải thực thi theo chuỗi 4 bước:

1. **Phân tích nội dung (Content Analysis):**
   - Đọc tên, mô tả, topics, ngôn ngữ chính và cấu trúc của repo.
   - Không chỉ dựa vào tên, mà đọc bản chất công nghệ để xếp đúng phân hệ.
2. **Hiển thị Dry-Run Preview:**
   - Trình bày bảng xem trước điểm đến:
     | Thông tin | Chi tiết |
     | :--- | :--- |
     | **Repository** | `owner/repo` |
     | **Phân hệ đích** | `tools/external/<name>` hoặc `<Module>/external/<name>` |
     | **Cơ chế bảo vệ** | Bắt buộc nằm trong vùng `external/` (đã có `.gitignore`) |
     | **Lệnh thực thi** | `git clone --depth 1 <url> <dest>` |
3. **Thực thi Shallow Clone an toàn:**
   - Chỉ clone nông (`--depth 1`) để tiết kiệm băng thông và dung lượng.
   - Tuyệt đối không clone vào Root hoặc thư mục mã nguồn chính.
4. **Cập nhật danh mục:**
   - Ghi nhận repo vào cache hoặc catalog của `repo_hub` để quản lý tập trung.

---

## 🛠️ 3. QUY TRÌNH TẠO MỚI HOẶC SỬA TOOL (TOOL SCAFFOLDING PROTOCOL)

Khi người dùng yêu cầu viết hoặc nâng cấp một công cụ tự động hóa:

1. **Thử nghiệm trong Sandbox:**
   - Toàn bộ script nháp, file dữ liệu giả định phải nằm trong `.workspace/scratch/`.
   - Chạy kiểm thử thực tế và xem log (Evidence-Based Verification).
2. **Đóng gói chuẩn hóa (Tool Modularization):**
   - Không để file script đơn lẻ trơ trọi tại `tools/`.
   - Bắt buộc tạo thư mục đóng gói:
     ```
     tools/<tool_name>/
     ├── __init__.py        # Khai báo package
     ├── cli.py             # Điểm tiếp nhận dòng lệnh (hoặc main.py)
     ├── core.py            # Logic nghiệp vụ độc lập
     └── README.md          # Hướng dẫn vận hành, cờ CLI & bảng phím tắt
     ```
3. **Đăng ký điểm gọi (Registry Integration):**
   - Tạo file entry point nhanh nếu cần (ví dụ: `tools/<tool_name>.py` gọi vào package).
   - Bổ sung lệnh tắt vào `boost.bat` để người dùng bấm số hoặc gõ CLI dùng được ngay.
   - Cập nhật thông tin vào `tools/README.md`.
4. **Hoàn trả môi trường (Cleanup):**
   - Dọn sạch toàn bộ file trung gian trong `.workspace/scratch/`.

---

## 🛡️ 4. KIỂM SOÁT AN TOÀN GIT & LƯU TRỮ

- Mọi thư mục thử nghiệm `.workspace/` và kho ngoài `**/external/*` phải luôn được khai báo trong `.gitignore`.
- Tuyệt đối không commit binary, file rác (`*.pyc`, `__pycache__`, `*.exe`, `*.log`) vào kho lưu trữ chính.
