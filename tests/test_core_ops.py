"""Tests for Tools 1 (Merge), 2 (Split), 4 (Rotate), and 5 (Delete & Reorder)."""

from __future__ import annotations

from pathlib import Path
import pymupdf
import pytest

from app.pdf_engine import (
    EmptyInputError,
    InvalidPageRangeError,
    delete_and_reorder_pages,
    extract_selected_pages,
    merge_pdfs,
    rotate_pages,
    split_by_ranges,
    split_every_n,
)


def test_merge_pdfs_preserves_page_count_and_order(english_pdf: Path, second_pdf: Path, tmp_path: Path) -> None:
    out = merge_pdfs([english_pdf, second_pdf], output_dir=tmp_path)
    assert out.is_file()
    assert out not in (english_pdf, second_pdf)
    with pymupdf.open(str(out)) as doc:
        assert doc.page_count == 8
        assert "PAGE_MARKER_1" in doc[0].get_text()
        assert "Second Doc Page 1" in doc[5].get_text()


def test_split_by_ranges(english_pdf: Path, tmp_path: Path) -> None:
    outputs = split_by_ranges(english_pdf, "1-2, 3, 4-5", output_dir=tmp_path)
    assert len(outputs) == 3
    counts = []
    for p in outputs:
        with pymupdf.open(str(p)) as doc:
            counts.append(doc.page_count)
    assert counts == [2, 1, 2]


def test_split_every_n(english_pdf: Path, tmp_path: Path) -> None:
    outputs = split_every_n(english_pdf, 2, output_dir=tmp_path)
    assert len(outputs) == 3
    counts = []
    for p in outputs:
        with pymupdf.open(str(p)) as doc:
            counts.append(doc.page_count)
    assert counts == [2, 2, 1]


def test_extract_selected_pages(english_pdf: Path, tmp_path: Path) -> None:
    out = extract_selected_pages(english_pdf, [0, 2, 4], output_dir=tmp_path)
    with pymupdf.open(str(out)) as doc:
        assert doc.page_count == 3
        assert "PAGE_MARKER_1" in doc[0].get_text()
        assert "PAGE_MARKER_3" in doc[1].get_text()
        assert "PAGE_MARKER_5" in doc[2].get_text()


def test_split_invalid_range_raises(english_pdf: Path, tmp_path: Path) -> None:
    with pytest.raises(InvalidPageRangeError):
        split_by_ranges(english_pdf, "1-99", output_dir=tmp_path)


def test_rotate_all_and_selected_pages(english_pdf: Path, tmp_path: Path) -> None:
    out_all = rotate_pages(english_pdf, 90, page_indices_0based=None, output_dir=tmp_path)
    with pymupdf.open(str(out_all)) as doc:
        assert all(page.rotation == 90 for page in doc)

    out_sel = rotate_pages(english_pdf, 180, page_indices_0based=[1, 3], output_dir=tmp_path)
    with pymupdf.open(str(out_sel)) as doc:
        rotations = [page.rotation for page in doc]
        assert rotations == [0, 180, 0, 180, 0]


def test_delete_and_reorder_pages(english_pdf: Path, tmp_path: Path) -> None:
    out = delete_and_reorder_pages(english_pdf, [4, 0, 2], output_dir=tmp_path)
    with pymupdf.open(str(out)) as doc:
        assert doc.page_count == 3
        assert "PAGE_MARKER_5" in doc[0].get_text()
        assert "PAGE_MARKER_1" in doc[1].get_text()
        assert "PAGE_MARKER_3" in doc[2].get_text()

    with pytest.raises(EmptyInputError):
        delete_and_reorder_pages(english_pdf, [], output_dir=tmp_path)
