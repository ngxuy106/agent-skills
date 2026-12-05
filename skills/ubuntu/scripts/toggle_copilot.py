"""
Toggle Co-Pilot Pause / Resume
Kich hoat boi:
- Click icon loi tat Desktop / Taskbar: Chuyen_Doi_AI_Nguoi.lnk
- Phim tat Windows toan cuc: Ctrl + Alt + P
"""
import os
import sys
import glob

ROOT_DIR = r"C:\New folder\Lập trình nâng cao\Ubuntu"
GLOBAL_FLAG = os.path.join(ROOT_DIR, ".copilot_pause")

# Tim tat ca cac file .copilot_pause co the ton tai trong thu muc goc va cac thu muc con
all_flags = [GLOBAL_FLAG]
try:
    for root, dirs, files in os.walk(ROOT_DIR):
        if ".copilot_pause" in files:
            all_flags.append(os.path.join(root, ".copilot_pause"))
except Exception:
    pass

any_flag_exists = any(os.path.exists(p) for p in all_flags)

if any_flag_exists:
    # 1. Chuyen sang RESUME: Xoa toan bo co tam dung
    for p in set(all_flags):
        try:
            if os.path.exists(p):
                os.remove(p)
        except Exception:
            pass
    print("[+] DA TIEP TUC GO (RESUME)!")
else:
    # 2. Chuyen sang PAUSE: Tao co tam dung tai thu muc goc
    try:
        with open(GLOBAL_FLAG, "w", encoding="utf-8") as f:
            f.write("paused")
    except Exception:
        pass
    print("[!] DA TAM DUNG DE DOC CODE (PAUSE)!")
