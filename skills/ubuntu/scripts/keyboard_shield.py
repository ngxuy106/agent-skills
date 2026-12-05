"""
Module: keyboard_shield.py
Khoa toan bo ban phim vat ly khi che do AI dang bat (Zero Keyboard Interference).
Nguoi dung chi dung chuot (click nut/icon) de chuyen doi che do.
"""
import ctypes, threading, time
from ctypes import wintypes

user32 = ctypes.windll.user32
kernel32 = ctypes.windll.kernel32

WH_KEYBOARD_LL = 13
WM_QUIT = 0x0012
HOOKPROC = ctypes.WINFUNCTYPE(ctypes.c_longlong, ctypes.c_int, wintypes.WPARAM, wintypes.LPARAM)

kernel32.GetModuleHandleW.restype = wintypes.HMODULE
kernel32.GetModuleHandleW.argtypes = [wintypes.LPCWSTR]

user32.SetWindowsHookExW.restype = wintypes.HHOOK
user32.SetWindowsHookExW.argtypes = [ctypes.c_int, HOOKPROC, wintypes.HMODULE, wintypes.DWORD]

user32.CallNextHookEx.restype = ctypes.c_longlong
user32.CallNextHookEx.argtypes = [wintypes.HHOOK, ctypes.c_int, wintypes.WPARAM, wintypes.LPARAM]

user32.UnhookWindowsHookEx.restype = wintypes.BOOL
user32.UnhookWindowsHookEx.argtypes = [wintypes.HHOOK]

class KeyboardShield:
    def __init__(self, target_vm_name="ubuntuxhuy"):
        self.target_vm_name = target_vm_name.lower()
        self.is_shield_active = False
        self.hook = None
        self.cb = None
        self.thread_id = None
        self._thread = None

    def _hook_callback(self, nCode, wParam, lParam):
        if nCode >= 0 and self.is_shield_active:
            # Chan tuyet doi 100% phim vat ly khi AI dang go
            return 1
        return user32.CallNextHookEx(None, nCode, wParam, lParam)

    def start(self):
        started_event = threading.Event()

        def loop():
            self.thread_id = kernel32.GetCurrentThreadId()
            self.cb = HOOKPROC(self._hook_callback)
            hmod = kernel32.GetModuleHandleW(None)
            self.hook = user32.SetWindowsHookExW(WH_KEYBOARD_LL, self.cb, hmod, 0)
            started_event.set()

            msg = wintypes.MSG()
            while user32.GetMessageW(ctypes.byref(msg), 0, 0, 0) > 0:
                user32.TranslateMessage(ctypes.byref(msg))
                user32.DispatchMessageW(ctypes.byref(msg))

            if self.hook:
                user32.UnhookWindowsHookEx(self.hook)
                self.hook = None

        self._thread = threading.Thread(target=loop, daemon=True)
        self._thread.start()
        started_event.wait(timeout=2.0)

    def stop(self):
        self.is_shield_active = False
        if self.thread_id:
            user32.PostThreadMessageW(self.thread_id, WM_QUIT, 0, 0)

    def enable(self):
        self.is_shield_active = True

    def disable(self):
        self.is_shield_active = False
