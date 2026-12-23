"""Shared pytest fixtures generating real sample PDFs and images offline."""

from __future__ import annotations

import html
import io
import os
from pathlib import Path
import random
import sys

from PIL import Image, ImageDraw
import pymupdf
import pytest

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app.resources import get_fonts_dir  # noqa: E402


@pytest.fixture
def english_pdf(tmp_path: Path) -> Path:
    """Create a 5-page English PDF with distinct text on each page."""
    pdf_path = tmp_path / "sample_en.pdf"
    doc = pymupdf.open()
    for i in range(1, 6):
        page = doc.new_page(width=595, height=842)
        page.insert_text((72, 100), f"English Sample Page {i}", fontsize=20)
        page.insert_text((72, 140), f"Unique marker: PAGE_MARKER_{i}", fontsize=12)
    doc.set_metadata({"title": "Sample EN", "author": "Test Author"})
    doc.save(str(pdf_path))
    doc.close()
    return pdf_path


@pytest.fixture
def second_pdf(tmp_path: Path) -> Path:
    """Create a 3-page PDF suitable for merging."""
    pdf_path = tmp_path / "sample_two.pdf"
    doc = pymupdf.open()
    for i in range(1, 4):
        page = doc.new_page(width=595, height=842)
        page.insert_text((72, 100), f"Second Doc Page {i}", fontsize=18)
    doc.save(str(pdf_path))
    doc.close()
    return pdf_path


@pytest.fixture
def arabic_pdf(tmp_path: Path) -> Path:
    """Create a real Arabic UTF-8 PDF shaped via HarfBuzz and bundled DejaVuSans."""
    pdf_path = tmp_path / "sample_ar.pdf"
    archive = pymupdf.Archive(str(get_fonts_dir()))
    css = (
        '@font-face { font-family: "AppAr"; src: url("DejaVuSans.ttf"); } '
        'body { font-family: "AppAr", sans-serif; font-size: 16pt; direction: rtl; }'
    )
    text_p1 = "مرحباً بكم في برنامج Moafi_PDF_Writer لمعالجة ملفات PDF محلياً"
    text_p2 = "اختبار استخراج النص العربي وحماية الخصوصية بدون إنترنت"

    doc = pymupdf.open()
    for line in (text_p1, text_p2):
        page = doc.new_page(width=595, height=842)
        page.insert_htmlbox(
            pymupdf.Rect(40, 60, 555, 260),
            f'<div dir="rtl" style="text-align:right;">{html.escape(line)}</div>',
            css=css,
            archive=archive,
        )
    doc.save(str(pdf_path))
    doc.close()
    return pdf_path


@pytest.fixture
def image_heavy_pdf(tmp_path: Path) -> Path:
    """Create a PDF with two large high-resolution uncompressed-style PNG images."""
    pdf_path = tmp_path / "heavy_images.pdf"
    rng = random.Random(42)

    def make_rich_png(w: int, h: int, seed_shift: int) -> bytes:
        img = Image.new("RGB", (w, h))
        draw = ImageDraw.Draw(img)
        for y in range(0, h, 8):
            color = ((y + seed_shift) % 256, (y * 2 + seed_shift) % 256, (255 - (y % 256)))
            draw.rectangle([0, y, w, y + 8], fill=color)
        for _ in range(120):
            x0 = rng.randint(0, w - 100)
            y0 = rng.randint(0, h - 100)
            x1 = x0 + rng.randint(20, 120)
            y1 = y0 + rng.randint(20, 120)
            c = (rng.randint(0, 255), rng.randint(0, 255), rng.randint(0, 255))
            draw.ellipse([x0, y0, x1, y1], fill=c)
        # Add mild noise to prevent trivial PNG deflation
        raw = bytearray(img.tobytes())
        for i in range(0, len(raw), 7):
            raw[i] = (raw[i] + rng.randint(-18, 18)) & 0xFF
        noisy = Image.frombytes("RGB", (w, h), bytes(raw))
        buf = io.BytesIO()
        noisy.save(buf, format="PNG", compress_level=0)
        return buf.getvalue()

    doc = pymupdf.open()
    for i in range(2):
        page = doc.new_page(width=595, height=842)
        png_data = make_rich_png(1400, 1000, i * 60)
        page.insert_image(pymupdf.Rect(20, 40, 575, 480), stream=png_data)
    doc.save(str(pdf_path), deflate=False)
    doc.close()
    return pdf_path


@pytest.fixture
def corrupted_pdf(tmp_path: Path) -> Path:
    """Create a truncated invalid PDF file."""
    bad = tmp_path / "corrupted.pdf"
    bad.write_bytes(b"%PDF-1.4\n1 0 obj\n<< /broken truncated bytes")
    return bad


@pytest.fixture
def encrypted_pdf(english_pdf: Path, tmp_path: Path) -> Path:
    """Create an AES-256 password-protected PDF fixture."""
    enc = tmp_path / "locked.pdf"
    doc = pymupdf.open(str(english_pdf))
    doc.save(
        str(enc),
        encryption=pymupdf.PDF_ENCRYPT_AES_256,
        user_pw="open123",
        owner_pw="owner456",
        permissions=pymupdf.PDF_PERM_PRINT,
    )
    doc.close()
    return enc


@pytest.fixture
def sample_png_rgba(tmp_path: Path) -> Path:
    """Create a transparent RGBA PNG suitable for watermark and signature tests."""
    p = tmp_path / "signature.png"
    img = Image.new("RGBA", (320, 120), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    draw.line([(20, 90), (100, 30), (180, 85), (290, 40)], fill=(11, 29, 58, 255), width=6)
    draw.line([(20, 102), (300, 102)], fill=(212, 175, 55, 255), width=4)
    img.save(str(p), format="PNG")
    return p


@pytest.fixture
def sample_jpg(tmp_path: Path) -> Path:
    """Create a sample RGB JPEG image."""
    p = tmp_path / "photo.jpg"
    img = Image.new("RGB", (640, 480), (24, 52, 96))
    draw = ImageDraw.Draw(img)
    draw.rectangle([80, 80, 560, 400], fill=(212, 175, 55))
    img.save(str(p), format="JPEG", quality=92)
    return p


@pytest.fixture
def sample_png_rgb(tmp_path: Path) -> Path:
    """Create a second RGB PNG image."""
    p = tmp_path / "chart.png"
    img = Image.new("RGB", (500, 700), (245, 247, 250))
    draw = ImageDraw.Draw(img)
    draw.ellipse([100, 200, 400, 500], fill=(11, 29, 58))
    img.save(str(p), format="PNG")
    return p
