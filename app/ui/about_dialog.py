"""About dialog showing app name, version, and explicit 100% offline privacy guarantee."""

from __future__ import annotations

import tkinter as tk
from PIL import Image, ImageTk

from app import APP_NAME, APP_VERSION
from app.i18n import Translator
from app.resources import get_icon_png_path
from app.theme import ui_font
from app.ui.widgets import make_button


class AboutDialog(tk.Toplevel):
    """Modal Navy & Gold About dialog."""

    def __init__(self, parent: tk.Widget, palette: dict[str, str], translator: Translator) -> None:
        super().__init__(parent)
        self.title(translator.t("about_title"))
        self.configure(bg=palette["bg"])
        self.resizable(False, False)
        self.transient(parent.winfo_toplevel())
        self.grab_set()
        self._icon_photo: ImageTk.PhotoImage | None = None

        # Navy & Gold header banner
        banner = tk.Frame(self, bg=palette["header_bg"], padx=28, pady=18)
        banner.pack(fill="x")

        icon_path = get_icon_png_path()
        if icon_path.is_file():
            try:
                img = Image.open(icon_path).resize((56, 56), Image.Resampling.LANCZOS)
                self._icon_photo = ImageTk.PhotoImage(img)
                tk.Label(banner, image=self._icon_photo, bg=palette["header_bg"]).pack(pady=(0, 6))
            except Exception:
                pass

        tk.Label(banner, text=APP_NAME, bg=palette["header_bg"], fg=palette["gold"], font=ui_font(18, "bold")).pack()
        tk.Label(banner, text=translator.t("about_version", version=APP_VERSION), bg=palette["header_bg"], fg=palette["header_sub"], font=ui_font(10)).pack(pady=(2, 0))

        # Gold hairline divider
        tk.Frame(self, bg=palette["gold"], height=3).pack(fill="x")

        body = tk.Frame(self, bg=palette["bg"], padx=24, pady=16)
        body.pack(fill="both", expand=True)

        tk.Label(
            body,
            text=translator.t("about_summary"),
            bg=palette["bg"],
            fg=palette["fg"],
            font=ui_font(10),
            wraplength=420,
            justify="center",
        ).pack(pady=(0, 12))

        # Prominent 100% local privacy box
        priv = tk.Frame(
            body,
            bg=palette["privacy_bg"],
            highlightbackground=palette["privacy_border"],
            highlightthickness=2,
            padx=14,
            pady=12,
        )
        priv.pack(fill="x", pady=(0, 12))

        tk.Label(
            priv,
            text=translator.t("about_privacy_title"),
            bg=palette["privacy_bg"],
            fg=palette["gold_ink"],
            font=ui_font(10, "bold"),
            anchor=translator.anchor(),
            justify=translator.justify(),
        ).pack(fill="x", pady=(0, 4))

        self.privacy_text = translator.t("about_privacy_body")
        tk.Label(
            priv,
            text=self.privacy_text,
            bg=palette["privacy_bg"],
            fg=palette["fg"],
            font=ui_font(9),
            anchor=translator.anchor(),
            justify=translator.justify(),
            wraplength=390,
        ).pack(fill="x")

        tk.Label(body, text=translator.t("about_tech"), bg=palette["bg"], fg=palette["fg_muted"], font=ui_font(9)).pack(pady=(2, 2))
        tk.Label(body, text=translator.t("about_license"), bg=palette["bg"], fg=palette["fg_muted"], font=ui_font(9)).pack(pady=(0, 12))

        make_button(body, translator.t("btn_close"), self.destroy, palette, variant="gold", size=10, padx=26, pady=6).pack()
        self.bind("<Escape>", lambda _e: self.destroy())
