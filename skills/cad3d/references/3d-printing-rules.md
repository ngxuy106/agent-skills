# Quy tắc Thiết kế In 3D (FDM / SLA)

Tài liệu tham khảo cho skill `cad3d`, chắt lọc từ thực tiễn in 3D FDM (đầu phun 0.4 mm, chiều cao lớp 0.2 mm) và `flowful-ai/cad-skill`.

## 1. Dung sai lắp ghép (Clearance / Tolerance)
Mặc định mọi chi tiết in FDM đều nở nhẹ theo phương ngang (X/Y). Luôn cộng/trừ khe hở khi 2 chi tiết lắp với nhau:

| Kiểu lắp | Khe hở mỗi bên (mm) | Ứng dụng |
| :--- | :--- | :--- |
| **Lắp chặt (Press / Friction fit)** | `0.10 – 0.15` | Gắn nam châm, vòng bi, trục cố định |
| **Lắp khít trượt nhẹ (Snug fit)** | `0.20 – 0.25` | Nắp đậy, vỏ mạch (Arduino/ESP32/PCB), chốt khớp |
| **Lắp lỏng / Chuyển động (Loose fit)** | `0.30 – 0.40` | Bản lề, rãnh trượt, nắp trượt dễ tháo |

## 2. Độ dày thành & Cấu trúc
- **Độ dày thành tối thiểu:** `1.6 mm` (tương đương 4 đường vỏ với nozzle 0.4 mm). Với hộp/vỏ chịu lực nên dùng `2.0 – 2.4 mm`.
- **Đáy hộp / đế phẳng:** Tối thiểu `1.6 – 2.0 mm`.
- **Gân tăng cứng (Ribs):** Dày `1.2 – 1.6 mm`, chiều cao ≤ 3× độ dày thành.

## 3. Lỗ vít tiêu chuẩn (Metric)
| Cỡ ốc | Lỗ xuyên tự do (Clearance) | Lỗ tự tarô vào nhựa | Lỗ ép đai ốc đồng (Heat-set insert) | Đầu lục giác chìm (Counterbore Ø) |
| :--- | :--- | :--- | :--- | :--- |
| **M2** | `2.3 mm` | `1.8 mm` | `3.2 mm` | `4.2 mm` |
| **M2.5** | `2.8 mm` | `2.2 mm` | `3.6 mm` | `5.0 mm` |
| **M3** | `3.4 mm` | `2.8 mm` | `4.6 mm` | `6.0 mm` |
| **M4** | `4.5 mm` | `3.7 mm` | `5.6 mm` | `7.6 mm` |
| **M5** | `5.5 mm` | `4.6 mm` | `6.4 mm` | `9.2 mm` |

## 4. Hướng in & Giảm Support
- **Đặt mặt phẳng lớn nhất ở đáy (`Z = 0`)**: Đảm bảo chi tiết bám bàn in tốt và ít cần support.
- **Overhang ≤ 45°**: Các phần nhô ra nghiêng ≤ 45° so với phương đứng in đẹp không cần support.
- **Đáy tiếp xúc bàn in dùng Chamfer (45°), không dùng Fillet**: Fillet ở đáy tạo góc overhang gần ngang dễ bị xù nhựa; Chamfer 0.4–0.8 mm ở đáy còn giúp chống hiệu ứng *elephant foot*.
- **Bo góc trong (Fillet đứng)**: Thêm fillet `1.0 – 2.0 mm` ở các góc vuông đứng để giảm tập trung ứng suất và giúp máy in chạy mượt hơn.
- **Lỗ nằm ngang**: Với lỗ trục nằm ngang (vuông góc trục Z), có thể tạo dạng giọt nước (*teardrop*) hoặc tăng thêm +0.2 mm đường kính để tránh võng đỉnh lỗ.
