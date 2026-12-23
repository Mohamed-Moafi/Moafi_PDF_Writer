"""Tool 13: Sign PDF with signature image or typed name on chosen page & position."""

from __future__ import annotations

from pathlib import Path
import tkinter as tk
from tkinter import colorchooser, filedialog, ttk

from app.pdf_engine import (
    EmptyInputError,
    get_page_count,
    sign_pdf_with_image,
    sign_pdf_with_text,
)
from app.theme import ui_font
from app.tools.base_tool import BaseToolScreen
from app.ui.widgets import (
    FileDropBanner,
    PagePreviewWidget,
    make_button,
    show_friendly_error,
)


class SignToolScreen(BaseToolScreen):
    tool_id = "sign"
    icon_text = "✍"
    title_key = "tool_sign_title"
    desc_key = "tool_sign_desc"

    def build_ui(self) -> None:
        self._pdf_path: str | None = None
        self._sig_img_path: str | None = None
        self._page_count = 0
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

        # Typed signature tab
        txt_tab = tk.Frame(self._notebook, bg=self.p["surface"], padx=8, pady=8)
        self._notebook.add(txt_tab, text=self.tr.t("tool_sign_mode_text"))

        tk.Label(txt_tab, text=self.tr.t("tool_sign_name_label"), bg=self.p["surface"], fg=self.p["fg"], font=ui_font(9, "bold"), anchor=self.tr.anchor()).pack(fill="x")
        self._name_var = tk.StringVar(value="")
        tk.Entry(txt_tab, textvariable=self._name_var, bg=self.p["input_bg"], fg=self.p["input_fg"], insertbackground=self.p["input_fg"], relief="flat", highlightbackground=self.p["border"], highlightthickness=1, font=ui_font(11), justify=self.tr.justify()).pack(fill="x", pady=4, ipady=3)

        row_t = tk.Frame(txt_tab, bg=self.p["surface"])
        row_t.pack(fill="x", pady=2)
        tk.Label(row_t, text=self.tr.t("tool_sign_font_size"), bg=self.p["surface"], fg=self.p["fg"], font=ui_font(9, "bold")).pack(side=self.tr.side_start(), padx=4)
        self._font_size_var = tk.IntVar(value=22)
        tk.Spinbox(row_t, from_=12, to=64, textvariable=self._font_size_var, width=5, bg=self.p["input_bg"], fg=self.p["input_fg"], font=ui_font(10)).pack(side=self.tr.side_start(), padx=6)
        self._swatch = tk.Label(row_t, text="   ", bg=self._color_hex, relief="solid", bd=1)
        self._swatch.pack(side=self.tr.side_start(), padx=6)
        make_button(row_t, "●", self._pick_color, self.p, variant="secondary", size=8, padx=8, pady=2).pack(side=self.tr.side_start())

        self._include_date_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(txt_tab, text=self.tr.t("tool_sign_include_date"), variable=self._include_date_var, style="App.TCheckbutton").pack(anchor=self.tr.anchor(), pady=4)

        # Image signature tab
        img_tab = tk.Frame(self._notebook, bg=self.p["surface"], padx=8, pady=8)
        self._notebook.add(img_tab, text=self.tr.t("tool_sign_mode_image"))
        img_row = tk.Frame(img_tab, bg=self.p["surface"])
        img_row.pack(fill="x", pady=4)
        self._sig_img_var = tk.StringVar(value=self.tr.t("lbl_no_file"))
        tk.Label(img_row, textvariable=self._sig_img_var, bg=self.p["surface_alt"], fg=self.p["fg_muted"], font=ui_font(9), anchor=self.tr.anchor(), padx=6, pady=4).pack(side=self.tr.side_start(), fill="x", expand=True, padx=4)
        make_button(img_row, self.tr.t("btn_browse_image"), self._browse_sig, self.p, variant="secondary", size=8, pady=4).pack(side=self.tr.side_end())

        self._width_var = tk.DoubleVar(value=24.0)
        self._width_lbl = tk.StringVar(value=self.tr.t("tool_sign_width_label", val=24))
        tk.Label(img_tab, textvariable=self._width_lbl, bg=self.p["surface"], fg=self.p["fg"], font=ui_font(9, "bold"), anchor=self.tr.anchor()).pack(fill="x", pady=(6, 0))
        ttk.Scale(img_tab, from_=8, to=60, variable=self._width_var, style="App.Horizontal.TScale", command=lambda v: self._width_lbl.set(self.tr.t("tool_sign_width_label", val=int(float(v))))).pack(fill="x")

        # Shared page & position controls
        page_row = tk.Frame(card, bg=self.p["surface"])
        page_row.pack(fill="x", pady=(2, 6))
        tk.Label(page_row, text=self.tr.t("tool_sign_page_label"), bg=self.p["surface"], fg=self.p["fg"], font=ui_font(9, "bold")).pack(side=self.tr.side_start(), padx=4)
        self._page_num_var = tk.IntVar(value=1)
        self._page_spin = tk.Spinbox(page_row, from_=1, to=1, textvariable=self._page_num_var, width=6, command=self._sync_preview_page, bg=self.p["input_bg"], fg=self.p["input_fg"], font=ui_font(10))
        self._page_spin.pack(side=self.tr.side_start(), padx=6)

        tk.Label(card, text=self.tr.t("tool_sign_click_hint"), bg=self.p["surface"], fg=self.p["gold_ink"], font=ui_font(8, "bold"), anchor=self.tr.anchor()).pack(fill="x", pady=(0, 4))

        self._x_var = tk.DoubleVar(value=72.0)
        self._y_var = tk.DoubleVar(value=84.0)
        self._x_lbl = tk.StringVar(value=self.tr.t("tool_sign_x_label", val=72))
        self._y_lbl = tk.StringVar(value=self.tr.t("tool_sign_y_label", val=84))

        tk.Label(card, textvariable=self._x_lbl, bg=self.p["surface"], fg=self.p["fg"], font=ui_font(9, "bold"), anchor=self.tr.anchor()).pack(fill="x")
        ttk.Scale(card, from_=5, to=95, variable=self._x_var, style="App.Horizontal.TScale", command=lambda _v: self._update_marker_from_sliders()).pack(fill="x")

        tk.Label(card, textvariable=self._y_lbl, bg=self.p["surface"], fg=self.p["fg"], font=ui_font(9, "bold"), anchor=self.tr.anchor()).pack(fill="x", pady=(4, 0))
        ttk.Scale(card, from_=5, to=95, variable=self._y_var, style="App.Horizontal.TScale", command=lambda _v: self._update_marker_from_sliders()).pack(fill="x", pady=(0, 8))

        self._run_btn = make_button(card, self.tr.t("tool_sign_action"), self._run, self.p, variant="gold", size=11, pady=8)
        self._run_btn.pack(fill="x", side="bottom")

        self.preview = PagePreviewWidget(
            preview_col,
            self.p,
            self.tr,
            on_pick_position=self._on_canvas_pick,
            on_page_changed=lambda idx: self._page_num_var.set(idx + 1),
        )
        self.preview.pack(fill="both", expand=True)
        self.preview.set_marker_ratio(0.72, 0.84)

    def _pick_color(self) -> None:
        chosen = colorchooser.askcolor(color=self._color_hex, parent=self)
        if chosen and chosen[1]:
            self._color_hex = chosen[1]
            self._swatch.configure(bg=self._color_hex)

    def _browse_pdf(self) -> None:
        path = filedialog.askopenfilename(title=self.tr.t("dlg_pick_pdf"), filetypes=[(self.tr.t("filetype_pdf"), "*.pdf"), (self.tr.t("filetype_all"), "*.*")])
        if path:
            self.on_files_dropped([path])

    def _browse_sig(self) -> None:
        path = filedialog.askopenfilename(
            title=self.tr.t("dlg_pick_image"),
            filetypes=[(self.tr.t("filetype_images"), "*.png *.jpg *.jpeg *.bmp *.webp"), (self.tr.t("filetype_all"), "*.*")],
        )
        if path:
            self._sig_img_path = path
            self._sig_img_var.set(Path(path).name)

    def on_files_dropped(self, paths: list[str]) -> None:
        for p in paths:
            ext = Path(p).suffix.lower()
            if ext == ".pdf":
                self._pdf_path = p
                self.app.record_recent(p)
                try:
                    self._page_count = get_page_count(p)
                    self._page_spin.configure(to=max(1, self._page_count))
                    self._page_num_var.set(1)
                    self._file_var.set(f"{Path(p).name}  ({self.tr.t('lbl_pages_count', count=self._page_count)})")
                except Exception as exc:
                    show_friendly_error(self, exc, self.tr, on_open_unlock=lambda fp: self.app.open_tool("security", [fp]))
                    return
                self.preview.load_pdf(p)
            elif ext in (".png", ".jpg", ".jpeg", ".bmp", ".webp"):
                self._sig_img_path = p
                self._sig_img_var.set(Path(p).name)
                self._notebook.select(1)

    def _sync_preview_page(self) -> None:
        try:
            idx = max(0, int(self._page_num_var.get()) - 1)
            self.preview.set_page(idx)
        except ValueError:
            pass

    def _update_marker_from_sliders(self) -> None:
        xv = float(self._x_var.get())
        yv = float(self._y_var.get())
        self._x_lbl.set(self.tr.t("tool_sign_x_label", val=int(round(xv))))
        self._y_lbl.set(self.tr.t("tool_sign_y_label", val=int(round(yv))))
        self.preview.set_marker_ratio(xv / 100.0, yv / 100.0)

    def _on_canvas_pick(self, rx: float, ry: float) -> None:
        self._x_var.set(rx * 100.0)
        self._y_var.set(ry * 100.0)
        self._x_lbl.set(self.tr.t("tool_sign_x_label", val=int(round(rx * 100))))
        self._y_lbl.set(self.tr.t("tool_sign_y_label", val=int(round(ry * 100))))

    def _run(self) -> None:
        if not self._pdf_path:
            show_friendly_error(self, EmptyInputError(self.tr.t("lbl_no_file")), self.tr)
            return
        src = self._pdf_path
        page_idx = max(0, int(self._page_num_var.get()) - 1)
        xr = float(self._x_var.get()) / 100.0
        yr = float(self._y_var.get()) / 100.0
        out_dir = self.get_output_dir()
        tab_idx = self._notebook.index(self._notebook.select())

        if tab_idx == 0:
            name = self._name_var.get().strip()
            if not name:
                show_friendly_error(self, EmptyInputError(self.tr.t("tool_sign_name_label")), self.tr)
                return
            fs = int(self._font_size_var.get())
            color = self._color_hex
            inc_date = bool(self._include_date_var.get())
            self._run_btn.configure(state="disabled")

            def job(progress_cb, cancel_event):
                return sign_pdf_with_text(src, name, page_index=page_idx, x_ratio=xr, y_ratio=yr, font_size=fs, color_hex=color, include_date=inc_date, output_dir=out_dir, progress_cb=progress_cb, cancel_event=cancel_event)
        else:
            if not self._sig_img_path:
                show_friendly_error(self, EmptyInputError(self.tr.t("tool_sign_mode_image")), self.tr)
                return
            sig_path = self._sig_img_path
            wr = float(self._width_var.get()) / 100.0
            self._run_btn.configure(state="disabled")

            def job(progress_cb, cancel_event):
                return sign_pdf_with_image(src, sig_path, page_index=page_idx, x_ratio=xr, y_ratio=yr, width_ratio=wr, output_dir=out_dir, progress_cb=progress_cb, cancel_event=cancel_event)

        def on_ok(dest: Path) -> None:
            self.app.record_recent(str(dest))
            self.preview.load_pdf(str(dest), page_index=page_idx)
            self.show_result(self.tr.t("lbl_saved_to", path=dest), dest)

        self.run_task(job, on_ok, on_done=lambda: self._run_btn.configure(state="normal"))
