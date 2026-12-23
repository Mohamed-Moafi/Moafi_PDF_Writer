"""Tool 1: Merge multiple PDFs with drag-to-reorder file list."""

from __future__ import annotations

from pathlib import Path
import tkinter as tk
from tkinter import filedialog

from app.pdf_engine import EmptyInputError, merge_pdfs
from app.theme import ui_font
from app.tools.base_tool import BaseToolScreen
from app.ui.widgets import (
    FileDropBanner,
    PagePreviewWidget,
    ReorderableFileList,
    make_button,
    show_friendly_error,
)


class MergeToolScreen(BaseToolScreen):
    tool_id = "merge"
    icon_text = "⇄"
    title_key = "tool_merge_title"
    desc_key = "tool_merge_desc"

    def build_ui(self) -> None:
        ctrl, preview_col = self.make_split_columns(preview_weight=2, controls_weight=3)

        card = self.make_card(ctrl)
        card.pack(fill="both", expand=True)

        drop = FileDropBanner(
            card,
            self.tr.t("lbl_drop_pdfs_hint"),
            self.tr.t("btn_browse_pdfs"),
            self._browse,
            self.p,
            self.tr,
        )
        drop.pack(fill="x", pady=(0, 8))

        self.file_list = ReorderableFileList(
            card,
            self.p,
            self.tr,
            is_pdf=True,
            height=10,
            on_change=self._on_list_change,
        )
        self.file_list.pack(fill="both", expand=True, pady=(0, 8))
        self.file_list.listbox.bind("<<ListboxSelect>>", self._on_select)

        name_row = tk.Frame(card, bg=self.p["surface"])
        name_row.pack(fill="x", pady=(0, 10))
        tk.Label(
            name_row,
            text=self.tr.t("tool_merge_output_name"),
            bg=self.p["surface"],
            fg=self.p["fg"],
            font=ui_font(9, "bold"),
        ).pack(side=self.tr.side_start(), padx=4)
        self._out_name_var = tk.StringVar()
        tk.Entry(
            name_row,
            textvariable=self._out_name_var,
            bg=self.p["input_bg"],
            fg=self.p["input_fg"],
            insertbackground=self.p["input_fg"],
            relief="flat",
            highlightbackground=self.p["border"],
            highlightthickness=1,
            font=ui_font(10),
            justify=self.tr.justify(),
        ).pack(side=self.tr.side_start(), fill="x", expand=True, padx=4, ipady=3)

        self._run_btn = make_button(
            card,
            self.tr.t("tool_merge_action"),
            self._run,
            self.p,
            variant="gold",
            size=11,
            pady=8,
        )
        self._run_btn.pack(fill="x")

        self.preview = PagePreviewWidget(preview_col, self.p, self.tr)
        self.preview.pack(fill="both", expand=True)

    def _browse(self) -> None:
        paths = filedialog.askopenfilenames(
            title=self.tr.t("dlg_pick_pdfs"),
            filetypes=[(self.tr.t("filetype_pdf"), "*.pdf"), (self.tr.t("filetype_all"), "*.*")],
        )
        if paths:
            self.on_files_dropped(list(paths))

    def on_files_dropped(self, paths: list[str]) -> None:
        pdfs = [p for p in paths if Path(p).suffix.lower() == ".pdf"]
        if pdfs:
            self.file_list.add_files(pdfs)
            for p in pdfs[:3]:
                self.app.record_recent(p)
            self.preview.load_pdf(pdfs[0])

    def _on_list_change(self, files: list[str]) -> None:
        if not files:
            self.preview.load_pdf(None)

    def _on_select(self, _e: tk.Event) -> None:
        sel = self.file_list.listbox.curselection()
        files = self.file_list.get_files()
        if sel and 0 <= sel[0] < len(files):
            self.preview.load_pdf(files[sel[0]])

    def _run(self) -> None:
        files = self.file_list.get_files()
        if len(files) < 2:
            show_friendly_error(self, EmptyInputError(self.tr.t("tool_merge_need_two")), self.tr)
            return

        custom_name = self._out_name_var.get().strip()
        out_dir = self.get_output_dir()
        output_path: Path | None = None
        if custom_name:
            if not custom_name.lower().endswith(".pdf"):
                custom_name += ".pdf"
            base = Path(out_dir) if out_dir else Path(files[0]).parent
            output_path = base / custom_name

        self._run_btn.configure(state="disabled")

        def job(progress_cb, cancel_event):
            return merge_pdfs(
                files,
                output_path=output_path,
                output_dir=out_dir,
                progress_cb=progress_cb,
                cancel_event=cancel_event,
            )

        def on_ok(dest: Path) -> None:
            self.app.record_recent(str(dest))
            self.show_result(self.tr.t("lbl_saved_to", path=dest), dest)

        self.run_task(job, on_ok, on_done=lambda: self._run_btn.configure(state="normal"))
