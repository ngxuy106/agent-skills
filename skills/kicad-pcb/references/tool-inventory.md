# Kiểm kê công cụ trước khi tích hợp

## Công cụ và plugin cần xác minh trước khi dùng

Danh sách plugin dưới đây **chưa được xác minh khả năng hoặc trạng thái kết nối**. Không gọi một plugin trong workflow chỉ dựa trên tên/mô tả một dòng.

| Plugin | Mô tả hiển thị | Việc cần xác minh |
| :--- | :--- | :--- |
| PCBKit | Design circuit boards | Đọc/ghi KiCad, export, quyền mạng |
| PCBBrew | Design and simulate real PCBs | KiCad compatibility, simulation evidence |
| Protoship | Check and finish ESP32 builds | Phạm vi PCB hay firmware, quyền ghi/upload |
| Embdr | Design circuits and PCBs | File format, ERC/DRC, export |
| siliXon | Design PCBs with Rocky | Nền tảng đích, KiCad interoperability |
| EasyGerber | AI PCB design and layout | Gerber import/export, KiCad interoperability |
| PartsPlan | Find datasheets by part number | Nguồn datasheet, MPN matching |
| BoardRepo | Your electronics workspace | File/version handling, quyền upload |

Với mỗi công cụ mới, ghi: giấy phép, ngày cập nhật, KiCad 8/9/10, thao tác đọc/ghi, headless, hành động mạng, test trên dự án bản sao, quyết định `dùng`/`bọc lại`/`bỏ`. Kiểm metadata/plugin tools thực tế khi kết nối được; nếu chưa có, dùng KiCad CLI và nguồn tài liệu gốc.

Các công cụ khác cần đánh giá theo đúng phiên bản trước khi dùng: `kiutils` (file KiCad), `kipy`/IPC API (PCB Editor), `pcbnew` Python (board), `skidl` (sinh mạch theo workflow riêng), Freerouting (đề xuất routing), KiBot và InteractiveHtmlBom (tài liệu/sản xuất). Không mặc định đã cài hoặc có khả năng thay lệnh F8.

## Hệ sinh thái AI-EDA gắn với KiCad

Đề xuất thiết kế từ công cụ AI (không tất định) chỉ được chấp nhận sau khi kiểm chứng qua lớp tất định (`kicad-cli` ERC/DRC/parity, ràng buộc thiết kế, datasheet). Ưu tiên mặc định công cụ chạy tại máy (`Local-First`); nhánh dịch vụ cloud chỉ dùng theo chế độ `Opt-in` khi người dùng chủ động yêu cầu và đã xác nhận chính sách bảo mật dữ liệu (IP).

| Nhóm công cụ | Đại diện tiêu biểu | Cách tích hợp với KiCad | Điều kiện an toàn bắt buộc |
| :--- | :--- | :--- | :--- |
| **KiCad MCP (Local)** | `kicad-mcp` (Rust), `KiCAD-MCP-Server` | Gọi thao tác đọc/sửa project, chạy DRC, xuất file qua MCP | Kiểm phiên bản KiCad, quyền ghi file; không sửa cùng lúc khi GUI đang mở project |
| **Hardware-as-Code** | `atopile`, `tscircuit` | Viết mạch bằng code/ràng buộc, biên dịch ra netlist hoặc cập nhật `.kicad_pcb` | Kiểm tra ánh xạ footprint/MPN và chạy `Update PCB from Schematic` / DRC parity sau biên dịch |
| **Cloud AI Layout (Opt-in)** | `Quilter`, `DeepPCB`, `Flux.ai`, `JITX` | Nhập schematic/board KiCad để sinh đề xuất placement hoặc autorouting | Chỉ dùng khi được phép đưa dữ liệu lên cloud; chạy lại toàn bộ DRC, parity và review datasheet tại local |
