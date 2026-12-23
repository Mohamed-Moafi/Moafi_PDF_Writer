"""Tests for Tools 9 (Extract Text), 10 (Extract Images), 11 (Images->PDF), 12 (PDF->Images)."""

from __future__ import annotations

from pathlib import Path
from PIL import Image
import pymupdf

from app.pdf_engine import (
    extract_images,
    extract_text,
    images_to_pdf,
    normalize_arabic_text,
    pdf_to_images,
)


def test_extract_arabic_text_preserved(arabic_pdf: Path, tmp_path: Path) -> None:
    txt_path, extracted = extract_text(arabic_pdf, output_dir=tmp_path, include_page_headers=True)
    assert txt_path.is_file()
    disk_text = txt_path.read_text(encoding="utf-8-sig")
    assert disk_text == extracted
    for word in ("مرحباً", "برنامج", "Moafi_PDF_Writer", "العربي", "إنترنت"):
        assert word in disk_text, f"Missing expected Arabic/English word: {word!r} in {disk_text!r}"


def test_normalize_arabic_presentation_forms() -> None:
    # Presentation forms for "مرحبا"
    pres = "\ufecc\ufeae\ufe91\ufef2"
    normalized = normalize_arabic_text(pres)
    assert normalized == "عربي"


def test_extract_images_from_pdf(image_heavy_pdf: Path, tmp_path: Path) -> None:
    imgs = extract_images(image_heavy_pdf, output_dir=tmp_path, min_size=16)
    assert len(imgs) >= 2
    for img_path in imgs:
        with Image.open(str(img_path)) as im:
            assert im.width >= 100 and im.height >= 100


def test_images_to_pdf_multiple_formats(sample_jpg: Path, sample_png_rgb: Path, sample_png_rgba: Path, tmp_path: Path) -> None:
    out_fit = images_to_pdf([sample_jpg, sample_png_rgb, sample_png_rgba], page_size="fit", output_dir=tmp_path)
    with pymupdf.open(str(out_fit)) as doc:
        assert doc.page_count == 3

    out_a4 = images_to_pdf([sample_jpg, sample_png_rgb], page_size="a4", orientation="auto", output_dir=tmp_path)
    with pymupdf.open(str(out_a4)) as doc:
        assert doc.page_count == 2
        # Landscape JPG -> landscape A4 page
        assert doc[0].rect.width > doc[0].rect.height
        # Portrait PNG -> portrait A4 page
        assert doc[1].rect.height > doc[1].rect.width


def test_pdf_to_images_dpi_scaling(english_pdf: Path, tmp_path: Path) -> None:
    out_72 = pdf_to_images(english_pdf, img_format="png", dpi=72, page_indices_0based=[0], output_dir=tmp_path)
    out_144 = pdf_to_images(english_pdf, img_format="jpg", dpi=144, page_indices_0based=[0, 1], output_dir=tmp_path)
    assert len(out_72) == 1 and out_72[0].suffix == ".png"
    assert len(out_144) == 2 and out_144[0].suffix == ".jpg"

    with Image.open(str(out_72[0])) as im72, Image.open(str(out_144[0])) as im144:
        assert abs((im144.width / im72.width) - 2.0) < 0.1
        assert abs((im144.height / im72.height) - 2.0) < 0.1
