"""Tool 14: PDF info viewer and metadata editor (title, author, subject, keywords)."""

from __future__ import annotations

from pathlib import Path
import tkinter as tk
from tkinter import filedialog

from app.pdf_engine import EmptyInputError, get_pdf_info, update_pdf_metadata
from app.theme import ui_font
from app.tools.base_tool import BaseToolScreen
from app.ui.widgets import (
    FileDropBanner,
    PagePreviewWidget,
    make_button,
    show_friendly_error,
)


class InfoToolScreen(BaseToolScreen):
    tool_id = "info"
    icon_text = "ℹ"
    title_key = "tool_info_title"
    desc_key = "tool_info_desc"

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

        self._info_vars: dict[str, tk.StringVar] = {}
        info_box = tk.Frame(card, bg=self.p["surface_alt"], highlightbackground=self.p["border"], highlightthickness=1, padx=10, pady=8)
        info_box.pack(fill="x", pady=(0, 10))

        for row_idx, key in enumerate((
            "tool_info_pages",
            "tool_info_size",
            "tool_info_version",
            "tool_info_dims",
            "tool_info_encrypted",
            "tool_info_creator",
            "tool_info_producer",
            "tool_info_created",
            "tool_info_modified",
        )):
            lbl_col = 1 if self.tr.is_rtl else 0
            val_col = 0 if self.tr.is_rtl else 1
            tk.Label(
                info_box,
                text=self.tr.t(key) + ":",
                bg=self.p["surface_alt"],
                fg=self.p["fg_muted"],
                font=ui_font(9, "bold"),
                anchor=self.tr.anchor(),
            ).grid(row=row_idx, column=lbl_col, sticky="e" if self.tr.is_rtl else "w", padx=6, pady=2)
            var = tk.StringVar(value="—")
            self._info_vars[key] = var
            tk.Label(
                info_box,
                textvariable=var,
                bg=self.p["surface_alt"],
                fg=self.p["fg"],
                font=ui_font(9),
                anchor=self.tr.anchor(),
            ).grid(row=row_idx, column=val_col, sticky="ew", padx=6, pady=2)
        info_box.columnconfigure(0, weight=1 if self.tr.is_rtl else 0)
        info_box.columnconfigure(1, weight=0 if self.tr.is_rtl else 1)

        tk.Label(card, text=self.tr.t("tool_info_edit_heading"), bg=self.p["surface"], fg=self.p["gold_ink"], font=ui_font(10, "bold"), anchor=self.tr.anchor()).pack(fill="x", pady=(4, 4))

        self._title_var = tk.StringVar()
        self._author_var = tk.StringVar()
        self._subject_var = tk.StringVar()
        self._keywords_var = tk.StringVar()

        for label_key, var in (
            ("tool_info_meta_title", self._title_var),
            ("tool_info_meta_author", self._author_var),
            ("tool_info_meta_subject", self._subject_var),
            ("tool_info_meta_keywords", self._keywords_var),
        ):
            tk.Label(card, text=self.tr.t(label_key), bg=self.p["surface"], fg=self.p["fg"], font=ui_font(9, "bold"), anchor=self.tr.anchor()).pack(fill="x")
            tk.Entry(card, textvariable=var, bg=self.p["input_bg"], fg=self.p["input_fg"], insertbackground=self.p["input_fg"], relief="flat", highlightbackground=self.p["border"], highlightthickness=1, font=ui_font(10), justify=self.tr.justify()).pack(fill="x", pady=(1, 6), ipady=2)

        self._run_btn = make_button(card, self.tr.t("tool_info_save_action"), self._run, self.p, variant="gold", size=10, pady=8)
        self._run_btn.pack(fill="x", side="bottom", pady=(6, 0))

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
            info = get_pdf_info(self._pdf_path)
        except Exception as exc:
            show_friendly_error(self, exc, self.tr)
            return

        self._info_vars["tool_info_pages"].set(str(info.page_count) if not info.encrypted else "🔒")
        self._info_vars["tool_info_size"].set(info.file_size_formatted)
        self._info_vars["tool_info_version"].set(info.pdf_version or "—")
        dims = f"{info.width_mm} × {info.height_mm} mm ({info.width_pt} × {info.height_pt} pt)" if info.page_count else "—"
        self._info_vars["tool_info_dims"].set(dims)
        self._info_vars["tool_info_encrypted"].set(self.tr.t("tool_info_yes") if info.encrypted else self.tr.t("tool_info_no"))
        self._info_vars["tool_info_creator"].set(info.creator or "—")
        self._info_vars["tool_info_producer"].set(info.producer or "—")
        self._info_vars["tool_info_created"].set(info.creation_date or "—")
        self._info_vars["tool_info_modified"].set(info.mod_date or "—")

        self._title_var.set(info.title)
        self._author_var.set(info.author)
        self._subject_var.set(info.subject)
        self._keywords_var.set(info.keywords)
        self.preview.load_pdf(self._pdf_path)

    def _run(self) -> None:
        if not self._pdf_path:
            show_friendly_error(self, EmptyInputError(self.tr.t("lbl_no_file")), self.tr)
            return
        src = self._pdf_path
        title = self._title_var.get()
        author = self._author_var.get()
        subject = self._subject_var.get()
        keywords = self._keywords_var.get()
        out_dir = self.get_output_dir()
        self._run_btn.configure(state="disabled")

        def job(progress_cb, cancel_event):
            return update_pdf_metadata(src, title=title, author=author, subject=subject, keywords=keywords, output_dir=out_dir, progress_cb=progress_cb, cancel_event=cancel_event)

        def on_ok(dest: Path) -> None:
            self.app.record_recent(str(dest))
            self.show_result(self.tr.t("lbl_saved_to", path=dest), dest)

        self.run_task(job, on_ok, on_done=lambda: self._run_btn.configure(state="normal"))
