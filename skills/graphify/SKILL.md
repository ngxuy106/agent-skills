---
name: graphify
description: >-
  Xây dựng và truy vấn bản đồ tri thức cục bộ (Knowledge Graph bằng Tree-sitter AST)
  cho codebase bằng CLI graphify (PyPI: graphifyy) giúp AI hiểu kiến trúc, call graph,
  god-nodes, vòng lặp phụ thuộc và tác động thay đổi mà không phải đọc/grep lặp lại toàn
  bộ source; đồng thời hỗ trợ xuất đồ thị sang HTML tương tác và Obsidian Vault cục bộ.
  Kích hoạt khi gọi /graphify hoặc khi người dùng muốn lập bản đồ codebase, giảm token
  đọc code, phân tích ảnh hưởng sửa hàm hoặc đồng bộ cấu trúc code sang Obsidian.
---

# Graphify — Bản đồ Tri thức Codebase & Liên kết Obsidian

Công cụ đã cài trên máy: `graphifyy` (`0.9.126`, Apache 2.0, Tree-sitter AST cục bộ hỗ trợ 26+ ngôn ngữ gồm C/C++, Python, Verilog, JS/TS, PowerShell, Rust, Go…).
Wrapper chuẩn Windows UTF-8 (tự tìm `graphify.exe` dù chưa thêm vào `PATH`):

```powershell
$GR = "C:\Users\PC\.gemini\config\skills\graphify\scripts\graphify_run.py"
```

---

## 1. Kiểm tra công cụ (Preflight)

```powershell
python $GR doctor
```

- Xác nhận vị trí `graphify.exe`, phiên bản và đường dẫn Obsidian Vault hiện tại (mặc định `C:\New folder\Obidian_emhuy`, đọc tự động từ `%APPDATA%\obsidian\obsidian.json`).
- Nếu máy khác chưa cài: `python -m pip install --user graphifyy`.

---

## 2. Nguyên tắc đọc Code tiết kiệm Token (Graph-First)

Khi làm việc trong dự án **đã có `graphify-out/graph.json`**:
1. **Xem tổng quan kiến trúc trước:**
   ```powershell
   python $GR overview "<PROJECT_ROOT>"
   ```
   *(Đọc phần đầu `GRAPH_REPORT.md`, top `god-nodes` và phát hiện `cycles` import vòng.)*
2. **Truy vấn đúng câu hỏi thay vì đọc/grep mù cả repo:**
   ```powershell
   python $GR query "<PROJECT_ROOT>" "<câu hỏi kiến trúc hoặc luồng gọi>" --depth 2 --budget 2000
   python $GR explain "<PROJECT_ROOT>" "<TênHàmHoặcClass>"
   python $GR path "<PROJECT_ROOT>" "<NodeA>" "<NodeB>"
   python $GR affected "<PROJECT_ROOT>" "<NodeSẽSửa>" --depth 2
   ```
3. Chỉ mở `read_file` vào đúng file và vùng dòng liên quan sau khi đã khoanh vùng từ graph.

---

## 3. Xây dựng, Cập nhật & Xuất Trực quan

Chạy bằng wrapper `graphify_run.py` (tự gọi `graphify extract . --code-only` cho lần đầu hoặc `graphify update .` khi cập nhật — **100% AST cục bộ, không cần API key**):

- **Tạo mới / cập nhật đồ thị AST cục bộ:**
  ```powershell
  python $GR build "<PROJECT_ROOT>"
  ```
- **Tạo kèm đồ thị HTML tương tác (`graphify-out/graph.html`):**
  ```powershell
  python $GR build "<PROJECT_ROOT>" --html
  ```
- **Xuất an toàn sang Obsidian Vault (`<Vault>\Graphify\<ten_du_an>`):**
  ```powershell
  python $GR build "<PROJECT_ROOT>" --obsidian --name "<ten_du_an>"
  ```
  - Xuất notes `.md` (có `[[wikilinks]]`) + `.canvas` vào **thư mục con cô lập** `C:\New folder\Obidian_emhuy\Graphify\<ten_du_an>`, tuyệt đối không chạm ghi chú viết tay khác.
  - Mở **Obsidian → Graph View** và lọc `path:Graphify/<ten_du_an>` để xem mạng lưới riêng dự án đó.
- **Tạo lại toàn bộ sau khi xóa/refactor lớn:** thêm `--force`.
- **Các lệnh xuất nâng cao khác của CLI `0.9.126`** *(chạy trực tiếp bằng `graphify.exe` trong `<PROJECT_ROOT>`)*:
  - Call-flow Mermaid HTML: `graphify export callflow-html .`
  - D3 Collapsible Tree HTML: `graphify tree --graph graphify-out/graph.json`
  - Đo mức tiết kiệm token: `graphify benchmark graphify-out/graph.json`

---

## 4. Quy tắc an toàn bắt buộc

- **Không tự chạy** `graphify install`, `graphify antigravity install` hay `graphify codex install` để tránh ghi đè `GEMINI.md` / `AGENTS.md` / `.agents/rules` hiện có.
- **Không tự cài** `graphify hook install` (git hook) nếu người dùng chưa xác nhận rõ ràng.
- **Ưu tiên `--code-only` (AST cục bộ):** không chạy chế độ gửi tài liệu/ảnh nhạy cảm lên LLM ngoài khi chưa hỏi người dùng.
- **Giữ sạch Git:** kiểm tra `.gitignore` của dự án và hỏi người dùng muốn ignore `graphify-out/` hay commit nó.

---

## 5. Kiểm chứng (Validation)

Sau mỗi lần chạy `build` hoặc xuất Obsidian, luôn kiểm chứng bằng output thực tế:
1. `graphify-out/graph.json` tồn tại, `nodes > 0`, `edges > 0`.
2. `graphify-out/GRAPH_REPORT.md` tồn tại và dung lượng `> 0`.
3. Nếu xuất HTML: xác nhận `graphify-out/graph.html` tồn tại (`> 0` bytes).
4. Nếu xuất Obsidian: xác nhận thư mục `<Vault>\Graphify\<ten_du_an>` có file `.md` và không làm thay đổi thư mục khác trong Vault.
