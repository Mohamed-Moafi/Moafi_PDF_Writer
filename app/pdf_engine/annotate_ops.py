"""Annotation PDF operations: page numbers, watermarks, and signatures."""

from __future__ import annotations

from datetime import date
import html
import io
from pathlib import Path

from PIL import Image, ImageOps
import pymupdf

from app.pdf_engine import (
    EmptyInputError,
    FileNotFoundPDFError,
    InvalidPageRangeError,
    PermissionDeniedError,
)
from app.pdf_engine.common import (
    CancelEvent,
    ProgressCallback,
    check_cancelled,
    cleanup_partial_file,
    contains_arabic,
    get_arabic_html_css,
    hex_to_rgb,
    render_arabic_text_to_png,
    safe_output_path,
    validate_pdf,
)


def _format_page_number(num: int, total: int, fmt: str) -> tuple[str, str]:
    """Return (formatted_text, html_dir)."""
    if fmt == "page_of_ar":
        return f"صفحة {num} من {total}", "rtl"
    if fmt == "page_of_en":
        return f"Page {num} of {total}", "ltr"
    if fmt == "slash":
        return f"{num} / {total}", "ltr"
    if fmt == "dash":
        return f"- {num} -", "ltr"
    return f"{num}", "ltr"


def add_page_numbers(
    pdf_path: str | Path,
    position: str = "bottom_center",
    fmt: str = "page_of_ar",
    start_number: int = 1,
    font_size: int = 11,
    color_hex: str = "#0B1D3A",
    margin: int = 24,
    output_dir: str | Path | None = None,
    progress_cb: ProgressCallback = None,
    cancel_event: CancelEvent = None,
) -> Path:
    """Stamp searchable Arabic or English page numbers onto every page."""
    src = validate_pdf(pdf_path)
    dest = safe_output_path(src, suffix="_numbered", output_dir=output_dir)
    archive, css = get_arabic_html_css(font_size=max(6, int(font_size)), color_hex=color_hex, bold=False)

    doc = pymupdf.open(str(src))
    try:
        total_pages = doc.page_count
        end_display = start_number + total_pages - 1
        box_h = max(24, int(font_size * 2.2))

        for i in range(total_pages):
            check_cancelled(cancel_event)
            page = doc[i]
            rect = page.rect
            label, direction = _format_page_number(start_number + i, end_display, fmt)

            if "top" in position:
                y0 = max(4.0, float(margin) * 0.5)
                y1 = y0 + box_h
            else:
                y1 = max(box_h + 4.0, rect.height - float(margin) * 0.5)
                y0 = y1 - box_h

            if "left" in position:
                align = "left"
            elif "right" in position:
                align = "right"
            else:
                align = "center"

            box_rect = pymupdf.Rect(float(margin), y0, max(float(margin) + 60.0, rect.width - float(margin)), y1)
            markup = (
                f'<div class="ar" dir="{direction}" style="text-align:{align}; direction:{direction};">'
                f"{html.escape(label)}</div>"
            )
            page.insert_htmlbox(box_rect, markup, css=css, archive=archive)

            if progress_cb:
                progress_cb(((i + 1) / total_pages) * 90.0, f"{i + 1}/{total_pages}")

        check_cancelled(cancel_event)
        doc.save(str(dest), deflate=True)
        if progress_cb:
            progress_cb(100.0, dest.name)
        return dest
    except PermissionError as exc:
        cleanup_partial_file(dest)
        raise PermissionDeniedError(str(dest)) from exc
    except Exception:
        cleanup_partial_file(dest)
        raise
    finally:
        doc.close()


def _place_watermark_on_page(
    page: pymupdf.Page,
    img_bytes: bytes,
    img_w: int,
    img_h: int,
    scale: float,
    tiled: bool,
) -> None:
    rect = page.rect
    if img_w <= 0 or img_h <= 0 or rect.width <= 0 or rect.height <= 0:
        return
    aspect = img_h / float(img_w)
    target_w = max(36.0, rect.width * max(0.08, min(0.95, scale)))
    target_h = target_w * aspect
    if target_h > rect.height * 0.85:
        target_h = rect.height * 0.85
        target_w = target_h / aspect

    if not tiled:
        x0 = (rect.width - target_w) / 2.0
        y0 = (rect.height - target_h) / 2.0
        target = pymupdf.Rect(x0, y0, x0 + target_w, y0 + target_h)
        page.insert_image(target, stream=img_bytes, overlay=True, keep_proportion=True)
    else:
        tile_w = min(target_w, rect.width * 0.34)
        tile_h = tile_w * aspect
        step_x = tile_w * 1.45
        step_y = max(tile_h * 1.65, rect.height * 0.24)
        y = step_y * 0.2
        row = 0
        while y < rect.height:
            x = -tile_w * 0.25 if (row % 2 == 1) else step_x * 0.1
            while x < rect.width:
                target = pymupdf.Rect(x, y, x + tile_w, y + tile_h)
                page.insert_image(target, stream=img_bytes, overlay=True, keep_proportion=True)
                x += step_x
            y += step_y
            row += 1


