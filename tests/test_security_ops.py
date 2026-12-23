"""Tests for Tool 8 (AES-256 Password Protect & Unlock round-trip)."""

from __future__ import annotations

from pathlib import Path
import pymupdf
import pytest

from app.pdf_engine import (
    InvalidPasswordError,
    PasswordRequiredError,
    merge_pdfs,
    protect_pdf,
    unlock_pdf,
)


def test_protect_and_unlock_round_trip(english_pdf: Path, tmp_path: Path) -> None:
    protected = protect_pdf(
        english_pdf,
        user_password="UserPass2026",
        owner_password="OwnerPass2026",
        allow_print=True,
        allow_copy=False,
        allow_modify=False,
        allow_annotate=False,
        output_dir=tmp_path,
    )
    assert protected.is_file()

    with pymupdf.open(str(protected)) as doc:
        assert doc.needs_pass

    # Operations expecting unlocked input must raise PasswordRequiredError
    with pytest.raises(PasswordRequiredError):
        merge_pdfs([protected, english_pdf], output_dir=tmp_path)

    # Wrong password must raise InvalidPasswordError
    with pytest.raises(InvalidPasswordError):
        unlock_pdf(protected, password="wrong-password", output_dir=tmp_path)

    # Correct password unlocks cleanly
    unlocked = unlock_pdf(protected, password="UserPass2026", output_dir=tmp_path)
    with pymupdf.open(str(unlocked)) as doc:
        assert not doc.needs_pass
        assert doc.page_count == 5
        assert "PAGE_MARKER_1" in doc[0].get_text()
