"""Registry of all 15 offline PDF tools."""

from __future__ import annotations

from app.tools.base_tool import BaseToolScreen
from app.tools.batch_tool import BatchToolScreen
from app.tools.compress_tool import CompressToolScreen
from app.tools.extract_images_tool import ExtractImagesToolScreen
from app.tools.extract_text_tool import ExtractTextToolScreen
from app.tools.images_to_pdf_tool import ImagesToPdfToolScreen
from app.tools.info_tool import InfoToolScreen
from app.tools.merge_tool import MergeToolScreen
from app.tools.organize_tool import OrganizeToolScreen
from app.tools.page_numbers_tool import PageNumbersToolScreen
from app.tools.pdf_to_images_tool import PdfToImagesToolScreen
from app.tools.rotate_tool import RotateToolScreen
from app.tools.security_tool import SecurityToolScreen
from app.tools.sign_tool import SignToolScreen
from app.tools.split_tool import SplitToolScreen
from app.tools.watermark_tool import WatermarkToolScreen

TOOL_CLASSES: list[type[BaseToolScreen]] = [
    MergeToolScreen,
    SplitToolScreen,
    CompressToolScreen,
    RotateToolScreen,
    OrganizeToolScreen,
    PageNumbersToolScreen,
    WatermarkToolScreen,
    SecurityToolScreen,
    ExtractTextToolScreen,
    ExtractImagesToolScreen,
    ImagesToPdfToolScreen,
    PdfToImagesToolScreen,
    SignToolScreen,
    InfoToolScreen,
    BatchToolScreen,
]

TOOL_MAP: dict[str, type[BaseToolScreen]] = {cls.tool_id: cls for cls in TOOL_CLASSES}

__all__ = ["TOOL_CLASSES", "TOOL_MAP", "BaseToolScreen"]
