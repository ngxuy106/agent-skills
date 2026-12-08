---
name: kicad-pcb
description: Thiết kế, sửa và review KiCad schematic và PCB layout từ ERC/DRC đến BOM, Gerber. Use for KiCad circuit design, footprint assignment, board routing, manufacturing files, or PCB review.
---

# KiCad PCB

Làm việc trên file KiCad thực, bám yêu cầu điện, cơ khí và nhà sản xuất. Ưu tiên thao tác có thể kiểm chứng bằng KiCad; không xem hình minh họa hay kết quả AI là bằng chứng mạch đã đúng.

## Chọn phạm vi

- Với dự án có sẵn: đọc `AGENTS.md`, trạng thái git và các file `.kicad_pro`, `.kicad_sch`, `.kicad_pcb`, thư viện dự án; giữ các thay đổi không liên quan. Không tạo lại dự án khi chỉ cần sửa một phần. Trước thay đổi cấu trúc, tạo bản sao có thể khôi phục hoặc dùng commit hiện có làm mốc; không commit thay người dùng chỉ để tạo mốc.
- Với dự án mới: xác định nguồn cấp, tải, giao tiếp, kích thước board, số lớp, đầu nối, ràng buộc lắp ráp và nhà gia công nếu có. Đánh dấu giả định cần xác minh thay vì tự khẳng định thông số linh kiện.
- Đọc [quy trình thiết kế](references/design-workflow.md) khi tạo hoặc sửa schematic/PCB. Đọc [lệnh KiCad](references/kicad-cli.md) khi chạy kiểm tra hoặc xuất file. Đọc [kiểm tra giao hàng](references/release-review.md) trước khi kết luận board sẵn sàng chế tạo.
- Nếu cần plugin/MCP/autorouter, đọc [kiểm kê công cụ](references/tool-inventory.md) và xác minh khả năng thực tế trước khi đưa vào quy trình.

## Nguồn và công cụ

- Tra datasheet chính hãng cho pinout, điện áp, package, exposed pad, decoupling, timing và yêu cầu layout; ghi mã linh kiện chính xác và nguồn của các quyết định quan trọng. Kiểm tra thư viện symbol/footprint và kích thước thực tế, kể cả chiều pin 1.
- Dùng `kicad-cli` cho ERC, DRC và xuất file; dùng KiCad editor, API hoặc MCP phù hợp để chỉnh thiết kế khi đã xác nhận phiên bản và khả năng. Không giả định một plugin PCB bên ngoài đọc/ghi được file KiCad. Chỉ dùng plugin đã kết nối và kiểm tra công cụ thật của nó.
- Khi không có GUI, đọc [phương án headless](references/headless.md). Không mô tả `kicad-cli` hoặc IPC API là có lệnh Update PCB from Schematic. Tránh chỉnh text hàng loạt trên S-expression khi có API ổn định hơn; sau mọi thay đổi cấu trúc phải kiểm tra lại bằng KiCad.
- Trên Windows, tìm `kicad-cli.exe` trong PATH rồi `C:\Program Files\KiCad\<version>\bin`; ghi nhận phiên bản thực tế. Không giả định KiCad 10 cho mọi máy.
- Có thể chạy `python scripts/verify_project.py <project-folder>` để thu evidence ERC/DRC mà không sửa project; khi xuất Gerber/drill, thêm cả `--export --layers <danh-sách-lớp>` theo stackup. Đọc `evidence.json` và report thật; script không thay thế review datasheet hoặc kiểm Gerber trực quan.
- Xem phiên bản tạo file trước khi lưu: KiCad major mới có thể khiến bản cũ không mở lại được. Không âm thầm nâng định dạng; làm trên bản sao khi phiên bản người dùng cần chưa rõ. Tránh hai tiến trình cùng sửa một project đang mở.

## Luồng công việc

1. Lập bảng yêu cầu và kiến trúc khối: rail nguồn, dòng tối đa, tín hiệu, connector, kích thước và tiêu chí nghiệm thu. Chỉ hỏi khi thông tin thiếu làm thay đổi thiết kế căn bản; vẫn làm phần độc lập.
2. Chọn linh kiện và tạo schematic: symbol đúng, reference/value, net label, power flags, chân NC, linh kiện bảo vệ và test point theo yêu cầu thực tế. Kiểm tra từng mạch quan trọng với datasheet; chạy ERC và xử lý từng vi phạm hoặc ghi lý do ngoại lệ.
3. Gán footprint từ package cụ thể; so sánh pad number với symbol pin number, pitch, kích thước, mounting, 3D orientation và khoảng trống linh kiện. Kiểm BOM bằng MPN và trạng thái nguồn hàng khi nhiệm vụ yêu cầu.
4. Chuyển schematic sang PCB bằng Update PCB from Schematic trong editor khi có thể. Bảo toàn UUID/liên kết; khi schematic đổi, đồng bộ lại PCB. Nếu chỉ có môi trường headless, làm theo [phương án headless](references/headless.md) và không tuyên bố đồng bộ đã xong khi chưa kiểm parity.
5. Thiết lập stackup, net classes, clearance, via/track width và quy tắc nhà sản xuất theo thông số đã xác minh. Vẽ board outline kín; đặt connector và lỗ cơ khí trước, rồi IC, decoupling, nguồn và tín hiệu. Routing theo yêu cầu điện và nhiệt; xem ground return, vùng đồng, EMI/ESD khi liên quan. Đọc [quy trình thiết kế](references/design-workflow.md) cho giới hạn autorouting và thiết kế đặc thù.
6. Chạy DRC có schematic parity; xuất SVG/PDF từng lớp hoặc render 3D nếu công cụ hỗ trợ, rồi kiểm tra trực quan silkscreen, mask, polarity, pin 1, khoan và vùng cấm. Không bỏ qua warning/exclusion mà không xem lý do.
7. Chỉ xuất Gerber, drill, BOM/position và bản vẽ lắp ráp sau khi kiểm tra đạt hoặc người dùng yêu cầu bản nháp. Kiểm tra file xuất bằng viewer độc lập/KiCad Gerber Viewer và so với board; không đặt hàng, gửi nhà sản xuất hay flash thiết bị nếu chưa được yêu cầu và cho phép.

## Báo cáo

Nêu file đã tạo/sửa, phiên bản KiCad, lệnh và kết quả ERC/DRC, lỗi còn lại, giả định chưa xác minh, file chế tạo đã kiểm tra, và giới hạn kiểm chứng trên phần cứng. Phân biệt rõ `đã chạy ERC/DRC`, `đã kiểm Gerber`, `đã sản xuất`, `đã lắp`, `đã thử điện`.

| Kiểm tra | Lệnh/công cụ | Kết quả thực tế | Trạng thái |
| --- | --- | --- | --- |
| ERC / DRC parity / Gerber / 3D | Ghi lệnh đã dùng | Số lỗi hoặc phát hiện | Đã kiểm / Chưa kiểm / Bị chặn |

Nếu thiếu `kicad-cli` hoặc lệnh kiểm thất bại, ghi `Chưa kiểm chứng` và nguyên nhân; không suy ra board đạt. Các mạch điện áp lưới/cao áp, pin Li-ion, RF, high-speed, y tế hoặc an toàn chức năng cần chuyên gia phù hợp duyệt thêm; ERC/DRC không phải chứng nhận an toàn.
