"""Tests for Tool 14 (Info Viewer & Metadata Editor) and Tool 15 (Batch Mode)."""

from __future__ import annotations

from pathlib import Path
import pymupdf

from app.pdf_engine import (
    batch_process,
    get_pdf_info,
    update_pdf_metadata,
)


def test_pdf_info_and_arabic_metadata_editor(english_pdf: Path, encrypted_pdf: Path, tmp_path: Path) -> None:
    info = get_pdf_info(english_pdf)
    assert info.page_count == 5
    assert info.file_size_bytes == english_pdf.stat().st_size
    assert info.encrypted is False
    assert info.title == "Sample EN"
    assert info.author == "Test Author"

    enc_info = get_pdf_info(encrypted_pdf)
    assert enc_info.encrypted is True
    assert enc_info.page_count == 0

    updated = update_pdf_metadata(
        english_pdf,
        title="تقرير المعافي السنوي",
        author="أحمد المعافي",
        subject="PDF Tools",
        keywords="offline,arabic",
        output_dir=tmp_path,
    )
    new_info = get_pdf_info(updated)
    assert new_info.title == "تقرير المعافي السنوي"
    assert new_info.author == "أحمد المعافي"
    assert new_info.subject == "PDF Tools"
    assert new_info.keywords == "offline,arabic"


def test_batch_process_isolates_corrupted_file(
    english_pdf: Path, second_pdf: Path, corrupted_pdf: Path, tmp_path: Path
) -> None:
    out_dir = tmp_path / "batch_out"
    results = batch_process(
        [english_pdf, corrupted_pdf, second_pdf],
        operation="rotate",
        options={"angle": 90},
        output_dir=out_dir,
    )
    assert len(results) == 3
    assert results[0].success and results[0].output_path is not None
    assert not results[1].success and results[1].error is not None
    assert results[2].success and results[2].output_path is not None
    with pymupdf.open(str(results[0].output_path)) as doc:
        assert doc[0].rotation == 90


def test_batch_compress_and_watermark(image_heavy_pdf: Path, second_pdf: Path, tmp_path: Path) -> None:
    comp_dir = tmp_path / "batch_comp"
    comp_res = batch_process([image_heavy_pdf, second_pdf], "compress", {"quality": "low"}, comp_dir)
    assert all(r.success for r in comp_res)

    wm_dir = tmp_path / "batch_wm"
    wm_res = batch_process([second_pdf], "watermark_text", {"text": "نسخة", "opacity": 0.3}, wm_dir)
    assert len(wm_res) == 1 and wm_res[0].success
