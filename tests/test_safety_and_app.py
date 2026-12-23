"""Tests for safety guarantees, offline purity, i18n parity, config, and headless GUI."""

from __future__ import annotations

import ast
import hashlib
from pathlib import Path
import threading

import pytest

from app import APP_NAME, APP_VERSION
from app.config import AppSettings, load_settings, save_settings
from app.i18n import STRINGS, Translator
from app.pdf_engine import (
    CorruptedPDFError,
    OperationCancelledError,
    PasswordRequiredError,
    merge_pdfs,
    rotate_pages,
    safe_output_path,
)
from app.tools import TOOL_CLASSES

PROJECT_ROOT = Path(__file__).resolve().parent.parent


def test_never_overwrites_original_and_increments(english_pdf: Path) -> None:
    before_hash = hashlib.sha256(english_pdf.read_bytes()).hexdigest()
    first = safe_output_path(english_pdf, suffix="_rotated_90")
    first.write_bytes(b"placeholder")
    second = safe_output_path(english_pdf, suffix="_rotated_90")
    assert first != english_pdf
    assert second != english_pdf
    assert second != first
    assert hashlib.sha256(english_pdf.read_bytes()).hexdigest() == before_hash


def test_friendly_arabic_and_english_errors(corrupted_pdf: Path, encrypted_pdf: Path, tmp_path: Path) -> None:
    tr_ar = Translator("ar")
    tr_en = Translator("en")

    with pytest.raises(CorruptedPDFError) as exc_bad:
        rotate_pages(corrupted_pdf, 90, output_dir=tmp_path)
    msg_ar, fix_ar = tr_ar.format_friendly_error(exc_bad.value)
    assert "تالف" in msg_ar and len(fix_ar) > 5

    with pytest.raises(PasswordRequiredError) as exc_pw:
        merge_pdfs([encrypted_pdf, encrypted_pdf], output_dir=tmp_path)
    msg_ar2, fix_ar2 = tr_ar.format_friendly_error(exc_pw.value)
    msg_en2, fix_en2 = tr_en.format_friendly_error(exc_pw.value)
    assert "كلمة مرور" in msg_ar2 and len(fix_ar2) > 5
    assert "password" in msg_en2.lower() and len(fix_en2) > 5


def test_cancellation_stops_cleanly(english_pdf: Path, tmp_path: Path) -> None:
    cancel = threading.Event()
    cancel.set()
    with pytest.raises(OperationCancelledError):
        rotate_pages(english_pdf, 90, output_dir=tmp_path, cancel_event=cancel)
    assert list(tmp_path.glob("*_rotated_90.pdf")) == []


def test_zero_network_imports_across_codebase() -> None:
    banned_roots = {
        "urllib",
        "requests",
        "http",
        "socket",
        "httpx",
        "aiohttp",
        "ftplib",
        "smtplib",
        "ssl",
        "websockets",
    }
    py_files = list((PROJECT_ROOT / "app").rglob("*.py")) + [PROJECT_ROOT / "main.py"]
    violations: list[str] = []
    for fpath in py_files:
        tree = ast.parse(fpath.read_text(encoding="utf-8"), filename=str(fpath))
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    root = alias.name.split(".")[0]
                    if root in banned_roots:
                        violations.append(f"{fpath.name}: import {alias.name}")
            elif isinstance(node, ast.ImportFrom) and node.module:
                root = node.module.split(".")[0]
                if root in banned_roots:
                    violations.append(f"{fpath.name}: from {node.module} import ...")
    assert violations == [], f"Unexpected network imports found: {violations}"


def test_i18n_key_parity() -> None:
    ar_keys = set(STRINGS["ar"].keys())
    en_keys = set(STRINGS["en"].keys())
    assert ar_keys == en_keys, f"Key mismatch: ar-en={ar_keys - en_keys}, en-ar={en_keys - ar_keys}"


def test_settings_persistence_round_trip(tmp_path: Path, english_pdf: Path) -> None:
    cfg = tmp_path / "settings.json"
    s = AppSettings(language="en", theme="dark", default_output_dir=str(tmp_path))
    s.add_recent_file(english_pdf)
    s.add_recent_file(english_pdf)  # deduplicated
    save_settings(s, cfg)

    loaded = load_settings(cfg)
    assert loaded.language == "en"
    assert loaded.theme == "dark"
    assert loaded.default_output_dir == str(tmp_path)
    assert len(loaded.recent_files) == 1
    assert loaded.get_existing_recent_files() == [str(english_pdf.resolve())]


def test_gui_smoke_all_screens(tmp_path: Path, english_pdf: Path) -> None:
    from app.ui.main_window import MainWindow

    cfg = tmp_path / "ui_settings.json"
    win = MainWindow(settings_path=cfg)
    try:
        win.root.update_idletasks()
        assert APP_NAME in win.root.title()
        assert len(TOOL_CLASSES) == 15

        # Toggle language & theme live
        win.toggle_language()
        win.root.update_idletasks()
        assert win.settings.language == "en"
        win.toggle_theme()
        win.root.update_idletasks()
        assert win.settings.theme == "dark"
        win.toggle_language()
        win.toggle_theme()
        win.root.update_idletasks()

        # Navigate every single tool screen
        for cls in TOOL_CLASSES:
            win.open_tool(cls.tool_id)
            win.root.update_idletasks()

        # Open Settings and About dialog
        win.show_settings()
        win.root.update_idletasks()
        about = win.show_about()
        win.root.update_idletasks()
        assert APP_VERSION in win.translator.t("about_version", version=APP_VERSION)
        assert "100%" in about.privacy_text
        about.destroy()
    finally:
        win.root.destroy()
