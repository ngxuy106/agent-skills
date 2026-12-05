"""
Module: sync_guard.py
1. NanoGuard: Chup anh man hinh VirtualBox de kiem tra nano co dang mo khong (chong tran phim ra bash).
2. SmartDiffTracker: So sanh file vua luu qua Ctrl+O voi code mau de xac dinh con tro va dong can go tiep.
"""
import os, sys, time, difflib, subprocess
import cv2, numpy as np

DEFAULT_VBOX_PATH = r"C:\Program Files\Oracle\VirtualBox\VBoxManage.exe"
DEFAULT_VM_NAME = "ubuntuxhuy"

class NanoGuard:
    def __init__(self, vm_name=DEFAULT_VM_NAME, vbox_path=DEFAULT_VBOX_PATH, tmp_img_path=None):
        self.vm_name = vm_name
        self.vbox_path = vbox_path
        self.tmp_img_path = tmp_img_path or os.path.join(os.environ.get("TEMP", "C:\\Temp"), "vbox_guard.png")
        self._last_check_time = 0
        self._last_state = True

    def check_nano_active(self, cache_seconds=1.0) -> bool:
        """Kiem tra xem cua so nano co dang hoat dong tren man hinh may ao hay khong."""
        now = time.time()
        if now - self._last_check_time < cache_seconds:
            return self._last_state

        self._last_check_time = now
        try:
            cmd = [self.vbox_path, "controlvm", self.vm_name, "screenshotpng", self.tmp_img_path]
            res = subprocess.run(cmd, capture_output=True, timeout=2.5)
            if res.returncode != 0 or not os.path.exists(self.tmp_img_path):
                return True # Fallback an toan neu khong chup duoc anh

            img = cv2.imread(self.tmp_img_path)
            if img is None:
                return True

            rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
            # Mau tim dac trung cua Ubuntu gnome-terminal
            mask = cv2.inRange(rgb, np.array([30, 0, 20]), np.array([70, 30, 60]))
            if cv2.countNonZero(mask) < 35000:
                self._last_state = False # Terminal dang bi minimize hoac bi che khuat
                return False

            contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            if not contours:
                self._last_state = False
                return False

            largest = max(contours, key=cv2.contourArea)
            x, y, w, h = cv2.boundingRect(largest)
            term_roi = rgb[y:y+h, x:x+w]

            # Kiem tra thanh tieu de trang ngang cua GNU nano (top 20% terminal)
            top_roi = term_roi[:int(h * 0.20), :]
            white_mask = cv2.inRange(top_roi, np.array([170, 170, 170]), np.array([255, 255, 255]))
            white_row_counts = np.sum(white_mask > 0, axis=1)
            max_white_span = np.max(white_row_counts) if len(white_row_counts) > 0 else 0

            # Neu co thanh trang > 35% chieu rong terminal -> nano dang mo
            self._last_state = bool(max_white_span > (w * 0.35))
            return self._last_state
        except Exception:
            return True

class SmartDiffTracker:
    def __init__(self, target_lines):
        # target_lines: danh sach dong code can dat duoc (da bo comment header)
        self.target_lines = [l for l in target_lines if l.strip()]

    def sync_with_disk(self, file_path: str):
        """Doc tep tren dia sau khi nguoi dung Ctrl+O va xac dinh dong can go tiep."""
        if not os.path.exists(file_path):
            return 0, (self.target_lines[0] if self.target_lines else None)

        try:
            with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                content = f.read()
        except Exception:
            return 0, None

        # Loc bo comment de bai dau tep truoc khi so sanh
        lines = content.split("\n")
        disk_code_lines = []
        in_header = True
        for l in lines:
            s = l.strip()
            if in_header and (s.startswith("//") or s.startswith("/*") or not s):
                continue
            in_header = False
            if s:
                disk_code_lines.append(s)

        if not disk_code_lines:
            return 0, (self.target_lines[0] if self.target_lines else None)

        norm = lambda s: "".join(s.split())
        target_norm = [norm(l) for l in self.target_lines]
        disk_norm = [norm(l) for l in disk_code_lines]
        matcher = difflib.SequenceMatcher(None, target_norm, disk_norm)
        matching_blocks = matcher.get_matching_blocks()

        last_matched_target_idx = -1
        for block in matching_blocks:
            if block.size > 0:
                last_matched_target_idx = max(last_matched_target_idx, block.a + block.size - 1)

        next_idx = last_matched_target_idx + 1
        if next_idx < len(self.target_lines):
            return next_idx, self.target_lines[next_idx]
        return len(self.target_lines), None # Da viet day du 100%
