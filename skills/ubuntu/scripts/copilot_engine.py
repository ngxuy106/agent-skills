"""
Ubuntu Co-Pilot Dual-Mode Engine - Student Beginner Edition
Tich hop SmartSync Ctrl+O, NanoGuard chong tran phim, va nhan xet phong cach sinh vien.
"""
import sys, os, time, threading, ctypes

sys.path.insert(0, os.path.dirname(__file__))
from typer_engine import (
    VirtualBoxTyper, VK_MEDIA_PLAY_PAUSE, VK_MEDIA_STOP, VK_SNAPSHOT,
    VK_F8, VK_F9, VK_PAUSE
)
from student_styler import enrich_c_code_with_student_comments
from sync_guard import NanoGuard, SmartDiffTracker
from keyboard_shield import KeyboardShield

if sys.stdout.encoding != 'utf-8':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass

user32 = ctypes.windll.user32

def strip_leading_header_comments(code: str) -> list:
    """Loc bo toan bo comment de bai o dau tep truoc khi go vao nano."""
    lines = code.split("\n")
    start_idx = 0
    in_block = False
    for idx, l in enumerate(lines):
        s = l.strip()
        if not s:
            continue
        if s.startswith("/*"):
            in_block = True
        if in_block:
            if "*/" in s:
                in_block = False
            continue
        if s.startswith("//"):
            continue
        start_idx = idx
        break
    return lines[start_idx:]

class CoPilotTyper:
    def __init__(self, target_file_path, full_target_code, vm_name="ubuntuxhuy", start_line_idx=0, typo_rate=None):
        self.target_file_path = target_file_path
        self.watch_dir = os.path.dirname(target_file_path)
        self.typo_rate = typo_rate
        self.formatted_code = enrich_c_code_with_student_comments(full_target_code)
        
        try:
            with open(self.target_file_path, "w", encoding="utf-8") as f:
                f.write(self.formatted_code)
        except Exception:
            pass

        self.lines = strip_leading_header_comments(self.formatted_code)
        self.typer = VirtualBoxTyper(vm_name=vm_name, watch_dir=self.watch_dir)
        self.guard = NanoGuard(vm_name=vm_name)
        self.shield = KeyboardShield(target_vm_name=vm_name)
        self.diff_tracker = SmartDiffTracker(self.lines)
        self.last_disk_mtime = os.path.getmtime(self.target_file_path) if os.path.exists(self.target_file_path) else 0
        self.current_line_idx = start_line_idx
        self.lock = threading.Lock()

    def is_toggle_pressed(self):
        play = (user32.GetAsyncKeyState(VK_MEDIA_PLAY_PAUSE) & 0x8000) != 0
        prt = (user32.GetAsyncKeyState(VK_SNAPSHOT) & 0x8000) != 0
        f8 = (user32.GetAsyncKeyState(VK_F8) & 0x8000) != 0
        pau = (user32.GetAsyncKeyState(VK_PAUSE) & 0x8000) != 0
        ctrl = (user32.GetAsyncKeyState(0x11) & 0x8000) != 0
        alt = (user32.GetAsyncKeyState(0x12) & 0x8000) != 0
        p_key = (user32.GetAsyncKeyState(0x50) & 0x8000) != 0
        return play or prt or f8 or pau or (ctrl and alt and p_key)

    def is_stop_pressed(self):
        stop_k = (user32.GetAsyncKeyState(VK_MEDIA_STOP) & 0x8000) != 0
        f9 = (user32.GetAsyncKeyState(VK_F9) & 0x8000) != 0
        ctrl = (user32.GetAsyncKeyState(0x11) & 0x8000) != 0
        alt = (user32.GetAsyncKeyState(0x12) & 0x8000) != 0
        s_key = (user32.GetAsyncKeyState(0x53) & 0x8000) != 0
        return stop_k or f9 or (ctrl and alt and s_key)

    def wait_for_release(self):
        while self.is_toggle_pressed() or self.is_stop_pressed():
            time.sleep(0.04)
        time.sleep(0.10)

    def start_hotkey_listener(self):
        def listener():
            while not self.typer.is_cancelled:
                if self.is_stop_pressed():
                    print("\n[!] [STOP KEY] Nguoi dung da huy bo qua trinh go!")
                    self.typer.is_cancelled = True
                    break
                if self.is_toggle_pressed():
                    with self.lock:
                        self.typer.toggle_pause()
                    self.wait_for_release()
                time.sleep(0.04)
        threading.Thread(target=listener, daemon=True).start()

    def run_copilot(self):
        self.start_hotkey_listener()
        print("=" * 65)
        print("   CHẾ ĐỘ GHOST TYPER - SINH VIÊN MỚI HỌC C (SMARTSYNC EDITION)")
        print("   • Tự động theo dõi Ctrl+O để đồng bộ con trỏ và code mới nhất")
        print("   • NanoGuard: Tự động khóa phím khi ở ngoài nano (chống tràn ra bash)")
        print("   • Phím F8 / Ctrl+Alt+P: TẠM DỪNG / TIẾP TỤC trong im lặng")
        print("   * Đang đếm ngược 5 giây... Hãy nhấp chuột vào cửa sổ nano!")
        print("=" * 65)

        for i in range(5, 0, -1):
            print(f"    -> Con {i} giay...")
            time.sleep(1)
        time.sleep(0.5)

        self.shield.start()
        self.shield.enable()
        total_lines = len(self.lines)
        try:
            while self.current_line_idx < total_lines and not self.typer.is_cancelled:
                if self.typer.is_paused or self.typer.is_flag_present:
                    self.shield.disable()
                    self.typer.wait_while_paused()
                    self.shield.enable()
                else:
                    self.typer.wait_while_paused()
                if self.typer.is_cancelled:
                    break

                # 1. NanoGuard: Kiem tra an toan, khong gõ khi terminal dong hoac dang o bash
                if not self.guard.check_nano_active(cache_seconds=1.2):
                    print("\n[!] [NANO GUARD] Ban dang o ngoai nano! Tam dung phim chong tran ra bash...")
                    self.shield.disable()
                    while not self.guard.check_nano_active(cache_seconds=0.8) and not self.typer.is_cancelled:
                        if self.is_stop_pressed():
                            self.typer.is_cancelled = True
                            break
                        time.sleep(0.5)
                    if self.typer.is_cancelled:
                        break
                    self.shield.enable()
                    print("\n[+] [NANO GUARD] Da phat hien nano dang mo! Tiep tuc go...")

                # 2. SmartSync Ctrl+O: So sanh file tren dia voi target code
                if os.path.exists(self.target_file_path):
                    cur_mtime = os.path.getmtime(self.target_file_path)
                    if cur_mtime > self.last_disk_mtime:
                        self.last_disk_mtime = cur_mtime
                        next_idx, next_l = self.diff_tracker.sync_with_disk(self.target_file_path)
                        print(f"\n[CTRL+O SYNC] Nguoi dung vua luu file trong nano! Dong bo vi tri tiep theo (idx={next_idx})...")
                        self.current_line_idx = next_idx
                        if self.current_line_idx >= total_lines or next_l is None:
                            break

                line = self.lines[self.current_line_idx]
                success = self.typer.type_line(line, typo_rate=self.typo_rate)
                if not success or self.typer.is_cancelled:
                    break
                self.current_line_idx += 1
        finally:
            self.shield.stop()

        if not self.typer.is_cancelled and self.current_line_idx >= total_lines:
            print("\n[*] Hoan thanh go ma nguon vao nano! Chuong trinh da san sang!")
