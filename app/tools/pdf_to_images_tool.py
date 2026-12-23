"""Tool 12: Convert PDF pages to JPG or PNG images at selectable DPI."""

from __future__ import annotations

from pathlib import Path
import tkinter as tk
from tkinter import filedialog, ttk

from app.pdf_engine import EmptyInputError, get_page_count, parse_page_selection, pdf_to_images
from app.theme import ui_font
from app.tools.base_tool import BaseToolScreen
from app.ui.widgets import (
    FileDropBanner,
    PagePreviewWidget,
    make_button,
    show_friendly_error,
)


class PdfToImagesToolScreen(BaseToolScreen):
    tool_id = "pdf_to_images"
    icon_text = "◫"
    title_key = "tool_pdf2img_title"
    desc_key = "tool_pdf2img_desc"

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
        tk.Label(card, textvariable=self._file_var, bg=self.p["surface_alt"], fg=self.p["fg"], font=ui_font(9, "bold"), anchor=self.tr.anchor(), padx=8, pady=6).pack(fill="x", pady=(0, 12))

        tk.Label(card, text=self.tr.t("tool_pdf2img_format"), bg=self.p["surface"], fg=self.p["fg"], font=ui_font(9, "bold"), anchor=self.tr.anchor()).pack(fill="x")
        self._fmt_var = tk.StringVar(value="PNG")
        ttk.Combobox(card, textvariable=self._fmt_var, values=["PNG", "JPG"], state="readonly", style="App.TCombobox").pack(fill="x", pady=(2, 10))

        tk.Label(card, text=self.tr.t("tool_pdf2img_dpi"), bg=self.p["surface"], fg=self.p["fg"], font=ui_font(9, "bold"), anchor=self.tr.anchor()).pack(fill="x")
        self._dpi_var = tk.StringVar(value="150")
        ttk.Combobox(card, textvariable=self._dpi_var, values=["72", "100", "150", "200", "300"], state="readonly", style="App.TCombobox").pack(fill="x", pady=(2, 10))

        tk.Label(card, text=self.tr.t("tool_pdf2img_pages"), bg=self.p["surface"], fg=self.p["fg"], font=ui_font(9, "bold"), anchor=self.tr.anchor()).pack(fill="x")
        self._pages_var = tk.StringVar(value="")
        tk.Entry(card, textvariable=self._pages_var, bg=self.p["input_bg"], fg=self.p["input_fg"], insertbackground=self.p["input_fg"], relief="flat", highlightbackground=self.p["border"], highlightthickness=1, font=ui_font(10)).pack(fill="x", pady=(2, 12), ipady=3)

        self._run_btn = make_button(card, self.tr.t("tool_pdf2img_action"), self._run, self.p, variant="gold", size=11, pady=8)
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
            self._page_count = get_page_count(self._pdf_path)
            self._file_var.set(f"{Path(self._pdf_path).name}  ({self.tr.t('lbl_pages_count', count=self._page_count)})")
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
        fmt = self._fmt_var.get().lower()
        dpi = int(self._dpi_var.get())
        pages_str = self._pages_var.get().strip()
        out_dir = self.get_output_dir()
        self._run_btn.configure(state="disabled")

        def job(progress_cb, cancel_event):
            indices = parse_page_selection(pages_str, self._page_count or get_page_count(src)) if pages_str else None
            return pdf_to_images(src, img_format=fmt, dpi=dpi, page_indices_0based=indices, output_dir=out_dir, progress_cb=progress_cb, cancel_event=cancel_event)

        def on_ok(outputs: list[Path]) -> None:
            if outputs:
                self.show_result(
                    self.tr.t("lbl_saved_multiple", count=len(outputs), folder=outputs[0].parent),
                    outputs[0].parent,
                )

        self.run_task(job, on_ok, on_done=lambda: self._run_btn.configure(state="normal"))
