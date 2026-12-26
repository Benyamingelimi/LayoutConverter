# -*- coding: utf-8 -*-
"""Windows Persian/English keyboard-layout text converter.

Hotkey: Ctrl + * (Ctrl + Shift + 8 on the main keyboard, or Ctrl + Numpad *)
Select text, press the hotkey, and the selected text is converted in place.
"""

from __future__ import annotations

import ctypes
import logging
import os
import threading
import time
from logging.handlers import RotatingFileHandler
from pathlib import Path
from ctypes import wintypes

import pyperclip
import pystray
from PIL import Image, ImageDraw, ImageFont


# ---------------------------------------------------------------------------
# Windows API setup
# ---------------------------------------------------------------------------
if os.name != "nt":
    raise SystemExit("این برنامه فقط برای ویندوز طراحی شده است.")

user32 = ctypes.WinDLL("user32", use_last_error=True)
kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)

MOD_CONTROL = 0x0002
MOD_SHIFT = 0x0004
MOD_NOREPEAT = 0x4000
WM_HOTKEY = 0x0312
WM_QUIT = 0x0012
PM_NOREMOVE = 0x0000
HOTKEY_ID_MAIN = 0x4A31
HOTKEY_ID_NUMPAD = 0x4A32
VK_CONTROL = 0x11
VK_SHIFT = 0x10
VK_8 = 0x38
VK_MULTIPLY = 0x6A  # Numeric keypad *
VK_C = 0x43
VK_V = 0x56
KEYEVENTF_KEYUP = 0x0002
ERROR_ALREADY_EXISTS = 183

# Correct pointer-sized type for keybd_event's final argument.
ULONG_PTR = ctypes.c_ulonglong if ctypes.sizeof(ctypes.c_void_p) == 8 else ctypes.c_ulong

user32.RegisterHotKey.argtypes = [wintypes.HWND, ctypes.c_int, wintypes.UINT, wintypes.UINT]
user32.RegisterHotKey.restype = wintypes.BOOL
user32.UnregisterHotKey.argtypes = [wintypes.HWND, ctypes.c_int]
user32.UnregisterHotKey.restype = wintypes.BOOL
user32.GetMessageW.argtypes = [ctypes.POINTER(wintypes.MSG), wintypes.HWND, wintypes.UINT, wintypes.UINT]
user32.GetMessageW.restype = wintypes.BOOL
user32.PeekMessageW.argtypes = [ctypes.POINTER(wintypes.MSG), wintypes.HWND, wintypes.UINT, wintypes.UINT, wintypes.UINT]
user32.PeekMessageW.restype = wintypes.BOOL
user32.PostThreadMessageW.argtypes = [wintypes.DWORD, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM]
user32.PostThreadMessageW.restype = wintypes.BOOL
user32.GetAsyncKeyState.argtypes = [ctypes.c_int]
user32.GetAsyncKeyState.restype = ctypes.c_short
user32.GetClipboardSequenceNumber.restype = wintypes.DWORD
user32.keybd_event.argtypes = [wintypes.BYTE, wintypes.BYTE, wintypes.DWORD, ULONG_PTR]
user32.keybd_event.restype = None
kernel32.GetCurrentThreadId.restype = wintypes.DWORD
kernel32.CreateMutexW.argtypes = [wintypes.LPVOID, wintypes.BOOL, wintypes.LPCWSTR]
kernel32.CreateMutexW.restype = wintypes.HANDLE


from layout_converter import convert_text


