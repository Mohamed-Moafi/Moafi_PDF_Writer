"""Extraction and conversion tools: Extract Text, Extract Images, Images->PDF, PDF->Images."""

from __future__ import annotations

import io
from pathlib import Path
from typing import Sequence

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
    normalize_arabic_text,
    safe_output_dir,
    safe_output_path,
    validate_pdf,
)

# Standard PDF points (1 inch = 72 pt)
PAGE_SIZES_PT: dict[str, tuple[float, float]] = {
    "a4": (595.28, 841.89),
    "letter": (612.0, 792.0),
}


def extract_text(
    pdf_path: str | Path,
    output_dir: str | Path | None = None,
    include_page_headers: bool = True,
    progress_cb: ProgressCallback = None,
    cancel_event: CancelEvent = None,
) -> tuple[Path, str]:
    """Extract UTF-8 text from a PDF, preserving Arabic letters accurately."""
    src = validate_pdf(pdf_path)
    dest = safe_output_path(src, suffix="_text", output_dir=output_dir, ext=".txt")

    doc = pymupdf.open(str(src))
    parts: list[str] = []
    try:
        total_pages = doc.page_count
        for i in range(total_pages):
            check_cancelled(cancel_event)
            raw_text = doc[i].get_text("text", flags=pymupdf.TEXT_PRESERVE_WHITESPACE)
            cleaned = normalize_arabic_text(raw_text).strip()
            if include_page_headers:
                parts.append(f"=== الصفحة / Page {i + 1} ===")
            if cleaned:
                parts.append(cleaned)
            if include_page_headers:
                parts.append("")
            if progress_cb:
                progress_cb(((i + 1) / total_pages) * 90.0, f"{i + 1}/{total_pages}")
    finally:
        doc.close()

    full_text = "\n".join(parts).strip() + "\n" if any(p.strip() for p in parts) else ""
    try:
        check_cancelled(cancel_event)
        dest.write_text(full_text, encoding="utf-8-sig")
    except PermissionError as exc:
        cleanup_partial_file(dest)
        raise PermissionDeniedError(str(dest)) from exc

    if progress_cb:
        progress_cb(100.0, dest.name)
    return dest, full_text


def extract_images(
    pdf_path: str | Path,
    output_dir: str | Path | None = None,
    min_size: int = 16,
    progress_cb: ProgressCallback = None,
    cancel_event: CancelEvent = None,
) -> list[Path]:
    """Extract all unique embedded images from a PDF into an output folder."""
    src = validate_pdf(pdf_path)
    target_dir = safe_output_dir(src, "_images", output_dir=output_dir)

    doc = pymupdf.open(str(src))
    outputs: list[Path] = []
    seen_xrefs: set[int] = set()
    try:
        total_pages = doc.page_count
        img_counter = 0

        for page_idx in range(total_pages):
            check_cancelled(cancel_event)
            page_images = doc[page_idx].get_images(full=True)
            for info in page_images:
                check_cancelled(cancel_event)
                xref = info[0]
                smask = info[1]
                if xref in seen_xrefs:
                    continue
                seen_xrefs.add(xref)

                extracted = doc.extract_image(xref)
                if not extracted or "image" not in extracted:
                    continue
                width = extracted.get("width", 0)
                height = extracted.get("height", 0)
                if width < min_size or height < min_size:
                    continue

                img_counter += 1
                img_bytes: bytes = extracted["image"]
                ext = extracted.get("ext", "png").lower()
                if ext == "jpeg":
                    ext = "jpg"

                if smask and smask > 0:
                    try:
                        base_pix = pymupdf.Pixmap(doc, xref)
                        mask_pix = pymupdf.Pixmap(doc, smask)
                        if base_pix.colorspace and base_pix.colorspace.n > 3:
                            base_pix = pymupdf.Pixmap(pymupdf.csRGB, base_pix)
                        combined = pymupdf.Pixmap(base_pix, mask_pix)
                        img_bytes = combined.tobytes("png")
                        ext = "png"
                    except Exception:
                        pass

                dest = safe_output_path(
                    src,
                    suffix=f"_p{page_idx + 1}_img{img_counter}",
                    output_dir=target_dir,
                    ext=f".{ext}",
                )
                try:
                    dest.write_bytes(img_bytes)
                except PermissionError as exc:
                    raise PermissionDeniedError(str(dest)) from exc
                outputs.append(dest)

            if progress_cb:
                progress_cb(((page_idx + 1) / total_pages) * 95.0, f"{page_idx + 1}/{total_pages}")
    finally:
        doc.close()

    if progress_cb:
        progress_cb(100.0, f"{len(outputs)} images")
    return outputs


