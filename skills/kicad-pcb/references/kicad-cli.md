# KiCad CLI và kiểm chứng headless

Nguồn: https://docs.kicad.org/10.0/en/cli/cli.html. Kiểm tra `--help` của phiên bản cài trên máy trước khi dùng tùy chọn có thể đổi giữa phiên bản.

Gate tự động kèm skill: `python scripts/verify_project.py <project-folder>`. Để xuất sau khi ERC/DRC đạt, thêm `--export --layers 'F.Cu,B.Cu,F.Mask,B.Mask,F.Silkscreen,B.Silkscreen,Edge.Cuts'` và điều chỉnh lớp theo board. Script tạo evidence mới trong temp nếu không truyền `--output`; không sửa file KiCad, không tự chứng nhận Gerber. Script yêu cầu một cặp `.kicad_sch`/`.kicad_pcb` cùng tên ở thư mục gốc; trường hợp nhiều board phải chọn/kiểm từng cặp bằng quy trình riêng.

Script tìm `kicad-cli` trong PATH trên mọi hệ điều hành, sau đó tìm đường cài mặc định Windows hoặc macOS. Với Flatpak, tạo wrapper executable gọi `flatpak run ...` theo môi trường thực tế rồi truyền `--cli <wrapper>`; chưa có wrapper mặc định vì ID ứng dụng và cách chuyển đối số cần được kiểm tra tại máy dùng.

`evidence.json` chỉ lưu số đếm và tối đa 30 mẫu mỗi report; đọc `erc.json`/`drc.json` đầy đủ để review mọi phát hiện. Gate coi severity `exclusion` là đã được loại trừ, nhưng vẫn ghi số lượng; các kiểm tra trong `ignored_checks` cũng cần review riêng. File Gerber/drill được kiểm header và tên lớp, chưa được nhập lại vào viewer để so hình học.

```powershell
$kicadCli = (Get-Command kicad-cli.exe -ErrorAction SilentlyContinue).Source
if (-not $kicadCli) {
  $kicadCli = Get-ChildItem 'C:\Program Files\KiCad' -Filter kicad-cli.exe -Recurse -ErrorAction SilentlyContinue |
    Sort-Object FullName -Descending | Select-Object -First 1 -ExpandProperty FullName
}
if (-not $kicadCli) { throw 'Không tìm thấy kicad-cli.exe' }
& $kicadCli version
```

Thay đường dẫn mẫu bằng file thật. Lưu report/output trong thư mục kết quả riêng; không ghi đè bản nguồn hoặc kết quả cũ ngoài phạm vi được giao. Kiểm `$LASTEXITCODE` và đọc report, vì có tùy chọn mới khiến violation trả exit code khác 0.

```powershell
& $kicadCli sch erc --format json --severity-all --exit-code-violations --output 'out\erc.json' 'board.kicad_sch'
& $kicadCli pcb drc --format json --severity-all --schematic-parity --refill-zones --exit-code-violations --output 'out\drc.json' 'board.kicad_pcb'
```

`--refill-zones` kiểm trên zone đã cập nhật; không tự lưu PCB trừ khi chủ ý dùng `--save-board`. Nếu đổi schematic/PCB sau kiểm tra, chạy lại. Trước khi xuất chế tạo, xem các tùy chọn bằng `pcb export gerbers --help`, `pcb export drill --help`, `sch export bom --help`, `pcb export pos --help`; chọn layer và định dạng theo stackup/nhà gia công, rồi kiểm file đầu ra. Ví dụ hai lớp phổ biến:

```powershell
& $kicadCli pcb export gerbers --layers 'F.Cu,B.Cu,F.Mask,B.Mask,F.Silkscreen,B.Silkscreen,Edge.Cuts' --output 'out\gerbers' 'board.kicad_pcb'
& $kicadCli pcb export drill --output 'out\gerbers' 'board.kicad_pcb'
```

Chỉ dùng ví dụ này sau khi xác nhận lớp thực tế; board lắp SMT có thể cần paste và position file. Kiểm Gerber/drill bằng viewer thay vì chỉ đếm file.

Để xem các lớp mà không cần PCB Editor, xuất SVG/PDF. Các lệnh dưới đây đã có trong KiCad 10; kiểm `--help` trên phiên bản đang dùng:

```powershell
& $kicadCli sch export pdf --output 'out\schematic.pdf' 'board.kicad_sch'
& $kicadCli pcb export svg --layers 'F.Cu,F.Silkscreen,Edge.Cuts' --output 'out\layers' 'board.kicad_pcb'
& $kicadCli pcb export pdf --layers 'F.Cu,F.Silkscreen,Edge.Cuts' --output 'out\layers' 'board.kicad_pcb'
& $kicadCli sch export bom --output 'out\bom.csv' 'board.kicad_sch'
& $kicadCli pcb export pos --format csv --units mm --output 'out\position.csv' 'board.kicad_pcb'
```

Xem từng lớp trên/dưới và mặt mask/paste theo stackup thực. SVG/PDF 2D không thay thế kiểm chiều cao/va chạm 3D. KiCad 10 có `pcb render`; kiểm `pcb render --help` trên bản đang dùng rồi xuất PNG/JPG, ví dụ `& $kicadCli pcb render --output 'out\board.png' 'board.kicad_pcb'`. Nếu không có lệnh này, dùng 3D Viewer/STEP hoặc ghi rõ chưa kiểm 3D. Không tự coi file xuất tồn tại là đã xem trực quan.

Trên Linux/CI, ví dụ tương đương:

```bash
cli="$(command -v kicad-cli)" || exit 1
mkdir -p out
"$cli" sch erc --format json --severity-all --exit-code-violations --output out/erc.json board.kicad_sch
"$cli" pcb drc --format json --severity-all --schematic-parity --refill-zones --exit-code-violations --output out/drc.json board.kicad_pcb
"$cli" pcb render --output out/board.png board.kicad_pcb
```

Nếu có `--severity-all`, exclusions đã được đưa vào report. `ignored_checks` trong JSON là kiểm tra bị vô hiệu hóa và cần xem riêng. Với board khác máy thiết kế, xác nhận `.kicad_dru`, `fp-lib-table`, `sym-lib-table` và biến đường dẫn 3D model; lỗi thiếu thư viện/model không được diễn giải là board đạt.
