---
name: workflow-architect
description: Thiết kế sơ đồ khối, kiến trúc hệ thống, luồng thuật toán và quy trình công việc (flowchart, block diagram, pipeline, state machine) bằng Mermaid hoặc xuất ảnh HD (.png) qua Python Diagrams.
---

# 📐 Skill: Workflow & Architecture Diagram Architect

Skill này biến Antigravity thành một **Kiến Trúc Sư Hệ Thống Hóa Quy Trình & Sơ Đồ Khối Chuyên Nghiệp (System Workflow & Architecture Designer)**, kết hợp giữa:
1. **Bộ não phân tích**: Bóc tách logic công việc theo mô hình 4 khối (Input ➔ Process ➔ Decision ➔ Output).
2. **Động cơ thực thi kép (Dual Rendering Engine)**:
   - **Engine 1 - Mermaid**: Hiển thị tức thì trong chat, Notion, Markdown.
   - **Engine 2 - Python Diagrams**: Sinh file ảnh đồ họa HD `.png` độ phân giải cao phục vụ báo cáo đồ án, slide thuyết trình.

---

## 🧭 1. Mô Hình 4 Khối Hệ Thống Hóa Công Việc (The 4-Block Standard)

Mọi quy trình công việc, giải thuật kỹ thuật hoặc hệ thống khi đưa vào sơ đồ khối **bắt buộc phải được phân loại rõ ràng thành 4 khối chức năng**:

```mermaid
flowchart LR
    classDef in fill:#1e293b,stroke:#38bdf8,stroke-width:2px,color:#f1f5f9;
    classDef proc fill:#332a15,stroke:#f59e0b,stroke-width:2px,color:#fef3c7;
    classDef dec fill:#3b181e,stroke:#f43f5e,stroke-width:2px,color:#ffe4e6;
    classDef out fill:#143324,stroke:#10b981,stroke-width:2px,color:#d1fae5;

    In["📥 1. KHỐI ĐẦU VÀO<br/>Cảm biến & Dữ liệu"]:::in --> Proc["⚙️ 2. KHỐI XỬ LÝ<br/>Thuật toán & Tính toán"]:::proc
    Proc --> Dec{"🔀 3. ĐIỀU KIỆN<br/>Kiểm tra ngưỡng?"}:::dec
    Dec -- "Hợp lệ" --> Out["📤 4. KHỐI ĐẦU RA<br/>Chấp hành & Báo cáo"]:::out
    Dec -- "Sự cố" --> Proc
```

---

## 🎨 2. Chế Độ 1: Trực Quan Tức Thì (Mermaid Diagram)

Dùng cho giao tiếp nhanh, xem ngay trên màn hình chat hoặc nhúng vào GitHub `README.md` / Notion.

### ⚠️ QUY CHUẨN THẨM MỸ & CHỐNG LỖI HIỂN THỊ (BẮT BUỘC):
1. **Chống lỗi chữ tàng hình trên Dark Mode**:
   - Khi định nghĩa `classDef`, **BẮT BUỘC PHẢI KHAI BÁO THUỘC TÍNH `color:`** rõ ràng. Tuyệt đối không để mặc định vì theme Dark Mode của IDE sẽ ép chữ màu trắng lên nền sáng gây mất chữ (tàng hình).
   - Bộ mã màu Dark Mode chuẩn tương phản cao:
     - `classDef in fill:#1e293b,stroke:#38bdf8,stroke-width:2px,color:#f1f5f9;` (Xanh dương)
     - `classDef proc fill:#332a15,stroke:#f59e0b,stroke-width:2px,color:#fef3c7;` (Vàng hổ phách)
     - `classDef dec fill:#3b181e,stroke:#f43f5e,stroke-width:2px,color:#ffe4e6;` (Đỏ cánh hoa hồng)
     - `classDef out fill:#143324,stroke:#10b981,stroke-width:2px,color:#d1fae5;` (Xanh lục ngọc)
2. **Kỷ luật tinh gọn Node (CẤM NHỒI NHÉT CHỮ VÀO NODE)**:
   - Mỗi node chỉ chứa tối đa 2 dòng: **[Icon Tên Khối]** + **[Vai trò tóm tắt 2-4 từ]**.
   - **TUYỆT ĐỐI KHÔNG** nhét danh sách gạch đầu dòng, thông số kích thước dài dằng dặc (180x120cm, cọc T1-T17...) vào ruột node khiến node phình to vỡ màn hình.
   - Mọi thông số kỹ thuật chi tiết phải được đưa xuống **Bảng Đặc Tả Tham Số (Specification Table)** ngay bên dưới sơ đồ!
