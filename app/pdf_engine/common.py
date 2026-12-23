"""Shared utilities: validation, safe paths, range parsing, Arabic text & rendering."""

from __future__ import annotations

import html
import io
import os
from pathlib import Path
import threading
import unicodedata
from typing import Callable

from PIL import Image
import pymupdf

from app.pdf_engine import (
    CorruptedPDFError,
    EmptyInputError,
    FileNotFoundPDFError,
    InvalidPageRangeError,
    OperationCancelledError,
    PasswordRequiredError,
    PermissionDeniedError,
)
from app.resources import get_fonts_dir

ProgressCallback = Callable[[float, str], None] | None
CancelEvent = threading.Event | None


def check_cancelled(cancel_event: CancelEvent) -> None:
    """Raise OperationCancelledError if the caller signaled cancellation."""
    if cancel_event is not None and cancel_event.is_set():
        raise OperationCancelledError("Operation cancelled by user.")


def cleanup_partial_file(path: Path | None) -> None:
    """Remove an incomplete output file safely after error or cancellation."""
    if path is None:
        return
    try:
        if path.is_file():
            path.unlink()
    except OSError:
        pass


def format_file_size(num_bytes: int) -> str:
    """Format byte counts cleanly for display."""
    size = float(max(0, num_bytes))
    for unit in ("B", "KB", "MB", "GB"):
        if size < 1024.0 or unit == "GB":
            if unit == "B":
                return f"{int(size)} {unit}"
            return f"{size:.2f} {unit}"
        size /= 1024.0
    return f"{size:.2f} GB"


def hex_to_rgb(color_hex: str) -> tuple[int, int, int]:
    """Convert #RRGGBB hex string into an (R, G, B) tuple in 0..255."""
    cleaned = color_hex.strip().lstrip("#")
    if len(cleaned) == 3:
        cleaned = "".join(c * 2 for c in cleaned)
    if len(cleaned) != 6:
        return (11, 29, 58)
    try:
        return (int(cleaned[0:2], 16), int(cleaned[2:4], 16), int(cleaned[4:6], 16))
    except ValueError:
        return (11, 29, 58)


def validate_pdf(path: str | Path, allow_encrypted: bool = False) -> Path:
    """Preflight-validate a PDF file with PyMuPDF before any operation.

    Raises typed exceptions for missing, corrupted, or password-protected PDFs.
    """
    if not path:
        raise EmptyInputError("No PDF file path provided.")
    pdf_path = Path(path)
    if not pdf_path.is_file():
        raise FileNotFoundPDFError(str(pdf_path))

    try:
        size = pdf_path.stat().st_size
    except PermissionError as exc:
        raise PermissionDeniedError(str(pdf_path)) from exc
    except OSError as exc:
        raise CorruptedPDFError(f"{pdf_path.name}: {exc}") from exc

    if size == 0:
        raise CorruptedPDFError(f"{pdf_path.name} (0 bytes)")

    doc: pymupdf.Document | None = None
    try:
        doc = pymupdf.open(str(pdf_path))
        if not doc.is_pdf:
            raise CorruptedPDFError(pdf_path.name)
        if doc.needs_pass and not allow_encrypted:
            raise PasswordRequiredError(pdf_path.name, path=str(pdf_path))
        if not doc.needs_pass and doc.page_count == 0:
            raise CorruptedPDFError(f"{pdf_path.name} (0 pages)")
    except (PasswordRequiredError, CorruptedPDFError, FileNotFoundPDFError, PermissionDeniedError):
        raise
    except PermissionError as exc:
        raise PermissionDeniedError(str(pdf_path)) from exc
    except Exception as exc:
        raise CorruptedPDFError(f"{pdf_path.name}: {exc}") from exc
    finally:
        if doc is not None:
            doc.close()

    return pdf_path


def get_page_count(path: str | Path, allow_encrypted: bool = False) -> int:
    """Return page count of a PDF (0 if encrypted and allow_encrypted=True)."""
    pdf_path = validate_pdf(path, allow_encrypted=allow_encrypted)
    doc = pymupdf.open(str(pdf_path))
    try:
        if doc.needs_pass:
            return 0
        return doc.page_count
    finally:
        doc.close()


def _sanitize_stem(stem: str) -> str:
    """Strip characters invalid in Windows filenames while keeping Unicode/Arabic."""
    forbidden = '<>:"/\\|?*'
    cleaned = "".join("_" if ch in forbidden else ch for ch in stem).strip(" .")
    return cleaned or "output"


