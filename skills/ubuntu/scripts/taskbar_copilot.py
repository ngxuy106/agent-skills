"""
Taskbar Co-Pilot Controller - Windows Taskbar Always-on-Top Floating Bar
Ho tro chuyen doi nhanh giua AI viet va Nguoi dung doc/sua code trong nano.
"""

import sys
import os
import time
import threading
import tkinter as tk

sys.path.insert(0, os.path.dirname(__file__))
from typer_engine import VirtualBoxTyper
from student_styler import enrich_c_code_with_student_comments

if sys.stdout.encoding != 'utf-8':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass

class TaskbarCoPilotApp:
    def __init__(self, target_file_path, full_target_code, vm_name="ubuntuxhuy"):
        self.target_file_path = target_file_path
        self.watch_dir = os.path.dirname(target_file_path)
        
        # Chuyen doi code sang phong cach sinh vien
        self.formatted_code = enrich_c_code_with_student_comments(full_target_code)
        self.lines = [l for l in self.formatted_code.split("\n")]
        
        # Luu truoc ban day du xuong dia
        try:
            with open(self.target_file_path, "w", encoding="utf-8") as f:
                f.write(self.formatted_code)
        except Exception:
            pass

        self.typer = VirtualBoxTyper(vm_name=vm_name, watch_dir=self.watch_dir)
        self.current_line_idx = 0
        
        # Xay dung giao dien Tkinter
        self.root = tk.Tk()
        self.root.title("CO-PILOT TASKBAR")
        
        screen_w = self.root.winfo_screenwidth()
        screen_h = self.root.winfo_screenheight()
        bar_w, bar_h = 500, 56
        pos_x = (screen_w - bar_w) // 2
        pos_y = screen_h - bar_h - 70
        
        self.root.geometry(f"{bar_w}x{bar_h}+{pos_x}+{pos_y}")
        self.root.attributes("-topmost", True)
        self.root.configure(bg="#0f172a", highlightthickness=2, highlightbackground="#f59e0b")

        main_frame = tk.Frame(self.root, bg="#0f172a", padx=6, pady=6)
        main_frame.pack(fill="both", expand=True)

        self.action_btn = tk.Button(
            main_frame,
            text="⏸ TẠM DỪNG (ĐỌC / SỬA CODE TRONG NANO)",
            font=("Segoe UI", 10, "bold"),
            bg="#f59e0b",
            fg="#000000",
            activebackground="#d97706",
            activeforeground="#ffffff",
            relief="flat",
            cursor="hand2",
            padx=12,
            command=self.toggle_mode
        )
        self.action_btn.pack(side="left", fill="both", expand=True, padx=(0, 6))

        self.cancel_btn = tk.Button(
            main_frame,
            text="✕ ĐÓNG",
            font=("Segoe UI", 9, "bold"),
            bg="#334155",
            fg="#cbd5e1",
            activebackground="#ef4444",
            activeforeground="#ffffff",
            relief="flat",
            cursor="hand2",
            padx=10,
            command=self.cancel_session
        )
        self.cancel_btn.pack(side="right", fill="y")

        self.type_thread = threading.Thread(target=self.run_typing_loop, daemon=True)

    def toggle_mode(self):
        self.typer.toggle_pause()
        is_paused = self.typer.is_paused or self.typer.is_flag_present
        if is_paused:
            self.action_btn.configure(
                text="▶ TIẾP TỤC GÕ (AI TIẾP QUẢN NANO)",
                bg="#10b981",
                fg="#ffffff",
                activebackground="#059669"
            )
        else:
            self.action_btn.configure(
                text="⏸ TẠM DỪNG (ĐỌC / SỬA CODE TRONG NANO)",
                bg="#f59e0b",
                fg="#000000",
                activebackground="#d97706"
            )

    def cancel_session(self):
        self.typer.is_cancelled = True
        self.root.destroy()

    def run_typing_loop(self):
        time.sleep(5)
        self.typer.send_enter()
        time.sleep(0.8)

        total_lines = len(self.lines)
        while self.current_line_idx < total_lines and not self.typer.is_cancelled:
            if self.typer.is_paused or self.typer.is_flag_present:
                time.sleep(0.08)
                continue

            line = self.lines[self.current_line_idx]
            success = self.typer.type_line(line, typo_rate=0.045)
            if not success or self.typer.is_cancelled:
                break

            self.current_line_idx += 1

        if not self.typer.is_cancelled and self.current_line_idx >= total_lines:
            try:
                self.action_btn.configure(text="✓ ĐÃ HOÀN TẤT TOÀN BỘ!", bg="#10b981", fg="#ffffff")
            except Exception:
                pass

    def start(self):
        self.type_thread.start()
        self.root.lift()
        self.root.mainloop()

if __name__ == "__main__":
    target = sys.argv[1] if len(sys.argv) > 1 else r"C:\New folder\Lập trình nâng cao\Ubuntu\demo.c"
    sample = """#include <stdio.h>
#include <unistd.h>

int main() {
    printf("hello linux from AI\\n");
    return 0;
}"""
    app = TaskbarCoPilotApp(target, sample)
    app.start()
