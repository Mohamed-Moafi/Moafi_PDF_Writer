"""Pure-stdlib Windows WM_DROPFILES drag-and-drop hook for Tkinter windows."""

from __future__ import annotations

import sys
import tkinter as tk
from typing import Callable

_DropCallback = Callable[[list[str]], None]

# Store references so Win32 callbacks are never garbage-collected.
_ACTIVE_HOOKS: dict[int, tuple] = {}


def attach_file_drop(root: tk.Tk, on_drop: _DropCallback) -> bool:
    """Attach native Windows drag-and-drop (WM_DROPFILES) to a Tk root window.

    Returns True when installed on Windows, False on non-Windows platforms or if
    Win32 API hooking is unavailable.
    """
    if sys.platform != "win32":
        return False

    try:
        import ctypes
        from ctypes import wintypes

        WM_DROPFILES = 0x0233
        GWLP_WNDPROC = -4
        GA_ROOT = 2

        is_64bit = ctypes.sizeof(ctypes.c_void_p) == 8
        LONG_PTR = ctypes.c_longlong if is_64bit else ctypes.c_long
        WNDPROC = ctypes.WINFUNCTYPE(
            LONG_PTR,
            wintypes.HWND,
            wintypes.UINT,
            wintypes.WPARAM,
            wintypes.LPARAM,
        )

        user32 = ctypes.windll.user32
        shell32 = ctypes.windll.shell32

        user32.GetAncestor.argtypes = [wintypes.HWND, wintypes.UINT]
        user32.GetAncestor.restype = wintypes.HWND

        user32.GetParent.argtypes = [wintypes.HWND]
        user32.GetParent.restype = wintypes.HWND

        user32.CallWindowProcW.argtypes = [
            LONG_PTR,
            wintypes.HWND,
            wintypes.UINT,
            wintypes.WPARAM,
            wintypes.LPARAM,
        ]
        user32.CallWindowProcW.restype = LONG_PTR

        set_wnd_long = getattr(user32, "SetWindowLongPtrW", user32.SetWindowLongW)
        set_wnd_long.argtypes = [wintypes.HWND, ctypes.c_int, LONG_PTR]
        set_wnd_long.restype = LONG_PTR

        shell32.DragAcceptFiles.argtypes = [wintypes.HWND, wintypes.BOOL]
        shell32.DragAcceptFiles.restype = None

        shell32.DragQueryFileW.argtypes = [
            wintypes.HANDLE,
            wintypes.UINT,
            wintypes.LPWSTR,
            wintypes.UINT,
        ]
        shell32.DragQueryFileW.restype = wintypes.UINT

        shell32.DragFinish.argtypes = [wintypes.HANDLE]
        shell32.DragFinish.restype = None

        root.update_idletasks()
        child_hwnd = root.winfo_id()
        frame_hwnd = user32.GetAncestor(child_hwnd, GA_ROOT) or user32.GetParent(child_hwnd) or child_hwnd

        targets = [frame_hwnd]
        if child_hwnd != frame_hwnd:
            targets.append(child_hwnd)

        installed_hwnds: list[int] = []
        for hwnd in targets:
            if not hwnd or hwnd in _ACTIVE_HOOKS:
                continue
            shell32.DragAcceptFiles(hwnd, True)

            def _make_proc(target_hwnd: int):
                old_proc_holder: list[int] = [0]

                def _wnd_proc(h: int, msg: int, wparam: int, lparam: int) -> int:
                    if msg == WM_DROPFILES:
                        hdrop = wparam
                        paths: list[str] = []
                        try:
                            count = shell32.DragQueryFileW(hdrop, 0xFFFFFFFF, None, 0)
                            for idx in range(count):
                                length = shell32.DragQueryFileW(hdrop, idx, None, 0)
                                if length > 0:
                                    buf = ctypes.create_unicode_buffer(length + 2)
                                    shell32.DragQueryFileW(hdrop, idx, buf, length + 1)
                                    if buf.value:
                                        paths.append(buf.value)
                        finally:
                            shell32.DragFinish(hdrop)
                        if paths:
                            try:
                                root.after(0, on_drop, paths)
                            except tk.TclError:
                                pass
                        return 0
                    return user32.CallWindowProcW(old_proc_holder[0], h, msg, wparam, lparam)

                cb = WNDPROC(_wnd_proc)
                cb_ptr = ctypes.cast(cb, ctypes.c_void_p).value or 0
                prev_proc = set_wnd_long(target_hwnd, GWLP_WNDPROC, cb_ptr)
                old_proc_holder[0] = prev_proc
                return cb, prev_proc

            cb, prev_proc = _make_proc(hwnd)
            _ACTIVE_HOOKS[hwnd] = (cb, prev_proc, set_wnd_long, shell32, GWLP_WNDPROC)
            installed_hwnds.append(hwnd)

        def _cleanup(event: tk.Event) -> None:
            if event.widget is not root:
                return
            for hwnd in installed_hwnds:
                entry = _ACTIVE_HOOKS.pop(hwnd, None)
                if entry is not None:
                    _cb, prev_proc, fn_set, fn_shell, idx = entry
                    try:
                        if prev_proc:
                            fn_set(hwnd, idx, prev_proc)
                        fn_shell.DragAcceptFiles(hwnd, False)
                    except Exception:
                        pass

        root.bind("<Destroy>", _cleanup, add="+")
        return bool(installed_hwnds)
    except Exception:
        return False
