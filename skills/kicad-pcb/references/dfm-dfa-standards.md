# Chuẩn DFM / DFA và Xử lý QFN / Thermal Via

Tài liệu này tổng hợp quy tắc chế tạo (DFM), lắp ráp (DFA) và xử lý thermal pad từ chuẩn IPC (`IPC-2221`, `IPC-2152`, `IPC-7351`, `IPC-7525`, `IPC-4761`) cùng thực hành của các nhà gia công/lắp ráp (JLCPCB, Eurocircuits, Sierra Circuits).

**Quy tắc khóa nguồn thông số (Chống neo baseline):** Mọi con số dưới đây chỉ là **giá trị nền (baseline)** để tham khảo ban đầu. Khi tạo rule thiết kế thật, bắt buộc nhập file `.kicad_dru` (file design rules tùy chỉnh của KiCad) hoặc bảng năng lực chính thức từ nhà gia công (fab). Nếu chưa có thông số fab thật, đánh dấu trạng thái **`Chưa khóa fab`** trong báo cáo và không kết luận board sẵn sàng xuất file sản xuất.

| Đặc tính board | Mục cần áp dụng |
| :--- | :--- |
| Mọi board chuẩn bị đặt mạch | Mục 1 (Năng lực fab & IPC) + Mục 2 (DFM) |
| Board có lắp ráp SMT (PCBA) | Mục 3 (DFA) |
| Board dùng IC QFN / DFN có exposed thermal pad | Mục 4 (Windowpane Paste & Thermal Vias) |

---

## 1. Khóa năng lực nhà gia công và Chuẩn IPC nền tảng

- **Chuẩn IPC liên quan:**
  - `IPC-2221` / `IPC-2221B`: Vật liệu mạch in, khoảng cách cách điện (creepage/clearance).
  - `IPC-2152`: Chuẩn hiện hành tính độ rộng trace theo dòng tải và độ tăng nhiệt (thay thế bảng cũ của `IPC-2221` vốn sai số lớn trên mạch nhiều lớp).
  - `IPC-7351`: Quy tắc tính land pattern (footprint) SMT đảm bảo mối hàn chuẩn.
  - `IPC-7525`: Thiết kế stencil kem hàn (tỷ lệ mở cửa sổ, giảm rỗ khí, chống cầu thiếc).
  - `IPC-4761`: Phân loại bảo vệ lỗ via (tenting, plugging, capping).
- **Cấu hình stackup 4 lớp phổ thông:** Xem chi tiết trong [playbook kỹ thuật PCB](pcb-engineering-playbook.md); lưu ý lớp đồng trong của stackup 4 lớp phổ thông thường chỉ dày `0.5 oz` (bằng một nửa lớp ngoài `1 oz`), cần tính toán độ rộng trace nguồn theo `IPC-2152` và dùng mảng nhiều power via cho dòng lớn (>1–2 A).
- **Bảng dung sai baseline tham khảo (chỉ dùng khi chưa khóa fab, phải xác nhận lại theo tier thực tế):**

| Thông số | Giá trị nền tham khảo | Lưu ý áp dụng |
| :--- | :--- | :--- |
| Min Trace / Space | 3.5–5 mil (0.09–0.127 mm) | Nhỏ hơn làm tăng giá hoặc đổi tier gia công |
| Min Finished Drill | 0.15–0.20 mm | Microvia/laser cần quy trình riêng |
| Dung sai lỗ mạ (PTH) | ±0.08–0.10 mm | Quan trọng với đầu nối press-fit |
| Min Annular Ring | 4 mil (lớp ngoài) / 5 mil (lớp trong) | Chống khoan lệch gây breakout |
| Board Outline | ±0.10–0.20 mm | Khác nhau giữa V-cut và phay (routing) |
| Độ dày tổng (1.6 mm) | ±10% | Phụ thuộc cấu hình ép prepreg/core |
| Bow & Twist | ≤ 0.75% (board có SMD) | Vượt ngưỡng gây hở chân khi hàn reflow |

---

## 2. Checklist DFM (Chế tạo mạch)

- **Annular Ring & Teardrops:** Giữ annular ring đạt giới hạn fab; bật teardrop tại điểm nối trace–pad hoặc via để tránh đứt mạch khi mũi khoan lệch nhẹ trong dung sai.
- **Tránh Acid Traps:** Không để góc nhọn $< 90^\circ$ tại chỗ rẽ nhánh hoặc nơi trace đi vào pad vì hóa chất ăn mòn dễ đọng lại gây ăn mòn quá mức.
- **Solder Mask Dam & Expansion trong KiCad:** Giữ cầu mặt nạ hàn tối thiểu khoảng 3–4 mil giữa các pad bước chân nhỏ (fine-pitch 0.4–0.5 mm) để chống cầu thiếc. Kiểm tra cấu hình `Solder Mask Expansion` mặc định trong KiCad `Board Setup` để tránh làm mất cầu mask; nếu khoảng cách pad quá hẹp, xác nhận quy trình **gang-mask** (mở chung một cửa sổ mask cho cả dãy chân) với xưởng lắp ráp.
- **Cân bằng đồng (Copper Balance):** Phân bố đồng đồng đều giữa hai mặt và giữa các lớp trong để giảm cong vênh (bow/twist) khi ép nhiệt và qua lò reflow.
- **Copper-to-Edge, V-cut & Panelization:** Giữ khoảng cách đồng tới mép phay `Edge.Cuts` (mốc ~0.25–0.30 mm) và tới đường V-cut (mốc lớn hơn ~0.40–0.50 mm) theo quy định fab. Nếu ghép panel (panelization), xác định trước rail viền, tooling holes và mousebites/V-cut. Xem xét bỏ non-functional pads ở lớp trong nếu fab khuyến nghị.

