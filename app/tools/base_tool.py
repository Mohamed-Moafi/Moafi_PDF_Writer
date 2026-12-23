"""Shared base class for all 15 tool screens."""

from __future__ import annotations

from pathlib import Path
import tkinter as tk
from typing import Any, Callable

from app.pdf_engine.common import open_in_file_manager
from app.theme import ui_font
from app.ui.widgets import (
    OutputFolderBar,
    ProgressBarPanel,
    make_button,
    show_friendly_error,
)
from app.worker import BackgroundWorker


class BaseToolScreen(tk.Frame):
    """Consistent header, RTL/LTR split body, output folder bar, worker & status banner."""

    tool_id: str = ""
    icon_text: str = "PDF"
    title_key: str = ""
    desc_key: str = ""

    def __init__(self, parent: tk.Widget, app: Any, initial_files: list[str] | None = None) -> None:
        self.app = app
        self.tr = app.translator
        self.p = app.palette
        super().__init__(parent, bg=self.p["bg"])

        self.worker = BackgroundWorker(self)
        self._last_output_path: Path | None = None
        self.bind("<Destroy>", self._on_destroy)

        # Tool header strip
        header = tk.Frame(self, bg=self.p["surface"], padx=16, pady=10, highlightbackground=self.p["border"], highlightthickness=1)
        header.pack(fill="x", padx=16, pady=(12, 8))

        back_btn = make_button(
            header,
            ("→ " if self.tr.is_rtl else "← ") + self.tr.t("nav_back"),
            self._go_home,
            self.p,
            variant="secondary",
            size=9,
            padx=12,
            pady=5,
        )
        back_btn.pack(side=self.tr.side_start(), padx=4)

        badge = tk.Label(
            header,
            text=self.icon_text,
            bg=self.p["badge_bg"],
            fg=self.p["badge_fg"],
            font=ui_font(12, "bold"),
            width=3,
            pady=3,
        )
        badge.pack(side=self.tr.side_start(), padx=10)

        title_wrap = tk.Frame(header, bg=self.p["surface"])
        title_wrap.pack(side=self.tr.side_start(), fill="x", expand=True)

        tk.Label(
            title_wrap,
            text=self.tr.t(self.title_key),
            bg=self.p["surface"],
            fg=self.p["fg"],
            font=ui_font(14, "bold"),
            anchor=self.tr.anchor(),
        ).pack(fill="x")

        tk.Label(
            title_wrap,
            text=self.tr.t(self.desc_key),
            bg=self.p["surface"],
            fg=self.p["fg_muted"],
            font=ui_font(9),
            anchor=self.tr.anchor(),
        ).pack(fill="x")

        # Main workspace container
        self.body = tk.Frame(self, bg=self.p["bg"])
        self.body.pack(fill="both", expand=True, padx=16, pady=4)

        # Bottom footer: Output folder + Progress + Success banner
        footer = tk.Frame(self, bg=self.p["bg"])
        footer.pack(fill="x", padx=16, pady=(4, 12))

        self.output_bar: OutputFolderBar | None = None
        if self.uses_output_bar():
            self.output_bar = OutputFolderBar(
                footer,
                self.p,
                self.tr,
                initial_dir=self.app.settings.default_output_dir,
            )
            self.output_bar.pack(fill="x", pady=(0, 6))

        self.progress_panel = ProgressBarPanel(footer, self.p, self.tr, on_cancel=self.worker.cancel)
        self.progress_panel.pack(fill="x")

        self.result_banner = tk.Frame(
            footer,
            bg=self.p["success_bg"],
            highlightbackground=self.p["success_border"],
            highlightthickness=1,
            padx=10,
            pady=6,
        )
        self._result_var = tk.StringVar(value="")
        self._result_lbl = tk.Label(
            self.result_banner,
            textvariable=self._result_var,
            bg=self.p["success_bg"],
            fg=self.p["success_fg"],
            font=ui_font(9, "bold"),
            anchor=self.tr.anchor(),
            justify=self.tr.justify(),
            wraplength=760,
        )
        self._result_lbl.pack(side=self.tr.side_start(), fill="x", expand=True, padx=6)
        self._open_out_btn = make_button(
            self.result_banner,
            self.tr.t("btn_open_folder"),
            self._open_last_output,
            self.p,
            variant="gold",
            size=9,
            padx=10,
            pady=4,
        )
        self._open_out_btn.pack(side=self.tr.side_end(), padx=4)

        self.build_ui()

        if initial_files:
            self.on_files_dropped(initial_files)

    def uses_output_bar(self) -> bool:
        return True

    def build_ui(self) -> None:
        raise NotImplementedError

    def on_files_dropped(self, paths: list[str]) -> None:
        """Handle files dropped onto the main window while this tool is open."""

    def get_output_dir(self) -> str | None:
        if self.output_bar is not None:
            return self.output_bar.get_output_dir()
        return self.app.settings.default_output_dir or None

    def make_split_columns(self, preview_weight: int = 1, controls_weight: int = 1) -> tuple[tk.Frame, tk.Frame]:
        """Return (controls_frame, preview_frame) ordered RTL for Arabic and LTR for English."""
        left_slot = tk.Frame(self.body, bg=self.p["bg"])
        right_slot = tk.Frame(self.body, bg=self.p["bg"])
        if self.tr.is_rtl:
            self.body.columnconfigure(0, weight=preview_weight, uniform="split")
            self.body.columnconfigure(1, weight=controls_weight, uniform="split")
            left_slot.grid(row=0, column=0, sticky="nsew", padx=(0, 6))
            right_slot.grid(row=0, column=1, sticky="nsew", padx=(6, 0))
            self.body.rowconfigure(0, weight=1)
            return right_slot, left_slot
        self.body.columnconfigure(0, weight=controls_weight, uniform="split")
        self.body.columnconfigure(1, weight=preview_weight, uniform="split")
        left_slot.grid(row=0, column=0, sticky="nsew", padx=(0, 6))
        right_slot.grid(row=0, column=1, sticky="nsew", padx=(6, 0))
        self.body.rowconfigure(0, weight=1)
        return left_slot, right_slot

    def make_card(self, parent: tk.Widget) -> tk.Frame:
        return tk.Frame(
            parent,
            bg=self.p["surface"],
            highlightbackground=self.p["border"],
            highlightthickness=1,
            padx=14,
            pady=12,
        )

    def show_result(self, message: str, output_path: Path | None = None) -> None:
        self._last_output_path = output_path
        self._result_var.set(message)
        if output_path is not None:
            self._open_out_btn.pack(side=self.tr.side_end(), padx=4)
        else:
            self._open_out_btn.pack_forget()
        self.result_banner.pack(fill="x", pady=(6, 0))

    def hide_result(self) -> None:
        self.result_banner.pack_forget()

    def run_task(
        self,
        fn: Callable[..., Any],
        on_success: Callable[[Any], None],
        *,
        on_done: Callable[[], None] | None = None,
    ) -> None:
        """Run a background PDF task wired to progress, cancel, and friendly error dialogs."""
        self.hide_result()
        self.progress_panel.reset(self.tr.t("lbl_processing"))
        self.progress_panel.set_busy(True, self.tr.t("lbl_processing"))

        def handle_progress(pct: float, msg: str) -> None:
            self.progress_panel.update_progress(pct, msg)

        def handle_success(res: Any) -> None:
            self.progress_panel.update_progress(100.0, self.tr.t("lbl_success"))
            self.progress_panel.set_busy(False, self.tr.t("lbl_success"))
            if on_done:
                on_done()
            on_success(res)

        def handle_cancelled() -> None:
            self.progress_panel.reset(self.tr.t("lbl_cancelled"))
            if on_done:
                on_done()

        def handle_error(exc: BaseException) -> None:
            self.progress_panel.reset(self.tr.t("lbl_ready"))
            if on_done:
                on_done()
            show_friendly_error(
                self,
                exc,
                self.tr,
                on_open_unlock=lambda path: self.app.open_tool("security", [path]),
            )

        self.worker.start(
            fn,
            on_progress=handle_progress,
            on_success=handle_success,
            on_error=handle_error,
            on_cancelled=handle_cancelled,
        )

    def _open_last_output(self) -> None:
        if self._last_output_path is not None:
            try:
                open_in_file_manager(self._last_output_path)
            except Exception as exc:
                show_friendly_error(self, exc, self.tr)

    def _go_home(self) -> None:
        if self.worker.is_running:
            self.worker.cancel()
        self.app.show_home()

    def _on_destroy(self, event: tk.Event) -> None:
        if event.widget is self:
            self.worker.stop_polling()
            self.worker.cancel()
