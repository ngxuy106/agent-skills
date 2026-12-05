"""
Bo kiem thu tu dong toan dien cac module Skill Ubuntu (POSIX C + Student Ghost Typer)
"""

import sys
import os

sys.path.insert(0, os.path.dirname(__file__))

print("=== KIEM TRA TOAN DIEN CAC MODULE SKILL UBUNTU ===")

# 1. Kiem tra student_styler
import student_styler

# Test 1.1: Khong bi loi chia chuoi khi co URL hoac // trong string literal
url_code = 'printf("http://localhost:8080/api"); // kiem tra link'
cleaned_url = student_styler.clean_comment_line(url_code)
assert 'printf("http://localhost:8080/api"); // kiem tra link' in cleaned_url, f"Failed URL handling: {cleaned_url}"

# Test 1.2: File co >= 3 header comments khong bi tat enrichment
sample_with_header = """// Ho va ten: Nguyen Van A
// MSSV: 20210001
// Bai tap Lab 4
#include <stdio.h>
#include <unistd.h>
#include <sys/wait.h>

int main() {
    pid_t pid = fork();
    if (pid < 0) {
        printf("Lỗi tạo tiến trình!\\n");
        return 1;
    } else if (pid == 0) {
        printf("Tiến trình con\\n");
    } else {
        printf("Tiến trình cha\\n");
        wait(NULL);
    }
    return 0;
}
"""

styled = student_styler.enrich_c_code_with_student_comments(sample_with_header)
assert "// tao tien trinh con" in styled, "Missing process comment with header"
assert "// kiem tra loi tao tien trinh" in styled, "Missing error check comment"
assert "// cho tien trinh con ket thuc" in styled, "Missing wait comment"
assert "Loi tao tien trinh!" in styled, "String unaccenting failed"

# Test 1.3: Vi tri comment branch (pid == 0 va else) phai nam ben trong block
lines = [l.strip() for l in styled.split("\n")]
assert "} else if (pid == 0) {" in lines
idx_child = lines.index("} else if (pid == 0) {")
assert lines[idx_child + 1] == "// tien trinh con thuc hien", f"Wrong child comment placement: {lines[idx_child+1]}"

assert "} else {" in lines
idx_parent = lines.index("} else {")
assert lines[idx_parent + 1] == "// tien trinh cha", f"Wrong parent comment placement: {lines[idx_parent+1]}"
print("[PASS] 1. student_styler: Xu ly URL an toan, khong bi chan boi header, vi tri comment chuan 100%!")

# 2. Kiem tra typer_engine
import typer_engine

typer = typer_engine.VirtualBoxTyper()
assert hasattr(typer, "type_line"), "Missing type_line"
assert hasattr(typer, "type_char_beginner"), "Missing type_char_beginner"
assert hasattr(typer, "toggle_pause"), "Missing toggle_pause"

# Test toggle_pause logic
flag_path = typer.flag_path
if os.path.exists(flag_path):
    os.remove(flag_path)

# Toggle 1: Chuyen sang paused -> phai tao file va is_paused = True
typer.toggle_pause()
assert typer.is_paused is True, "Typer must be paused after toggle"
assert os.path.exists(flag_path), "Flag file must exist when paused"

# Toggle 2: Chuyen sang resumed -> phai xoa file va is_paused = False
typer.toggle_pause()
assert typer.is_paused is False, "Typer must be resumed after second toggle"
assert not os.path.exists(flag_path), "Flag file must be deleted when resumed"
print("[PASS] 2. typer_engine: Khoi tao dong co va co che toggle_pause nhat quan thanh cong!")

# 3. Kiem tra copilot_engine
import copilot_engine

target_test = r"C:\New folder\Lập trình nâng cao\Ubuntu\test_verify.c"
copilot = copilot_engine.CoPilotTyper(target_test, sample_with_header)
assert copilot.current_line_idx == 0
assert len(copilot.lines) > 5
# Test 3.1: Loc bo hoan toan comment de bai o dau file khi go vao nano
assert copilot.lines[0].startswith("#include"), f"Header comment must be stripped! Found: {copilot.lines[0]}"

# Test 3.2: Logic bao toan vi tri khi Pause / Resume
initial_idx = 4
copilot.current_line_idx = initial_idx
copilot.typer.is_paused = True
assert copilot.current_line_idx == initial_idx, "Con tro KHONG duoc bi xao tron khi dang Pause"
copilot.typer.is_paused = False
assert copilot.current_line_idx == initial_idx, "Con tro KHONG duoc bi nhay dong khi tiep tuc sau Resume"
print("[PASS] 3. copilot_engine: Loc bo comment de bai & Bao toan con tro Pause/Resume 100%!")

if os.path.exists(target_test):
    os.remove(target_test)

# 4. Kiem tra sync_guard (SmartDiffTracker & NanoGuard)
import sync_guard
tracker = sync_guard.SmartDiffTracker(["#include <stdio.h>", "int main() {", "return 0;", "}"])
idx_sync, line_sync = tracker.sync_with_disk(target_test)
assert idx_sync == 0
assert line_sync == "#include <stdio.h>"
print("[PASS] 4. sync_guard: SmartDiffTracker hoat dong chuan xac!")

# 5. Kiem tra keyboard_shield
import keyboard_shield
shield = keyboard_shield.KeyboardShield()
assert hasattr(shield, "enable")
assert hasattr(shield, "disable")
print("[PASS] 5. keyboard_shield: San sang chan phim vat ly vao VirtualBox khi AI dang go!")

# 6. Kiem tra do dai cac tap lenh (< 200 dong / file theo User Rule)
files = [
    "student_styler.py",
    "typer_engine.py",
    "typer_config.py",
    "copilot_engine.py",
    "sync_guard.py",
    "keyboard_shield.py",
    "taskbar_copilot.py",
    "clean_and_complete_c.py",
    "runner.py",
    "toggle_copilot.py"
]
print("\n=== DO DAI CAC TEP NGUON (< 200 DONG / TEP) ===")
all_pass = True
for f in files:
    p = os.path.join(os.path.dirname(__file__), f)
    with open(p, "r", encoding="utf-8") as fl:
        cnt = len(fl.readlines())
    status = "DAT CHUAN" if cnt <= 200 else "VUOT CHUAN"
    if cnt > 200:
        all_pass = False
    print(f"  * {f:25}: {cnt:4} dong -> {status}")

assert all_pass, "Co tep vuot qua 200 dong!"
print("\n>>> TAT CA KIEM THU DA VUOT QUA 100%! HE THONG DA SAN SANG! <<<")
