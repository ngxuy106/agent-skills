# Agent Skills Collection (`ngxuy106/agent-skills`)

Bộ sưu tập 16 Agent Skills chuẩn cấu trúc `skills/<skill-name>/SKILL.md`, tương thích đa công cụ và đa mô hình AI (Google Antigravity, Gemini CLI, Claude Code, Cursor, OpenAI Codex, ChatGPT/Claude Projects).

## Danh sách Skills

| Skill | Mô tả ngắn | Entry point |
| :--- | :--- | :--- |
| `academic-pdf-translator` | Dịch PDF học thuật / giáo trình Anh–Việt (nhánh DOCX Rebuilder + nhánh BabelDOC/pdf2zh), bảo toàn công thức, bảng, hình và từ điển song ngữ | [`skills/academic-pdf-translator/SKILL.md`](skills/academic-pdf-translator/SKILL.md) |
| `agent-relay` | Theo dõi tiến độ task, điều phối & đổi vai giữa Antigravity và OpenAI Codex qua `.agent-relay/BOARD.md` và CLI chống lặp | [`skills/agent-relay/SKILL.md`](skills/agent-relay/SKILL.md) |
| `ai` | Điều phối song song Antigravity và Codex (`/ai`), tự ghi sổ hội thoại toàn cục và theo dõi trên giao diện 2 bảng | [`skills/ai/SKILL.md`](skills/ai/SKILL.md) |
| `cad3d` | Thiết kế mô hình CAD 3D tham số bằng Python (`build123d`), kiểm định lưới kín khối và xuất `.stl`/`.step`, PNG 4 góc & HTML 3D viewer | [`skills/cad3d/SKILL.md`](skills/cad3d/SKILL.md) |
| `embedded-firmware` | Quy trình kỹ thuật firmware nhúng STM32 / ESP32 v3.2 (Review-First L0–L4, Iron Laws, Selective Host TDD, Two-Stage Review, benchmark) | [`skills/embedded-firmware/SKILL.md`](skills/embedded-firmware/SKILL.md) |
| `graphify` | Xây dựng và truy vấn bản đồ tri thức codebase (Knowledge Graph Tree-sitter AST) bằng `graphify`, xuất HTML tương tác & Obsidian | [`skills/graphify/SKILL.md`](skills/graphify/SKILL.md) |
| `kicad-pcb` | Thiết kế, sửa và review KiCad schematic & PCB layout từ ERC/DRC đến BOM, Gerber kèm script thu thập evidence | [`skills/kicad-pcb/SKILL.md`](skills/kicad-pcb/SKILL.md) |
| `master-notion` | Thiết kế & quản trị Notion qua Notion MCP (Modular Dashboard, Formula 2.0, kiểm định hiển thị) | [`skills/master-notion/SKILL.md`](skills/master-notion/SKILL.md) |
| `nlm-skill` | Tương tác & tự động hóa NotebookLM qua `nlm` CLI hoặc MCP (nạp nguồn, truy vấn, tạo report/quiz/mindmap) | [`skills/nlm-skill/SKILL.md`](skills/nlm-skill/SKILL.md) |
| `report-architect` | Tạo báo cáo kỹ thuật / đồ án / Lab chuẩn Word (Times New Roman 14pt, lề A4 3-2-2-2 cm, mục lục, đánh số trang) và khử văn AI Việt–Anh | [`skills/report-architect/SKILL.md`](skills/report-architect/SKILL.md) |
| `skilldev` | Tìm kiếm, thẩm định và đóng gói skill mới từ cộng đồng (`skilld.dev`, GitHub, Marketplace) | [`skills/skilldev/SKILL.md`](skills/skilldev/SKILL.md) |
| `study` | Cố vấn học tập kỹ thuật đại học bám sát giáo trình NotebookLM, datasheet và barem chấm | [`skills/study/SKILL.md`](skills/study/SKILL.md) |
| `tech-brief` | Tổng hợp bản tin xu thế công nghệ & Edge AI hằng ngày bằng tiếng Việt (Python stdlib-only, 42 nguồn mở, HTML tự chứa, kho lưu trữ Obsidian) | [`skills/tech-brief/SKILL.md`](skills/tech-brief/SKILL.md) |
| `ubuntu` | Tự động hóa giải bài tập và lập trình C chuẩn POSIX Linux trên máy ảo Ubuntu VirtualBox (Shared Folder) | [`skills/ubuntu/SKILL.md`](skills/ubuntu/SKILL.md) |
| `uidesign` | Thiết kế, nâng cấp, tinh gọn và kiểm định giao diện web/dashboard (`frontend-design` + `impeccable` + nhánh mở rộng IoT/ESP32) | [`skills/uidesign/SKILL.md`](skills/uidesign/SKILL.md) |
| `workflow-architect` | Thiết kế sơ đồ khối, luồng thuật toán và kiến trúc hệ thống bằng Mermaid hoặc xuất ảnh HD qua Python `diagrams` | [`skills/workflow-architect/SKILL.md`](skills/workflow-architect/SKILL.md) |

---

## Quy tắc chung (`rules/`)

| Tệp | Mô tả | Đường dẫn |
| :--- | :--- | :--- |
| `GEMINI.md` | Global Agent Rules v2.1 (ưu tiên, giao tiếp, code, kiểm chứng, ranh giới an toàn) | [`rules/GEMINI.md`](rules/GEMINI.md) |
| `embedded-firmware-v31-review.md` | Quy tắc review-first cho firmware nhúng | [`rules/embedded-firmware-v31-review.md`](rules/embedded-firmware-v31-review.md) |
| `repo-and-tool-hygiene.md` | Quy tắc quản trị repo GitHub & đóng gói tool | [`rules/repo-and-tool-hygiene.md`](rules/repo-and-tool-hygiene.md) |

---

## Cài đặt cho các công cụ & mô hình khác nhau

### 1. Cài nhanh bằng Vercel Skills CLI (đa nền tảng)
```bash
npx skills add ngxuy106/agent-skills
```

### 2. Clone trực tiếp theo từng AI Coding Agent
```bash
git clone https://github.com/ngxuy106/agent-skills.git
```

Sao chép thư mục con trong `skills/` vào đúng thư mục skill của công cụ bạn dùng:

- **Google Antigravity / Gemini CLI:**
  - Toàn cục: `~/.gemini/config/skills/` (Windows: `%USERPROFILE%\.gemini\config\skills\`)
  - Theo dự án: `<project>/.agents/skills/`
- **Claude Code:**
  - Toàn cục: `~/.claude/skills/`
  - Theo dự án: `<project>/.claude/skills/`
- **Cursor:**
  - Theo dự án: `<project>/.cursor/skills/` hoặc `<project>/.agents/skills/`
- **OpenAI Codex:**
  - Toàn cục: `~/.codex/skills/`
  - Theo dự án: `<project>/.agents/skills/`

### 3. Dùng trên giao diện Web (ChatGPT Projects, Claude Projects, Gemini Gems)
Với các nền tảng web không hỗ trợ đọc thư mục skill tự động, tải lên trực tiếp file `SKILL.md` và các file trong `references/` của skill tương ứng vào phần **Project Instructions / Knowledge** của dự án.

---

## Cài đặt môi trường Python (cho các skill có `scripts/`)

```bash
pip install -r requirements.txt
```

> **Lưu ý cấu hình cá nhân (`EXTEND.md`):** Các file `EXTEND.md`, `.env`, cache `*.sqlite` được liệt kê trong `.gitignore` để bạn thoải mái tùy biến thông tin cá nhân (tác giả, đơn vị, glossary riêng) trên máy mà không bị đẩy lên Git.
