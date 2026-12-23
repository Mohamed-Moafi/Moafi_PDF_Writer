"""Tool 3: Compress PDF with three quality levels and before/after file size display."""

from __future__ import annotations

from pathlib import Path
import tkinter as tk
from tkinter import filedialog, ttk

from app.pdf_engine import (
    CompressionResult,
    EmptyInputError,
    compress_pdf,
    format_file_size,
    get_page_count,
)
from app.theme import ui_font
from app.tools.base_tool import BaseToolScreen
from app.ui.widgets import (
    FileDropBanner,
    PagePreviewWidget,
    make_button,
    show_friendly_error,
)


class CompressToolScreen(BaseToolScreen):
    tool_id = "compress"
    icon_text = "⇣"
    title_key = "tool_compress_title"
    desc_key = "tool_compress_desc"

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
        tk.Label(
            card,
            textvariable=self._file_var,
            bg=self.p["surface_alt"],
            fg=self.p["fg"],
            font=ui_font(9, "bold"),
            anchor=self.tr.anchor(),
            padx=10,
            pady=7,
            wraplength=420,
        ).pack(fill="x", pady=(0, 12))

        tk.Label(
            card,
            text=self.tr.t("tool_compress_level"),
            bg=self.p["surface"],
            fg=self.p["fg"],
            font=ui_font(10, "bold"),
            anchor=self.tr.anchor(),
        ).pack(fill="x", pady=(0, 6))

        self._quality_var = tk.StringVar(value="medium")
        for value, key in (
            ("high", "tool_compress_high"),
            ("medium", "tool_compress_medium"),
            ("low", "tool_compress_low"),
        ):
            ttk.Radiobutton(
                card,
                text=self.tr.t(key),
                value=value,
                variable=self._quality_var,
                style="App.TRadiobutton",
            ).pack(anchor=self.tr.anchor(), pady=4, padx=6)

        # Before / After comparison card
        self._stats_frame = tk.Frame(
            card,
            bg=self.p["surface_alt"],
            highlightbackground=self.p["border"],
            highlightthickness=1,
            padx=12,
            pady=10,
        )
        self._stats_frame.pack(fill="x", pady=14)

        self._before_var = tk.StringVar(value="—")
        self._after_var = tk.StringVar(value="—")
        self._saved_var = tk.StringVar(value="—")

        for label_key, var, color_key in (
            ("tool_compress_before", self._before_var, "fg"),
            ("tool_compress_after", self._after_var, "gold_ink"),
            ("tool_compress_saved", self._saved_var, "success_fg"),
        ):
            row = tk.Frame(self._stats_frame, bg=self.p["surface_alt"])
            row.pack(fill="x", pady=3)
            tk.Label(
                row,
                text=self.tr.t(label_key),
                bg=self.p["surface_alt"],
                fg=self.p["fg_muted"],
                font=ui_font(9, "bold"),
            ).pack(side=self.tr.side_start())
            tk.Label(
                row,
                textvariable=var,
                bg=self.p["surface_alt"],
                fg=self.p[color_key],
                font=ui_font(10, "bold"),
            ).pack(side=self.tr.side_end())

        self._run_btn = make_button(
            card,
            self.tr.t("tool_compress_action"),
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
        size = Path(self._pdf_path).stat().st_size
        self._before_var.set(format_file_size(size))
        self._after_var.set("—")
        self._saved_var.set("—")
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
        quality = self._quality_var.get()
        out_dir = self.get_output_dir()
        self._run_btn.configure(state="disabled")

        def job(progress_cb, cancel_event):
            return compress_pdf(src, quality=quality, output_dir=out_dir, progress_cb=progress_cb, cancel_event=cancel_event)

        def on_ok(res: CompressionResult) -> None:
            self._before_var.set(format_file_size(res.original_size))
            self._after_var.set(format_file_size(res.compressed_size))
            if res.saved_bytes > 0:
                self._saved_var.set(f"{format_file_size(res.saved_bytes)} ({res.reduction_percent:.1f}%)")
            else:
                self._saved_var.set(self.tr.t("tool_compress_already_opt"))
            self.app.record_recent(str(res.output_path))
            self.show_result(self.tr.t("lbl_saved_to", path=res.output_path), res.output_path)

        self.run_task(job, on_ok, on_done=lambda: self._run_btn.configure(state="normal"))