def add_text_watermark(
    pdf_path: str | Path,
    text: str,
    opacity: float = 0.25,
    angle: float = 45.0,
    font_size: int = 48,
    color_hex: str = "#0B1D3A",
    tiled: bool = False,
    output_dir: str | Path | None = None,
    progress_cb: ProgressCallback = None,
    cancel_event: CancelEvent = None,
) -> Path:
    """Apply an Arabic or English text watermark across every PDF page."""
    if not (text or "").strip():
        raise EmptyInputError("Watermark text cannot be empty.")

    src = validate_pdf(pdf_path)
    dest = safe_output_path(src, suffix="_watermarked", output_dir=output_dir)

    rgb = hex_to_rgb(color_hex)
    png_bytes = render_arabic_text_to_png(
        text=text,
        font_size=max(12, int(font_size)),
        color_rgb=rgb,
        opacity=opacity,
        angle=angle,
        bold=True,
    )
    with Image.open(io.BytesIO(png_bytes)) as wm_img:
        img_w, img_h = wm_img.size

    # Scale watermark smoothly relative to chosen font size
    rel_scale = max(0.28, min(0.88, float(font_size) / 72.0))

    doc = pymupdf.open(str(src))
    try:
        total_pages = doc.page_count
        for i in range(total_pages):
            check_cancelled(cancel_event)
            _place_watermark_on_page(doc[i], png_bytes, img_w, img_h, rel_scale, tiled)
            if progress_cb:
                progress_cb(((i + 1) / total_pages) * 90.0, f"{i + 1}/{total_pages}")

        check_cancelled(cancel_event)
        doc.save(str(dest), deflate=True)
        if progress_cb:
            progress_cb(100.0, dest.name)
        return dest
    except PermissionError as exc:
        cleanup_partial_file(dest)
        raise PermissionDeniedError(str(dest)) from exc
    except Exception:
        cleanup_partial_file(dest)
        raise
    finally:
        doc.close()


def add_image_watermark(
    pdf_path: str | Path,
    image_path: str | Path,
    opacity: float = 0.25,
    scale: float = 0.4,
    angle: float = 0.0,
    tiled: bool = False,
    output_dir: str | Path | None = None,
    progress_cb: ProgressCallback = None,
    cancel_event: CancelEvent = None,
) -> Path:
    """Apply an image watermark (PNG/JPG) with opacity and rotation to every page."""
    src = validate_pdf(pdf_path)
    wm_path = Path(image_path)
    if not wm_path.is_file():
        raise FileNotFoundPDFError(str(wm_path))

    dest = safe_output_path(src, suffix="_watermarked", output_dir=output_dir)

    with Image.open(str(wm_path)) as raw_img:
        img = ImageOps.exif_transpose(raw_img).convert("RGBA")
        if max(img.size) > 1600:
            img.thumbnail((1600, 1600), Image.Resampling.LANCZOS)
        if angle % 360 != 0:
            img = img.rotate(angle, resample=Image.Resampling.BICUBIC, expand=True)
        clamped_opacity = max(0.05, min(1.0, float(opacity)))
        if clamped_opacity < 0.999:
            alpha = img.getchannel("A")
            alpha = alpha.point(lambda a: int(round(a * clamped_opacity)))
            img.putalpha(alpha)
        img_w, img_h = img.size
        buf = io.BytesIO()
        img.save(buf, format="PNG")
        png_bytes = buf.getvalue()

    doc = pymupdf.open(str(src))
    try:
        total_pages = doc.page_count
        for i in range(total_pages):
            check_cancelled(cancel_event)
            _place_watermark_on_page(doc[i], png_bytes, img_w, img_h, scale, tiled)
            if progress_cb:
                progress_cb(((i + 1) / total_pages) * 90.0, f"{i + 1}/{total_pages}")

        check_cancelled(cancel_event)
        doc.save(str(dest), deflate=True)
        if progress_cb:
            progress_cb(100.0, dest.name)
        return dest
    except PermissionError as exc:
        cleanup_partial_file(dest)
        raise PermissionDeniedError(str(dest)) from exc
    except Exception:
        cleanup_partial_file(dest)
        raise
    finally:
        doc.close()


