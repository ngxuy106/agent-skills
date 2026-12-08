"""Create a KiCad parser/CLI smoke fixture, not an electrical design."""
import sys
import uuid
from pathlib import Path

import pcbnew

out = Path(sys.argv[1])
out.mkdir(parents=True, exist_ok=False)
name = "blank_smoke"
(out / f"{name}.kicad_sch").write_text(
    f'(kicad_sch (version 20250114) (generator "eeschema") (uuid "{uuid.uuid4()}") '
    '(paper "A4") (lib_symbols) (embedded_fonts no))\n', encoding="utf-8")
board = pcbnew.BOARD()
if len(sys.argv) > 2:
    board.SetCopperLayerCount(int(sys.argv[2]))
for a, b in [((0, 0), (30, 0)), ((30, 0), (30, 20)),
             ((30, 20), (0, 20)), ((0, 20), (0, 0))]:
    edge = pcbnew.PCB_SHAPE(board)
    edge.SetShape(pcbnew.SHAPE_T_SEGMENT)
    edge.SetLayer(pcbnew.Edge_Cuts)
    edge.SetStart(pcbnew.VECTOR2I(pcbnew.FromMM(a[0]), pcbnew.FromMM(a[1])))
    edge.SetEnd(pcbnew.VECTOR2I(pcbnew.FromMM(b[0]), pcbnew.FromMM(b[1])))
    board.Add(edge)
pcbnew.SaveBoard(str(out / f"{name}.kicad_pcb"), board)
print(out)
