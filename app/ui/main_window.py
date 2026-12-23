"""Main application window shell hosting header navigation, screens, and global DnD."""

from __future__ import annotations

from pathlib import Path
import sys
import tkinter as tk
from typing import Any

from app import APP_NAME
from app.config import AppSettings, load_settings, save_settings
from app.dnd import attach_file_drop
from app.i18n import Translator
from app.resources import get_icon_path, get_icon_png_path
from app.theme import apply_ttk_theme, get_palette, ui_font
from app.tools import TOOL_MAP
from app.ui.about_dialog import AboutDialog
from app.ui.home_screen import HomeScreen
from app.ui.settings_screen import SettingsScreen
from app.ui.widgets import make_button, show_friendly_error


class MainWindow:
    """Root desktop application controller for Moafi_PDF_Writer."""

    def __init__(self, initial_files: list[str] | None = None, settings_path: Path | None = None) -> None:
        self._settings_path = settings_path
        self.settings: AppSettings = load_settings(settings_path)
        self.translator = Translator(self.settings.language)
        self.palette = get_palette(self.settings.theme)

        self.root = tk.Tk()
        self.root.title(self.translator.t("app_title"))
        self.root.geometry("1180x780")
        self.root.minsize(920, 620)
        self.root.configure(bg=self.palette["bg"])
        self._icon_photo: tk.PhotoImage | None = None
        self._set_window_icon()

        apply_ttk_theme(self.root, self.settings.theme)
        self.root.report_callback_exception = self._on_tk_exception

        self._header_frame: tk.Frame | None = None
        self._content_frame: tk.Frame | None = None
        self._active_screen: tk.Widget | None = None
        self._current_view: str = "home"
        self._current_tool_id: str | None = None

        self._build_shell()
        attach_file_drop(self.root, self._handle_dropped_files)

        if initial_files:
            valid = [str(Path(p)) for p in initial_files if Path(p).exists()]
            if valid:
                self.root.after(150, lambda: self._handle_dropped_files(valid))

    def _set_window_icon(self) -> None:
        if sys.platform == "win32":
            ico = get_icon_path()
            if ico.is_file():
                try:
                    self.root.iconbitmap(default=str(ico))
                except tk.TclError:
                    pass
        png = get_icon_png_path()
        if png.is_file():
            try:
                self._icon_photo = tk.PhotoImage(file=str(png))
                self.root.iconphoto(True, self._icon_photo)
            except tk.TclError:
                pass

    def _build_shell(self) -> None:
        self.palette = apply_ttk_theme(self.root, self.settings.theme)
        self.translator.set_language(self.settings.language)
        self.root.title(self.translator.t("app_title"))
        self.root.configure(bg=self.palette["bg"])

        if self._header_frame is not None:
            self._header_frame.destroy()
        if self._content_frame is not None:
            self._content_frame.destroy()

        # Top Navy header bar
        header = tk.Frame(self.root, bg=self.palette["header_bg"], padx=18, pady=10)
        header.pack(fill="x")
        self._header_frame = header

        # Brand block
        brand = tk.Frame(header, bg=self.palette["header_bg"], cursor="hand2")
        brand.pack(side=self.translator.side_start())
        brand_title = tk.Label(
            brand,
            text=APP_NAME,
            bg=self.palette["header_bg"],
            fg=self.palette["gold"],
            font=ui_font(15, "bold"),
        )
        brand_title.pack(side=self.translator.side_start())

        offline_pill = tk.Label(
            brand,
            text=self.translator.t("offline_badge"),
            bg="#15325E",
            fg="#E6C65C",
            font=ui_font(8, "bold"),
            padx=8,
            pady=3,
        )
        offline_pill.pack(side=self.translator.side_start(), padx=10)

        for w in (brand, brand_title, offline_pill):
            w.bind("<Button-1>", lambda _e: self.show_home())

        # Right/Left action buttons
        actions = tk.Frame(header, bg=self.palette["header_bg"])
        actions.pack(side=self.translator.side_end())

        make_button(actions, self.translator.t("nav_about"), self.show_about, self.palette, variant="header", size=9, padx=10, pady=5).pack(side=self.translator.side_end(), padx=3)
        make_button(actions, self.translator.t("nav_settings"), self.show_settings, self.palette, variant="header", size=9, padx=10, pady=5).pack(side=self.translator.side_end(), padx=3)
        theme_key = "nav_theme_light" if self.settings.theme == "dark" else "nav_theme_dark"
        make_button(actions, self.translator.t(theme_key), self.toggle_theme, self.palette, variant="header", size=9, padx=10, pady=5).pack(side=self.translator.side_end(), padx=3)
        make_button(actions, self.translator.t("nav_lang_toggle"), self.toggle_language, self.palette, variant="gold", size=9, padx=12, pady=5).pack(side=self.translator.side_end(), padx=5)

        # Gold accent bar
        tk.Frame(self.root, bg=self.palette["gold"], height=3).pack(fill="x")

        self._content_frame = tk.Frame(self.root, bg=self.palette["bg"])
        self._content_frame.pack(fill="both", expand=True)

        if self._current_view == "tool" and self._current_tool_id:
            self.open_tool(self._current_tool_id)
        elif self._current_view == "settings":
            self.show_settings()
        else:
            self.show_home()

    def _clear_screen(self) -> None:
        if self._active_screen is not None:
            self._active_screen.destroy()
            self._active_screen = None

    def show_home(self) -> None:
        self._current_view = "home"
        self._current_tool_id = None
        self._clear_screen()
        assert self._content_frame is not None
        screen = HomeScreen(self._content_frame, self)
        screen.pack(fill="both", expand=True)
        self._active_screen = screen

    def open_tool(self, tool_id: str, initial_files: list[str] | None = None) -> None:
        tool_cls = TOOL_MAP.get(tool_id)
        if tool_cls is None:
            self.show_home()
            return
        self._current_view = "tool"
        self._current_tool_id = tool_id
        self._clear_screen()
        assert self._content_frame is not None
        screen = tool_cls(self._content_frame, self, initial_files=initial_files)
        screen.pack(fill="both", expand=True)
        self._active_screen = screen

    def show_settings(self) -> None:
        self._current_view = "settings"
        self._current_tool_id = None
        self._clear_screen()
        assert self._content_frame is not None
        screen = SettingsScreen(self._content_frame, self)
        screen.pack(fill="both", expand=True)
        self._active_screen = screen

    def show_about(self) -> AboutDialog:
        return AboutDialog(self.root, self.palette, self.translator)

    def toggle_language(self) -> None:
        self.settings.language = "en" if self.settings.language == "ar" else "ar"
        self.persist_settings()
        self._build_shell()

    def toggle_theme(self) -> None:
        self.settings.theme = "dark" if self.settings.theme == "light" else "light"
        self.persist_settings()
        self._build_shell()

    def apply_settings(self, *, language: str, theme: str, default_output_dir: str) -> None:
        self.settings.language = language
        self.settings.theme = theme
        self.settings.default_output_dir = default_output_dir
        self.persist_settings()
        self._build_shell()

    def persist_settings(self) -> None:
        try:
            save_settings(self.settings, self._settings_path)
        except OSError:
            pass

    def record_recent(self, path: str) -> None:
        self.settings.add_recent_file(path)
        self.persist_settings()

    def clear_recent(self) -> None:
        self.settings.clear_recent_files()
        self.persist_settings()
        if self._current_view == "home":
            self.show_home()

    def _handle_dropped_files(self, paths: list[str]) -> None:
        if self._active_screen is not None and hasattr(self._active_screen, "on_files_dropped"):
            self._active_screen.on_files_dropped(paths)  # type: ignore[attr-defined]

    def _on_tk_exception(self, _exc_type: Any, exc_value: BaseException, _tb: Any) -> None:
        show_friendly_error(self.root, exc_value, self.translator)

    def run(self) -> None:
        self.root.mainloop()
