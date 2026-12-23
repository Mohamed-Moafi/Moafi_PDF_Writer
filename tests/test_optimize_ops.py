"""Tests for Tool 3 (Compress PDF) at all three quality levels."""

from __future__ import annotations

from pathlib import Path
import pymupdf
import pytest

from app.pdf_engine import compress_pdf


@pytest.mark.parametrize("quality", ["high", "medium", "low"])
def test_compress_reduces_image_heavy_pdf(image_heavy_pdf: Path, quality: str, tmp_path: Path) -> None:
    res = compress_pdf(image_heavy_pdf, quality=quality, output_dir=tmp_path)
    assert res.output_path.is_file()
    assert res.original_size == image_heavy_pdf.stat().st_size
    assert res.compressed_size < res.original_size
    assert res.saved_bytes > 0
    assert res.reduction_percent > 0
    with pymupdf.open(str(res.output_path)) as doc:
        assert doc.page_count == 2


def test_compress_low_smaller_than_high(image_heavy_pdf: Path, tmp_path: Path) -> None:
    res_high = compress_pdf(image_heavy_pdf, quality="high", output_dir=tmp_path)
    res_low = compress_pdf(image_heavy_pdf, quality="low", output_dir=tmp_path)
    assert res_low.compressed_size < res_high.compressed_size
