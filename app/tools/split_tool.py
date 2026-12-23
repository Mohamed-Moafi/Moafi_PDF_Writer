"""Tool 2: Split PDF by page ranges, every N pages, or extract selected pages."""

from __future__ import annotations

from pathlib import Path
import tkinter as tk
from tkinter import filedialog, ttk

from app.pdf_engine import (
    EmptyInputError,
    extract_selected_pages,
    get_page_count,
    parse_page_selection,
    split_by_ranges,
    split_every_n,
)
from app.theme import ui_font
from app.tools.base_tool import BaseToolScreen
from app.ui.widgets import (
    FileDropBanner,
    ThumbnailGridWidget,
    format_indices_as_ranges,
    make_button,
    show_friendly_error,
)


class SplitToolScreen(BaseToolScreen):
    tool_id = "split"
    icon_text = "✂"
    title_key = "tool_split_title"
    desc_key = "tool_split_desc"

    def build_ui(self) -> None:
        self._pdf_path: str | None = None
        self._page_count = 0

        ctrl, thumbs_col = self.make_split_columns(preview_weight=3, controls_weight=2)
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
            wraplength=360,
        ).pack(fill="x", pady=(0, 10))

        self._mode_var = tk.StringVar(value="ranges")
        for value, key in (
            ("ranges", "tool_split_mode_ranges"),
            ("every_n", "tool_split_mode_every_n"),
            ("extract", "tool_split_mode_extract"),
        ):
            ttk.Radiobutton(
                card,
                text=self.tr.t(key),
                value=value,
                variable=self._mode_var,
                style="App.TRadiobutton",
                command=self._update_mode_fields,
            ).pack(anchor=self.tr.anchor(), pady=3)

        self._opts_frame = tk.Frame(card, bg=self.p["surface"], pady=10)
        self._opts_frame.pack(fill="x")

        # Ranges controls
        self._ranges_box = tk.Frame(self._opts_frame, bg=self.p["surface"])
        tk.Label(
            self._ranges_box,
            text=self.tr.t("tool_split_ranges_label"),
            bg=self.p["surface"],
            fg=self.p["fg"],
            font=ui_font(9, "bold"),
            anchor=self.tr.anchor(),
        ).pack(fill="x")
        self._ranges_var = tk.StringVar(value="1-2")
        tk.Entry(
            self._ranges_box,
            textvariable=self._ranges_var,
            bg=self.p["input_bg"],
            fg=self.p["input_fg"],
            insertbackground=self.p["input_fg"],
            relief="flat",
            highlightbackground=self.p["border"],
            highlightthickness=1,
            font=ui_font(10),
        ).pack(fill="x", pady=4, ipady=3)

        # Every N controls
        self._every_box = tk.Frame(self._opts_frame, bg=self.p["surface"])
        tk.Label(
            self._every_box,
            text=self.tr.t("tool_split_every_n_label"),
            bg=self.p["surface"],
            fg=self.p["fg"],
            font=ui_font(9, "bold"),
            anchor=self.tr.anchor(),
        ).pack(fill="x")
        self._every_n_var = tk.IntVar(value=2)
        tk.Spinbox(
            self._every_box,
            from_=1,
            to=9999,
            textvariable=self._every_n_var,
            bg=self.p["input_bg"],
            fg=self.p["input_fg"],
            font=ui_font(10),
        ).pack(fill="x", pady=4, ipady=2)

        # Extract selected controls
        self._extract_box = tk.Frame(self._opts_frame, bg=self.p["surface"])
        tk.Label(
            self._extract_box,
            text=self.tr.t("tool_split_extract_hint"),
            bg=self.p["surface"],
            fg=self.p["fg_muted"],
            font=ui_font(9),
            anchor=self.tr.anchor(),
            wraplength=340,
        ).pack(fill="x")
        self._extract_var = tk.StringVar(value="")
        tk.Entry(
            self._extract_box,
            textvariable=self._extract_var,
            bg=self.p["input_bg"],
            fg=self.p["input_fg"],
            insertbackground=self.p["input_fg"],
            relief="flat",
            highlightbackground=self.p["border"],
            highlightthickness=1,
            font=ui_font(10),
        ).pack(fill="x", pady=4, ipady=3)

        btn_row = tk.Frame(self._extract_box, bg=self.p["surface"])
        btn_row.pack(fill="x")
        make_button(btn_row, self.tr.t("btn_select_all"), lambda: self.thumbs.select_all(), self.p, variant="secondary", size=8, pady=3).pack(side=self.tr.side_start(), padx=2)
        make_button(btn_row, self.tr.t("btn_deselect_all"), lambda: self.thumbs.deselect_all(), self.p, variant="secondary", size=8, pady=3).pack(side=self.tr.side_start(), padx=2)

        self._run_btn = make_button(
            card,
            self.tr.t("tool_split_action"),
            self._run,
            self.p,
            variant="gold",
            size=11,
            pady=8,
        )
        self._run_btn.pack(fill="x", side="bottom", pady=(10, 0))

        self.thumbs = ThumbnailGridWidget(
            thumbs_col,
            self.p,
            self.tr,
            allow_reorder=False,
            on_selection_change=self._on_thumbs_selected,
        )
        self.thumbs.pack(fill="both", expand=True)

        self._update_mode_fields()

    def _update_mode_fields(self) -> None:
        for b in (self._ranges_box, self._every_box, self._extract_box):
            b.pack_forget()
        mode = self._mode_var.get()
        if mode == "ranges":
            self._ranges_box.pack(fill="x")
        elif mode == "every_n":
            self._every_box.pack(fill="x")
        else:
            self._extract_box.pack(fill="x")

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
            if self._page_count >= 2:
                half = self._page_count // 2
                self._ranges_var.set(f"1-{half}, {half + 1}-{self._page_count}")
            else:
                self._ranges_var.set("1")
        except Exception as exc:
            self._page_count = 0
            self._file_var.set(Path(self._pdf_path).name)
            show_friendly_error(self, exc, self.tr, on_open_unlock=lambda p: self.app.open_tool("security", [p]))
            return
        self.thumbs.load_pdf(self._pdf_path)

    def _on_thumbs_selected(self, indices: list[int]) -> None:
        self._extract_var.set(format_indices_as_ranges(indices))

    def _run(self) -> None:
        if not self._pdf_path:
            show_friendly_error(self, EmptyInputError(self.tr.t("lbl_no_file")), self.tr)
            return

        mode = self._mode_var.get()
        pdf_path = self._pdf_path
        out_dir = self.get_output_dir()
        ranges_str = self._ranges_var.get().strip()
        every_n = self._every_n_var.get()
        extract_str = self._extract_var.get().strip()
        self._run_btn.configure(state="disabled")

        def job(progress_cb, cancel_event):
            if mode == "ranges":
                return split_by_ranges(pdf_path, ranges_str, output_dir=out_dir, progress_cb=progress_cb, cancel_event=cancel_event)
            if mode == "every_n":
                return split_every_n(pdf_path, int(every_n), output_dir=out_dir, progress_cb=progress_cb, cancel_event=cancel_event)
            if extract_str:
                indices = parse_page_selection(extract_str, self._page_count or get_page_count(pdf_path))
            else:
                indices = self.thumbs.get_selected_pages()
            return extract_selected_pages(pdf_path, indices, output_dir=out_dir, progress_cb=progress_cb, cancel_event=cancel_event)

        def on_ok(res) -> None:
            if isinstance(res, list) and res:
                self.show_result(
                    self.tr.t("lbl_saved_multiple", count=len(res), folder=res[0].parent),
                    res[0].parent,
                )
            elif isinstance(res, Path):
                self.app.record_recent(str(res))
                self.show_result(self.tr.t("lbl_saved_to", path=res), res)

        self.run_task(job, on_ok, on_done=lambda: self._run_btn.configure(state="normal"))