3. **An toàn cú pháp**: Bọc nhãn node trong dấu ngoặc kép `["Nhãn (thông tin)"]` để chống lỗi cú pháp khi có ký tự đặc biệt.

---

## 🖼️ 3. Chế Độ 2: Xuất Ảnh Đồ Họa HD (Python Diagrams Engine - Chỉ khi được yêu cầu)

> [!IMPORTANT]
> **QUY TẮC MẶC ĐỊNH (DEFAULT POLICY - OPTION A):**
> - Khi người dùng gọi `/workflow-architect`, **MẶC ĐỊNH CHỈ hiển thị sơ đồ Mermaid trực quan trong chat** (Engine 1).
> - **TUYỆT ĐỐI KHÔNG tự ý tạo file kịch bản `.py` hay file ảnh `.png`** trong workspace để giữ không gian làm việc luôn sạch sẽ.
> - **CHỈ kích hoạt Engine 2 (Python Diagrams)** khi người dùng có **yêu cầu rõ ràng** (ví dụ: *"xuất ảnh cho tôi"*, *"tạo file ảnh png"*, *"vẽ ảnh HD"*).

Khi người dùng yêu cầu rõ ràng cần **file ảnh sơ đồ khối chất lượng cao để chèn vào Word, slide báo cáo, đồ án**, Agent mới sử dụng thư viện `diagrams` của Python.

### Mẫu mã Python chuẩn (`generate_workflow.py`):
```python
import os
import sys

# Thêm đường dẫn MSYS2 Graphviz nếu chưa có trong PATH
graphviz_bin = r"C:\msys64\ucrt64\bin"
if os.path.exists(graphviz_bin) and graphviz_bin not in os.environ["PATH"]:
    os.environ["PATH"] = graphviz_bin + ";" + os.environ["PATH"]

from diagrams import Diagram, Cluster, Edge
from diagrams.programming.language import Python, Cpp
from diagrams.onprem.client import User
from diagrams.generic.device import Mobile
from diagrams.generic.os import Ubuntu
from diagrams.onprem.queue import Kafka

with Diagram("Sơ Đồ Khối Quy Trình", show=False, filename="workflow_output", direction="LR"):
    user = User("Người Dùng")
    
    with Cluster("Xử Lý Trung Tâm"):
        controller = Cpp("MCU STM32 / Alg")
        decision = Python("Bộ Lọc & Quyết Định")
    
    output = Mobile("Động Cơ / Hiển Thị")
    
    user >> controller >> decision >> output
```

### Lệnh chạy sinh ảnh tự động:
```powershell
python <tên_file>.py
```
Sau khi chạy, file ảnh `workflow_output.png` sắc nét sẽ được tạo ngay trong thư mục!

---

## 📋 4. Bảng Ma Trận Phân Rã Công Việc (Work Decomposition Matrix)

Đi kèm mỗi sơ đồ khối, Agent luôn lập bảng ma trận tóm tắt:

| ID Khối | Tên Khối Công Việc | Đầu Vào (Input) | Thuật Toán / Công Nghệ | Đầu Ra (Output) | Xử Lý Khi Có Sự Cố |
| :---: | :--- | :--- | :--- | :--- | :--- |
| **B1** | `[Tên khối]` | `[Dữ liệu nhận]` | `[Cách thức thực hiện]` | `[Kết quả trả về]` | `[Phương án dự phòng]` |
| **B2** | `[Tên khối]` | `[Dữ liệu nhận]` | `[Cách thức thực hiện]` | `[Kết quả trả về]` | `[Phương án dự phòng]` |

---

## ✅ 5. Quy Trình Tự Kiểm Chứng (Self-Verification)

1. **Với Mermaid**: Kiểm tra cú pháp không chứa thẻ HTML, đảm bảo render không lỗi.
2. **Với Python Diagrams**: Tự chạy lệnh `python <script>.py` trên terminal của máy, xác minh `Exit Code 0` và kiểm tra file ảnh `.png` thực tế đã sinh ra trên đĩa trước khi báo hoàn tất.
