"""Tool 15: Batch mode applying compress, rotate, or watermark across multiple PDFs."""

from __future__ import annotations

from pathlib import Path
import tkinter as tk
from tkinter import filedialog, ttk

from app.pdf_engine import BatchItemResult, EmptyInputError, batch_process
from app.theme import ui_font
from app.tools.base_tool import BaseToolScreen
from app.ui.widgets import (
    FileDropBanner,
    ReorderableFileList,
    make_button,
    show_friendly_error,
)


class BatchToolScreen(BaseToolScreen):
    tool_id = "batch"
    icon_text = "☰"
    title_key = "tool_batch_title"
    desc_key = "tool_batch_desc"

    def build_ui(self) -> None:
        self._wm_img_path: str | None = None
        ctrl, results_col = self.make_split_columns(preview_weight=2, controls_weight=3)

        card = self.make_card(ctrl)
        card.pack(fill="both", expand=True)

        FileDropBanner(
            card,
            self.tr.t("lbl_drop_pdfs_hint"),
            self.tr.t("btn_browse_pdfs"),
            self._browse_pdfs,
            self.p,
            self.tr,
        ).pack(fill="x", pady=(0, 6))

        self.file_list = ReorderableFileList(card, self.p, self.tr, is_pdf=True, height=7)
        self.file_list.pack(fill="both", expand=True, pady=(0, 8))

        tk.Label(card, text=self.tr.t("tool_batch_op_label"), bg=self.p["surface"], fg=self.p["fg"], font=ui_font(9, "bold"), anchor=self.tr.anchor()).pack(fill="x")
        self._op_map = {
            self.tr.t("tool_batch_op_compress"): "compress",
            self.tr.t("tool_batch_op_rotate"): "rotate",
            self.tr.t("tool_batch_op_wm_text"): "watermark_text",
            self.tr.t("tool_batch_op_wm_image"): "watermark_image",
        }
        self._op_var = tk.StringVar(value=self.tr.t("tool_batch_op_compress"))
        op_cb = ttk.Combobox(card, textvariable=self._op_var, values=list(self._op_map.keys()), state="readonly", style="App.TCombobox")
        op_cb.pack(fill="x", pady=(2, 8))
        op_cb.bind("<<ComboboxSelected>>", lambda _e: self._sync_op_options())

        self._opts_box = tk.Frame(card, bg=self.p["surface_alt"], padx=8, pady=8, highlightbackground=self.p["border"], highlightthickness=1)
        self._opts_box.pack(fill="x", pady=(0, 8))

        # Compress opts
        self._opt_compress = tk.Frame(self._opts_box, bg=self.p["surface_alt"])
        self._quality_var = tk.StringVar(value="medium")
        for val, key in (("high", "tool_compress_high"), ("medium", "tool_compress_medium"), ("low", "tool_compress_low")):
            ttk.Radiobutton(self._opt_compress, text=self.tr.t(key), value=val, variable=self._quality_var, style="App.TRadiobutton").pack(anchor=self.tr.anchor(), pady=1)

        # Rotate opts
        self._opt_rotate = tk.Frame(self._opts_box, bg=self.p["surface_alt"])
        self._angle_var = tk.IntVar(value=90)
        for val, key in ((90, "tool_rotate_90"), (180, "tool_rotate_180"), (270, "tool_rotate_270")):
            ttk.Radiobutton(self._opt_rotate, text=self.tr.t(key), value=val, variable=self._angle_var, style="App.TRadiobutton").pack(anchor=self.tr.anchor(), pady=1)

        # Text watermark opts
        self._opt_wm_text = tk.Frame(self._opts_box, bg=self.p["surface_alt"])
        tk.Label(self._opt_wm_text, text=self.tr.t("tool_wm_text_label"), bg=self.p["surface_alt"], fg=self.p["fg"], font=ui_font(9, "bold"), anchor=self.tr.anchor()).pack(fill="x")
        self._wm_text_var = tk.StringVar(value=self.tr.t("tool_wm_text_default"))
        tk.Entry(self._opt_wm_text, textvariable=self._wm_text_var, bg=self.p["input_bg"], fg=self.p["input_fg"], font=ui_font(10), justify=self.tr.justify()).pack(fill="x", pady=3)

        # Image watermark opts
        self._opt_wm_img = tk.Frame(self._opts_box, bg=self.p["surface_alt"])
        row_img = tk.Frame(self._opt_wm_img, bg=self.p["surface_alt"])
        row_img.pack(fill="x")
        self._wm_img_var = tk.StringVar(value=self.tr.t("lbl_no_file"))
        tk.Label(row_img, textvariable=self._wm_img_var, bg=self.p["surface_alt"], fg=self.p["fg"], font=ui_font(9), anchor=self.tr.anchor()).pack(side=self.tr.side_start(), fill="x", expand=True)
        make_button(row_img, self.tr.t("btn_browse_image"), self._browse_wm_image, self.p, variant="secondary", size=8, pady=3).pack(side=self.tr.side_end())

        self._run_btn = make_button(card, self.tr.t("tool_batch_action"), self._run, self.p, variant="gold", size=11, pady=8)
        self._run_btn.pack(fill="x")

        # Results log card
        res_card = self.make_card(results_col)
        res_card.pack(fill="both", expand=True)
        tk.Label(res_card, text=self.tr.t("tool_batch_results"), bg=self.p["surface"], fg=self.p["fg"], font=ui_font(10, "bold"), anchor=self.tr.anchor()).pack(fill="x", pady=(0, 6))

        wrap = tk.Frame(res_card, bg=self.p["surface"])
        wrap.pack(fill="both", expand=True)
        self._log_box = tk.Text(
            wrap,
            bg=self.p["input_bg"],
            fg=self.p["input_fg"],
            relief="flat",
            highlightbackground=self.p["border"],
            highlightthickness=1,
            font=ui_font(9),
            wrap="word",
            padx=8,
            pady=6,
        )
        sb = ttk.Scrollbar(wrap, orient="vertical", command=self._log_box.yview, style="App.Vertical.TScrollbar")
        self._log_box.configure(yscrollcommand=sb.set)
        self._log_box.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")

        self._sync_op_options()

    def _sync_op_options(self) -> None:
        for f in (self._opt_compress, self._opt_rotate, self._opt_wm_text, self._opt_wm_img):
            f.pack_forget()
        op = self._op_map[self._op_var.get()]
        if op == "compress":
            self._opt_compress.pack(fill="x")
        elif op == "rotate":
            self._opt_rotate.pack(fill="x")
        elif op == "watermark_text":
            self._opt_wm_text.pack(fill="x")
        else:
            self._opt_wm_img.pack(fill="x")

    def _browse_pdfs(self) -> None:
        paths = filedialog.askopenfilenames(title=self.tr.t("dlg_pick_pdfs"), filetypes=[(self.tr.t("filetype_pdf"), "*.pdf"), (self.tr.t("filetype_all"), "*.*")])
        if paths:
            self.on_files_dropped(list(paths))

    def _browse_wm_image(self) -> None:
        path = filedialog.askopenfilename(title=self.tr.t("dlg_pick_image"), filetypes=[(self.tr.t("filetype_images"), "*.png *.jpg *.jpeg *.bmp *.webp")])
        if path:
            self._wm_img_path = path
            self._wm_img_var.set(Path(path).name)

    def on_files_dropped(self, paths: list[str]) -> None:
        pdfs = [p for p in paths if Path(p).suffix.lower() == ".pdf"]
        if pdfs:
            self.file_list.add_files(pdfs)

    def _run(self) -> None:
        files = self.file_list.get_files()
        if not files:
            show_friendly_error(self, EmptyInputError(self.tr.t("lbl_no_file")), self.tr)
            return

        out_dir = self.get_output_dir()
        if not out_dir:
            chosen = filedialog.askdirectory(title=self.tr.t("tool_batch_need_folder"))
            if not chosen:
                return
            out_dir = chosen
            if self.output_bar:
                self.output_bar.set_output_dir(out_dir)

        op = self._op_map[self._op_var.get()]
        options: dict[str, object] = {}
        if op == "compress":
            options["quality"] = self._quality_var.get()
        elif op == "rotate":
            options["angle"] = int(self._angle_var.get())
        elif op == "watermark_text":
            options["text"] = self._wm_text_var.get().strip()
        elif op == "watermark_image":
            if not self._wm_img_path:
                show_friendly_error(self, EmptyInputError(self.tr.t("tool_wm_image_label")), self.tr)
                return
            options["image_path"] = self._wm_img_path

        self._log_box.delete("1.0", "end")
        self._run_btn.configure(state="disabled")

        def job(progress_cb, cancel_event):
            return batch_process(files, op, options, out_dir, progress_cb=progress_cb, cancel_event=cancel_event)

        def on_ok(results: list[BatchItemResult]) -> None:
            ok_cnt = 0
            fail_cnt = 0
            lines: list[str] = []
            for r in results:
                if r.success:
                    ok_cnt += 1
                    extra = f" ({r.detail})" if r.detail else ""
                    lines.append(f"✓ {r.source_path.name} → {r.output_path.name if r.output_path else ''}{extra}")
                else:
                    fail_cnt += 1
                    msg, _ = self.tr.format_friendly_error(r.error or Exception(r.detail))
                    lines.append(f"✕ {r.source_path.name}: {msg.splitlines()[0]}")
            self._log_box.insert("1.0", "\n".join(lines))
            summary = self.tr.t("tool_batch_summary", ok=ok_cnt, failed=fail_cnt, total=len(results))
            self.show_result(summary, Path(out_dir))

        self.run_task(job, on_ok, on_done=lambda: self._run_btn.configure(state="normal"))