# ---------------------------------------------------------------------------
# Application
# ---------------------------------------------------------------------------
class LayoutConverterApp:
    def __init__(self) -> None:
        self.enabled = threading.Event()
        self.enabled.set()
        self.running = threading.Event()
        self.running.set()
        self.convert_lock = threading.Lock()
        self.hotkey_thread_id: int | None = None
        self.hotkey_thread: threading.Thread | None = None
        self.icon: pystray.Icon | None = None
        self.logger = self._make_logger()

    @staticmethod
    def _make_logger() -> logging.Logger:
        logger = logging.getLogger("LayoutConverter")
        logger.setLevel(logging.INFO)
        if logger.handlers:
            return logger

        app_data = Path(os.environ.get("LOCALAPPDATA", str(Path.home())))
        log_dir = app_data / "LayoutConverter"
        log_dir.mkdir(parents=True, exist_ok=True)
        handler = RotatingFileHandler(
            log_dir / "app.log", maxBytes=1_000_000, backupCount=2, encoding="utf-8"
        )
        handler.setFormatter(logging.Formatter("%(asctime)s [%(levelname)s] %(message)s"))
        logger.addHandler(handler)
        return logger

    @staticmethod
    def _make_icon_image() -> Image.Image:
        image = Image.new("RGB", (64, 64), (35, 48, 70))
        draw = ImageDraw.Draw(image)
        draw.rounded_rectangle((5, 5, 59, 59), radius=13, fill=(40, 105, 130))
        draw.text((14, 21), "FA", fill=(255, 255, 255), font=ImageFont.load_default())
        return image

    def _refresh_tray(self) -> None:
        if self.icon is None:
            return
        state = "فعال" if self.enabled.is_set() else "غیرفعال"
        self.icon.title = f"مبدل چیدمان صفحه‌کلید - {state} | Ctrl + *"
        try:
            self.icon.update_menu()
        except Exception:
            self.logger.exception("Could not refresh tray menu")

    def _toggle_enabled(self, icon: pystray.Icon, item: pystray.MenuItem) -> None:
        if self.enabled.is_set():
            self.enabled.clear()
            self.logger.info("Converter disabled from tray menu")
        else:
            self.enabled.set()
            self.logger.info("Converter enabled from tray menu")
        self._refresh_tray()

    def _exit_app(self, icon: pystray.Icon, item: pystray.MenuItem) -> None:
        self.logger.info("Application exit requested")
        self.running.clear()
        if self.hotkey_thread_id is not None:
            user32.PostThreadMessageW(self.hotkey_thread_id, WM_QUIT, 0, 0)
        icon.stop()

    @staticmethod
    def _is_key_down(vk: int) -> bool:
        return bool(user32.GetAsyncKeyState(vk) & 0x8000)

    @staticmethod
    def _send_ctrl_shortcut(vk: int) -> None:
        """Send Ctrl+C or Ctrl+V through the Windows API (no keyboard-hook library)."""
        user32.keybd_event(VK_CONTROL, 0, 0, 0)
        user32.keybd_event(vk, 0, 0, 0)
        user32.keybd_event(vk, 0, KEYEVENTF_KEYUP, 0)
        user32.keybd_event(VK_CONTROL, 0, KEYEVENTF_KEYUP, 0)

    def _wait_for_hotkey_release(self, keys_to_check: tuple[int, ...]) -> bool:
        """Wait until the user releases the hotkey before sending Ctrl+C."""
        deadline = time.monotonic() + 1.25
        while time.monotonic() < deadline:
            if not any(self._is_key_down(vk) for vk in keys_to_check):
                time.sleep(0.06)
                return True
            time.sleep(0.01)
        return False

    def _wait_for_clipboard(self, previous_sequence: int, timeout: float = 1.2) -> bool:
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            if user32.GetClipboardSequenceNumber() != previous_sequence:
                return True
            time.sleep(0.01)
        return False

    def _convert_selected_text(self, keys_to_check: tuple[int, ...]) -> None:
        if not self.enabled.is_set():
            return
        if not self.convert_lock.acquire(blocking=False):
            return

        try:
            if not self._wait_for_hotkey_release(keys_to_check):
                self.logger.warning("Hotkey keys were not released; conversion skipped")
                return

            sequence_before_copy = user32.GetClipboardSequenceNumber()
            self._send_ctrl_shortcut(VK_C)

            # If no text was selected, Ctrl+C normally does not update the clipboard.
            if not self._wait_for_clipboard(sequence_before_copy):
                self.logger.info("No copied selection detected; nothing changed")
                return

            try:
                original_text = pyperclip.paste()
            except Exception:
                self.logger.exception("Could not read text from clipboard")
                return

            if not original_text:
                return

            converted_text = convert_text(original_text)
            if converted_text == original_text:
                self.logger.info("Selection contained no characters requiring conversion")
                return

            try:
                pyperclip.copy(converted_text)
                time.sleep(0.04)
                self._send_ctrl_shortcut(VK_V)
                self.logger.info("Converted selected text (%d characters)", len(original_text))
            except Exception:
                self.logger.exception("Could not paste converted text")

        except Exception:
            self.logger.exception("Unexpected conversion error")
        finally:
            self.convert_lock.release()

    def _hotkey_loop(self) -> None:
        # Create this thread's message queue before registering the global hotkey.
        message = wintypes.MSG()
        user32.PeekMessageW(ctypes.byref(message), None, 0, 0, PM_NOREMOVE)
        self.hotkey_thread_id = int(kernel32.GetCurrentThreadId())

        # Asterisk on the main keyboard is Shift+8. Also register the numeric
        # keypad multiply key so Ctrl+* works from either keyboard location.
        hotkey_specs = (
            (HOTKEY_ID_MAIN, MOD_CONTROL | MOD_SHIFT | MOD_NOREPEAT, VK_8,
             (VK_CONTROL, VK_SHIFT, VK_8), "Ctrl+Shift+8 (Ctrl+*)"),
            (HOTKEY_ID_NUMPAD, MOD_CONTROL | MOD_NOREPEAT, VK_MULTIPLY,
             (VK_CONTROL, VK_MULTIPLY), "Ctrl+Numpad *"),
        )
        registered: dict[int, tuple[int, ...]] = {}
        for hotkey_id, modifiers, virtual_key, release_keys, label in hotkey_specs:
            if user32.RegisterHotKey(None, hotkey_id, modifiers, virtual_key):
                registered[hotkey_id] = release_keys
                self.logger.info("Global hotkey registered: %s", label)
            else:
                error_code = ctypes.get_last_error()
                self.logger.warning(
                    "Could not register %s; Windows error %s", label, error_code
                )

        if not registered:
            ctypes.windll.user32.MessageBoxW(
                None,
                "میانبر Ctrl + * در دسترس نیست. ممکن است برنامهٔ دیگری از آن استفاده کند.\n"
                "برنامهٔ دیگر را ببندید یا میانبر آن را تغییر دهید.",
                "مبدل چیدمان صفحه‌کلید",
                0x10,
            )
            return

        try:
            while self.running.is_set():
                result = user32.GetMessageW(ctypes.byref(message), None, 0, 0)
                if result <= 0:
                    break
                if message.message == WM_HOTKEY:
                    release_keys = registered.get(int(message.wParam))
                    if release_keys is not None:
                        self._convert_selected_text(release_keys)
        except Exception:
            self.logger.exception("Hotkey message loop failed")
        finally:
            for hotkey_id in registered:
                user32.UnregisterHotKey(None, hotkey_id)
            self.logger.info("Global hotkeys unregistered")

    def run(self) -> None:
        menu = pystray.Menu(
            pystray.MenuItem(
                "تبدیل خودکار",
                self._toggle_enabled,
                checked=lambda item: self.enabled.is_set(),
            ),
            pystray.Menu.SEPARATOR,
            pystray.MenuItem("میانبر: Ctrl + *", None, enabled=False),
            pystray.MenuItem("خروج", self._exit_app),
        )
        self.icon = pystray.Icon(
            "LayoutConverter",
            self._make_icon_image(),
            "مبدل چیدمان صفحه‌کلید - فعال | Ctrl + *",
            menu,
        )

        self.hotkey_thread = threading.Thread(
            target=self._hotkey_loop, name="LayoutConverterHotkey", daemon=True
        )
        self.hotkey_thread.start()
        self.logger.info("Application started")

        try:
            self.icon.run()
        finally:
            self.running.clear()
            if self.hotkey_thread_id is not None:
                user32.PostThreadMessageW(self.hotkey_thread_id, WM_QUIT, 0, 0)
            self.logger.info("Application stopped")


def main() -> None:
    # A named mutex prevents the application from opening twice.
    mutex_name = "Local\\OpenAI_LayoutConverter_SingleInstance_2026"
    ctypes.set_last_error(0)
    mutex_handle = kernel32.CreateMutexW(None, False, mutex_name)
    if not mutex_handle:
        raise ctypes.WinError(ctypes.get_last_error())
    if ctypes.get_last_error() == ERROR_ALREADY_EXISTS:
        return

    app = LayoutConverterApp()
    app.run()


if __name__ == "__main__":
    main()
