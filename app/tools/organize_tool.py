"""Tool 5: Delete pages and reorder visually with drag-and-drop thumbnails."""

from __future__ import annotations

from pathlib import Path
import tkinter as tk
from tkinter import filedialog

from app.pdf_engine import EmptyInputError, delete_and_reorder_pages
from app.theme import ui_font
from app.tools.base_tool import BaseToolScreen
from app.ui.widgets import (
    FileDropBanner,
    ThumbnailGridWidget,
    make_button,
    show_friendly_error,
)


class OrganizeToolScreen(BaseToolScreen):
    tool_id = "organize"
    icon_text = "▦"
    title_key = "tool_organize_title"
    desc_key = "tool_organize_desc"

    def build_ui(self) -> None:
        self._pdf_path: str | None = None
        top_card = self.make_card(self.body)
        top_card.pack(fill="x", pady=(0, 8))

        FileDropBanner(
            top_card,
            self.tr.t("lbl_drop_pdf_hint"),
            self.tr.t("btn_browse_pdf"),
            self._browse,
            self.p,
            self.tr,
        ).pack(fill="x", pady=(0, 8))

        action_bar = tk.Frame(top_card, bg=self.p["surface"])
        action_bar.pack(fill="x")

        tk.Label(
            action_bar,
            text=self.tr.t("tool_organize_hint"),
            bg=self.p["surface"],
            fg=self.p["fg_muted"],
            font=ui_font(9),
            anchor=self.tr.anchor(),
        ).pack(side=self.tr.side_start(), padx=4)

        self._status_var = tk.StringVar(value="")
        tk.Label(
            action_bar,
            textvariable=self._status_var,
            bg=self.p["surface"],
            fg=self.p["gold_ink"],
            font=ui_font(9, "bold"),
        ).pack(side=self.tr.side_end(), padx=6)

        btns = tk.Frame(top_card, bg=self.p["surface"])
        btns.pack(fill="x", pady=(8, 0))

        make_button(
            btns,
            self.tr.t("tool_organize_delete_btn"),
            lambda: self.thumbs.toggle_delete_active(),
            self.p,
            variant="danger",
            size=9,
            pady=5,
        ).pack(side=self.tr.side_start(), padx=4)

        make_button(
            btns,
            self.tr.t("tool_organize_reset_btn"),
            lambda: self.thumbs.reset_order(),
            self.p,
            variant="secondary",
            size=9,
            pady=5,
        ).pack(side=self.tr.side_start(), padx=4)

        self._run_btn = make_button(
            btns,
            self.tr.t("tool_organize_action"),
            self._run,
            self.p,
            variant="gold",
            size=10,
            padx=18,
            pady=6,
        )
        self._run_btn.pack(side=self.tr.side_end(), padx=4)

        self.thumbs = ThumbnailGridWidget(
            self.body,
            self.p,
            self.tr,
            allow_reorder=True,
            on_order_change=self._on_order_change,
        )
        self.thumbs.pack(fill="both", expand=True)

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
        self.thumbs.load_pdf(self._pdf_path)

    def _on_order_change(self, kept: list[int]) -> None:
        self._status_var.set(
            self.tr.t("tool_organize_status", kept=len(kept), deleted=self.thumbs.get_deleted_count())
        )

    def _run(self) -> None:
        if not self._pdf_path:
            show_friendly_error(self, EmptyInputError(self.tr.t("lbl_no_file")), self.tr)
            return
        kept = self.thumbs.get_kept_ordered_pages()
        if not kept:
            show_friendly_error(self, EmptyInputError(self.tr.t("err_empty_input", detail="0 pages")), self.tr)
            return
        src = self._pdf_path
        out_dir = self.get_output_dir()
        self._run_btn.configure(state="disabled")

        def job(progress_cb, cancel_event):
            return delete_and_reorder_pages(src, kept, output_dir=out_dir, progress_cb=progress_cb, cancel_event=cancel_event)

        def on_ok(dest: Path) -> None:
            self.app.record_recent(str(dest))
            self.show_result(self.tr.t("lbl_saved_to", path=dest), dest)

        self.run_task(job, on_ok, on_done=lambda: self._run_btn.configure(state="normal"))
