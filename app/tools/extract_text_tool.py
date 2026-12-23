"""Tool 9: Extract text to UTF-8 .txt file preserving Arabic letters properly."""

from __future__ import annotations

from pathlib import Path
import tkinter as tk
from tkinter import filedialog, ttk

from app.pdf_engine import EmptyInputError, extract_text, get_page_count
from app.theme import ui_font
from app.tools.base_tool import BaseToolScreen
from app.ui.widgets import FileDropBanner, make_button, show_friendly_error


class ExtractTextToolScreen(BaseToolScreen):
    tool_id = "extract_text"
    icon_text = "¶"
    title_key = "tool_extract_text_title"
    desc_key = "tool_extract_text_desc"

    def build_ui(self) -> None:
        self._pdf_path: str | None = None
        card = self.make_card(self.body)
        card.pack(fill="both", expand=True)

        FileDropBanner(
            card,
            self.tr.t("lbl_drop_pdf_hint"),
            self.tr.t("btn_browse_pdf"),
            self._browse,
            self.p,
            self.tr,
        ).pack(fill="x", pady=(0, 8))

        info_row = tk.Frame(card, bg=self.p["surface"])
        info_row.pack(fill="x", pady=(0, 8))
        self._file_var = tk.StringVar(value=self.tr.t("lbl_no_file"))
        tk.Label(info_row, textvariable=self._file_var, bg=self.p["surface_alt"], fg=self.p["fg"], font=ui_font(9, "bold"), anchor=self.tr.anchor(), padx=8, pady=5).pack(side=self.tr.side_start(), fill="x", expand=True, padx=4)

        self._headers_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(info_row, text=self.tr.t("tool_ext_text_headers"), variable=self._headers_var, style="App.TCheckbutton").pack(side=self.tr.side_end(), padx=8)

        self._run_btn = make_button(card, self.tr.t("tool_ext_text_action"), self._run, self.p, variant="gold", size=11, pady=8)
        self._run_btn.pack(fill="x", pady=(0, 10))

        tk.Label(card, text=self.tr.t("tool_ext_text_preview"), bg=self.p["surface"], fg=self.p["fg"], font=ui_font(9, "bold"), anchor=self.tr.anchor()).pack(fill="x", pady=(0, 4))

        text_wrap = tk.Frame(card, bg=self.p["surface"])
        text_wrap.pack(fill="both", expand=True)
        self._text_box = tk.Text(
            text_wrap,
            wrap="word",
            bg=self.p["input_bg"],
            fg=self.p["input_fg"],
            relief="flat",
            highlightbackground=self.p["border"],
            highlightthickness=1,
            font=ui_font(10),
            padx=10,
            pady=8,
        )
        sb = ttk.Scrollbar(text_wrap, orient="vertical", command=self._text_box.yview, style="App.Vertical.TScrollbar")
        self._text_box.configure(yscrollcommand=sb.set)
        self._text_box.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")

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

    def _run(self) -> None:
        if not self._pdf_path:
            show_friendly_error(self, EmptyInputError(self.tr.t("lbl_no_file")), self.tr)
            return
        src = self._pdf_path
        include_headers = self._headers_var.get()
        out_dir = self.get_output_dir()
        self._run_btn.configure(state="disabled")

        def job(progress_cb, cancel_event):
            return extract_text(src, output_dir=out_dir, include_page_headers=include_headers, progress_cb=progress_cb, cancel_event=cancel_event)

        def on_ok(res: tuple[Path, str]) -> None:
            dest, text = res
            self._text_box.delete("1.0", "end")
            self._text_box.insert("1.0", text if text.strip() else self.tr.t("tool_ext_text_empty"))
            self.show_result(self.tr.t("lbl_saved_to", path=dest), dest)

        self.run_task(job, on_ok, on_done=lambda: self._run_btn.configure(state="normal"))
