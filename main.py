"""Entry point for Moafi_PDF_Writer desktop application."""

from __future__ import annotations

import json
from pathlib import Path
import sys
import tempfile

from app import APP_NAME, APP_VERSION


def _enable_windows_dpi_awareness() -> None:
    if sys.platform != "win32":
        return
    try:
        import ctypes
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except Exception:
        try:
            import ctypes
            ctypes.windll.user32.SetProcessDPIAware()
        except Exception:
            pass


def _run_smoke_test(output_json_path: str) -> int:
    """Headless self-check used to verify the standalone frozen executable offline."""
    import html
    import pymupdf
    from app.pdf_engine import (
        compress_pdf,
        extract_text,
        merge_pdfs,
        protect_pdf,
        unlock_pdf,
    )
    from app.resources import get_arabic_font_path, get_fonts_dir
    from app.tools import TOOL_CLASSES
    from app.ui.main_window import MainWindow

    result: dict[str, object] = {
        "app_name": APP_NAME,
        "app_version": APP_VERSION,
        "frozen": bool(getattr(sys, "frozen", False)),
        "tool_count": len(TOOL_CLASSES),
        "font_exists": get_arabic_font_path().is_file(),
    }

    with tempfile.TemporaryDirectory(prefix="moafi_smoke_") as tmpdir:
        tmp = Path(tmpdir)
        archive = pymupdf.Archive(str(get_fonts_dir()))
        css = (
            '@font-face { font-family: "AppAr"; src: url("DejaVuSans.ttf"); } '
            'body { font-family: "AppAr", sans-serif; font-size: 16pt; direction: rtl; }'
        )
        arabic_sample = "مرحباً بكم في برنامج Moafi_PDF_Writer"
        pdf1 = tmp / "doc1.pdf"
        d1 = pymupdf.open()
        p1 = d1.new_page()
        p1.insert_htmlbox(pymupdf.Rect(40, 40, 550, 200), html.escape(arabic_sample), css=css, archive=archive)
        d1.save(str(pdf1))
        d1.close()

        pdf2 = tmp / "doc2.pdf"
        d2 = pymupdf.open()
        p2 = d2.new_page()
        p2.insert_text((72, 72), "Page Two")
        d2.save(str(pdf2))
        d2.close()

        merged = merge_pdfs([pdf1, pdf2], output_dir=tmp)
        txt_path, extracted = extract_text(pdf1, output_dir=tmp)
        protected = protect_pdf(merged, user_password="secret", owner_password="owner", output_dir=tmp)
        unlocked = unlock_pdf(protected, password="secret", output_dir=tmp)
        comp = compress_pdf(unlocked, quality="low", output_dir=tmp)

        with pymupdf.open(str(merged)) as dm:
            merged_pages = dm.page_count
        with pymupdf.open(str(protected)) as dp:
            is_locked = bool(dp.needs_pass)
        with pymupdf.open(str(unlocked)) as du:
            unlocked_pages = du.page_count

        win = MainWindow(settings_path=tmp / "settings.json")
        win.root.update_idletasks()
        window_title = win.root.title()
        about = win.show_about()
        about_privacy = about.privacy_text
        about.destroy()
        win.root.destroy()

        result.update(
            {
                "window_title": window_title,
                "about_mentions_local": "100%" in about_privacy,
                "merged_pages": merged_pages,
                "arabic_extracted": "مرحباً" in extracted and txt_path.is_file(),
                "protected_locked": is_locked,
                "unlocked_pages": unlocked_pages,
                "compressed_exists": comp.output_path.is_file(),
                "status": "ok",
            }
        )

    out_path = Path(output_json_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    return 0


def main() -> int:
    _enable_windows_dpi_awareness()
    args = sys.argv[1:]
    if len(args) >= 2 and args[0] == "--smoke-test":
        return _run_smoke_test(args[1])

    from app.ui.main_window import MainWindow

    app = MainWindow(initial_files=args if args else None)
    app.run()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
