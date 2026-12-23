"""Offline PDF processing engine powered exclusively by PyMuPDF, pypdf, and Pillow."""

from __future__ import annotations


class PDFAppError(Exception):
    """Base typed exception mapped to friendly Arabic/English UI messages."""

    error_code: str = "unexpected"

    def __init__(self, message: str = "", error_code: str | None = None) -> None:
        super().__init__(message)
        if error_code is not None:
            self.error_code = error_code


class FileNotFoundPDFError(PDFAppError):
    error_code = "file_not_found"


class CorruptedPDFError(PDFAppError):
    error_code = "corrupted_pdf"


class PasswordRequiredError(PDFAppError):
    error_code = "password_required"

    def __init__(self, message: str = "", path: str = "") -> None:
        super().__init__(message)
        self.path = path


class InvalidPasswordError(PDFAppError):
    error_code = "invalid_password"


class InvalidPageRangeError(PDFAppError):
    error_code = "invalid_page_range"


class PermissionDeniedError(PDFAppError):
    error_code = "permission_denied"


class OperationCancelledError(PDFAppError):
    error_code = "cancelled"


class EmptyInputError(PDFAppError):
    error_code = "empty_input"


from app.pdf_engine.common import (  # noqa: E402
    check_cancelled,
    format_file_size,
    get_page_count,
    hex_to_rgb,
    normalize_arabic_text,
    parse_page_ranges,
    parse_page_selection,
    render_arabic_text_to_png,
    render_page_image,
    safe_output_dir,
    safe_output_path,
    validate_pdf,
)
from app.pdf_engine.core_ops import (  # noqa: E402
    delete_and_reorder_pages,
    extract_selected_pages,
    merge_pdfs,
    rotate_pages,
    split_by_ranges,
    split_every_n,
)
from app.pdf_engine.optimize_ops import (  # noqa: E402
    CompressionResult,
    compress_pdf,
)
from app.pdf_engine.annotate_ops import (  # noqa: E402
    add_image_watermark,
    add_page_numbers,
    add_text_watermark,
    sign_pdf_with_image,
    sign_pdf_with_text,
)
from app.pdf_engine.security_ops import (  # noqa: E402
    protect_pdf,
    unlock_pdf,
)
from app.pdf_engine.extract_convert_ops import (  # noqa: E402
    extract_images,
    extract_text,
    images_to_pdf,
    pdf_to_images,
)
from app.pdf_engine.metadata_ops import (  # noqa: E402
    PDFInfo,
    get_pdf_info,
    update_pdf_metadata,
)
from app.pdf_engine.batch_ops import (  # noqa: E402
    BatchItemResult,
    batch_process,
)

__all__ = [
    "PDFAppError",
    "FileNotFoundPDFError",
    "CorruptedPDFError",
    "PasswordRequiredError",
    "InvalidPasswordError",
    "InvalidPageRangeError",
    "PermissionDeniedError",
    "OperationCancelledError",
    "EmptyInputError",
    "check_cancelled",
    "format_file_size",
    "get_page_count",
    "hex_to_rgb",
    "normalize_arabic_text",
    "parse_page_ranges",
    "parse_page_selection",
    "render_arabic_text_to_png",
    "render_page_image",
    "safe_output_dir",
    "safe_output_path",
    "validate_pdf",
    "merge_pdfs",
    "split_by_ranges",
    "split_every_n",
    "extract_selected_pages",
    "rotate_pages",
    "delete_and_reorder_pages",
    "CompressionResult",
    "compress_pdf",
    "add_page_numbers",
    "add_text_watermark",
    "add_image_watermark",
    "sign_pdf_with_image",
    "sign_pdf_with_text",
    "protect_pdf",
    "unlock_pdf",
    "extract_text",
    "extract_images",
    "images_to_pdf",
    "pdf_to_images",
    "PDFInfo",
    "get_pdf_info",
    "update_pdf_metadata",
    "BatchItemResult",
    "batch_process",
]
