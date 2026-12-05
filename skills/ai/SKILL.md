---
name: ai
description: Lệnh điều phối song song Antigravity và Codex (/AI hoặc /ai). Chỉ kích hoạt cho các cuộc hội thoại người dùng yêu cầu cả 2 AI cùng làm hoặc tương tác; tự ghi sổ hội thoại toàn cục (~/.agent-relay/sessions) để xem tường minh trên giao diện 2 bảng (http://127.0.0.1:8765) và PowerShell Monitor.
---

# /AI — Hội thoại Song song Antigravity ⇄ Codex

Chỉ dùng cho những cuộc hội thoại mà người dùng gõ `/AI` yêu cầu **cả Antigravity và Codex cùng làm / trao đổi** (không ghi các chat thông thường). Mọi dữ liệu lưu gọn ở `~/.agent-relay/sessions/` nên **không tạo file rác trong thư mục dự án**.

## Công cụ

```powershell
$RELAY = "C:\Users\PC\.gemini\config\skills\agent-relay\scripts\relay.py"
$WATCH = "C:\Users\PC\.gemini\config\skills\agent-relay\scripts\watch.ps1"
```

## Quy trình chuẩn khi người dùng gõ `/AI <yêu cầu>` (trên Antigravity App)

1. **Mở 1 cuộc hội thoại `/AI` mới** (nếu là yêu cầu mới; nếu đang nối tiếp ngay cùng chủ đề thì bỏ qua bước này và dùng `--conv current`):
   ```powershell
   python $RELAY start --title "<Tóm tắt ngắn>" --cwd "<PROJECT_DIR>" --orchestrator antigravity --prompt "<Nguyên văn yêu cầu /AI của người dùng>"
   ```
2. **Ghi rõ việc Antigravity đang làm / vừa làm xong** lên cột trái (để người dùng nhìn thấy tường minh):
   ```powershell
   python $RELAY log --conv current --agent antigravity --kind work --text "<Tóm tắt việc Antigravity đang làm hoặc kết quả>"
   ```
3. **Gọi Codex thực hiện phần việc của Codex** (mọi câu hỏi, live stream, model, thời gian và token tự hiện sang cột phải):
   ```powershell
   python $RELAY ask --conv current --from antigravity --to codex --mode review --effort medium --diff --prompt "<Yêu cầu cụ thể cho Codex>"
   ```
   *(Dùng `--mode work` nếu cho Codex sửa file; dùng `--prompt-file` nếu yêu cầu dài hoặc có dấu ngoặc kép.)*
4. **Đổi vai Nhạc trưởng ↔ Người làm** (nếu người dùng yêu cầu):
   ```powershell
   python $RELAY swap --conv current --reason "<Lý do>"
   ```
5. **Xem trực tiếp:**
   - Web UI 2 bảng: `http://127.0.0.1:8765` (tự theo dõi cuộc hội thoại `/AI` mới nhất).
   - PowerShell: `powershell -ExecutionPolicy Bypass -File $WATCH` (thêm `-Once` để xem nhanh 1 khung).

## Quy tắc an toàn

- Cấm gọi vòng tròn: bên được gọi qua `ask` không được gọi ngược lại `relay.py`, `agy` hay `codex`.
- Không sửa file đồng thời giữa 2 bên; ưu tiên `--mode review` khi chỉ cần phản biện.
- Kiểm tra hạn mức bằng `python $RELAY doctor` khi cần theo dõi quota ChatGPT Plus.