def sign_pdf_with_image(
    pdf_path: str | Path,
    signature_image_path: str | Path,
    page_index: int = 0,
    x_ratio: float = 0.72,
    y_ratio: float = 0.84,
    width_ratio: float = 0.22,
    output_dir: str | Path | None = None,
    progress_cb: ProgressCallback = None,
    cancel_event: CancelEvent = None,
) -> Path:
    """Place a signature image (preserving PNG alpha) onto the selected page & position."""
    src = validate_pdf(pdf_path)
    sig_path = Path(signature_image_path)
    if not sig_path.is_file():
        raise FileNotFoundPDFError(str(sig_path))

    dest = safe_output_path(src, suffix="_signed", output_dir=output_dir)

    with Image.open(str(sig_path)) as raw_img:
        sig_img = ImageOps.exif_transpose(raw_img).convert("RGBA")
        if max(sig_img.size) > 1200:
            sig_img.thumbnail((1200, 1200), Image.Resampling.LANCZOS)
        sig_w, sig_h = sig_img.size
        buf = io.BytesIO()
        sig_img.save(buf, format="PNG")
        png_bytes = buf.getvalue()

    doc = pymupdf.open(str(src))
    try:
        if page_index < 0 or page_index >= doc.page_count:
            raise InvalidPageRangeError(f"Page {page_index + 1} (1..{doc.page_count})")
        check_cancelled(cancel_event)
        if progress_cb:
            progress_cb(40.0, dest.name)

        page = doc[page_index]
        rect = page.rect
        target_w = max(36.0, rect.width * max(0.06, min(0.85, float(width_ratio))))
        aspect = (sig_h / float(sig_w)) if sig_w > 0 else 0.4
        target_h = min(rect.height * 0.5, target_w * aspect)
        target_w = target_h / aspect if aspect > 0 else target_w

        cx = rect.width * max(0.0, min(1.0, float(x_ratio)))
        cy = rect.height * max(0.0, min(1.0, float(y_ratio)))
        x0 = max(4.0, min(rect.width - target_w - 4.0, cx - target_w / 2.0))
        y0 = max(4.0, min(rect.height - target_h - 4.0, cy - target_h / 2.0))

        sig_rect = pymupdf.Rect(x0, y0, x0 + target_w, y0 + target_h)
        page.insert_image(sig_rect, stream=png_bytes, overlay=True, keep_proportion=True)

        check_cancelled(cancel_event)
        doc.save(str(dest), deflate=True)
        if progress_cb:
            progress_cb(100.0, dest.name)
        return dest
    except PermissionError as exc:
        cleanup_partial_file(dest)
        raise PermissionDeniedError(str(dest)) from exc
    except Exception:
        cleanup_partial_file(dest)
        raise
    finally:
        doc.close()


def sign_pdf_with_text(
    pdf_path: str | Path,
    signer_name: str,
    page_index: int = 0,
    x_ratio: float = 0.72,
    y_ratio: float = 0.84,
    font_size: int = 22,
    color_hex: str = "#0B1D3A",
    include_date: bool = False,
    output_dir: str | Path | None = None,
    progress_cb: ProgressCallback = None,
    cancel_event: CancelEvent = None,
) -> Path:
    """Place a typed Arabic or English signature onto the chosen page & position."""
    name = (signer_name or "").strip()
    if not name:
        raise EmptyInputError("Signer name cannot be empty.")

    src = validate_pdf(pdf_path)
    dest = safe_output_path(src, suffix="_signed", output_dir=output_dir)

    direction = "rtl" if contains_arabic(name) else "ltr"
    date_html = ""
    if include_date:
        date_html = (
            f'<div style="font-size:{max(8, int(font_size * 0.45))}pt; color:#4A5A75; margin-top:2pt;">'
            f"{date.today().isoformat()}</div>"
        )
    archive, css = get_arabic_html_css(font_size=max(10, int(font_size)), color_hex=color_hex, bold=True)
    markup = (
        f'<div class="ar" dir="{direction}" '
        f'style="text-align:center; direction:{direction}; font-style:italic; '
        f'border-bottom:2pt solid #D4AF37; padding-bottom:2pt;">'
        f"{html.escape(name)}{date_html}</div>"
    )

    doc = pymupdf.open(str(src))
    try:
        if page_index < 0 or page_index >= doc.page_count:
            raise InvalidPageRangeError(f"Page {page_index + 1} (1..{doc.page_count})")
        check_cancelled(cancel_event)
        if progress_cb:
            progress_cb(40.0, dest.name)

        page = doc[page_index]
        rect = page.rect
        box_w = min(rect.width - 16.0, max(160.0, len(name) * font_size * 0.85 + 36.0))
        box_h = max(46.0, font_size * (3.0 if include_date else 2.2))

        cx = rect.width * max(0.0, min(1.0, float(x_ratio)))
        cy = rect.height * max(0.0, min(1.0, float(y_ratio)))
        x0 = max(6.0, min(rect.width - box_w - 6.0, cx - box_w / 2.0))
        y0 = max(6.0, min(rect.height - box_h - 6.0, cy - box_h / 2.0))

        sig_rect = pymupdf.Rect(x0, y0, x0 + box_w, y0 + box_h)
        page.insert_htmlbox(sig_rect, markup, css=css, archive=archive)

        check_cancelled(cancel_event)
        doc.save(str(dest), deflate=True)
        if progress_cb:
            progress_cb(100.0, dest.name)
        return dest
    except PermissionError as exc:
        cleanup_partial_file(dest)
        raise PermissionDeniedError(str(dest)) from exc
    except Exception:
        cleanup_partial_file(dest)
        raise
    finally:
        doc.close()
