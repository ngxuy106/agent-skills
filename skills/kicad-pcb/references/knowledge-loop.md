# Vòng lặp Tri thức Đa Bo & Kiểm định Lỗi Ẩn (`K01–K08`)

## 1. Tra cứu Kho Tri thức Obsidian Trước khi Thiết kế / Review
Trước khi lập schematic, bố trí linh kiện, cấu hình `.kicad_dru` hoặc review board mới, tra cứu các trụ cột liên quan trong kho tri thức (Obsidian Vault của bạn):
- `00 - Ma trận Đối chiếu Đa Bo (Cross-Board Loop).md` — so sánh định lượng đa bo theo số lớp, cỡ via, mật độ GND via, khoảng cách tụ decoupling, hình học đi dây (`per_layer_routing`, `return_via_by_class`, `via_budget_by_class`, `junction_and_stub_topology`, `meander_and_length_matching`) và bẫy thực tế.
- `01` → `07` (7 trụ cột, trọng tâm `05 - Đi dây (Routing).md` với 14 playbook đi dây nguyên tử trong `Kỹ thuật & Pattern/`, gồm 4 playbook mới: `Phân lớp & Đi dây Vuông góc`, `Căn Chiều dài Serpentine-Trombone & Chống Stub T-Junction`, `Đi dây Nguồn Công suất, Hot-Loop Buck & Đường Cảm biến Kelvin`, `Thoát Chân BGA-QFN`) + `Lỗi ẩn & Kiểm định/`.
- Tuyệt đối **không sao chép mù `W/S`** từ bo tham chiếu nếu khác stackup hoặc nhà gia công; luôn gắn nhãn `Chưa khóa fab` khi chưa chọn bảng stackup thật.

## 2. Quy trình Vòng lặp Đối chiếu Đa Bo (Cross-Board Loop)
Khi phân tích thêm một bo tham chiếu mới (KiCad, Altium qua `kicad-cli pcb import --format altium`, hoặc Allegro qua ODB++):
1. **Ingest Read-Only:** Giữ nguyên file gốc trong `02_Training_Data/<ten_bo>/`; không lưu đè để tránh âm thầm nâng định dạng KiCad.
2. **Trích xuất Chuẩn hóa:** Chạy `verify_project.py` (ERC/DRC; truyền `--output <thư-mục-mới>` nếu muốn lưu cố định), `pcb_teardown_extract.py` (dùng `"C:\Program Files\KiCad\10.0\bin\python.exe"` cho `.kicad_pcb`, hoặc `odb_ipc_extract.py` cho ODB++), `pcb_routing_analyzer.py` (dùng KiCad Python cho `.kicad_pcb`, System Python cho ODB++), và `pcb_block_analyzer.py` ra `03_Training_Output/<ten_bo>/`.
3. **Đối chiếu Ngang:** So số đo mới với `00 - Ma trận Đối chiếu Đa Bo` và các Atomic Notes hiện có; nếu phát hiện xung đột hoặc ngưỡng tốt hơn, cập nhật mục `## 1`–`## 4`, tăng `revision_count` và ghi 1 dòng vào `## 5. Nhật ký Đối chiếu Đa Bo (Cross-Board Loop Log)`.
4. **Mã hóa Luật Kiểm & Kiểm toán:** Nếu phát hiện lỗi ẩn mới, thêm luật kiểm deterministic vào `pcb_audit_check.py`, chạy lại regression và chạy `obsidian_kb_audit.py` đảm bảo `0` broken links, `0` orphans, `100%` note đủ 6 mục.

## 3. Kiểm định 4 Tầng & Danh mục Lỗi Ẩn `K01–K08`
Không đánh giá chất lượng layout bằng `% routed` (một bo đi dây `98%` vẫn có thể trượt timing, ô nhiễm plane hoặc hở kết nối). Luôn lưu đủ 3 mốc CAD (**`input` → `raw` → `final`**) và chạy:
- `verify_project.py`: ERC + DRC (`--schematic-parity` khi `mode == "full"`, `--refill-zones`) + phân loại 4 mức (`blocking/review/cosmetic/excluded`); pass khi `active == 0` (mọi vi phạm chưa exclude bằng `0`).
- `pcb_cad_diff.py`: So sánh 2 mốc `board_facts.json`, tự động bật `plane_pollution_alerts` nếu có dây tín hiệu lấn vào mặt phẳng `GND/PWR` vượt ngưỡng `> 5.0 mm` hoặc `> 10` đoạn.
- `pcb_audit_check.py`: Chạy bằng `"C:\Program Files\KiCad\10.0\bin\python.exe"` với `--spec <spec.json>` (khai báo `role_claims`, `programmable_nets`, `zone_expectations`, `diff_pairs_across_series`, `required_constraint_groups`, `"tp_min_pitch_mm": 1.34`) và `--fail-on warning` để bắt đủ `K01–K08`:
  - `K01`: Lệch thuyết minh chức năng (ví dụ đảo `FB` vs `UVLO`) so với netlist thật.
  - `K02`: Điện trở 2 chân đầu hở trên chân lập trình (`RT/FREQ/SS`) — kiểm tra datasheet trước khi nối GND.
  - `K03`: Đổ đồng sai net (`VIN` gán nhầm sang `SW`) hoặc vùng `SW` quá lớn gây EMI.
  - `K04`: Đảo cực tính cặp vi sai (`USB D+/D-`) sau điện trở nối tiếp (`22–33 Ω`).
  - `K05`: Bỏ sót ràng buộc `netclass` cho nhóm tín hiệu bắt buộc (`EMMC`, `DDR`, `USB`).
  - `K06`: Đứt đoạn đồng nhỏ hoặc hở kết nối sau `--refill-zones`.
  - `K07`: Rò rỉ rule cao áp (`POE`/`HV`) vào `GND`/`+3V3`/`+5V` do `rule_area` trên schematic bao qua ký hiệu nguồn toàn cục.
  - `K08`: Khoảng cách giữa các testpoint `TP*` trên `B.Cu` nhỏ hơn ngưỡng pogo-pin ICT (`1.34 mm`).

## 4. Lưu ý Headless trên Windows (KiCad 10)
- Mọi script gọi `pcbnew` trên Windows **phải** chuyển hướng `wx.LogStderr()` + `wx.Log.EnableLogging(False)` trước `LoadBoard()` để tránh hộp thoại modal thiếu font (`Font 'Lato' not found...`) làm treo tiến trình.
- **Cấm** gọi `pcbnew.PCB_IO_MGR.ALLEGRO` trực tiếp trên file nhị phân `.brd` (gây popup `wxWidgets Debug Alert` treo headless); dùng `odb_ipc_extract.py` trên ODB++ thay thế.