def images_to_pdf(
    image_paths: Sequence[str | Path],
    page_size: str = "fit",
    orientation: str = "auto",
    output_dir: str | Path | None = None,
    progress_cb: ProgressCallback = None,
    cancel_event: CancelEvent = None,
) -> Path:
    """Combine multiple images (JPG, PNG, BMP, WEBP, TIFF) into a single PDF."""
    if not image_paths:
        raise EmptyInputError("Please select at least one image.")

    paths = [Path(p) for p in image_paths]
    for p in paths:
        if not p.is_file():
            raise FileNotFoundPDFError(str(p))

    dest = safe_output_path(paths[0], suffix="_images", output_dir=output_dir, ext=".pdf")
    doc = pymupdf.open()
    try:
        total = len(paths)
        for i, img_path in enumerate(paths):
            check_cancelled(cancel_event)
            with Image.open(str(img_path)) as raw:
                img = ImageOps.exif_transpose(raw)
                # Convert RGBA/P onto clean white background for consistent PDF display
                if img.mode in ("RGBA", "LA", "PA"):
                    bg = Image.new("RGB", img.size, (255, 255, 255))
                    rgba = img.convert("RGBA")
                    bg.paste(rgba, mask=rgba.getchannel("A"))
                    final_img = bg
                elif img.mode != "RGB":
                    final_img = img.convert("RGB")
                else:
                    final_img = img.copy()

            w_px, h_px = final_img.size
            if page_size in PAGE_SIZES_PT:
                pw, ph = PAGE_SIZES_PT[page_size]
                if orientation == "landscape":
                    pw, ph = max(pw, ph), min(pw, ph)
                elif orientation == "portrait":
                    pw, ph = min(pw, ph), max(pw, ph)
                else:  # auto
                    if w_px > h_px:
                        pw, ph = max(pw, ph), min(pw, ph)
                    else:
                        pw, ph = min(pw, ph), max(pw, ph)

                margin = 18.0
                avail_w = pw - 2 * margin
                avail_h = ph - 2 * margin
                scale = min(avail_w / float(w_px), avail_h / float(h_px))
                draw_w = w_px * scale
                draw_h = h_px * scale
                x0 = (pw - draw_w) / 2.0
                y0 = (ph - draw_h) / 2.0
                target = pymupdf.Rect(x0, y0, x0 + draw_w, y0 + draw_h)
            else:
                # Fit page directly to image dimensions (assuming 96 DPI -> 72 pt/in)
                pw = max(36.0, float(w_px) * 72.0 / 96.0)
                ph = max(36.0, float(h_px) * 72.0 / 96.0)
                target = pymupdf.Rect(0, 0, pw, ph)

            buf = io.BytesIO()
            final_img.save(buf, format="JPEG", quality=92)
            page = doc.new_page(width=pw, height=ph)
            page.insert_image(target, stream=buf.getvalue(), keep_proportion=True)

            if progress_cb:
                progress_cb(((i + 1) / total) * 90.0, img_path.name)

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


def pdf_to_images(
    pdf_path: str | Path,
    img_format: str = "png",
    dpi: int = 150,
    page_indices_0based: Sequence[int] | None = None,
    jpg_quality: int = 90,
    output_dir: str | Path | None = None,
    progress_cb: ProgressCallback = None,
    cancel_event: CancelEvent = None,
) -> list[Path]:
    """Render PDF pages to PNG or JPG image files at the chosen DPI."""
    src = validate_pdf(pdf_path)
    fmt = "jpg" if img_format.lower() in ("jpg", "jpeg") else "png"
    safe_dpi = max(36, min(600, int(dpi)))
    zoom = safe_dpi / 72.0

    target_dir = safe_output_dir(src, f"_{fmt}_{safe_dpi}dpi", output_dir=output_dir)
    doc = pymupdf.open(str(src))
    outputs: list[Path] = []
    try:
        total_pages = doc.page_count
        if page_indices_0based is None:
            indices = list(range(total_pages))
        else:
            indices = list(page_indices_0based)
            if not indices:
                raise EmptyInputError("No pages selected to convert.")
            for idx in indices:
                if idx < 0 or idx >= total_pages:
                    raise InvalidPageRangeError(f"Page {idx + 1} (1..{total_pages})")

        matrix = pymupdf.Matrix(zoom, zoom)
        for step, page_idx in enumerate(indices):
            check_cancelled(cancel_event)
            pix = doc[page_idx].get_pixmap(matrix=matrix, alpha=False)
            dest = safe_output_path(
                src,
                suffix=f"_page_{page_idx + 1:03d}",
                output_dir=target_dir,
                ext=f".{fmt}",
            )
            try:
                if fmt == "png":
                    pix.save(str(dest))
                else:
                    img = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
                    img.save(str(dest), format="JPEG", quality=max(30, min(100, jpg_quality)))
            except PermissionError as exc:
                raise PermissionDeniedError(str(dest)) from exc
            finally:
                pix = None  # Free memory immediately for large PDFs

            outputs.append(dest)
            if progress_cb:
                progress_cb(((step + 1) / len(indices)) * 95.0, f"{step + 1}/{len(indices)}")
    finally:
        doc.close()

    if progress_cb:
        progress_cb(100.0, f"{len(outputs)} images")
    return outputs
