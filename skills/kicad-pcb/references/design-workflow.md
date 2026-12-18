# Thiết kế schematic và PCB

## Schematic

- Tạo sơ đồ theo khối chức năng, tên net nhất quán và hướng luồng tín hiệu dễ đọc. Chân nguồn ẩn, chân NC và power flag phải được xử lý có chủ ý.
- Với mỗi IC, đối chiếu datasheet: absolute maximum, recommended operating conditions, pinout, nguồn cấp, trình tự bật nguồn, bypass, pull-up/down, reset/boot, clock, giao tiếp và reference design. Không dùng reference design thay datasheet cho phiên bản linh kiện khác.
- Trước khi chọn footprint, khóa MPN hoặc ít nhất package variant. Kiểm tra symbol pin ↔ footprint pad, đặc biệt IC nhiều biến thể và exposed pad. Không suy footprint từ tên chung như `SOT-23` khi datasheet ghi thêm hậu tố/package drawing khác.
- ERC sạch không xác nhận chức năng điện. Đọc và phân loại tất cả cảnh báo, kể cả ngoại lệ lưu trong project.

## PCB

- Xác nhận kích thước enclosure, vị trí connector, lỗ và keepout trước khi đặt linh kiện. Với nhiều lớp, khóa **stackup-first** và năng lực nhà gia công trước khi đặt giới hạn impedance, trace/space và via (xem [playbook kỹ thuật PCB](pcb-engineering-playbook.md) và [chuẩn DFM/DFA](dfm-dfa-standards.md)).
- Đặt tụ decoupling sát chân cấp nguồn theo đường dòng và mặt phẳng return, không chỉ theo khoảng cách hình học. Thu nhỏ *hot loop* trên mạch nguồn xung, đặt TVS **in-line** sát connector, và ưu tiên một mặt phẳng `GND` liền khối kết hợp phân vùng vật lý thay vì cắt plane cho mạch mixed-signal.
- Với USB, RF, ADC/DAC, nguồn xung, high current hoặc differential pair, đọc hướng dẫn layout của IC và chuẩn giao tiếp tương ứng. Đặt return via cạnh signal via khi tín hiệu tốc độ cao chuyển lớp; không áp cùng một quy tắc khoảng cách/chiều dài cho mọi board.
- Sau routing: refill zone, xác nhận không còn unrouted, chạy DRC và schematic parity, xem layer copper/mask/paste/silk/fab/courtyard/Edge.Cuts (kể cả windowpane paste và thermal via của QFN/DFN), kiểm tra 3D và chiều connector.
- Chỉ coi DRC là một gate; kiểm thiết kế điện và khả năng lắp ráp bằng mắt và datasheet vẫn bắt buộc.

## Routing và điểm dừng

- Autorouter như Freerouting chỉ tạo đề xuất đường mạch. Xem từng net quan trọng, đường return, via, clearance, impedance, chiều dài và DRC sau khi nhập lại board; không coi kết quả autoroute là bản thiết kế được duyệt.
- Với nguồn xung, RF, USB tốc độ cao, DDR, high current hoặc yêu cầu EMC, xác định constraint từ datasheet/reference design và stackup thật trước khi route. Nếu không có thông số hoặc không kiểm được impedance/nhiệt/EMI, dừng ở bản nháp có danh sách vấn đề cần kỹ sư phụ trách duyệt.
- Với điện áp lưới/cao áp, cách điện/creepage/clearance phụ thuộc chuẩn áp dụng, điện áp, môi trường, vật liệu và quy trình sản xuất. Với Li-ion, kiểm bảo vệ sạc/xả/nhiệt và yêu cầu nhà sản xuất cell. Không đặt một khoảng cách hoặc cấu hình bảo vệ chung rồi kết luận an toàn.
