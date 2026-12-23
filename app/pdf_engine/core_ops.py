"""Core structural PDF operations: Merge, Split, Rotate, Delete & Reorder."""

from __future__ import annotations

from pathlib import Path
from typing import Sequence

import pymupdf
from pypdf import PdfReader, PdfWriter

from app.pdf_engine import (
    CorruptedPDFError,
    EmptyInputError,
    InvalidPageRangeError,
    PermissionDeniedError,
)
from app.pdf_engine.common import (
    CancelEvent,
    ProgressCallback,
    check_cancelled,
    cleanup_partial_file,
    parse_page_ranges,
    safe_output_dir,
    safe_output_path,
    validate_pdf,
)


def merge_pdfs(
    input_paths: Sequence[str | Path],
    output_path: str | Path | None = None,
    output_dir: str | Path | None = None,
    progress_cb: ProgressCallback = None,
    cancel_event: CancelEvent = None,
) -> Path:
    """Merge multiple PDFs into a single PDF while preserving order."""
    if not input_paths or len(input_paths) < 2:
        raise EmptyInputError("At least two PDF files are required for merging.")

    validated = [validate_pdf(p) for p in input_paths]
    if output_path is not None:
        dest = Path(output_path)
        forbidden = {p.resolve() for p in validated}
        if dest.resolve() in forbidden or dest.exists():
            dest = safe_output_path(
                dest,
                suffix="",
                output_dir=dest.parent,
                ext=dest.suffix or ".pdf",
                forbidden_paths=forbidden,
            )
        else:
            dest.parent.mkdir(parents=True, exist_ok=True)
    else:
        dest = safe_output_path(
            validated[0],
            suffix="_merged",
            output_dir=output_dir,
            forbidden_paths={p.resolve() for p in validated},
        )

    writer = PdfWriter()
    total = len(validated)
    try:
        for i, src in enumerate(validated):
            check_cancelled(cancel_event)
            if progress_cb:
                progress_cb((i / total) * 85.0, src.name)
            writer.append(str(src))

        check_cancelled(cancel_event)
        if progress_cb:
            progress_cb(90.0, dest.name)
        with open(dest, "wb") as fh:
            writer.write(fh)
        if progress_cb:
            progress_cb(100.0, dest.name)
        return dest
    except PermissionError as exc:
        cleanup_partial_file(dest)
        raise PermissionDeniedError(str(dest)) from exc
    except Exception as exc:
        cleanup_partial_file(dest)
        if isinstance(exc, (EmptyInputError, PermissionDeniedError, CorruptedPDFError)):
            raise
        if cancel_event is not None and cancel_event.is_set():
            raise
        # Clean PyMuPDF fallback for PDFs with quirks pypdf cannot append
        return _merge_pdfs_pymupdf_fallback(validated, dest, progress_cb, cancel_event)
    finally:
        writer.close()


def _merge_pdfs_pymupdf_fallback(
    validated: list[Path],
    dest: Path,
    progress_cb: ProgressCallback,
    cancel_event: CancelEvent,
) -> Path:
    merged = pymupdf.open()
    try:
        total = len(validated)
        for i, src in enumerate(validated):
            check_cancelled(cancel_event)
            if progress_cb:
                progress_cb((i / total) * 85.0, src.name)
            part = pymupdf.open(str(src))
            try:
                merged.insert_pdf(part)
            finally:
                part.close()
        check_cancelled(cancel_event)
        merged.save(str(dest), deflate=True)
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
        merged.close()


def _write_page_subset(
    reader: PdfReader,
    page_indices: list[int],
    dest: Path,
    cancel_event: CancelEvent,
) -> Path:
    writer = PdfWriter()
    try:
        for idx in page_indices:
            check_cancelled(cancel_event)
            writer.add_page(reader.pages[idx])
        check_cancelled(cancel_event)
        with open(dest, "wb") as fh:
            writer.write(fh)
        return dest
    except Exception:
        cleanup_partial_file(dest)
        raise
    finally:
        writer.close()


def split_by_ranges(
    pdf_path: str | Path,
    ranges_str: str,
    output_dir: str | Path | None = None,
    progress_cb: ProgressCallback = None,
    cancel_event: CancelEvent = None,
) -> list[Path]:
    """Split a PDF into separate files for each range segment (e.g., '1-3, 4-5')."""
    src = validate_pdf(pdf_path)
    reader = PdfReader(str(src))
    total_pages = len(reader.pages)
    groups = parse_page_ranges(ranges_str, total_pages)
    target_dir = safe_output_dir(src, "_split", output_dir=output_dir)

    outputs: list[Path] = []
    total_groups = len(groups)
    for i, grp in enumerate(groups):
        check_cancelled(cancel_event)
        first_p = grp[0] + 1
        last_p = grp[-1] + 1
        label = f"p{first_p}" if first_p == last_p else f"p{first_p}-{last_p}"
        dest = safe_output_path(
            src,
            suffix=f"_part{i + 1}_{label}",
            output_dir=target_dir,
            forbidden_paths={src.resolve()},
        )
        if progress_cb:
            progress_cb((i / total_groups) * 95.0, dest.name)
        _write_page_subset(reader, grp, dest, cancel_event)
        outputs.append(dest)

    if progress_cb:
        progress_cb(100.0, f"{len(outputs)} files")
    return outputs


