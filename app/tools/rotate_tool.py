"""Tool 4: Rotate all or selected PDF pages by 90, 180, or 270 degrees."""

from __future__ import annotations

from pathlib import Path
import tkinter as tk
from tkinter import filedialog, ttk

from app.pdf_engine import EmptyInputError, get_page_count, parse_page_selection, rotate_pages
from app.theme import ui_font
from app.tools.base_tool import BaseToolScreen
from app.ui.widgets import (
    FileDropBanner,
    PagePreviewWidget,
    make_button,
    show_friendly_error,
)


class RotateToolScreen(BaseToolScreen):
    tool_id = "rotate"
    icon_text = "↻"
    title_key = "tool_rotate_title"
    desc_key = "tool_rotate_desc"

    def build_ui(self) -> None:
        self._pdf_path: str | None = None
        self._page_count = 0
        ctrl, preview_col = self.make_split_columns(preview_weight=2, controls_weight=3)

        card = self.make_card(ctrl)
        card.pack(fill="both", expand=True)

        FileDropBanner(
            card,
            self.tr.t("lbl_drop_pdf_hint"),
            self.tr.t("btn_browse_pdf"),
            self._browse,
            self.p,
            self.tr,
        ).pack(fill="x", pady=(0, 8))

        self._file_var = tk.StringVar(value=self.tr.t("lbl_no_file"))
        tk.Label(
            card,
            textvariable=self._file_var,
            bg=self.p["surface_alt"],
            fg=self.p["fg"],
            font=ui_font(9, "bold"),
            anchor=self.tr.anchor(),
            padx=8,
            pady=6,
        ).pack(fill="x", pady=(0, 12))

        tk.Label(
            card,
            text=self.tr.t("tool_rotate_angle"),
            bg=self.p["surface"],
            fg=self.p["fg"],
            font=ui_font(10, "bold"),
            anchor=self.tr.anchor(),
        ).pack(fill="x", pady=(0, 4))

        self._angle_var = tk.IntVar(value=90)
        for val, key in ((90, "tool_rotate_90"), (180, "tool_rotate_180"), (270, "tool_rotate_270")):
            ttk.Radiobutton(
                card,
                text=self.tr.t(key),
                value=val,
                variable=self._angle_var,
                style="App.TRadiobutton",
                command=lambda: self.preview.set_rotation_delta(self._angle_var.get()),
            ).pack(anchor=self.tr.anchor(), pady=3, padx=6)

        tk.Label(
            card,
            text=self.tr.t("tool_rotate_scope"),
            bg=self.p["surface"],
            fg=self.p["fg"],
            font=ui_font(10, "bold"),
            anchor=self.tr.anchor(),
        ).pack(fill="x", pady=(12, 4))

        self._scope_var = tk.StringVar(value="all")
        ttk.Radiobutton(card, text=self.tr.t("tool_rotate_all"), value="all", variable=self._scope_var, style="App.TRadiobutton").pack(anchor=self.tr.anchor(), pady=2, padx=6)
        ttk.Radiobutton(card, text=self.tr.t("tool_rotate_selected"), value="selected", variable=self._scope_var, style="App.TRadiobutton").pack(anchor=self.tr.anchor(), pady=2, padx=6)

        tk.Label(
            card,
            text=self.tr.t("tool_rotate_pages_label"),
            bg=self.p["surface"],
            fg=self.p["fg_muted"],
            font=ui_font(9),
            anchor=self.tr.anchor(),
        ).pack(fill="x", pady=(8, 2))

        self._pages_var = tk.StringVar(value="1")
        tk.Entry(
            card,
            textvariable=self._pages_var,
            bg=self.p["input_bg"],
            fg=self.p["input_fg"],
            insertbackground=self.p["input_fg"],
            relief="flat",
            highlightbackground=self.p["border"],
            highlightthickness=1,
            font=ui_font(10),
        ).pack(fill="x", ipady=3)

        self._run_btn = make_button(
            card,
            self.tr.t("tool_rotate_action"),
            self._run,
            self.p,
            variant="gold",
            size=11,
            pady=8,
        )
        self._run_btn.pack(fill="x", side="bottom")

        self.preview = PagePreviewWidget(preview_col, self.p, self.tr)
        self.preview.pack(fill="both", expand=True)

    def _browse(self) -> None:
        path = filedialog.askopenfilename(
            title=self.tr.t("dlg_pick_pdf"),
            filetypes=[(self.tr.t("filetype_pdf"), "*.pdf"), (self.tr.t("filetype_all"), "*.*")],
        )
        if path:
            self.on_files_dropped([path])

    def on_files_dropped(self, paths: list[str]) -> None:
        pdfs = [p for p in paths if Path(p).suffix.lower() == ".pdf"]
        if not pdfs:
            return
        self._pdf_path = pdfs[0]
        self.app.record_recent(self._pdf_path)
        try:
            self._page_count = get_page_count(self._pdf_path)
            self._file_var.set(f"{Path(self._pdf_path).name}  ({self.tr.t('lbl_pages_count', count=self._page_count)})")
        except Exception as exc:
            self._file_var.set(Path(self._pdf_path).name)
            show_friendly_error(self, exc, self.tr, on_open_unlock=lambda p: self.app.open_tool("security", [p]))
            return
        self.preview.load_pdf(self._pdf_path, rotation_delta=self._angle_var.get())

    def _run(self) -> None:
        if not self._pdf_path:
            show_friendly_error(self, EmptyInputError(self.tr.t("lbl_no_file")), self.tr)
            return
        src = self._pdf_path
        angle = self._angle_var.get()
        scope = self._scope_var.get()
        pages_str = self._pages_var.get().strip()
        out_dir = self.get_output_dir()
        self._run_btn.configure(state="disabled")

        def job(progress_cb, cancel_event):
            indices = None
            if scope == "selected":
                indices = parse_page_selection(pages_str, self._page_count or get_page_count(src))
            return rotate_pages(src, angle, page_indices_0based=indices, output_dir=out_dir, progress_cb=progress_cb, cancel_event=cancel_event)

        def on_ok(dest: Path) -> None:
            self.app.record_recent(str(dest))
            self.show_result(self.tr.t("lbl_saved_to", path=dest), dest)

        self.run_task(job, on_ok, on_done=lambda: self._run_btn.configure(state="normal"))
