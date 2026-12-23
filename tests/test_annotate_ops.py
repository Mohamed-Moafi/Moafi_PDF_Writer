"""Tests for Tools 6 (Page Numbers), 7 (Watermarks), and 13 (Sign PDF)."""

from __future__ import annotations

from pathlib import Path
import pymupdf

from app.pdf_engine import (
    add_image_watermark,
    add_page_numbers,
    add_text_watermark,
    normalize_arabic_text,
    sign_pdf_with_image,
    sign_pdf_with_text,
)


def test_add_page_numbers_english_and_arabic(english_pdf: Path, tmp_path: Path) -> None:
    out_en = add_page_numbers(english_pdf, position="bottom_center", fmt="page_of_en", output_dir=tmp_path)
    with pymupdf.open(str(out_en)) as doc:
        assert doc.page_count == 5
        assert "Page 1 of 5" in doc[0].get_text()
        assert "Page 5 of 5" in doc[4].get_text()

    out_ar = add_page_numbers(english_pdf, position="top_right", fmt="page_of_ar", output_dir=tmp_path)
    with pymupdf.open(str(out_ar)) as doc:
        text_p1 = normalize_arabic_text(doc[0].get_text("text", flags=pymupdf.TEXT_PRESERVE_WHITESPACE))
        assert "1" in text_p1 and "5" in text_p1
        assert "صفحة" in text_p1


def test_add_text_watermark_arabic_and_tiled(english_pdf: Path, tmp_path: Path) -> None:
    out = add_text_watermark(
        english_pdf,
        text="سري — نسخة تجريبية",
        opacity=0.25,
        angle=45,
        font_size=44,
        color_hex="#0B1D3A",
        tiled=True,
        output_dir=tmp_path,
    )
    assert out.is_file()
    with pymupdf.open(str(out)) as doc:
        assert doc.page_count == 5
        assert len(doc[0].get_images()) >= 1


def test_add_image_watermark(english_pdf: Path, sample_png_rgba: Path, tmp_path: Path) -> None:
    out = add_image_watermark(
        english_pdf,
        image_path=sample_png_rgba,
        opacity=0.3,
        scale=0.35,
        angle=15,
        tiled=False,
        output_dir=tmp_path,
    )
    assert out.is_file()
    with pymupdf.open(str(out)) as doc:
        assert doc.page_count == 5
        assert len(doc[0].get_images()) >= 1


def test_sign_pdf_with_image_and_arabic_text(english_pdf: Path, sample_png_rgba: Path, tmp_path: Path) -> None:
    out_img = sign_pdf_with_image(
        english_pdf,
        signature_image_path=sample_png_rgba,
        page_index=0,
        x_ratio=0.72,
        y_ratio=0.84,
        width_ratio=0.22,
        output_dir=tmp_path,
    )
    with pymupdf.open(str(out_img)) as doc:
        assert len(doc[0].get_images()) >= 1
        assert len(doc[1].get_images()) == 0

    out_txt = sign_pdf_with_text(
        english_pdf,
        signer_name="أحمد المعافي",
        page_index=4,
        x_ratio=0.72,
        y_ratio=0.84,
        font_size=22,
        include_date=True,
        output_dir=tmp_path,
    )
    with pymupdf.open(str(out_txt)) as doc:
        p5_text = normalize_arabic_text(doc[4].get_text("text", flags=pymupdf.TEXT_PRESERVE_WHITESPACE))
        assert "أحمد" in p5_text and "المعافي" in p5_text
