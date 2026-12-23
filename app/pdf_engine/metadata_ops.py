"""PDF metadata inspection and editing."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import pymupdf

from app.pdf_engine import PermissionDeniedError
from app.pdf_engine.common import (
    CancelEvent,
    ProgressCallback,
    check_cancelled,
    cleanup_partial_file,
    format_file_size,
    safe_output_path,
    validate_pdf,
)

PT_TO_MM = 25.4 / 72.0


@dataclass
class PDFInfo:
    """Structured document properties and metadata."""

    path: Path
    file_size_bytes: int
    file_size_formatted: str
    page_count: int
    pdf_version: str
    encrypted: bool
    width_pt: float
    height_pt: float
    width_mm: float
    height_mm: float
    title: str
    author: str
    subject: str
    keywords: str
    creator: str
    producer: str
    creation_date: str
    mod_date: str


def get_pdf_info(pdf_path: str | Path) -> PDFInfo:
    """Read document properties and metadata safely (even on locked PDFs)."""
    src = validate_pdf(pdf_path, allow_encrypted=True)
    size_bytes = src.stat().st_size

    doc = pymupdf.open(str(src))
    try:
        encrypted = bool(doc.needs_pass or doc.is_encrypted)
        if doc.needs_pass:
            return PDFInfo(
                path=src,
                file_size_bytes=size_bytes,
                file_size_formatted=format_file_size(size_bytes),
                page_count=0,
                pdf_version="",
                encrypted=True,
                width_pt=0.0,
                height_pt=0.0,
                width_mm=0.0,
                height_mm=0.0,
                title="",
                author="",
                subject="",
                keywords="",
                creator="",
                producer="",
                creation_date="",
                mod_date="",
            )

        meta = doc.metadata or {}
        rect = doc[0].rect if doc.page_count > 0 else pymupdf.Rect(0, 0, 0, 0)
        return PDFInfo(
            path=src,
            file_size_bytes=size_bytes,
            file_size_formatted=format_file_size(size_bytes),
            page_count=doc.page_count,
            pdf_version=str(meta.get("format", "") or ""),
            encrypted=encrypted,
            width_pt=round(rect.width, 2),
            height_pt=round(rect.height, 2),
            width_mm=round(rect.width * PT_TO_MM, 1),
            height_mm=round(rect.height * PT_TO_MM, 1),
            title=str(meta.get("title", "") or ""),
            author=str(meta.get("author", "") or ""),
            subject=str(meta.get("subject", "") or ""),
            keywords=str(meta.get("keywords", "") or ""),
            creator=str(meta.get("creator", "") or ""),
            producer=str(meta.get("producer", "") or ""),
            creation_date=str(meta.get("creationDate", "") or ""),
            mod_date=str(meta.get("modDate", "") or ""),
        )
    finally:
        doc.close()


def update_pdf_metadata(
    pdf_path: str | Path,
    title: str | None = None,
    author: str | None = None,
    subject: str | None = None,
    keywords: str | None = None,
    output_dir: str | Path | None = None,
    progress_cb: ProgressCallback = None,
    cancel_event: CancelEvent = None,
) -> Path:
    """Write updated metadata (title, author, subject, keywords) to a new PDF copy."""
    src = validate_pdf(pdf_path)
    dest = safe_output_path(src, suffix="_metadata", output_dir=output_dir)

    doc = pymupdf.open(str(src))
    try:
        check_cancelled(cancel_event)
        if progress_cb:
            progress_cb(35.0, src.name)
        meta = dict(doc.metadata or {})
        if title is not None:
            meta["title"] = title
        if author is not None:
            meta["author"] = author
        if subject is not None:
            meta["subject"] = subject
        if keywords is not None:
            meta["keywords"] = keywords
        doc.set_metadata(meta)

        check_cancelled(cancel_event)
        if progress_cb:
            progress_cb(75.0, dest.name)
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