def safe_output_path(
    source_path: str | Path,
    suffix: str,
    output_dir: str | Path | None = None,
    ext: str = ".pdf",
    forbidden_paths: set[Path] | None = None,
) -> Path:
    """Compute a unique output file path that never overwrites the source or existing files."""
    src = Path(source_path).resolve()
    target_dir = Path(output_dir).resolve() if output_dir else src.parent
    try:
        target_dir.mkdir(parents=True, exist_ok=True)
    except PermissionError as exc:
        raise PermissionDeniedError(str(target_dir)) from exc
    except OSError as exc:
        raise PermissionDeniedError(f"{target_dir}: {exc}") from exc

    norm_ext = ext if ext.startswith(".") else f".{ext}"
    stem = _sanitize_stem(src.stem)
    blocked = {src}
    if forbidden_paths:
        blocked.update(p.resolve() for p in forbidden_paths)

    candidate = target_dir / f"{stem}{suffix}{norm_ext}"
    counter = 1
    while candidate.resolve() in blocked or candidate.exists():
        candidate = target_dir / f"{stem}{suffix}_{counter}{norm_ext}"
        counter += 1
    return candidate


def safe_output_dir(
    source_path: str | Path,
    suffix: str,
    output_dir: str | Path | None = None,
) -> Path:
    """Compute a unique output directory path for multi-file extractions."""
    src = Path(source_path).resolve()
    base_dir = Path(output_dir).resolve() if output_dir else src.parent
    try:
        base_dir.mkdir(parents=True, exist_ok=True)
    except PermissionError as exc:
        raise PermissionDeniedError(str(base_dir)) from exc

    stem = _sanitize_stem(src.stem)
    candidate = base_dir / f"{stem}{suffix}"
    counter = 1
    while candidate.exists() and any(candidate.iterdir()):
        candidate = base_dir / f"{stem}{suffix}_{counter}"
        counter += 1
    try:
        candidate.mkdir(parents=True, exist_ok=True)
    except PermissionError as exc:
        raise PermissionDeniedError(str(candidate)) from exc
    return candidate


def parse_page_ranges(range_str: str, total_pages: int) -> list[list[int]]:
    """Parse 1-based range string like '1-3, 5, 7-9' into 0-based page groups."""
    if total_pages <= 0:
        raise InvalidPageRangeError("Document has no pages.")
    raw = (range_str or "").strip()
    if not raw:
        raise InvalidPageRangeError("Range string is empty.")

    # Support Arabic comma '،' and en-dash/em-dash
    normalized = raw.replace("،", ",").replace("–", "-").replace("—", "-")
    groups: list[list[int]] = []

    for token in normalized.split(","):
        part = token.strip()
        if not part:
            continue
        if "-" in part:
            pieces = part.split("-")
            if len(pieces) != 2 or not pieces[0].strip() or not pieces[1].strip():
                raise InvalidPageRangeError(part)
            try:
                start = int(pieces[0].strip())
                end = int(pieces[1].strip())
            except ValueError as exc:
                raise InvalidPageRangeError(part) from exc
            if start < 1 or end < 1 or start > total_pages or end > total_pages or start > end:
                raise InvalidPageRangeError(f"{part} (1..{total_pages})")
            groups.append(list(range(start - 1, end)))
        else:
            try:
                page_num = int(part)
            except ValueError as exc:
                raise InvalidPageRangeError(part) from exc
            if page_num < 1 or page_num > total_pages:
                raise InvalidPageRangeError(f"{part} (1..{total_pages})")
            groups.append([page_num - 1])

    if not groups:
        raise InvalidPageRangeError(raw)
    return groups


def parse_page_selection(range_str: str, total_pages: int) -> list[int]:
    """Flatten 1-based range string into unique sorted-by-appearance 0-based indices."""
    groups = parse_page_ranges(range_str, total_pages)
    seen: set[int] = set()
    indices: list[int] = []
    for grp in groups:
        for idx in grp:
            if idx not in seen:
                seen.add(idx)
                indices.append(idx)
    return indices


def normalize_arabic_text(text: str) -> str:
    """Normalize Arabic Presentation Forms to standard UTF-8 letters safely."""
    if not text:
        return ""
    out_chars: list[str] = []
    for ch in text:
        code = ord(ch)
        if (0xFB50 <= code <= 0xFDFF) or (0xFE70 <= code <= 0xFEFF):
            out_chars.append(unicodedata.normalize("NFKC", ch))
        else:
            out_chars.append(ch)
    return "".join(out_chars)


def contains_arabic(text: str) -> bool:
    """Return True if string contains any Arabic script characters."""
    for ch in text:
        code = ord(ch)
        if (
            (0x0600 <= code <= 0x06FF)
            or (0x0750 <= code <= 0x077F)
            or (0x08A0 <= code <= 0x08FF)
            or (0xFB50 <= code <= 0xFDFF)
            or (0xFE70 <= code <= 0xFEFF)
        ):
            return True
    return False


