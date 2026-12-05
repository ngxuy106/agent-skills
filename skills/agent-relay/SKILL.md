---
name: agent-relay
description: Theo dõi tiến độ task, chuyển đổi vai trò giữa Nhạc trưởng (Orchestrator) và Người làm/Phản biện (Worker) giữa Antigravity và OpenAI Codex qua bảng trạng thái dùng chung (.agent-relay/BOARD.md) và CLI an toàn chống lặp, chống đốt quota. Kích hoạt khi người dùng muốn phối hợp Antigravity với Codex, đổi vai nhạc trưởng/người làm, xem bảng task hoặc gọi /agent-relay.
---

# Agent Relay — Điều phối & Chuyển vai Antigravity ↔ Codex

Dùng một bảng theo dõi duy nhất tại `<project>/.agent-relay/BOARD.md` (`task.json` + `.gitignore` tự chặn commit) để **Antigravity** và **Codex** phối hợp có trật tự: luôn chỉ có **1 Nhạc trưởng** và **1 Người làm/Phản biện** tại mỗi thời điểm.

## Đường dẫn công cụ

```powershell
$RELAY = "C:\Users\PC\.gemini\config\skills\agent-relay\scripts\relay.py"
```

## Quy trình chuẩn

1. **Kiểm tra công cụ (lần đầu hoặc khi nghi lỗi):**
   ```powershell
   python $RELAY doctor
   ```
2. **Khởi tạo task & chọn vai ban đầu** (mặc định Antigravity = Nhạc trưởng, Codex = Người làm/Phản biện, trần 2 vòng):
   ```powershell
   python $RELAY --dir "<PROJECT_DIR>" init --title "Tên task" --orchestrator antigravity --worker codex --max-rounds 2 --step "Bước 1" --step "Bước 2"
   ```
3. **Xem trạng thái hiện tại** (ai đang là Nhạc trưởng, ai là Người làm, vòng gọi đã dùng, checklist):
   ```powershell
   python $RELAY --dir "<PROJECT_DIR>" status
   ```
4. **Cập nhật checklist từng bước:**
   ```powershell
   python $RELAY --dir "<PROJECT_DIR>" step add --title "Mô tả bước" --owner worker
   python $RELAY --dir "<PROJECT_DIR>" step set --id 1 --status in_progress --note "Đang xử lý"
   python $RELAY --dir "<PROJECT_DIR>" step set --id 1 --status done --note "Đã pass test"
   ```
5. **Giao việc hoặc nhờ phản biện cho agent còn lại:**
   - **Phản biện chỉ đọc (khuyên dùng cho review diff/thiết kế — không sửa file):**
     ```powershell
     python $RELAY --dir "<PROJECT_DIR>" dispatch --mode review --diff --prompt "Soi bug, edge case và rủi ro thiết kế"
     ```
   - **Giao thực thi gói việc hẹp (cho phép sửa file trong phạm vi):**
     ```powershell
     python $RELAY --dir "<PROJECT_DIR>" dispatch --mode work --files "src/a.py" --prompt "Triển khai hàm X và chạy test Y"
     ```
6. **Chuyển đổi vai trò Nhạc trưởng ↔ Người làm:**
   ```powershell
   python $RELAY --dir "<PROJECT_DIR>" swap --reason "Chuyển Codex làm nhạc trưởng review giai đoạn 2" --reset-rounds
   ```
   Hoặc chỉ định thẳng: `--orchestrator codex` hoặc `--orchestrator antigravity`.
7. **Đóng task khi hoàn tất:**
   ```powershell
   python $RELAY --dir "<PROJECT_DIR>" close --status done --note "Đã kiểm chứng xong"
   ```

## Quy tắc bắt buộc (Chống xung đột & Bảo vệ quota ChatGPT Plus)

- **1 chiều rõ ràng:** Chỉ **Nhạc trưởng** được phép chạy `dispatch` gọi **Người làm**. Agent được gọi tuyệt đối không gọi ngược lại `relay.py`, `agy`, hay `codex`.
- **Không sửa file đồng thời:** Khi Nhạc trưởng đang chỉnh sửa, chỉ gọi bên kia ở `--mode review` (ép `--sandbox read-only` với Codex, `--mode plan` với Antigravity). Khi gọi `--mode work`, Nhạc trưởng phải chờ xong rồi mới đọc diff và kiểm chứng.
- **Tôn trọng trần vòng gọi (`max_rounds`):** Mặc định tối đa **2 vòng**. Không dùng `--force-round` trừ khi người dùng yêu cầu rõ.
- **Đóng gói ngữ cảnh hẹp:** Dùng `--diff` hoặc `--files` đúng phạm vi thay vì yêu cầu quét lại toàn bộ repo.
- **Báo cáo rõ ràng:** Sau mỗi lần `swap` hoặc `dispatch`, hiển thị lại vai hiện tại, trạng thái bảng `.agent-relay/BOARD.md` và đường dẫn log vòng chạy (`.agent-relay/runs/...`).
