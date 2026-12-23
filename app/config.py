"""Persistent user settings and recent files management."""

from __future__ import annotations

from dataclasses import dataclass, field, asdict
import json
import os
from pathlib import Path
import sys

from app import APP_NAME

MAX_RECENT_FILES = 15


def get_config_dir() -> Path:
    """Return platform-appropriate per-user configuration directory."""
    if sys.platform == "win32":
        appdata = os.environ.get("APPDATA")
        base = Path(appdata) if appdata else Path.home() / "AppData" / "Roaming"
    else:
        xdg = os.environ.get("XDG_CONFIG_HOME")
        base = Path(xdg) if xdg else Path.home() / ".config"
    return base / APP_NAME


def get_settings_path() -> Path:
    """Return the path to settings.json."""
    return get_config_dir() / "settings.json"


@dataclass
class AppSettings:
    """Serializable application preferences."""

    language: str = "ar"
    theme: str = "light"
    default_output_dir: str = ""
    recent_files: list[str] = field(default_factory=list)

    def normalize(self) -> None:
        """Ensure setting values remain valid."""
        if self.language not in ("ar", "en"):
            self.language = "ar"
        if self.theme not in ("light", "dark"):
            self.theme = "light"
        if not isinstance(self.default_output_dir, str):
            self.default_output_dir = ""
        if not isinstance(self.recent_files, list):
            self.recent_files = []
        cleaned: list[str] = []
        seen: set[str] = set()
        for item in self.recent_files:
            if not isinstance(item, str) or not item.strip():
                continue
            key = os.path.normcase(os.path.normpath(item))
            if key in seen:
                continue
            seen.add(key)
            cleaned.append(item)
        self.recent_files = cleaned[:MAX_RECENT_FILES]

    def get_existing_recent_files(self) -> list[str]:
        """Return recent file entries that currently exist on disk."""
        result: list[str] = []
        for entry in self.recent_files:
            try:
                if Path(entry).exists():
                    result.append(entry)
            except OSError:
                continue
        return result

    def add_recent_file(self, path: str | Path) -> None:
        """Insert a file path at the front of the recent files list."""
        resolved = str(Path(path).resolve()) if path else ""
        if not resolved:
            return
        norm_new = os.path.normcase(os.path.normpath(resolved))
        filtered = [
            p for p in self.recent_files
            if os.path.normcase(os.path.normpath(p)) != norm_new
        ]
        self.recent_files = [resolved] + filtered[: MAX_RECENT_FILES - 1]

    def clear_recent_files(self) -> None:
        """Clear the recent files history."""
        self.recent_files = []


def load_settings(settings_path: Path | None = None) -> AppSettings:
    """Load settings from JSON; fall back cleanly to defaults if missing or corrupt."""
    path = settings_path or get_settings_path()
    try:
        if path.is_file():
            data = json.loads(path.read_text(encoding="utf-8"))
            if isinstance(data, dict):
                settings = AppSettings(
                    language=data.get("language", "ar"),
                    theme=data.get("theme", "light"),
                    default_output_dir=data.get("default_output_dir", ""),
                    recent_files=data.get("recent_files", []),
                )
                settings.normalize()
                return settings
    except (OSError, json.JSONDecodeError, TypeError, ValueError):
        pass
    return AppSettings()


def save_settings(settings: AppSettings, settings_path: Path | None = None) -> Path:
    """Persist settings safely to JSON."""
    settings.normalize()
    path = settings_path or get_settings_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = path.with_suffix(".json.tmp")
    tmp_path.write_text(
        json.dumps(asdict(settings), ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    tmp_path.replace(path)
    return path
