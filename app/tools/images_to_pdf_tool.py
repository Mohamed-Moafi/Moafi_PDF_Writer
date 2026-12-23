"""Tool 11: Convert multiple images (JPG, PNG, etc.) into one PDF."""

from __future__ import annotations

from pathlib import Path
import tkinter as tk
from tkinter import filedialog, ttk

from PIL import Image, ImageOps, ImageTk

from app.pdf_engine import EmptyInputError, images_to_pdf
from app.theme import ui_font
from app.tools.base_tool import BaseToolScreen
from app.ui.widgets import (
    FileDropBanner,
    ReorderableFileList,
    make_button,
    show_friendly_error,
)

SUPPORTED_IMG_EXTS = {".jpg", ".jpeg", ".png", ".bmp", ".webp", ".tif", ".tiff"}


class ImagesToPdfToolScreen(BaseToolScreen):
    tool_id = "images_to_pdf"
    icon_text = "⊞"
    title_key = "tool_img2pdf_title"
    desc_key = "tool_img2pdf_desc"

    def build_ui(self) -> None:
        self._photo: ImageTk.PhotoImage | None = None
        ctrl, preview_col = self.make_split_columns(preview_weight=2, controls_weight=3)

        card = self.make_card(ctrl)
        card.pack(fill="both", expand=True)

        FileDropBanner(
            card,
            self.tr.t("lbl_drop_images_hint"),
            self.tr.t("btn_browse_images"),
            self._browse,
            self.p,
            self.tr,
        ).pack(fill="x", pady=(0, 8))

        self.file_list = ReorderableFileList(card, self.p, self.tr, is_pdf=False, height=9)
        self.file_list.pack(fill="both", expand=True, pady=(0, 8))
        self.file_list.listbox.bind("<<ListboxSelect>>", self._on_select)

        opts = tk.Frame(card, bg=self.p["surface"])
        opts.pack(fill="x", pady=(0, 10))

        left = tk.Frame(opts, bg=self.p["surface"])
        left.pack(side=self.tr.side_start(), fill="x", expand=True, padx=4)
        tk.Label(left, text=self.tr.t("tool_img2pdf_page_size"), bg=self.p["surface"], fg=self.p["fg"], font=ui_font(9, "bold"), anchor=self.tr.anchor()).pack(fill="x")
        self._size_map = {
            self.tr.t("tool_img2pdf_fit"): "fit",
            self.tr.t("tool_img2pdf_a4"): "a4",
            self.tr.t("tool_img2pdf_letter"): "letter",
        }
        self._size_var = tk.StringVar(value=self.tr.t("tool_img2pdf_fit"))
        ttk.Combobox(left, textvariable=self._size_var, values=list(self._size_map.keys()), state="readonly", style="App.TCombobox").pack(fill="x", pady=2)

        right = tk.Frame(opts, bg=self.p["surface"])
        right.pack(side=self.tr.side_start(), fill="x", expand=True, padx=4)
        tk.Label(right, text=self.tr.t("tool_img2pdf_orient"), bg=self.p["surface"], fg=self.p["fg"], font=ui_font(9, "bold"), anchor=self.tr.anchor()).pack(fill="x")
        self._orient_map = {
            self.tr.t("tool_img2pdf_auto"): "auto",
            self.tr.t("tool_img2pdf_portrait"): "portrait",
            self.tr.t("tool_img2pdf_landscape"): "landscape",
        }
        self._orient_var = tk.StringVar(value=self.tr.t("tool_img2pdf_auto"))
        ttk.Combobox(right, textvariable=self._orient_var, values=list(self._orient_map.keys()), state="readonly", style="App.TCombobox").pack(fill="x", pady=2)

        self._run_btn = make_button(card, self.tr.t("tool_img2pdf_action"), self._run, self.p, variant="gold", size=11, pady=8)
        self._run_btn.pack(fill="x")

        # Image preview card
        prev_card = self.make_card(preview_col)
        prev_card.pack(fill="both", expand=True)
        tk.Label(prev_card, text=self.tr.t("lbl_preview"), bg=self.p["surface"], fg=self.p["fg"], font=ui_font(9, "bold"), anchor=self.tr.anchor()).pack(fill="x", pady=(0, 6))
        self._img_lbl = tk.Label(prev_card, bg=self.p["bg"], fg=self.p["fg_muted"], text="—", font=ui_font(10))
        self._img_lbl.pack(fill="both", expand=True)

    def _browse(self) -> None:
        paths = filedialog.askopenfilenames(
            title=self.tr.t("dlg_pick_images"),
            filetypes=[(self.tr.t("filetype_images"), "*.jpg *.jpeg *.png *.bmp *.webp *.tif *.tiff"), (self.tr.t("filetype_all"), "*.*")],
        )
        if paths:
            self.on_files_dropped(list(paths))

    def on_files_dropped(self, paths: list[str]) -> None:
        imgs = [p for p in paths if Path(p).suffix.lower() in SUPPORTED_IMG_EXTS]
        if imgs:
            self.file_list.add_files(imgs)
            self._show_preview(imgs[0])

    def _on_select(self, _e: tk.Event) -> None:
        sel = self.file_list.listbox.curselection()
        files = self.file_list.get_files()
        if sel and 0 <= sel[0] < len(files):
            self._show_preview(files[sel[0]])

    def _show_preview(self, img_path: str) -> None:
        try:
            with Image.open(img_path) as raw:
                img = ImageOps.exif_transpose(raw)
                img.thumbnail((360, 420), Image.Resampling.LANCZOS)
                self._photo = ImageTk.PhotoImage(img)
                self._img_lbl.configure(image=self._photo, text="")
        except Exception:
            self._img_lbl.configure(image="", text="—")

    def _run(self) -> None:
        files = self.file_list.get_files()
        if not files:
            show_friendly_error(self, EmptyInputError(self.tr.t("lbl_no_file")), self.tr)
            return
        page_size = self._size_map[self._size_var.get()]
        orientation = self._orient_map[self._orient_var.get()]
        out_dir = self.get_output_dir()
        self._run_btn.configure(state="disabled")

        def job(progress_cb, cancel_event):
            return images_to_pdf(files, page_size=page_size, orientation=orientation, output_dir=out_dir, progress_cb=progress_cb, cancel_event=cancel_event)

        def on_ok(dest: Path) -> None:
            self.app.record_recent(str(dest))
            self.show_result(self.tr.t("lbl_saved_to", path=dest), dest)

        self.run_task(job, on_ok, on_done=lambda: self._run_btn.configure(state="normal"))
