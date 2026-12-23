"""PDF compression with three quality levels and before/after size metrics."""

from __future__ import annotations

from dataclasses import dataclass
import io
from pathlib import Path

from PIL import Image
import pymupdf

from app.pdf_engine import PermissionDeniedError
from app.pdf_engine.common import (
    CancelEvent,
    ProgressCallback,
    check_cancelled,
    cleanup_partial_file,
    safe_output_path,
    validate_pdf,
)

COMPRESSION_PRESETS: dict[str, dict[str, int]] = {
    "high": {"max_dim": 2200, "jpeg_quality": 85},
    "medium": {"max_dim": 1600, "jpeg_quality": 72},
    "low": {"max_dim": 1100, "jpeg_quality": 50},
}


@dataclass
class CompressionResult:
    """Summary returned by compress_pdf."""

    output_path: Path
    original_size: int
    compressed_size: int
    saved_bytes: int
    reduction_percent: float


def compress_pdf(
    pdf_path: str | Path,
    quality: str = "medium",
    output_dir: str | Path | None = None,
    progress_cb: ProgressCallback = None,
    cancel_event: CancelEvent = None,
) -> CompressionResult:
    """Compress embedded images and optimize PDF object streams offline."""
    src = validate_pdf(pdf_path)
    preset_key = quality if quality in COMPRESSION_PRESETS else "medium"
    preset = COMPRESSION_PRESETS[preset_key]
    max_dim = preset["max_dim"]
    jpeg_quality = preset["jpeg_quality"]

    original_size = src.stat().st_size
    dest = safe_output_path(src, suffix=f"_compressed_{preset_key}", output_dir=output_dir)

    doc = pymupdf.open(str(src))
    try:
        total_pages = max(1, doc.page_count)
        processed_xrefs: set[int] = set()
        smask_xrefs: set[int] = set()

        # First pass: collect soft-mask xrefs so alpha masks are never JPEG-mangled.
        for page_idx in range(total_pages):
            check_cancelled(cancel_event)
            for info in doc[page_idx].get_images(full=True):
                smask = info[1]
                if smask and smask > 0:
                    smask_xrefs.add(smask)

        # Second pass: recompress unique raster images when strictly smaller.
        for page_idx in range(total_pages):
            check_cancelled(cancel_event)
            page = doc[page_idx]
            images = page.get_images(full=True)
            for img_info in images:
                check_cancelled(cancel_event)
                xref = img_info[0]
                smask = img_info[1]
                if xref in processed_xrefs or xref in smask_xrefs:
                    continue
                processed_xrefs.add(xref)

                # Skip masked images that need transparency preservation unless resizing helps
                if smask and smask > 0:
                    continue

                try:
                    extracted = doc.extract_image(xref)
                    if not extracted or "image" not in extracted:
                        continue
                    orig_bytes: bytes = extracted["image"]
                    orig_len = len(orig_bytes)
                    if orig_len < 4096:
                        continue

                    with Image.open(io.BytesIO(orig_bytes)) as pil_img:
                        if pil_img.mode in ("RGBA", "LA", "PA"):
                            # Preserve alpha by skipping destructive JPEG replacement
                            continue
                        rgb_img = pil_img.convert("RGB") if pil_img.mode != "RGB" else pil_img.copy()

                    w, h = rgb_img.size
                    if max(w, h) > max_dim:
                        ratio = max_dim / float(max(w, h))
                        new_size = (max(1, int(w * ratio)), max(1, int(h * ratio)))
                        rgb_img = rgb_img.resize(new_size, Image.Resampling.LANCZOS)

                    buf = io.BytesIO()
                    rgb_img.save(buf, format="JPEG", quality=jpeg_quality, optimize=True)
                    new_bytes = buf.getvalue()

                    if len(new_bytes) < int(orig_len * 0.95):
                        page.replace_image(xref, stream=new_bytes)
                except Exception:
                    # Leave any unusual image codec untouched instead of failing the PDF
                    continue

            if progress_cb:
                progress_cb(((page_idx + 1) / total_pages) * 82.0, f"{page_idx + 1}/{total_pages}")

        check_cancelled(cancel_event)
        if preset_key == "low":
            meta = doc.metadata or {}
            doc.set_metadata(
                {
                    "title": meta.get("title", ""),
                    "author": meta.get("author", ""),
                }
            )

        if progress_cb:
            progress_cb(90.0, dest.name)

        doc.save(
            str(dest),
            garbage=4,
            deflate=True,
            deflate_images=True,
            deflate_fonts=True,
            clean=True,
        )
    except PermissionError as exc:
        cleanup_partial_file(dest)
        raise PermissionDeniedError(str(dest)) from exc
    except Exception:
        cleanup_partial_file(dest)
        raise
    finally:
        doc.close()

    compressed_size = dest.stat().st_size
    saved_bytes = original_size - compressed_size
    reduction = (saved_bytes / original_size * 100.0) if original_size > 0 else 0.0
    if progress_cb:
        progress_cb(100.0, dest.name)

    return CompressionResult(
        output_path=dest,
        original_size=original_size,
        compressed_size=compressed_size,
        saved_bytes=saved_bytes,
        reduction_percent=reduction,
    )
