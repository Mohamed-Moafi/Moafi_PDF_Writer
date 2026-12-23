"""Settings screen for language, theme (light/dark), default output folder, and recent files."""

from __future__ import annotations

from pathlib import Path
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from typing import Any

from app.theme import ui_font
from app.ui.widgets import make_button


class SettingsScreen(tk.Frame):
    """User preferences screen persisting instantly to local JSON config."""

    def __init__(self, parent: tk.Widget, app: Any) -> None:
        self.app = app
        self.tr = app.translator
        self.p = app.palette
        super().__init__(parent, bg=self.p["bg"])

        header = tk.Frame(self, bg=self.p["surface"], padx=16, pady=10, highlightbackground=self.p["border"], highlightthickness=1)
        header.pack(fill="x", padx=16, pady=(12, 8))

        make_button(
            header,
            ("→ " if self.tr.is_rtl else "← ") + self.tr.t("nav_back"),
            self.app.show_home,
            self.p,
            variant="secondary",
            size=9,
            padx=12,
            pady=5,
        ).pack(side=self.tr.side_start(), padx=6)

        title_wrap = tk.Frame(header, bg=self.p["surface"])
        title_wrap.pack(side=self.tr.side_start(), fill="x", expand=True)
        tk.Label(title_wrap, text=self.tr.t("settings_title"), bg=self.p["surface"], fg=self.p["fg"], font=ui_font(14, "bold"), anchor=self.tr.anchor()).pack(fill="x")
        tk.Label(title_wrap, text=self.tr.t("settings_desc"), bg=self.p["surface"], fg=self.p["fg_muted"], font=ui_font(9), anchor=self.tr.anchor()).pack(fill="x")

        card = tk.Frame(self, bg=self.p["surface"], highlightbackground=self.p["border"], highlightthickness=1, padx=22, pady=18)
        card.pack(fill="x", padx=16, pady=8)

        # Language
        tk.Label(card, text=self.tr.t("settings_lang_label"), bg=self.p["surface"], fg=self.p["fg"], font=ui_font(11, "bold"), anchor=self.tr.anchor()).pack(fill="x", pady=(0, 6))
        self._lang_var = tk.StringVar(value=self.app.settings.language)
        ttk.Radiobutton(card, text=self.tr.t("settings_lang_ar"), value="ar", variable=self._lang_var, style="App.TRadiobutton").pack(anchor=self.tr.anchor(), padx=10, pady=2)
        ttk.Radiobutton(card, text=self.tr.t("settings_lang_en"), value="en", variable=self._lang_var, style="App.TRadiobutton").pack(anchor=self.tr.anchor(), padx=10, pady=2)

        ttk.Separator(card, orient="horizontal").pack(fill="x", pady=14)

        # Theme
        tk.Label(card, text=self.tr.t("settings_theme_label"), bg=self.p["surface"], fg=self.p["fg"], font=ui_font(11, "bold"), anchor=self.tr.anchor()).pack(fill="x", pady=(0, 6))
        self._theme_var = tk.StringVar(value=self.app.settings.theme)
        ttk.Radiobutton(card, text=self.tr.t("settings_theme_light"), value="light", variable=self._theme_var, style="App.TRadiobutton").pack(anchor=self.tr.anchor(), padx=10, pady=2)
        ttk.Radiobutton(card, text=self.tr.t("settings_theme_dark"), value="dark", variable=self._theme_var, style="App.TRadiobutton").pack(anchor=self.tr.anchor(), padx=10, pady=2)

        ttk.Separator(card, orient="horizontal").pack(fill="x", pady=14)

        # Default Output Folder
        tk.Label(card, text=self.tr.t("settings_output_label"), bg=self.p["surface"], fg=self.p["fg"], font=ui_font(11, "bold"), anchor=self.tr.anchor()).pack(fill="x", pady=(0, 4))
        tk.Label(card, text=self.tr.t("settings_output_note"), bg=self.p["surface"], fg=self.p["fg_muted"], font=ui_font(9), anchor=self.tr.anchor()).pack(fill="x", pady=(0, 6))

        out_row = tk.Frame(card, bg=self.p["surface"])
        out_row.pack(fill="x", pady=(0, 6))
        self._out_var = tk.StringVar(value=self.app.settings.default_output_dir)
        tk.Entry(
            out_row,
            textvariable=self._out_var,
            bg=self.p["input_bg"],
            fg=self.p["input_fg"],
            insertbackground=self.p["input_fg"],
            relief="flat",
            highlightbackground=self.p["border"],
            highlightthickness=1,
            font=ui_font(10),
        ).pack(side=self.tr.side_start(), fill="x", expand=True, padx=4, ipady=4)

        make_button(out_row, self.tr.t("btn_change_folder"), self._pick_dir, self.p, variant="secondary", size=9, pady=5).pack(side=self.tr.side_end(), padx=3)
        make_button(out_row, self.tr.t("btn_reset_folder"), lambda: self._out_var.set(""), self.p, variant="secondary", size=9, pady=5).pack(side=self.tr.side_end(), padx=3)

        ttk.Separator(card, orient="horizontal").pack(fill="x", pady=14)

        # Recent files
        rec_row = tk.Frame(card, bg=self.p["surface"])
        rec_row.pack(fill="x", pady=(0, 12))
        tk.Label(rec_row, text=self.tr.t("settings_recent_label"), bg=self.p["surface"], fg=self.p["fg"], font=ui_font(10, "bold")).pack(side=self.tr.side_start(), padx=4)
        make_button(rec_row, self.tr.t("home_clear_recent"), self._clear_recent, self.p, variant="danger", size=9, pady=4).pack(side=self.tr.side_end(), padx=4)

        make_button(card, self.tr.t("btn_save"), self._save, self.p, variant="gold", size=11, pady=9).pack(fill="x", pady=(6, 0))

    def _pick_dir(self) -> None:
        chosen = filedialog.askdirectory(
            title=self.tr.t("dlg_pick_folder"),
            initialdir=self._out_var.get() or str(Path.home()),
        )
        if chosen:
            self._out_var.set(chosen)

    def _clear_recent(self) -> None:
        self.app.settings.clear_recent_files()
        self.app.persist_settings()
        messagebox.showinfo(self.tr.t("settings_title"), self.tr.t("settings_saved_msg"), parent=self)

    def _save(self) -> None:
        self.app.apply_settings(
            language=self._lang_var.get(),
            theme=self._theme_var.get(),
            default_output_dir=self._out_var.get().strip(),
        )
        messagebox.showinfo(self.tr.t("settings_title"), self.tr.t("settings_saved_msg"), parent=self.app)
