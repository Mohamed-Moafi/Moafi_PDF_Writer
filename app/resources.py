"""Resource path resolution supporting both source runs and PyInstaller frozen executables."""

from pathlib import Path
import sys


def get_base_dir() -> Path:
    """Return the runtime root directory (sys._MEIPASS when frozen)."""
    meipass = getattr(sys, "_MEIPASS", None)
    if meipass:
        return Path(meipass)
    return Path(__file__).resolve().parent.parent


def resource_path(relative_path: str) -> Path:
    """Resolve a path relative to the application root or frozen bundle."""
    return get_base_dir() / relative_path


def get_assets_dir() -> Path:
    """Return the assets directory path."""
    return resource_path("assets")


def get_fonts_dir() -> Path:
    """Return the bundled fonts directory path."""
    return resource_path("assets/fonts")


def get_arabic_font_path(bold: bool = False) -> Path:
    """Return the path to the bundled Arabic-capable DejaVu Sans font."""
    filename = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
    return get_fonts_dir() / filename


def get_icon_path() -> Path:
    """Return the path to the Windows .ico application icon."""
    return resource_path("assets/icon.ico")


def get_icon_png_path() -> Path:
    """Return the path to the 64x64 PNG application icon."""
    return resource_path("assets/icon_64.png")
