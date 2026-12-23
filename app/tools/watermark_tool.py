"""Tool 7: Text watermark (Arabic/English) and Image watermark with opacity control."""

from __future__ import annotations

from pathlib import Path
import tkinter as tk
from tkinter import colorchooser, filedialog, ttk

from app.pdf_engine import (
    EmptyInputError,
    add_image_watermark,
    add_text_watermark,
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


class WatermarkToolScreen(BaseToolScreen):
    tool_id = "watermark"
    icon_text = "◈"
    title_key = "tool_watermark_title"
    desc_key = "tool_watermark_desc"

    def build_ui(self) -> None:
        self._pdf_path: str | None = None
        self._wm_image_path: str | None = None
        self._color_hex = "#0B1D3A"
        ctrl, preview_col = self.make_split_columns(preview_weight=2, controls_weight=3)

        card = self.make_card(ctrl)
        card.pack(fill="both", expand=True)

        FileDropBanner(
            card,
            self.tr.t("lbl_drop_pdf_hint"),
            self.tr.t("btn_browse_pdf"),
            self._browse_pdf,
            self.p,
            self.tr,
        ).pack(fill="x", pady=(0, 6))

        self._file_var = tk.StringVar(value=self.tr.t("lbl_no_file"))
        tk.Label(card, textvariable=self._file_var, bg=self.p["surface_alt"], fg=self.p["fg"], font=ui_font(9, "bold"), anchor=self.tr.anchor(), padx=8, pady=5).pack(fill="x", pady=(0, 8))

        self._notebook = ttk.Notebook(card, style="App.TNotebook")
        self._notebook.pack(fill="x", pady=(0, 8))

        # Text watermark tab
        txt_tab = tk.Frame(self._notebook, bg=self.p["surface"], padx=8, pady=8)
        self._notebook.add(txt_tab, text=self.tr.t("tool_wm_tab_text"))

        tk.Label(txt_tab, text=self.tr.t("tool_wm_text_label"), bg=self.p["surface"], fg=self.p["fg"], font=ui_font(9, "bold"), anchor=self.tr.anchor()).pack(fill="x")
        self._text_var = tk.StringVar(value=self.tr.t("tool_wm_text_default"))
        tk.Entry(txt_tab, textvariable=self._text_var, bg=self.p["input_bg"], fg=self.p["input_fg"], insertbackground=self.p["input_fg"], relief="flat", highlightbackground=self.p["border"], highlightthickness=1, font=ui_font(10), justify=self.tr.justify()).pack(fill="x", pady=4, ipady=3)

        row_txt = tk.Frame(txt_tab, bg=self.p["surface"])
        row_txt.pack(fill="x", pady=4)
        tk.Label(row_txt, text=self.tr.t("tool_wm_font_size"), bg=self.p["surface"], fg=self.p["fg"], font=ui_font(9, "bold")).pack(side=self.tr.side_start(), padx=4)
        self._font_size_var = tk.IntVar(value=48)
        tk.Spinbox(row_txt, from_=14, to=140, textvariable=self._font_size_var, width=6, bg=self.p["input_bg"], fg=self.p["input_fg"], font=ui_font(10)).pack(side=self.tr.side_start(), padx=6)

        tk.Label(row_txt, text=self.tr.t("tool_wm_color"), bg=self.p["surface"], fg=self.p["fg"], font=ui_font(9, "bold")).pack(side=self.tr.side_start(), padx=6)
        self._swatch = tk.Label(row_txt, text="   ", bg=self._color_hex, relief="solid", bd=1)
        self._swatch.pack(side=self.tr.side_start(), padx=3)
        make_button(row_txt, "●", self._pick_color, self.p, variant="secondary", size=8, padx=8, pady=2).pack(side=self.tr.side_start())

        # Image watermark tab
        img_tab = tk.Frame(self._notebook, bg=self.p["surface"], padx=8, pady=8)
        self._notebook.add(img_tab, text=self.tr.t("tool_wm_tab_image"))

        tk.Label(img_tab, text=self.tr.t("tool_wm_image_label"), bg=self.p["surface"], fg=self.p["fg"], font=ui_font(9, "bold"), anchor=self.tr.anchor()).pack(fill="x")
        img_row = tk.Frame(img_tab, bg=self.p["surface"])
        img_row.pack(fill="x", pady=4)
        self._img_var = tk.StringVar(value=self.tr.t("lbl_no_file"))
        tk.Label(img_row, textvariable=self._img_var, bg=self.p["surface_alt"], fg=self.p["fg_muted"], font=ui_font(9), anchor=self.tr.anchor(), padx=6, pady=4).pack(side=self.tr.side_start(), fill="x", expand=True, padx=4)
        make_button(img_row, self.tr.t("btn_browse_image"), self._browse_image, self.p, variant="secondary", size=8, pady=4).pack(side=self.tr.side_end())

        self._scale_var = tk.DoubleVar(value=40.0)
        self._scale_lbl_var = tk.StringVar(value=self.tr.t("tool_wm_scale", val=40))
        tk.Label(img_tab, textvariable=self._scale_lbl_var, bg=self.p["surface"], fg=self.p["fg"], font=ui_font(9, "bold"), anchor=self.tr.anchor()).pack(fill="x", pady=(6, 0))
        ttk.Scale(img_tab, from_=10, to=90, variable=self._scale_var, style="App.Horizontal.TScale", command=lambda v: self._scale_lbl_var.set(self.tr.t("tool_wm_scale", val=int(float(v))))).pack(fill="x")

        # Shared controls
        self._opacity_var = tk.DoubleVar(value=25.0)
        self._opacity_lbl_var = tk.StringVar(value=self.tr.t("tool_wm_opacity", val=25))
        tk.Label(card, textvariable=self._opacity_lbl_var, bg=self.p["surface"], fg=self.p["fg"], font=ui_font(9, "bold"), anchor=self.tr.anchor()).pack(fill="x")
        ttk.Scale(card, from_=5, to=100, variable=self._opacity_var, style="App.Horizontal.TScale", command=lambda v: self._opacity_lbl_var.set(self.tr.t("tool_wm_opacity", val=int(float(v))))).pack(fill="x", pady=(0, 6))

        self._angle_var = tk.DoubleVar(value=45.0)
        self._angle_lbl_var = tk.StringVar(value=self.tr.t("tool_wm_angle", val=45))
        tk.Label(card, textvariable=self._angle_lbl_var, bg=self.p["surface"], fg=self.p["fg"], font=ui_font(9, "bold"), anchor=self.tr.anchor()).pack(fill="x")
        ttk.Scale(card, from_=-90, to=90, variable=self._angle_var, style="App.Horizontal.TScale", command=lambda v: self._angle_lbl_var.set(self.tr.t("tool_wm_angle", val=int(float(v))))).pack(fill="x", pady=(0, 6))

        self._tiled_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(card, text=self.tr.t("tool_wm_tiled"), variable=self._tiled_var, style="App.TCheckbutton").pack(anchor=self.tr.anchor(), pady=4)

        self._run_btn = make_button(card, self.tr.t("tool_wm_action"), self._run, self.p, variant="gold", size=11, pady=8)
        self._run_btn.pack(fill="x", side="bottom")

        self.preview = PagePreviewWidget(preview_col, self.p, self.tr)
        self.preview.pack(fill="both", expand=True)

    def _pick_color(self) -> None:
        chosen = colorchooser.askcolor(color=self._color_hex, parent=self)
        if chosen and chosen[1]:
            self._color_hex = chosen[1]
            self._swatch.configure(bg=self._color_hex)

    def _browse_pdf(self) -> None:
        path = filedialog.askopenfilename(title=self.tr.t("dlg_pick_pdf"), filetypes=[(self.tr.t("filetype_pdf"), "*.pdf"), (self.tr.t("filetype_all"), "*.*")])
        if path:
            self.on_files_dropped([path])

    def _browse_image(self) -> None:
        path = filedialog.askopenfilename(
            title=self.tr.t("dlg_pick_image"),
            filetypes=[(self.tr.t("filetype_images"), "*.png *.jpg *.jpeg *.bmp *.webp"), (self.tr.t("filetype_all"), "*.*")],
        )
        if path:
            self._wm_image_path = path
            self._img_var.set(Path(path).name)

    def on_files_dropped(self, paths: list[str]) -> None:
        for p in paths:
            ext = Path(p).suffix.lower()
            if ext == ".pdf":
                self._pdf_path = p
                self.app.record_recent(p)
                try:
                    cnt = get_page_count(p)
                    self._file_var.set(f"{Path(p).name}  ({self.tr.t('lbl_pages_count', count=cnt)})")
                except Exception as exc:
                    show_friendly_error(self, exc, self.tr, on_open_unlock=lambda fp: self.app.open_tool("security", [fp]))
                    return
                self.preview.load_pdf(p)
            elif ext in (".png", ".jpg", ".jpeg", ".bmp", ".webp"):
                self._wm_image_path = p
                self._img_var.set(Path(p).name)
                self._notebook.select(1)

    def _run(self) -> None:
        if not self._pdf_path:
            show_friendly_error(self, EmptyInputError(self.tr.t("lbl_no_file")), self.tr)
            return

        tab_idx = self._notebook.index(self._notebook.select())
        src = self._pdf_path
        opacity = float(self._opacity_var.get()) / 100.0
        angle = float(self._angle_var.get())
        tiled = bool(self._tiled_var.get())
        out_dir = self.get_output_dir()

        if tab_idx == 0:
            text = self._text_var.get().strip()
            if not text:
                show_friendly_error(self, EmptyInputError(self.tr.t("tool_wm_text_label")), self.tr)
                return
            font_size = int(self._font_size_var.get())
            color = self._color_hex
            self._run_btn.configure(state="disabled")

            def job(progress_cb, cancel_event):
                return add_text_watermark(src, text, opacity=opacity, angle=angle, font_size=font_size, color_hex=color, tiled=tiled, output_dir=out_dir, progress_cb=progress_cb, cancel_event=cancel_event)
        else:
            if not self._wm_image_path:
                show_friendly_error(self, EmptyInputError(self.tr.t("tool_wm_image_label")), self.tr)
                return
            wm_img = self._wm_image_path
            scale = float(self._scale_var.get()) / 100.0
            self._run_btn.configure(state="disabled")

            def job(progress_cb, cancel_event):
                return add_image_watermark(src, wm_img, opacity=opacity, scale=scale, angle=angle, tiled=tiled, output_dir=out_dir, progress_cb=progress_cb, cancel_event=cancel_event)

        def on_ok(dest: Path) -> None:
            self.app.record_recent(str(dest))
            self.preview.load_pdf(str(dest))
            self.show_result(self.tr.t("lbl_saved_to", path=dest), dest)

        self.run_task(job, on_ok, on_done=lambda: self._run_btn.configure(state="normal"))
