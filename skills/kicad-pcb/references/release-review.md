# Kiểm tra trước khi giao file chế tạo

1. **Điện ([playbook kỹ thuật PCB](pcb-engineering-playbook.md)):** pinout, MPN, cực tính, nguồn/dòng (`IPC-2152`), hot loop SMPS, return path liên tục và return via/stitching cap, TVS in-line, RF keepout, creepage/clearance và milled slots (nếu có HV), boot/reset, termination theo datasheet; ghi rõ kết quả kiểm từng khối quan trọng và các dấu hỏi còn lại.
2. **Schematic ↔ PCB:** footprint mapping, pad numbers, net parity, thay đổi schematic đã đồng bộ, ERC/DRC đọc đầy đủ kể cả warnings và exclusions.
3. **Cơ khí:** kích thước board, outline kín, lỗ, connector, chiều lắp, courtyard, vỏ, cổng và linh kiện cao.
4. **Sản xuất/lắp ráp ([chuẩn DFM/DFA](dfm-dfa-standards.md)):** khóa thông số fab (hoặc gắn nhãn `Chưa khóa fab`), copper, mask/solder mask dam, QFN windowpane paste và chống solder siphoning, thermal relief đối xứng chống tombstoning, silkscreen pin 1/cực tính ngoài thân linh kiện, fiducial, drill PTH/NPTH, annular ring, copper-to-edge/V-cut, file Gerber/drill/BOM/CPL nhất quán revision.
5. **Bằng chứng:** lưu report ERC/DRC, ảnh hoặc kết quả xem Gerber/3D và danh sách file xuất; nêu phiên bản KiCad, tiêu chuẩn nhà sản xuất đã dùng và các ngoại lệ. Không gọi board là 'production ready' nếu chưa xác minh điều kiện chế tạo hoặc chức năng phần cứng.
6. **Rủi ro đặc thù:** điện áp lưới/cao áp, pin Li-ion, RF/high-speed, y tế và an toàn chức năng phải có người có chuyên môn duyệt theo chuẩn phù hợp. File KiCad, ERC/DRC hoặc review AI không phải chứng nhận an toàn hay tuân thủ pháp lý.

## Chế độ review board có sẵn (Triage 3 mức)

| Mức triage | Ý nghĩa | Hành động yêu cầu |
| :--- | :--- | :--- |
| `blocking` | Lỗi điện, parity, hoặc vi phạm fab/an toàn (`clearance`, `shorting_items`, `unconnected_items`, `solder_mask_bridge`, `hole_clearance`, `courtyards_overlap`, mọi `error`) | Chặn giao file; phải sửa trong KiCad hoặc chứng minh lý do ngoại lệ trước khi xuất Gerber |
| `review` | Cảnh báo cần kỹ sư xác minh có chủ đích (`track_dangling`, `lib_footprint_mismatch`, `unconnected_wire_endpoint`) | Kiểm tra từng mục trên schematic/PCB; sửa hoặc ghi rõ lý do chấp nhận |
| `cosmetic` | Lỗi hiển thị silkscreen/chữ (`silk_over_copper`, `silk_overlap`, `silk_edge_clearance`, `text_height`, `text_thickness`, `nonmirrored_text_on_back_layer` ở mức warning) | Dọn trước khi sản xuất để tránh chữ bị cắt/mất; không che khuất lỗi `blocking` |

Với board chỉ có `.kicad_pcb` (`drc_only_passed`), báo cáo bắt buộc gắn cờ **`Chưa kiểm ERC & schematic parity`**.

## Kiểm tra lỗi ẩn (`K01–K08`) & Diff 3 mốc CAD
Ngoài ERC/DRC mặc định, với bo phức tạp hoặc layout có hỗ trợ AI/autorouter, kiểm thêm theo [vòng lặp tri thức & kiểm định K01-K08](knowledge-loop.md):
- Lưu đủ 3 mốc **`input` → `raw` → `final`** và chạy `pcb_cad_diff.py` xác nhận **`plane_pollution_alerts == []`** (không để dây tín hiệu xé mặt phẳng `GND/PWR`).
- Chạy `pcb_audit_check.py` rà soát `K01–K08`: lệch thuyết minh vs netlist (`K01`), điện trở đầu hở trên chân lập trình (`K02`), đồng `SW` sai net/quá lớn (`K03`), đảo cặp vi sai sau điện trở nối tiếp (`K04`), bỏ sót `netclass` (`K05`), hở kết nối sau `--refill-zones` (`K06`), rò rỉ rule cao áp `POE/HV` sang `GND/+3V3` qua `rule_area` (`K07`), và khoảng cách `TP*` `B.Cu >= 1.34 mm` (`K08`).

## Sổ chứng cứ linh kiện (`parts.yaml`)

Với các IC chính (MCU, SMPS, LDO, RF, USB/ESD, transceiver), ghi lại bảng chứng cứ ngắn để tránh suy đoán pinout:

```yaml
- refdes: U1
  mpn: "[MÃ_LINH_KIỆN_CHÍNH_XÁC]"
  package: "[QFN-48 / LQFP-48 / ...]"
  datasheet_source: "[URL hoặc tên PDF + trang pinout/layout]"
  pin1_ep_verified: true # Đã đối chiếu chiều pin 1 và exposed pad
  layout_notes: "[Ví dụ: tụ bypass sát VDD, windowpane paste 55%]"
```
