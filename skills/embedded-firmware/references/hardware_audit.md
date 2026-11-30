# 🔍 Hướng Dẫn Khám Nghiệm Phần Cứng Toàn Diện (Hardware Audit SOP)

---

## 1. Triết Lý Đa Nguồn (Cross-Source Grounding)

Để đạt đẳng cấp **Zero Hallucinations**, Antigravity Agent bắt buộc phải đối chiếu chéo (Cross-Validation) qua 4 nguồn dữ liệu độc lập:

```text
Schematic (.kicad_sch / netlist) <───> PCB Layout (.kicad_pcb)
            ▲                                      ▲
            │                                      │
            ▼                                      ▼
Component Datasheets (PDF)       <───> Board Photos (Ảnh chụp thực tế)
```

---

## 2. Kỷ Luật Phân Tích Hình Ảnh & Thị Giác Máy Tính (Vision / OCR)
- **Công dụng của ảnh chụp bo mạch**:
  1. Đọc mã ký hiệu khắc trên lưng linh kiện (Laser Marking/IC Top Marking).
  2. Xác định hướng lắp đặt chân số 1 (Pin 1 Dot / Orientation Notch).
  3. Kiểm tra các linh kiện DNP (Do Not Populate) xem thực tế có hàn trên bo hay không.
  4. Phát hiện lỗi vật lý (cháy nổ, hàn bắc cầu, lệch chân IC).
- **HÀNG RÀO AN TOÀN BẤT DI BẤT DỊCH**:
  - **Ảnh chụp PCB KHÔNG ĐỦ để chứng minh kết nối điện**: Hai đường mạch trên ảnh có thể trông như giao nhau nhưng thực chất nằm ở hai lớp khác nhau (Layer 1 vs Layer 2), hoặc có via đi xuyên.
  - Mọi kết luận về tính liên tục của mạch (Electrical Connectivity) **bắt buộc phải lấy từ Netlist hoặc file `.kicad_pcb`**, không được phỏng đoán từ ảnh chụp.

---

## 3. Quy Trình Sử Dụng Các Script Phân Tích
Khi bắt đầu dự án, Agent chạy các công cụ trong `scripts/`:

1. **Quét toàn bộ workspace**:
   ```bash
   python scripts/scan_workspace.py --workspace . --output hardware_context/manifest.yaml
   ```
2. **Xuất và phân tích Netlist KiCad**:
   ```bash
   kicad-cli sch export netlist -o hardware/netlist.xml hardware/schematic/*.kicad_sch
   python scripts/parse_kicad.py hardware/netlist.xml -o hardware_context/kicad_data.yaml
   ```
3. **Phân tích danh mục linh kiện (BOM)**:
   ```bash
   python scripts/analyze_bom.py hardware/bom/bom.csv -o hardware_context/bom_data.json
   ```
4. **Trích xuất thông số từ Datasheet PDF**:
   ```bash
   python scripts/parse_datasheet.py hardware/datasheets/MCU_Datasheet.pdf --query "pin description" -o hardware_context/mcu_pins.json
   ```
5. **Tổng hợp dữ liệu chuẩn vào `hardware_context/`**:
   ```bash
   python scripts/generate_hardware_context.py --output-dir hardware_context
   ```
