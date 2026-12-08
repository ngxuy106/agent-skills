# Kiểm kê công cụ trước khi tích hợp

Danh sách plugin dưới đây lấy từ ảnh danh mục Codex do người dùng gửi, **chưa xác minh khả năng hoặc trạng thái kết nối**. Không gọi một plugin trong workflow chỉ dựa trên tên/mô tả một dòng.

| Plugin | Mô tả hiển thị | Việc cần xác minh |
| --- | --- | --- |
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