def render_page_image(
    pdf_path: str | Path,
    page_index: int = 0,
    max_width: int = 260,
    max_height: int = 340,
    rotation_delta: int = 0,
) -> Image.Image:
    """Render a PDF page to a PIL Image fitted within (max_width, max_height)."""
    validated = validate_pdf(pdf_path)
    doc = pymupdf.open(str(validated))
    try:
        idx = max(0, min(page_index, doc.page_count - 1))
        page = doc[idx]
        rect = page.rect
        if rect.width <= 0 or rect.height <= 0:
            return Image.new("RGB", (max_width, max_height), "white")
        scale = min(max_width / rect.width, max_height / rect.height)
        scale = max(0.05, min(scale, 4.0))
        pix = page.get_pixmap(matrix=pymupdf.Matrix(scale, scale), alpha=False)
        img = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
        if rotation_delta % 360 != 0:
            img = img.rotate(-rotation_delta, expand=True)
            img.thumbnail((max_width, max_height), Image.Resampling.LANCZOS)
        return img
    finally:
        doc.close()


def render_arabic_text_to_png(
    text: str,
    font_size: int = 48,
    color_rgb: tuple[int, int, int] = (11, 29, 58),
    opacity: float = 0.25,
    angle: float = 0.0,
    bold: bool = True,
) -> bytes:
    """Render RTL Arabic or LTR English text via PyMuPDF HarfBuzz into a transparent PNG."""
    content = text.strip()
    if not content:
        raise EmptyInputError("Watermark or signature text is empty.")

    fonts_dir = get_fonts_dir()
    font_file = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
    archive = pymupdf.Archive(str(fonts_dir))

    direction = "rtl" if contains_arabic(content) else "ltr"
    escaped = html.escape(content).replace("\n", "<br/>")
    r, g, b = color_rgb
    weight = "bold" if bold else "normal"

    # Estimate generous scratch canvas so text never clips before tight cropping
    render_pt = max(12, int(font_size * 2))
    lines = content.split("\n")
    longest = max(len(line) for line in lines)
    canvas_w = max(800, int(longest * render_pt * 1.15) + 200)
    canvas_h = max(300, int(len(lines) * render_pt * 2.2) + 200)

    css = f"""
    @font-face {{
        font-family: "AppArabic";
        src: url("{font_file}");
        font-weight: {weight};
    }}
    body {{
        margin: 0;
        padding: 40px;
        background: transparent;
    }}
    .txt {{
        font-family: "AppArabic", sans-serif;
        font-size: {render_pt}px;
        font-weight: {weight};
        color: rgb({r}, {g}, {b});
        text-align: center;
        direction: {direction};
        line-height: 1.35;
    }}
    """
    markup = f'<div class="txt" dir="{direction}">{escaped}</div>'

    doc = pymupdf.open()
    try:
        page = doc.new_page(width=canvas_w, height=canvas_h)
        rect = pymupdf.Rect(10, 10, canvas_w - 10, canvas_h - 10)
        page.insert_htmlbox(rect, markup, css=css, archive=archive)
        pix = page.get_pixmap(matrix=pymupdf.Matrix(1, 1), alpha=True)
        img = Image.frombytes("RGBA", (pix.width, pix.height), pix.samples)
    finally:
        doc.close()

    bbox = img.getbbox()
    if bbox:
        pad = 8
        crop_box = (
            max(0, bbox[0] - pad),
            max(0, bbox[1] - pad),
            min(img.width, bbox[2] + pad),
            min(img.height, bbox[3] + pad),
        )
        img = img.crop(crop_box)

    if angle % 360 != 0:
        img = img.rotate(angle, resample=Image.Resampling.BICUBIC, expand=True)

    clamped_opacity = max(0.05, min(1.0, float(opacity)))
    if clamped_opacity < 0.999:
        alpha = img.getchannel("A")
        alpha = alpha.point(lambda a: int(round(a * clamped_opacity)))
        img.putalpha(alpha)

    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def get_arabic_html_css(font_size: int = 11, color_hex: str = "#0B1D3A", bold: bool = False) -> tuple[pymupdf.Archive, str]:
    """Return a PyMuPDF Archive pointing at bundled fonts plus matching CSS."""
    fonts_dir = get_fonts_dir()
    font_file = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
    weight = "bold" if bold else "normal"
    archive = pymupdf.Archive(str(fonts_dir))
    css = f"""
    @font-face {{
        font-family: "AppArabic";
        src: url("{font_file}");
        font-weight: {weight};
    }}
    body {{ margin: 0; padding: 0; }}
    .ar {{
        font-family: "AppArabic", sans-serif;
        font-size: {font_size}pt;
        font-weight: {weight};
        color: {color_hex};
        line-height: 1.3;
    }}
    """
    return archive, css


def open_in_file_manager(path: str | Path) -> None:
    """Open a file or folder in the native OS file manager."""
    target = Path(path)
    folder = target if target.is_dir() else target.parent
    if os.name == "nt":
        os.startfile(str(folder))  # type: ignore[attr-defined]
    else:
        import subprocess
        subprocess.Popen(["xdg-open", str(folder)])
