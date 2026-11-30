# Mẫu Tùy Chọn Cá Nhân (`EXTEND.md`)

Đặt file tên `EXTEND.md` vào một trong 2 vị trí (ưu tiên theo thứ tự):
1. Theo dự án: `<thư_mục_dự_án>/.agents/academic-pdf-translator/EXTEND.md`
2. Toàn cục: `~/.gemini/config/skills/academic-pdf-translator/EXTEND.md` (hoặc `<SKILL_DIR>/EXTEND.md`)

Tham số truyền qua CLI luôn ghi đè giá trị trong `EXTEND.md`.

```yaml
---
engine: auto
mode: fast
service: bing
glossary_mode: first
lang_in: en
lang_out: vi
layout_backend: pdf2zh-babeldoc
model: gemini-3.8-flash

glossary:
  - Kernel: Nhân hệ điều hành
  - System call: Lời gọi hệ thống
  - Interrupt Service Routine: Trình phục vụ ngắt
  - Direct Memory Access: Truy cập bộ nhớ trực tiếp
---
```
