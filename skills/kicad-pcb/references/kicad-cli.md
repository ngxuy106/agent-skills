# KiCad CLI và kiểm chứng headless

Nguồn tham chiếu: [tài liệu KiCad CLI 10.0](https://docs.kicad.org/10.0/en/cli/cli.html). Kiểm tra `--help` của phiên bản cài trên máy trước khi dùng tùy chọn có thể đổi giữa các bản KiCad 8/9/10.

## Gate tự động (`verify_project.py`)

Chạy [script kiểm chứng](../scripts/verify_project.py): `python scripts/verify_project.py <project-folder>`. Để xuất sau khi ERC/DRC đạt, thêm `--export --layers 'F.Cu,B.Cu,F.Mask,B.Mask,F.Silkscreen,B.Silkscreen,Edge.Cuts'` và điều chỉnh danh sách lớp (phân tách bằng dấu phẩy) theo stackup thực tế.

- Nếu không truyền `--output`, script tự tạo thư mục mới trong temp để lưu kết quả. Nếu truyền `--output`, thư mục đích **không được tồn tại trước**.
- Hỗ trợ `--timeout <giây>` (mặc định `300` giây cho mỗi lệnh `kicad-cli`).
- Script không sửa file KiCad, bỏ qua thư mục `_restore_backup_*` và tự nhận diện 3 chế độ: `full` (`erc_drc_passed`, có `--schematic-parity`), `pcb_only` (`drc_only_passed`, chạy DRC không có `--schematic-parity` và ghi `parity_verified: false`), `sch_only` (`erc_only_passed`). Nếu có nhiều board hoặc tên `.kicad_sch`/`.kicad_pcb` lệch nhau, script dùng `.kicad_pro` duy nhất cùng stem để gỡ mơ hồ hoặc yêu cầu truyền `--sch` / `--pcb`.
- Triage tất định trong `counts_by_triage` và `triage_summary` phân loại vi phạm thành `blocking`, `review`, `cosmetic`, `excluded` để ưu tiên sửa mà **không nới lỏng gate** (`passed` vẫn yêu cầu `active_violations == 0`). Truyền `--baseline <prev-evidence.json>` để xuất `baseline_diff` (`resolved`, `new`, `unchanged_types`, `net_active_delta`) qua các vòng sửa.
- `evidence.json` chỉ lưu số đếm và tối đa 30 mẫu `sample_violations`; đọc `erc.json`/`drc.json` đầy đủ để review mọi phát hiện. Gate coi `exclusion` là đã loại trừ nhưng vẫn ghi số lượng; `ignored_checks` cần review riêng. File Gerber/drill được kiểm header và tên lớp, chưa thay thế kiểm hình học trong viewer.

## Tìm `kicad-cli` theo hệ điều hành

Script tìm `kicad-cli` trong PATH, sau đó tìm đường dẫn cài mặc định trên Windows hoặc macOS. Với Flatpak, tạo wrapper executable gọi `flatpak run ...` theo môi trường thực tế rồi truyền `--cli <wrapper>`.

```powershell
$kicadCli = (Get-Command kicad-cli.exe -ErrorAction SilentlyContinue).Source
if (-not $kicadCli) {
  $kicadCli = Get-ChildItem 'C:\Program Files\KiCad' -Filter kicad-cli.exe -Recurse -ErrorAction SilentlyContinue |
    Sort-Object FullName -Descending | Select-Object -First 1 -ExpandProperty FullName
}
if (-not $kicadCli) { throw 'Không tìm thấy kicad-cli.exe' }
& $kicadCli version
```

## Chạy ERC và DRC

Thay đường dẫn mẫu bằng file thật. Lưu report/output vào thư mục kết quả riêng; kiểm `$LASTEXITCODE` và đọc report vì các tùy chọn `--exit-code-violations` sẽ trả exit code khác 0 khi có vi phạm.

```powershell
& $kicadCli sch erc --format json --severity-all --exit-code-violations --output 'out\erc.json' 'board.kicad_sch'
& $kicadCli pcb drc --format json --severity-all --schematic-parity --refill-zones --exit-code-violations --output 'out\drc.json' 'board.kicad_pcb'
```

`--refill-zones` kiểm trên zone đã cập nhật nhưng không tự lưu PCB (trừ khi truyền `--save-board`). Nếu đổi schematic/PCB sau kiểm tra, chạy lại cả hai lệnh.

## Xuất file sản xuất và kiểm tra trực quan

Xem trước tùy chọn theo phiên bản trên máy bằng `pcb export gerbers --help`, `pcb export drill --help`, `sch export bom --help`, `pcb export pos --help`:

```powershell
& $kicadCli pcb export gerbers --layers 'F.Cu,B.Cu,F.Mask,B.Mask,F.Silkscreen,B.Silkscreen,Edge.Cuts' --output 'out\gerbers' 'board.kicad_pcb'
& $kicadCli pcb export drill --output 'out\gerbers' 'board.kicad_pcb'
& $kicadCli sch export bom --output 'out\bom.csv' 'board.kicad_sch'
& $kicadCli pcb export pos --format csv --units mm --output 'out\position.csv' 'board.kicad_pcb'
```

Để kiểm tra từng lớp hoặc toàn bộ board không cần GUI:

```powershell
& $kicadCli sch export pdf --output 'out\schematic.pdf' 'board.kicad_sch'
& $kicadCli pcb export svg --mode-multi --layers 'F.Cu,F.Silkscreen,Edge.Cuts' --output 'out\layers' 'board.kicad_pcb'
& $kicadCli pcb export pdf --mode-separate --layers 'F.Cu,F.Silkscreen,Edge.Cuts' --output 'out\layers' 'board.kicad_pcb'
```

Lưu ý: Truyền tường minh `--mode-multi` cho `pcb export svg` và `--mode-separate` (hoặc `--mode-multipage --output 'out\layers.pdf'`) cho `pcb export pdf` để hành vi nhất quán giữa KiCad 8/9/10 khi xuất vào thư mục `'out\layers'`. KiCad 10 có lệnh `& $kicadCli pcb render --output 'out\board.png' 'board.kicad_pcb'` (nếu bản KiCad cũ hơn chưa có lệnh này, dùng 3D Viewer/STEP hoặc ghi rõ chưa kiểm 3D). Không tự coi file xuất tồn tại là đã kiểm trực quan.

## Ví dụ Linux / CI và lưu ý thư viện

```bash
cli="$(command -v kicad-cli)" || exit 1
mkdir -p out
"$cli" sch erc --format json --severity-all --exit-code-violations --output out/erc.json board.kicad_sch
"$cli" pcb drc --format json --severity-all --schematic-parity --refill-zones --exit-code-violations --output out/drc.json board.kicad_pcb
"$cli" pcb render --output out/board.png board.kicad_pcb
```

Nếu có `--severity-all`, `exclusions` đã được đưa vào report; `ignored_checks` trong JSON là kiểm tra bị tắt và cần rà soát riêng. Với board mở trên máy khác, xác nhận `.kicad_dru`, `fp-lib-table`, `sym-lib-table` và đường dẫn 3D model; lỗi thiếu thư viện không được diễn giải là board đạt.
