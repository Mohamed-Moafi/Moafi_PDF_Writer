"""Navy & Gold color palettes, typography helpers, and ttk styling."""

from __future__ import annotations

import sys
import tkinter as tk
from tkinter import ttk

LIGHT_THEME: dict[str, str] = {
    "name": "light",
    "bg": "#F5F7FA",
    "surface": "#FFFFFF",
    "surface_alt": "#EDF1F7",
    "header_bg": "#0B1D3A",
    "header_fg": "#FFFFFF",
    "header_sub": "#CBD5E1",
    "navy": "#0B1D3A",
    "navy_hover": "#15325E",
    "gold": "#D4AF37",
    "gold_hover": "#B8931E",
    "gold_soft": "#FAF3DA",
    "gold_ink": "#6E5407",
    "fg": "#0F1E36",
    "fg_muted": "#4A5A75",
    "border": "#CBD5E1",
    "border_strong": "#94A3B8",
    "input_bg": "#FFFFFF",
    "input_fg": "#0F1E36",
    "drop_bg": "#EEF3FA",
    "drop_border": "#1E3A68",
    "success_bg": "#E7F6EC",
    "success_fg": "#135D2E",
    "success_border": "#7BC996",
    "danger": "#B42318",
    "danger_hover": "#911B12",
    "danger_bg": "#FDECEB",
    "warning_bg": "#FEF6E0",
    "warning_fg": "#7C5604",
    "badge_bg": "#0B1D3A",
    "badge_fg": "#E6C65C",
    "select_bg": "#0B1D3A",
    "select_fg": "#FFFFFF",
    "card_hover_border": "#D4AF37",
    "privacy_bg": "#EAF0F9",
    "privacy_border": "#0B1D3A",
}

DARK_THEME: dict[str, str] = {
    "name": "dark",
    "bg": "#0C192E",
    "surface": "#142644",
    "surface_alt": "#1B3156",
    "header_bg": "#071326",
    "header_fg": "#F5F7FA",
    "header_sub": "#B0C0D8",
    "navy": "#1E3A68",
    "navy_hover": "#2A4E89",
    "gold": "#E0BE52",
    "gold_hover": "#C7A438",
    "gold_soft": "#2A2B26",
    "gold_ink": "#F2D778",
    "fg": "#F0F4FA",
    "fg_muted": "#A9B8CF",
    "border": "#2A426B",
    "border_strong": "#416196",
    "input_bg": "#0F203A",
    "input_fg": "#F0F4FA",
    "drop_bg": "#112442",
    "drop_border": "#E0BE52",
    "success_bg": "#123225",
    "success_fg": "#8CE0AE",
    "success_border": "#2C7B52",
    "danger": "#E15347",
    "danger_hover": "#C43E32",
    "danger_bg": "#3A1919",
    "warning_bg": "#332910",
    "warning_fg": "#F3CF6E",
    "badge_bg": "#E0BE52",
    "badge_fg": "#071326",
    "select_bg": "#E0BE52",
    "select_fg": "#071326",
    "card_hover_border": "#E0BE52",
    "privacy_bg": "#0F203A",
    "privacy_border": "#E0BE52",
}

THEMES: dict[str, dict[str, str]] = {
    "light": LIGHT_THEME,
    "dark": DARK_THEME,
}


def get_palette(theme_name: str) -> dict[str, str]:
    """Return the active color palette dictionary."""
    return DARK_THEME if theme_name == "dark" else LIGHT_THEME


def get_ui_font_family() -> str:
    """Choose a clean Arabic-capable UI font for the current platform."""
    if sys.platform == "win32":
        return "Segoe UI"
    return "DejaVu Sans"


def ui_font(size: int = 10, weight: str = "normal") -> tuple[str, int, str]:
    """Build a Tk font tuple."""
    return (get_ui_font_family(), size, weight)


def apply_ttk_theme(root: tk.Misc, theme_name: str) -> dict[str, str]:
    """Configure ttk widget styles to match the Navy & Gold palette."""
    p = get_palette(theme_name)
    style = ttk.Style(root)
    try:
        style.theme_use("clam")
    except tk.TclError:
        pass

    font_family = get_ui_font_family()

    style.configure(
        "App.TFrame",
        background=p["bg"],
    )
    style.configure(
        "Card.TFrame",
        background=p["surface"],
    )
    style.configure(
        "App.Horizontal.TProgressbar",
        troughcolor=p["surface_alt"],
        background=p["gold"],
        bordercolor=p["border"],
        lightcolor=p["gold"],
        darkcolor=p["gold_hover"],
        thickness=16,
    )
    style.configure(
        "App.TCombobox",
        fieldbackground=p["input_bg"],
        background=p["surface_alt"],
        foreground=p["input_fg"],
        arrowcolor=p["gold"] if theme_name == "dark" else p["navy"],
        bordercolor=p["border"],
        lightcolor=p["border"],
        darkcolor=p["border"],
        padding=4,
        font=(font_family, 10),
    )
    style.map(
        "App.TCombobox",
        fieldbackground=[("readonly", p["input_bg"])],
        foreground=[("readonly", p["input_fg"])],
        selectbackground=[("readonly", p["select_bg"])],
        selectforeground=[("readonly", p["select_fg"])],
    )
    style.configure(
        "App.Vertical.TScrollbar",
        background=p["surface_alt"],
        troughcolor=p["bg"],
        bordercolor=p["border"],
        arrowcolor=p["fg_muted"],
    )
    style.configure(
        "App.Horizontal.TScrollbar",
        background=p["surface_alt"],
        troughcolor=p["bg"],
        bordercolor=p["border"],
        arrowcolor=p["fg_muted"],
    )
    style.configure(
        "App.Horizontal.TScale",
        background=p["surface"],
        troughcolor=p["surface_alt"],
    )
    style.configure(
        "App.TCheckbutton",
        background=p["surface"],
        foreground=p["fg"],
        font=(font_family, 10),
    )
    style.map(
        "App.TCheckbutton",
        background=[("active", p["surface"])],
        foreground=[("active", p["fg"])],
    )
    style.configure(
        "App.TRadiobutton",
        background=p["surface"],
        foreground=p["fg"],
        font=(font_family, 10),
    )
    style.map(
        "App.TRadiobutton",
        background=[("active", p["surface"])],
        foreground=[("active", p["fg"])],
    )
    style.configure(
        "App.TNotebook",
        background=p["bg"],
        bordercolor=p["border"],
    )
    style.configure(
        "App.TNotebook.Tab",
        background=p["surface_alt"],
        foreground=p["fg"],
        padding=(14, 6),
        font=(font_family, 10, "bold"),
    )
    style.map(
        "App.TNotebook.Tab",
        background=[("selected", p["navy"])],
        foreground=[("selected", p["gold"])],
    )

    root.option_add("*TCombobox*Listbox.background", p["input_bg"])
    root.option_add("*TCombobox*Listbox.foreground", p["input_fg"])
    root.option_add("*TCombobox*Listbox.selectBackground", p["select_bg"])
    root.option_add("*TCombobox*Listbox.selectForeground", p["select_fg"])
    root.option_add("*TCombobox*Listbox.font", (font_family, 10))
    return p
