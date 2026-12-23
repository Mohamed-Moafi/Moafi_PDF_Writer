"""PDF password protection (AES-256) and unlocking."""

from __future__ import annotations

from pathlib import Path

import pymupdf

from app.pdf_engine import (
    EmptyInputError,
    InvalidPasswordError,
    PasswordRequiredError,
    PermissionDeniedError,
)
from app.pdf_engine.common import (
    CancelEvent,
    ProgressCallback,
    check_cancelled,
    cleanup_partial_file,
    safe_output_path,
    validate_pdf,
)


def protect_pdf(
    pdf_path: str | Path,
    user_password: str,
    owner_password: str = "",
    allow_print: bool = True,
    allow_copy: bool = False,
    allow_modify: bool = False,
    allow_annotate: bool = False,
    output_dir: str | Path | None = None,
    progress_cb: ProgressCallback = None,
    cancel_event: CancelEvent = None,
) -> Path:
    """Encrypt a PDF using AES-256 with open password and permission flags."""
    user_pw = user_password or ""
    owner_pw = owner_password or ""
    if not user_pw and not owner_pw:
        raise EmptyInputError("At least an open password or owner password must be provided.")

    src = validate_pdf(pdf_path)
    effective_owner = owner_pw if owner_pw else user_pw

    perms = pymupdf.PDF_PERM_ACCESSIBILITY
    if allow_print:
        perms |= pymupdf.PDF_PERM_PRINT
    if allow_copy:
        perms |= pymupdf.PDF_PERM_COPY
    if allow_modify:
        perms |= pymupdf.PDF_PERM_MODIFY
    if allow_annotate:
        perms |= pymupdf.PDF_PERM_ANNOTATE

    dest = safe_output_path(src, suffix="_protected", output_dir=output_dir)
    doc = pymupdf.open(str(src))
    try:
        check_cancelled(cancel_event)
        if progress_cb:
            progress_cb(35.0, dest.name)
        doc.save(
            str(dest),
            encryption=pymupdf.PDF_ENCRYPT_AES_256,
            user_pw=user_pw,
            owner_pw=effective_owner,
            permissions=perms,
            deflate=True,
        )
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


def unlock_pdf(
    pdf_path: str | Path,
    password: str,
    output_dir: str | Path | None = None,
    progress_cb: ProgressCallback = None,
    cancel_event: CancelEvent = None,
) -> Path:
    """Remove password protection when the valid password is supplied."""
    src = validate_pdf(pdf_path, allow_encrypted=True)
    doc = pymupdf.open(str(src))
    dest: Path | None = None
    try:
        check_cancelled(cancel_event)
        if not doc.needs_pass:
            raise PasswordRequiredError("PDF is not password-protected.", path=str(src))

        if progress_cb:
            progress_cb(25.0, src.name)
        authenticated = doc.authenticate(password or "")
        if not authenticated:
            raise InvalidPasswordError(src.name)

        dest = safe_output_path(src, suffix="_unlocked", output_dir=output_dir)
        check_cancelled(cancel_event)
        if progress_cb:
            progress_cb(65.0, dest.name)
        doc.save(
            str(dest),
            encryption=pymupdf.PDF_ENCRYPT_NONE,
            deflate=True,
        )
        if progress_cb:
            progress_cb(100.0, dest.name)
        return dest
    except PermissionError as exc:
        cleanup_partial_file(dest)
        raise PermissionDeniedError(str(dest or src)) from exc
    except (InvalidPasswordError, PasswordRequiredError):
        cleanup_partial_file(dest)
        raise
    except Exception:
        cleanup_partial_file(dest)
        raise
    finally:
        doc.close()
