"""
VirtualBox Ghost Typer Engine - Human Beginner Simulation
Mo phong nguoi moi hoc C: co che go nham, xoa bang Backspace chuan xac, tuy bien qua typer_config.py.
"""
import os, sys, time, random, ctypes, subprocess
import typer_config as cfg

DEFAULT_VBOX_PATH = r"C:\Program Files\Oracle\VirtualBox\VBoxManage.exe"
DEFAULT_VM_NAME = "ubuntuxhuy"
GLOBAL_WATCH_DIR = r"C:\New folder\Lập trình nâng cao\Ubuntu"
GLOBAL_PAUSE_FLAG = os.path.join(GLOBAL_WATCH_DIR, ".copilot_pause")
GLOBAL_STOP_FLAG = os.path.join(GLOBAL_WATCH_DIR, ".stop")

VK_MEDIA_PLAY_PAUSE, VK_MEDIA_STOP, VK_SNAPSHOT = 0xB3, 0xB2, 0x2C
VK_F8, VK_F9, VK_PAUSE = 0x77, 0x78, 0x13

QWERTY_NEIGHBORS = {
    'a': ['s', 'q', 'z'], 'b': ['v', 'n', 'g'], 'c': ['x', 'v', 'd'], 'd': ['s', 'f', 'e'],
    'e': ['w', 'r', 'd'], 'f': ['d', 'g', 'r'], 'g': ['f', 'h', 't'], 'h': ['g', 'j', 'y'],
    'i': ['u', 'o', 'k'], 'j': ['h', 'k', 'u'], 'k': ['j', 'l', 'i'], 'l': ['k', 'o', 'p'],
    'm': ['n', 'k', 'j'], 'n': ['b', 'm', 'h'], 'o': ['i', 'p', 'l'], 'p': ['o', '['],
    'q': ['w', 'a', '1'], 'r': ['e', 't', 'f'], 's': ['a', 'd', 'w'], 't': ['r', 'y', 'g'],
    'u': ['y', 'i', 'j'], 'v': ['c', 'b', 'f'], 'w': ['q', 'e', 's'], 'x': ['z', 'c', 's'],
    'y': ['t', 'u', 'h'], 'z': ['a', 'x', 's']
}
SPECIAL_CHARS = set("#<>{}[];\"'%&()\\|:!~`$^*-+=")

