"""Batch processing engine applying compress, rotate, or watermark to multiple PDFs."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any, Sequence

from app.pdf_engine import EmptyInputError, OperationCancelledError, PDFAppError
from app.pdf_engine.annotate_ops import add_image_watermark, add_text_watermark
from app.pdf_engine.common import CancelEvent, ProgressCallback, check_cancelled
from app.pdf_engine.core_ops import rotate_pages
from app.pdf_engine.optimize_ops import compress_pdf


@dataclass
class BatchItemResult:
    """Outcome for a single PDF processed inside batch mode."""

    source_path: Path
    success: bool
    output_path: Path | None = None
    error: BaseException | None = None
    detail: str = ""


def batch_process(
    pdf_paths: Sequence[str | Path],
    operation: str,
    options: dict[str, Any],
    output_dir: str | Path,
    progress_cb: ProgressCallback = None,
    cancel_event: CancelEvent = None,
) -> list[BatchItemResult]:
    """Process multiple PDFs into output_dir, isolating per-file errors cleanly."""
    if not pdf_paths:
        raise EmptyInputError("No PDF files provided for batch processing.")
    if not output_dir:
        raise EmptyInputError("Output folder is required for batch processing.")

    out_folder = Path(output_dir)
    out_folder.mkdir(parents=True, exist_ok=True)

    results: list[BatchItemResult] = []
    total = len(pdf_paths)

    for idx, raw_path in enumerate(pdf_paths):
        check_cancelled(cancel_event)
        src = Path(raw_path)
        if progress_cb:
            progress_cb((idx / total) * 100.0, src.name)

        try:
            if operation == "compress":
                comp = compress_pdf(
                    src,
                    quality=str(options.get("quality", "medium")),
                    output_dir=out_folder,
                    cancel_event=cancel_event,
                )
                results.append(
                    BatchItemResult(
                        source_path=src,
                        success=True,
                        output_path=comp.output_path,
                        detail=f"{comp.reduction_percent:.1f}%",
                    )
                )
            elif operation == "rotate":
                out = rotate_pages(
                    src,
                    angle=int(options.get("angle", 90)),
                    page_indices_0based=None,
                    output_dir=out_folder,
                    cancel_event=cancel_event,
                )
                results.append(BatchItemResult(source_path=src, success=True, output_path=out))
            elif operation == "watermark_text":
                out = add_text_watermark(
                    src,
                    text=str(options.get("text", "")),
                    opacity=float(options.get("opacity", 0.25)),
                    angle=float(options.get("angle", 45.0)),
                    font_size=int(options.get("font_size", 48)),
                    color_hex=str(options.get("color_hex", "#0B1D3A")),
                    tiled=bool(options.get("tiled", False)),
                    output_dir=out_folder,
                    cancel_event=cancel_event,
                )
                results.append(BatchItemResult(source_path=src, success=True, output_path=out))
            elif operation == "watermark_image":
                out = add_image_watermark(
                    src,
                    image_path=str(options.get("image_path", "")),
                    opacity=float(options.get("opacity", 0.25)),
                    scale=float(options.get("scale", 0.4)),
                    angle=float(options.get("angle", 0.0)),
                    tiled=bool(options.get("tiled", False)),
                    output_dir=out_folder,
                    cancel_event=cancel_event,
                )
                results.append(BatchItemResult(source_path=src, success=True, output_path=out))
            else:
                raise PDFAppError(f"Unsupported batch operation: {operation}")
        except OperationCancelledError:
            raise
        except PDFAppError as exc:
            results.append(
                BatchItemResult(source_path=src, success=False, error=exc, detail=str(exc))
            )
        except Exception as exc:
            results.append(
                BatchItemResult(source_path=src, success=False, error=exc, detail=str(exc))
            )

    if progress_cb:
        progress_cb(100.0, f"{sum(1 for r in results if r.success)}/{total}")
    return results
