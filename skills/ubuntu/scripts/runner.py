"""
Ubuntu Skill Main Entrypoint - Runner
Kich hoat bo go Ghost Typer mo phong sinh vien moi hoc C vao nano/Linux.
"""

import sys
import os
import glob

sys.path.insert(0, os.path.dirname(__file__))
from copilot_engine import CoPilotTyper

if __name__ == "__main__":
    target_file = sys.argv[1] if len(sys.argv) > 1 else r"C:\New folder\Lập trình nâng cao\Ubuntu\demo.c"
    solution_file = sys.argv[2] if len(sys.argv) > 2 and sys.argv[2] != "None" else None
    start_line = int(sys.argv[3]) if len(sys.argv) > 3 else 0
    
    # 1. Tu dong don sach co cu truoc khi chay bai moi (tranh bi ket pause tu lan chay truoc hoac sau khi bat lai may)
    root_dir = r"C:\New folder\Lập trình nâng cao\Ubuntu"
    for pattern in [".copilot_pause", ".stop"]:
        for f in glob.glob(os.path.join(root_dir, "**", pattern), recursive=True):
            try:
                os.remove(f)
            except Exception:
                pass
    
    # 2. Doc ma nguon bai tap
    if solution_file and os.path.exists(solution_file):
        with open(solution_file, "r", encoding="utf-8", errors="ignore") as f:
            code = f.read()
    elif os.path.exists(target_file):
        with open(target_file, "r", encoding="utf-8", errors="ignore") as f:
            code = f.read()
    else:
        code = """#include <stdio.h>
#include <unistd.h>

int main() {
    printf("hello linux from AI\\n");
    return 0;
}"""

    copilot = CoPilotTyper(target_file_path=target_file, full_target_code=code, start_line_idx=start_line)
    copilot.run_copilot()
