"""Tool 10: Extract embedded images from a PDF into a folder."""

from __future__ import annotations

from pathlib import Path
import tkinter as tk
from tkinter import filedialog

from app.pdf_engine import EmptyInputError, extract_images, get_page_count
from app.theme import ui_font
from app.tools.base_tool import BaseToolScreen
from app.ui.widgets import (
    FileDropBanner,
    PagePreviewWidget,
    make_button,
    show_friendly_error,
)


class ExtractImagesToolScreen(BaseToolScreen):
    tool_id = "extract_images"
    icon_text = "▣"
    title_key = "tool_extract_images_title"
    desc_key = "tool_extract_images_desc"

    def build_ui(self) -> None:
        self._pdf_path: str | None = None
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
        tk.Label(card, textvariable=self._file_var, bg=self.p["surface_alt"], fg=self.p["fg"], font=ui_font(9, "bold"), anchor=self.tr.anchor(), padx=8, pady=6).pack(fill="x", pady=(0, 12))

        row = tk.Frame(card, bg=self.p["surface"])
        row.pack(fill="x", pady=(0, 12))
        tk.Label(row, text=self.tr.t("tool_ext_img_min"), bg=self.p["surface"], fg=self.p["fg"], font=ui_font(9, "bold")).pack(side=self.tr.side_start(), padx=4)
        self._min_var = tk.IntVar(value=16)
        tk.Spinbox(row, from_=1, to=2000, textvariable=self._min_var, width=7, bg=self.p["input_bg"], fg=self.p["input_fg"], font=ui_font(10)).pack(side=self.tr.side_start(), padx=8)

        self._run_btn = make_button(card, self.tr.t("tool_ext_img_action"), self._run, self.p, variant="gold", size=11, pady=8)
        self._run_btn.pack(fill="x", side="bottom")

        self.preview = PagePreviewWidget(preview_col, self.p, self.tr)
        self.preview.pack(fill="both", expand=True)

    def _browse(self) -> None:
        path = filedialog.askopenfilename(title=self.tr.t("dlg_pick_pdf"), filetypes=[(self.tr.t("filetype_pdf"), "*.pdf"), (self.tr.t("filetype_all"), "*.*")])
        if path:
            self.on_files_dropped([path])

    def on_files_dropped(self, paths: list[str]) -> None:
        pdfs = [p for p in paths if Path(p).suffix.lower() == ".pdf"]
        if not pdfs:
            return
        self._pdf_path = pdfs[0]
        self.app.record_recent(self._pdf_path)
        try:
            cnt = get_page_count(self._pdf_path)
            self._file_var.set(f"{Path(self._pdf_path).name}  ({self.tr.t('lbl_pages_count', count=cnt)})")
        except Exception as exc:
            self._file_var.set(Path(self._pdf_path).name)
            show_friendly_error(self, exc, self.tr, on_open_unlock=lambda p: self.app.open_tool("security", [p]))
            return
        self.preview.load_pdf(self._pdf_path)

    def _run(self) -> None:
        if not self._pdf_path:
            show_friendly_error(self, EmptyInputError(self.tr.t("lbl_no_file")), self.tr)
            return
        src = self._pdf_path
        min_sz = int(self._min_var.get())
        out_dir = self.get_output_dir()
        self._run_btn.configure(state="disabled")

        def job(progress_cb, cancel_event):
            return extract_images(src, output_dir=out_dir, min_size=min_sz, progress_cb=progress_cb, cancel_event=cancel_event)

        def on_ok(paths: list[Path]) -> None:
            if not paths:
                self.show_result(self.tr.t("tool_ext_img_none"), None)
            else:
                self.show_result(
                    f"{self.tr.t('tool_ext_img_count', count=len(paths))} — {paths[0].parent}",
                    paths[0].parent,
                )

        self.run_task(job, on_ok, on_done=lambda: self._run_btn.configure(state="normal"))
