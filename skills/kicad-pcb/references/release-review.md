# Kiểm tra trước khi giao file chế tạo

1. **Điện:** pinout, MPN, cực tính, nguồn và dòng, protection, boot/reset, interface termination, analog/RF/high speed theo datasheet; dấu hỏi còn lại được ghi rõ.
2. **Schematic ↔ PCB:** footprint mapping, pad numbers, net parity, thay đổi schematic đã đồng bộ, ERC/DRC đọc đầy đủ kể cả warnings và exclusions.
3. **Cơ khí:** kích thước board, outline kín, lỗ, connector, chiều lắp, courtyard, vỏ, cổng và linh kiện cao.
4. **Sản xuất/lắp ráp:** copper, mask, paste, silkscreen, pin 1, fiducial nếu cần, drill PTH/NPTH, annular ring, via, copper-to-edge, file Gerber/drill/BOM/CPL nhất quán revision.
5. **Bằng chứng:** lưu report ERC/DRC, ảnh hoặc kết quả xem Gerber/3D và danh sách file xuất; nêu phiên bản KiCad, tiêu chuẩn nhà sản xuất đã dùng và các ngoại lệ. Không gọi board là 'production ready' nếu chưa xác minh điều kiện chế tạo hoặc chức năng phần cứng.
6. **Rủi ro đặc thù:** điện áp lưới/cao áp, pin Li-ion, RF/high-speed, y tế và an toàn chức năng phải có người có chuyên môn duyệt theo chuẩn phù hợp. File KiCad, ERC/DRC hoặc review AI không phải chứng nhận an toàn hay tuân thủ pháp lý.