def split_every_n(
    pdf_path: str | Path,
    n_pages: int,
    output_dir: str | Path | None = None,
    progress_cb: ProgressCallback = None,
    cancel_event: CancelEvent = None,
) -> list[Path]:
    """Split a PDF into consecutive chunks of N pages."""
    if n_pages < 1:
        raise InvalidPageRangeError("N must be at least 1.")
    src = validate_pdf(pdf_path)
    reader = PdfReader(str(src))
    total_pages = len(reader.pages)
    chunks = [
        list(range(start, min(start + n_pages, total_pages)))
        for start in range(0, total_pages, n_pages)
    ]
    target_dir = safe_output_dir(src, f"_every_{n_pages}", output_dir=output_dir)

    outputs: list[Path] = []
    for i, chunk in enumerate(chunks):
        check_cancelled(cancel_event)
        first_p = chunk[0] + 1
        last_p = chunk[-1] + 1
        dest = safe_output_path(
            src,
            suffix=f"_part{i + 1}_p{first_p}-{last_p}",
            output_dir=target_dir,
            forbidden_paths={src.resolve()},
        )
        if progress_cb:
            progress_cb((i / len(chunks)) * 95.0, dest.name)
        _write_page_subset(reader, chunk, dest, cancel_event)
        outputs.append(dest)

    if progress_cb:
        progress_cb(100.0, f"{len(outputs)} files")
    return outputs


def extract_selected_pages(
    pdf_path: str | Path,
    page_indices_0based: Sequence[int],
    output_dir: str | Path | None = None,
    progress_cb: ProgressCallback = None,
    cancel_event: CancelEvent = None,
) -> Path:
    """Extract chosen 0-based page indices into a single new PDF."""
    if not page_indices_0based:
        raise EmptyInputError("No pages selected to extract.")
    src = validate_pdf(pdf_path)
    reader = PdfReader(str(src))
    total_pages = len(reader.pages)

    for idx in page_indices_0based:
        if idx < 0 or idx >= total_pages:
            raise InvalidPageRangeError(f"Page {idx + 1} out of bounds (1..{total_pages}).")

    dest = safe_output_path(src, suffix="_extracted", output_dir=output_dir)
    if progress_cb:
        progress_cb(25.0, dest.name)
    _write_page_subset(reader, list(page_indices_0based), dest, cancel_event)
    if progress_cb:
        progress_cb(100.0, dest.name)
    return dest


def rotate_pages(
    pdf_path: str | Path,
    angle: int,
    page_indices_0based: Sequence[int] | None = None,
    output_dir: str | Path | None = None,
    progress_cb: ProgressCallback = None,
    cancel_event: CancelEvent = None,
) -> Path:
    """Rotate selected pages (or all when None) by 90, 180, or 270 degrees."""
    norm_angle = int(angle) % 360
    if norm_angle not in (90, 180, 270):
        raise InvalidPageRangeError(f"Rotation angle must be 90, 180, or 270 (got {angle}).")

    src = validate_pdf(pdf_path)
    reader = PdfReader(str(src))
    total_pages = len(reader.pages)
    target_set: set[int] | None = None
    if page_indices_0based is not None:
        if not page_indices_0based:
            raise EmptyInputError("No pages selected to rotate.")
        for idx in page_indices_0based:
            if idx < 0 or idx >= total_pages:
                raise InvalidPageRangeError(f"Page {idx + 1} out of bounds (1..{total_pages}).")
        target_set = set(page_indices_0based)

    dest = safe_output_path(src, suffix=f"_rotated_{norm_angle}", output_dir=output_dir)
    writer = PdfWriter()
    try:
        for i, page in enumerate(reader.pages):
            check_cancelled(cancel_event)
            if target_set is None or i in target_set:
                page.rotate(norm_angle)
            writer.add_page(page)
            if progress_cb:
                progress_cb(((i + 1) / total_pages) * 90.0, f"{i + 1}/{total_pages}")

        check_cancelled(cancel_event)
        with open(dest, "wb") as fh:
            writer.write(fh)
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
        writer.close()


def delete_and_reorder_pages(
    pdf_path: str | Path,
    kept_ordered_indices_0based: Sequence[int],
    output_dir: str | Path | None = None,
    progress_cb: ProgressCallback = None,
    cancel_event: CancelEvent = None,
) -> Path:
    """Save a new PDF containing only the specified pages in the requested order."""
    if not kept_ordered_indices_0based:
        raise EmptyInputError("Cannot save a PDF with zero remaining pages.")

    src = validate_pdf(pdf_path)
    reader = PdfReader(str(src))
    total_pages = len(reader.pages)
    for idx in kept_ordered_indices_0based:
        if idx < 0 or idx >= total_pages:
            raise InvalidPageRangeError(f"Page {idx + 1} out of bounds (1..{total_pages}).")

    dest = safe_output_path(src, suffix="_organized", output_dir=output_dir)
    if progress_cb:
        progress_cb(20.0, dest.name)
    _write_page_subset(reader, list(kept_ordered_indices_0based), dest, cancel_event)
    if progress_cb:
        progress_cb(100.0, dest.name)
    return dest
