"""Thread-safe background job runner for non-blocking Tk operations."""

from __future__ import annotations

import queue
import threading
import tkinter as tk
from typing import Any, Callable

from app.pdf_engine import OperationCancelledError


class BackgroundWorker:
    """Runs long PDF tasks off the Tk main thread with progress and cancellation."""

    def __init__(self, widget: tk.Misc) -> None:
        self._widget = widget
        self._queue: queue.Queue[tuple[str, Any]] = queue.Queue()
        self._cancel_event: threading.Event | None = None
        self._thread: threading.Thread | None = None
        self._poll_id: str | None = None
        self._callbacks: dict[str, Callable[..., None] | None] = {}

    @property
    def is_running(self) -> bool:
        """Return True when a background task is currently executing."""
        return self._thread is not None and self._thread.is_alive()

    def start(
        self,
        fn: Callable[..., Any],
        *,
        on_progress: Callable[[float, str], None] | None = None,
        on_success: Callable[[Any], None] | None = None,
        on_error: Callable[[BaseException], None] | None = None,
        on_cancelled: Callable[[], None] | None = None,
    ) -> bool:
        """Launch `fn(progress_cb, cancel_event)` in a daemon thread."""
        if self.is_running:
            return False

        self._cancel_event = threading.Event()
        cancel_event = self._cancel_event
        self._callbacks = {
            "progress": on_progress,
            "success": on_success,
            "error": on_error,
            "cancelled": on_cancelled,
        }

        def progress_cb(percent: float, message: str = "") -> None:
            clamped = max(0.0, min(100.0, float(percent)))
            self._queue.put(("progress", (clamped, message)))

        def runner() -> None:
            try:
                result = fn(progress_cb, cancel_event)
                if cancel_event.is_set():
                    self._queue.put(("cancelled", None))
                else:
                    self._queue.put(("success", result))
            except OperationCancelledError:
                self._queue.put(("cancelled", None))
            except BaseException as exc:  # noqa: BLE001
                self._queue.put(("error", exc))

        self._thread = threading.Thread(target=runner, daemon=True)
        self._thread.start()
        self._schedule_poll()
        return True

    def cancel(self) -> None:
        """Signal the active task to abort gracefully."""
        if self._cancel_event is not None:
            self._cancel_event.set()

    def stop_polling(self) -> None:
        """Cancel pending Tk `after` polling callback on widget destroy."""
        if self._poll_id is not None:
            try:
                self._widget.after_cancel(self._poll_id)
            except tk.TclError:
                pass
            self._poll_id = None

    def _schedule_poll(self) -> None:
        self.stop_polling()
        try:
            self._poll_id = self._widget.after(50, self._poll)
        except tk.TclError:
            self._poll_id = None

    def _poll(self) -> None:
        self._poll_id = None
        done = False
        try:
            while True:
                kind, payload = self._queue.get_nowait()
                if kind == "progress":
                    cb = self._callbacks.get("progress")
                    if cb:
                        pct, msg = payload
                        cb(pct, msg)
                elif kind == "success":
                    done = True
                    cb = self._callbacks.get("success")
                    if cb:
                        cb(payload)
                elif kind == "cancelled":
                    done = True
                    cb = self._callbacks.get("cancelled")
                    if cb:
                        cb()
                elif kind == "error":
                    done = True
                    cb = self._callbacks.get("error")
                    if cb:
                        cb(payload)
        except queue.Empty:
            pass
        except tk.TclError:
            return

        if not done and self.is_running:
            self._schedule_poll()
        elif not done:
            # Drain any trailing message once thread exits
            try:
                self._poll_id = self._widget.after(20, self._poll)
            except tk.TclError:
                pass
