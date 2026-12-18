# Playbook kỹ thuật PCB (SI / PI / EMC / Cách ly)

Sổ tay này tổng hợp các quy tắc thiết kế điện và layout từ khuyến nghị của nhà sản xuất bán dẫn (TI, ADI, ST, Espressif) và chuyên gia SI/EMC (Rick Hartley, Eric Bogatin, Robert Feranec, Phil's Lab). Mọi thông số là **mốc tham khảo ban đầu**; luôn ưu tiên datasheet linh kiện cụ thể và stackup thực tế từ nhà gia công.

**Trigger đọc theo đặc tính mạch:** Chỉ áp dụng các mục tương ứng khi board có khối chức năng đó (ví dụ: mạch 2 lớp tốc độ thấp không cần nạp phần High-Speed hay RF).

| Đặc tính board | Mục cần áp dụng |
| :--- | :--- |
| Board 4+ lớp, tín hiệu số/clock nhanh | Mục 1 (Stackup & Return Path) |
| Nguồn xung Buck/Boost/SMPS, tải dòng lớn | Mục 2 (SMPS, Decoupling & Dòng tải) |
| ADC/DAC, cảm biến analog độ chính xác cao | Mục 3 (Mixed-Signal Grounding) |
| USB, Ethernet, SPI/SDIO nhanh, Crystal, cổng ngoài | Mục 4 (High-Speed, Crystal & ESD/TVS) |
| Module/IC RF (Wi-Fi, BLE, Sub-GHz) | Mục 5 (RF & Keepout) |
| AC mains, >48V DC, mạch cách ly | Mục 6 (Điện áp cao & Creepage/Clearance) |

---

## 1. Stackup và Return Path (SI/EMC)

- **Nguyên lý:** Năng lượng điện từ lan truyền trong lớp điện môi giữa trace và mặt phẳng tham chiếu. Ở tần số cao, dòng hồi (return current) đi theo đường **trở kháng/điện cảm nhỏ nhất** ngay bên dưới trace trên mặt phẳng tham chiếu gần nhất.
- **Không cắt mặt phẳng `GND` (và ngoại lệ):** Tránh chia tách mặt phẳng mass dưới đường tín hiệu vì khe cắt làm tăng diện tích vòng lặp và phát xạ EMI. Ngoại lệ chỉ áp dụng khi có yêu cầu cách ly bắt buộc (như vùng cách ly Ethernet RJ45/PoE, mạch đo shunt dòng nhỏ hoặc cách ly an toàn) và không được cho dây tín hiệu thường băng qua khe cắt.
- **Stackup 4 lớp (Stackup-first trước khi route):**
  - *Cấu hình mặc định khuyến nghị cho SI/EMC (`Sig+PWR / GND / GND / Sig+PWR`):* Hai mặt `GND` liền kề sát hai lớp tín hiệu ngoài, giữ mọi tín hiệu tốc độ cao cách mặt mass đúng một lớp prepreg mỏng và vẫn cho phép đo kiểm/debug trên lớp ngoài.
  - *Cấu hình `GND / Sig+PWR / Sig+PWR / GND` (che chắn tối đa):* Hạn chế dùng cho board cần bảo trì/debug vì toàn bộ trace bị chôn vào lớp trong `L2/L3`, dễ xảy ra nhiễu xuyên âm (broadside crosstalk) nếu `L2` và `L3` không đi dây vuông góc, và pad SMD lớp ngoài làm thủng mặt phẳng `GND`.
  - *Cấu hình truyền thống (`Sig / GND / PWR / Sig`):* Lõi giữa `GND`–`PWR` thường dày (~1.0–1.1 mm) nên điện dung liên lớp thấp; tín hiệu lớp đáy tham chiếu mặt `PWR`. Bắt buộc đặt tụ bypass/stitching gần điểm chuyển lớp.
- **Return Via & Stitching Capacitor:**
  - Khi tín hiệu tốc độ cao chuyển lớp giữa hai mặt phẳng `GND`, đặt một **return via nối `GND`** ngay sát cạnh signal via (Bogatin's Law).
  - Trên stackup `Sig / GND / PWR / Sig`, khi tín hiệu chuyển từ `Top` (`GND`) sang `Bottom` (`PWR`), đặt **stitching capacitor** (ví dụ $0.1\,\mu\text{F}$) nối giữa `PWR` và `GND` ngay sát cạnh signal via để nối đường hồi dòng AC.
- **Tốc độ cạnh lên ($t_r / t_f$) & Copper Pour:** Nhiễu EMC chủ yếu sinh ra từ hài bậc cao của cạnh chuyển mạch nhanh ($t_r / t_f$), không chỉ tần số clock cơ bản. Đặt stitching vias dọc viền board; xóa các đảo đồng thả nổi (floating copper islands) trên lớp tín hiệu.

---

## 2. Nguồn xung (Buck / SMPS), Decoupling và Dòng tải

- **Thu nhỏ Hot Loop:** Giữ diện tích vòng dòng $di/dt$ cao ($C_{IN}$ → khóa high-side → khóa low-side/diode → `PGND`) nhỏ nhất có thể.
- **Tụ đầu vào ($C_{IN}$) & Quy tắc Thermal Relief:** Đặt tụ gốm cao tần ($0.1\,\mu\text{F}$–$10\,\mu\text{F}$) sát hai chân `VIN` và `PGND`. Khác với quy tắc chung trong [chuẩn DFM/DFA](dfm-dfa-standards.md) (mặc định dùng thermal relief), các pad dòng lớn như `PGND` của $C_{IN}$ hoặc pad công suất SMPS nên nối vùng đồng đặc hoặc dùng spoke rộng/nhiều via trực tiếp nếu dây chuyền hàn reflow hỗ trợ, nhằm giảm điện cảm vòng nóng.
- **Node `SW`, Cuộn cảm & `FB`:** Đặt cuộn cảm sát chân `SW`; giữ đồng `SW` ngắn, đủ rộng cho dòng tải và cách ly khỏi mạch analog, clock, RF. Kéo đường hồi tiếp (`FB`) tránh xa cuộn cảm/`SW`, nối mass cầu phân áp về quiet `GND` hoặc điểm sao theo datasheet IC.
- **Decoupling / Bypass:** Ghép tụ gốm giá trị nhỏ, package nhỏ (0402/0603 để giảm ESL) **sát chân nguồn IC nhất** cùng tụ bulk ($10\,\mu\text{F}$–$22\,\mu\text{F}$); nối chân mass tụ xuống mặt `GND` bằng via ngắn hoặc via kép.
- **Tính dòng tải (`IPC-2152`) & Power Via:** Dùng chuẩn **`IPC-2152`** (thay vì `IPC-2221` vốn sai số cao trên mạch nhiều lớp) để tính độ rộng mạch theo dòng và độ tăng nhiệt. Lưu ý lớp đồng trong phổ thông thường dày `0.5 oz` (bằng một nửa lớp ngoài `1 oz`), nên trace nguồn đi lớp trong cần tăng độ rộng tương ứng. Với dòng chuyển lớp lớn (>1–2 A), dùng **mảng nhiều power via** thay vì một via đơn.

---

## 3. Mixed-Signal Grounding

- **Solid Ground Plane + Phân vùng vật lý:** Theo khuyến nghị của TI và ADI, dùng **một mặt phẳng `GND` liền khối** cho toàn bộ board và phân vùng vị trí linh kiện tách biệt giữa khu vực Analog và Digital, thay vì cắt đôi mặt phẳng mass.
- **Chống nhiễu chéo & Nối chân IC:** Đi dây số ở vùng Digital, dây analog ở vùng Analog; không cho tín hiệu số tốc độ cao hoặc clock đi ngang qua vùng analog. Với IC có chân `AGND`/`DGND` riêng (ADC/DAC), nối chung ngay dưới thân IC hoặc theo đúng sơ đồ datasheet.

---

## 4. Giao tiếp tốc độ cao, Crystal và ESD / TVS

- **Differential Pairs (USB / Ethernet / HDMI):**
  - Tính độ rộng và khoảng cách theo bảng stackup thật của fab bằng công cụ tính trở kháng (ví dụ KiCad Calculator hoặc calculator của fab; mốc USB 2.0 là $90\,\Omega$ vi sai).
  - Đi liên tục trên mặt phẳng `GND` không khe cắt; cân bằng chiều dài nội cặp (intra-pair skew) và tránh rẽ góc $90^\circ$ trên đường cao tốc (giữ đối xứng $45^\circ$/bo tròn; lưu ý tránh góc $90^\circ$ trong SI khác với quy tắc tránh góc nhọn $< 90^\circ$ chống acid trap trong DFM).
  - Với giao tiếp tốc độ rất cao (>1 Gbps như USB 3.0, PCIe), kiểm soát **via stub** (hạn chế chuyển lớp hoặc dùng back-drilling nếu cần) và đặt **tụ AC coupling** đối xứng theo chuẩn giao tiếp.
- **Series Termination:** Đặt điện trở nối tiếp (mốc phổ biến $22\,\Omega$–$33\,\Omega$) sát chân nguồn phát trên đường clock, SPI hoặc SDIO tốc độ cao khi cần giảm ringing và phát xạ EMI.
- **ESD / TVS Protection:** Đặt diode TVS **in-line** ngay sát mép connector trên đường đi vào IC (không rẽ nhánh tạo stub); chân mass của TVS xả thẳng xuống mặt phẳng `GND` bằng nhiều via ngắn.
- **Crystal Oscillator:** Đặt thạch anh và tụ tải sát chân IC; giữ mặt phẳng `GND` liền bên dưới; không đi dây số ồn hoặc nguồn xung ngang bên dưới cụm thạch anh.

---

## 5. RF và Module không dây (như ESP32)

- **Vùng cấm (Keep-out):** Tuân thủ chính xác kích thước keep-out của datasheet quanh anten PCB hoặc đầu nối U.FL (không đồng, không trace, không test point, không linh kiện).
- **Đường truyền RF & Nguồn phát:** Kiểm soát trở kháng $50\,\Omega$ (coplanar waveguide có ground hoặc microstrip theo stackup thật) và ngắn nhất có thể. Đặt tụ bulk ($10\,\mu\text{F}+$) kèm tụ gốm cao tần ($0.1\,\mu\text{F}$) sát chân `VDD` để đáp ứng xung dòng phát Wi-Fi/BLE; giữ mặt `GND` liền dưới thân module và tách xa đường SPI flash/thạch anh.

---

## 6. Điện áp cao và Cách ly (Creepage & Clearance)

- **Giới hạn của KiCad DRC:** KiCad DRC chỉ kiểm **Clearance** (khoảng cách không khí đồng–đồng), **không tự tính Creepage** (khoảng cách dọc theo bề mặt điện môi phụ thuộc chỉ số CTI của vật liệu, Pollution Degree, điện áp đỉnh theo `IPC-2221B` / `IEC 62368-1`).
- **Quy tắc thiết kế bắt buộc:**
  - Tạo **Net Class riêng** cho các net điện áp cao/lưới (`AC_L`, `AC_N`, `HV_DC`) với clearance tối thiểu lấy từ chuẩn áp dụng.
  - Khi khoảng cách bề mặt không đủ, vẽ rãnh cắt cách ly (**milled slots**, bề rộng đạt ngưỡng chuẩn áp dụng, thường $\ge 1.0\text{ mm}$ tùy Pollution Degree để tránh bụi/ẩm bắc cầu) trên lớp `Edge.Cuts` nhằm tăng chiều dài creepage; giữ vùng cấm không đổ đồng, không đặt linh kiện và không in `Silkscreen` hoặc cầu `Solder Mask` bắc qua ranh giới cách ly.
  - Mọi mạch điện áp lưới/cao áp đều yêu cầu chuyên gia an toàn duyệt trước khi sản xuất.

---

## 7. Cách kiểm tra nhanh trong KiCad (và giới hạn Headless)

1. **Stackup & Trở kháng:** Kiểm `Board Setup → Physical Stackup` đã khớp fab, sau đó dùng KiCad Calculator (hoặc công cụ của fab) tính độ rộng/khoảng cách trace trước khi khai báo Net Class.
2. **Kiểm Split Plane & Return Via (GUI / Render):** Bật đồng thời lớp tín hiệu (`F.Cu`/`B.Cu`) và lớp `GND` liền kề để rà soát không có diff pair, RF hay crystal đi ngang khe cắt; xác nhận có return via hoặc stitching capacitor cạnh via chuyển lớp của tín hiệu nhanh.
3. **Kiểm Hot Loop & TVS:** Kiểm tra $C_{IN}$ nằm sát `VIN`/`PGND` (dây nối ngắn, trực tiếp không vòng qua linh kiện khác) và TVS nằm trên đường thẳng từ connector tới IC.
4. **Ranh giới môi trường Headless:** `kicad-cli drc` **không tự phát hiện** lỗi split plane, thiếu return via, hot loop rộng hay thiếu creepage. Trong môi trường headless không có GUI, agent phải xuất ảnh SVG/PDF từng cặp lớp (`F.Cu`+`GND`, `Edge.Cuts`) hoặc dừng ở bản nháp liệt kê các khối cần kỹ sư mở KiCad GUI kiểm tra trực quan; các bước này **không thay thế** mô phỏng SI/PI/EMC hay đo kiểm phần cứng.