class VirtualBoxTyper:
    def __init__(self, vm_name=DEFAULT_VM_NAME, vbox_path=DEFAULT_VBOX_PATH, watch_dir=None):
        self.vm_name = vm_name
        self.vbox_path = vbox_path
        self.watch_dir = watch_dir or GLOBAL_WATCH_DIR
        self.flag_path = GLOBAL_PAUSE_FLAG
        self.stop_path = GLOBAL_STOP_FLAG
        self.is_paused = False
        self.is_cancelled = False
        self.user32 = ctypes.windll.user32

    def is_key_pressed(self, vk):
        return (self.user32.GetAsyncKeyState(vk) & 0x8000) != 0

    @property
    def is_flag_present(self):
        local_flag = os.path.join(self.watch_dir, ".copilot_pause")
        return os.path.exists(GLOBAL_PAUSE_FLAG) or os.path.exists(local_flag)

    def toggle_pause(self):
        local_flag = os.path.join(self.watch_dir, ".copilot_pause")
        if self.is_flag_present or self.is_paused:
            self.is_paused = False
            for p in [GLOBAL_PAUSE_FLAG, local_flag]:
                try:
                    if os.path.exists(p):
                        os.remove(p)
                except Exception:
                    pass
            print("\n" + "=" * 60 + "\n[RESUME] AI tiep tuc go ma nguon vao nano...\n" + "=" * 60)
        else:
            self.is_paused = True
            try:
                with open(GLOBAL_PAUSE_FLAG, "w") as f:
                    f.write("paused")
            except Exception:
                pass
            print("\n" + "=" * 60 + "\n[PAUSE] AI tam dung de ban doc code trong nano...\n" + "=" * 60)

    def check_signals(self):
        local_stop = os.path.join(self.watch_dir, ".stop")
        if self.is_key_pressed(VK_MEDIA_STOP) or self.is_key_pressed(VK_F9) or \
           os.path.exists(GLOBAL_STOP_FLAG) or os.path.exists(local_stop):
            self.is_cancelled = True
            return
        self.is_paused = self.is_flag_present

    def wait_while_paused(self):
        was_paused = self.is_paused or self.is_flag_present
        while (self.is_paused or self.is_flag_present) and not self.is_cancelled:
            self.check_signals()
            if self.is_cancelled:
                break
            time.sleep(0.04)
        if was_paused and not self.is_cancelled:
            self.is_paused = False
            time.sleep(0.15)

    def send_scancode(self, make_hex, break_hex):
        cmd = [self.vbox_path, "controlvm", self.vm_name, "keyboardputscancode", make_hex, break_hex]
        subprocess.run(cmd, capture_output=True)

    def send_enter(self):
        self.send_scancode("1c", "9c")

    def send_backspace(self):
        """Gui Backspace chuan (giu phim 60ms) de Linux nano luon nhan 100%."""
        subprocess.run([self.vbox_path, "controlvm", self.vm_name, "keyboardputscancode", "0e"], capture_output=True)
        time.sleep(0.06)
        subprocess.run([self.vbox_path, "controlvm", self.vm_name, "keyboardputscancode", "8e"], capture_output=True)
        time.sleep(0.04)

    def send_string(self, text):
        cmd = [self.vbox_path, "controlvm", self.vm_name, "keyboardputstring", text]
        subprocess.run(cmd, capture_output=True)

    def type_char_beginner(self, char, next_char=None, typo_rate=None):
        """Co che go nham phim roi xoa sua lai, toc do tuy bien qua typer_config.py."""
        rate = typo_rate if typo_rate is not None else cfg.TYPO_RATE
        low = char.lower()
        if rate > 0 and low in QWERTY_NEIGHBORS and random.random() < rate:
            roll = random.random()
            if roll < 0.75:
                wrong = random.choice(QWERTY_NEIGHBORS[low])
                self.send_string(wrong.upper() if char.isupper() else wrong)
                time.sleep(random.uniform(cfg.TYPO_RECOGNIZE_MIN, cfg.TYPO_RECOGNIZE_MAX))
                self.send_backspace()
                time.sleep(random.uniform(0.10, 0.20))
            else:
                self.send_string(char)
                self.send_string(char)
                time.sleep(random.uniform(cfg.TYPO_RECOGNIZE_MIN, cfg.TYPO_RECOGNIZE_MAX))
                self.send_backspace()
                time.sleep(random.uniform(0.10, 0.20))
                return

        self.send_string(char)
        if char in SPECIAL_CHARS:
            time.sleep(random.uniform(cfg.SPECIAL_CHAR_DELAY_MIN, cfg.SPECIAL_CHAR_DELAY_MAX))
        elif char == ' ':
            time.sleep(random.uniform(cfg.SPACE_DELAY_MIN, cfg.SPACE_DELAY_MAX))
        else:
            time.sleep(random.uniform(cfg.CHAR_DELAY_MIN, cfg.CHAR_DELAY_MAX))

    def type_line(self, line, typo_rate=None):
        """Go tung dong: thut le dau dong tu nhien, ngap ngung suy nghi theo cau hinh."""
        self.check_signals()
        self.wait_while_paused()
        if self.is_cancelled:
            return False

        s = line.strip()
        if not s:
            self.send_enter()
            time.sleep(random.uniform(0.20, 0.35))
            return True

        # Do tre suy nghi dau dong
        if s.startswith("//") or s.startswith("#include") or "main(" in s or "void*" in s:
            time.sleep(random.uniform(cfg.LINE_THINKING_MIN, cfg.LINE_THINKING_MAX))
        else:
            time.sleep(random.uniform(cfg.LINE_THINKING_MIN * 0.7, cfg.LINE_THINKING_MAX * 0.8))

        indent_len = len(line) - len(line.lstrip())
        leading_ws = line[:indent_len]
        code_part = line[indent_len:]

        if leading_ws:
            self.send_string(leading_ws)
            time.sleep(random.uniform(0.08, 0.15))

        chars = list(code_part)
        for i, char in enumerate(chars):
            self.check_signals()
            self.wait_while_paused()
            if self.is_cancelled:
                return False
            next_c = chars[i+1] if i + 1 < len(chars) else None
            self.type_char_beginner(char, next_char=next_c, typo_rate=typo_rate)

        self.send_enter()
        if s.endswith("{"):
            time.sleep(random.uniform(0.4, 0.7))
        else:
            time.sleep(random.uniform(0.2, 0.4))
        return True
