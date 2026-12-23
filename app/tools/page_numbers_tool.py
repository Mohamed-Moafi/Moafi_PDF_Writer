"""Tool 6: Add Arabic or English page numbers with position & format options."""

from __future__ import annotations

from pathlib import Path
import tkinter as tk
from tkinter import colorchooser, filedialog, ttk

from app.pdf_engine import EmptyInputError, add_page_numbers, get_page_count
from app.theme import ui_font
from app.tools.base_tool import BaseToolScreen
from app.ui.widgets import (
    FileDropBanner,
    PagePreviewWidget,
    make_button,
    show_friendly_error,
)

POSITIONS = (
    ("bottom_center", "pos_bottom_center"),
    ("bottom_right", "pos_bottom_right"),
    ("bottom_left", "pos_bottom_left"),
    ("top_center", "pos_top_center"),
    ("top_right", "pos_top_right"),
    ("top_left", "pos_top_left"),
)

FORMATS = (
    ("page_of_ar", "fmt_page_of_ar"),
    ("page_of_en", "fmt_page_of_en"),
    ("slash", "fmt_slash"),
    ("number", "fmt_number"),
    ("dash", "fmt_dash"),
)


class PageNumbersToolScreen(BaseToolScreen):
    tool_id = "page_numbers"
    icon_text = "#"
    title_key = "tool_pagenums_title"
    desc_key = "tool_pagenums_desc"

    def build_ui(self) -> None:
        self._pdf_path: str | None = None
        self._color_hex = "#0B1D3A"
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
        ).pack(fill="x", pady=(0, 10))

        # Position combo
        tk.Label(card, text=self.tr.t("tool_pagenums_position"), bg=self.p["surface"], fg=self.p["fg"], font=ui_font(9, "bold"), anchor=self.tr.anchor()).pack(fill="x")
        self._pos_map = {self.tr.t(k): v for v, k in POSITIONS}
        self._pos_var = tk.StringVar(value=self.tr.t("pos_bottom_center"))
        ttk.Combobox(card, textvariable=self._pos_var, values=list(self._pos_map.keys()), state="readonly", style="App.TCombobox").pack(fill="x", pady=(2, 10))

        # Format combo
        tk.Label(card, text=self.tr.t("tool_pagenums_format"), bg=self.p["surface"], fg=self.p["fg"], font=ui_font(9, "bold"), anchor=self.tr.anchor()).pack(fill="x")
        self._fmt_map = {self.tr.t(k): v for v, k in FORMATS}
        default_fmt = "fmt_page_of_ar" if self.tr.is_rtl else "fmt_page_of_en"
        self._fmt_var = tk.StringVar(value=self.tr.t(default_fmt))
        ttk.Combobox(card, textvariable=self._fmt_var, values=list(self._fmt_map.keys()), state="readonly", style="App.TCombobox").pack(fill="x", pady=(2, 10))

        # Start number & Font size
        row = tk.Frame(card, bg=self.p["surface"])
        row.pack(fill="x", pady=(0, 10))
        left = tk.Frame(row, bg=self.p["surface"])
        left.pack(side=self.tr.side_start(), fill="x", expand=True, padx=4)
        tk.Label(left, text=self.tr.t("tool_pagenums_start"), bg=self.p["surface"], fg=self.p["fg"], font=ui_font(9, "bold"), anchor=self.tr.anchor()).pack(fill="x")
        self._start_var = tk.IntVar(value=1)
        tk.Spinbox(left, from_=1, to=9999, textvariable=self._start_var, bg=self.p["input_bg"], fg=self.p["input_fg"], font=ui_font(10)).pack(fill="x", pady=2)

        right = tk.Frame(row, bg=self.p["surface"])
        right.pack(side=self.tr.side_start(), fill="x", expand=True, padx=4)
        tk.Label(right, text=self.tr.t("tool_pagenums_size"), bg=self.p["surface"], fg=self.p["fg"], font=ui_font(9, "bold"), anchor=self.tr.anchor()).pack(fill="x")
        self._size_var = tk.IntVar(value=11)
        tk.Spinbox(right, from_=7, to=48, textvariable=self._size_var, bg=self.p["input_bg"], fg=self.p["input_fg"], font=ui_font(10)).pack(fill="x", pady=2)

        # Color picker
        color_row = tk.Frame(card, bg=self.p["surface"])
        color_row.pack(fill="x", pady=(0, 12))
        tk.Label(color_row, text=self.tr.t("tool_pagenums_color"), bg=self.p["surface"], fg=self.p["fg"], font=ui_font(9, "bold")).pack(side=self.tr.side_start(), padx=4)
        self._swatch = tk.Label(color_row, text="   ", bg=self._color_hex, relief="solid", bd=1)
        self._swatch.pack(side=self.tr.side_start(), padx=6)
        make_button(color_row, self._color_hex, self._pick_color, self.p, variant="secondary", size=8, pady=3).pack(side=self.tr.side_start())

        self._run_btn = make_button(card, self.tr.t("tool_pagenums_action"), self._run, self.p, variant="gold", size=11, pady=8)
        self._run_btn.pack(fill="x", side="bottom")

        self.preview = PagePreviewWidget(preview_col, self.p, self.tr)
        self.preview.pack(fill="both", expand=True)

    def _pick_color(self) -> None:
        chosen = colorchooser.askcolor(color=self._color_hex, parent=self)
        if chosen and chosen[1]:
            self._color_hex = chosen[1]
            self._swatch.configure(bg=self._color_hex)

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
        pos = self._pos_map[self._pos_var.get()]
        fmt = self._fmt_map[self._fmt_var.get()]
        start_num = int(self._start_var.get())
        font_size = int(self._size_var.get())
        color = self._color_hex
        out_dir = self.get_output_dir()
        self._run_btn.configure(state="disabled")

        def job(progress_cb, cancel_event):
            return add_page_numbers(
                src,
                position=pos,
                fmt=fmt,
                start_number=start_num,
                font_size=font_size,
                color_hex=color,
                output_dir=out_dir,
                progress_cb=progress_cb,
                cancel_event=cancel_event,
            )

        def on_ok(dest: Path) -> None:
            self.app.record_recent(str(dest))
            self.preview.load_pdf(str(dest))
            self.show_result(self.tr.t("lbl_saved_to", path=dest), dest)

        self.run_task(job, on_ok, on_done=lambda: self._run_btn.configure(state="normal"))