---

## 3. Checklist DFA (Lắp ráp và Hàn)

- **Land Pattern chuẩn `IPC-7351`:** Kiểm tra kích thước pad toe/heel/side khớp với package thực tế của **MPN (Manufacturer Part Number)** đã chọn, không suy diễn chung từ tên package rút gọn.
- **Khoảng trống AOI, Rework & Hàn 2 mặt:** Giữ khoảng hở giữa thân linh kiện (mốc phổ biến 0.5–1.0 mm tùy chiều cao thân) đủ cho kiểm tra quang học tự động (AOI) và sửa tay. Khi thiết kế SMT 2 mặt (double-sided reflow), đặt linh kiện nặng và connector ở mặt `Top` để tránh rơi linh kiện ở lần qua lò thứ hai.
- **Fiducials:** Đặt **3 fiducial toàn cục** (bố trí bất đối xứng để chống xoay ngược board; tham khảo đồng tròn `1.0 mm`, mở solder mask `2.0–3.0 mm` không đổ đồng xung quanh) và **fiducial cục bộ** cạnh BGA hoặc QFP bước chân nhỏ.
- **Thermal Relief & Chống Tombstoning:**
  - Mặc định dùng **thermal relief** cho pad nối vào vùng đồng lớn để tránh tản nhiệt quá nhanh gây hàn nguội. Ngoại lệ cho pad dòng cao (`VIN`/`PGND` của tụ đầu vào SMPS, MOSFET công suất): xem quy tắc nối đặc/spoke rộng trong [playbook kỹ thuật PCB](pcb-engineering-playbook.md) nếu dây chuyền hàn cho phép.
  - Với linh kiện thụ động nhỏ (0402, 0603), giữ độ rộng đường đồng nối vào hai đầu pad đối xứng và cân bằng nhiệt; nối một đầu vào plane đặc còn đầu kia là trace mảnh gây chênh tốc độ nóng chảy và dẫn đến **tombstoning** (dựng đứng linh kiện).
- **Polarity & Pin 1:** Ký hiệu pin 1, cực tính diode/tụ và chiều IC trên lớp `Silkscreen` phải nằm **bên ngoài thân linh kiện** để vẫn đọc được sau khi gắn linh kiện lên mạch.

---

## 4. QFN / DFN Exposed Pad, Windowpane Paste và Thermal Vias

- **Cơ chế lỗi khi mở paste 1:1:** Mở stencil 1:1 phủ kín toàn bộ exposed thermal pad làm khí dung môi từ kem hàn không thoát kịp khi các chân viền nóng chảy bịt kín mép, tạo rỗ khí (**voids > 50%**) làm giảm tản nhiệt và tăng trở kháng nối đất; lượng thiếc dư còn làm IC nổi lên (**package floating**) gây hở chân viền.
- **Windowpane Stencil (`IPC-7525`):**
  - Chia vùng mở lớp `F.Paste` / `B.Paste` trên thermal pad đồng liền thành lưới ô cửa sổ nhỏ (ví dụ lưới 2×2 hoặc 3×3) ngăn cách bởi **vách ngăn stencil (stencil web)** khoảng 0.25–0.30 mm.
  - Giảm tổng diện tích kem hàn xuống khoảng **50%–60%** diện tích đồng của thermal pad (hoặc theo tỷ lệ cụ thể trong datasheet IC) để tạo rãnh thoát khí ngang và kiểm soát độ cao thiếc.
- **Chống Solder Siphoning (thiếc chảy tụt xuống lỗ thermal via):**
  1. **IPC-4761 Type VII (Plugged & Capped):** Bít lỗ via bằng epoxy và mạ đồng phẳng lên trên — đạt độ phẳng bề mặt và dẫn nhiệt cao hơn so với via hở hoặc tented (chi phí fab cao hơn).
  2. **Tented Vias:** Phủ lớp solder mask mặt đáy nếu quy trình lắp ráp cho phép.
  3. **Via đường kính nhỏ:** Nếu dùng via hở, giữ đường kính khoan **$\le 0.3\text{ mm}$** (mốc 0.20–0.25 mm) để hạn chế lực mao dẫn kéo thiếc xuống ống via.
  4. **Đặt via vào khoảng trống giữa các ô paste & giữ đối xứng:** Đặt thermal via nằm trong vùng khoảng trống giữa các ô windowpane paste (không đặt ngay tâm ô paste; chỉ gọi là mask web nếu chủ động tạo cầu solder mask chia nhỏ pad đồng). Bố trí mảng via và ô paste đối xứng để tránh lực căng bề mặt kéo lệch hoặc xoay IC khi reflow.
