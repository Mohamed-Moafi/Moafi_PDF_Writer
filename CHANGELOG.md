# Changelog

All notable changes to **Moafi_PDF_Writer** will be documented in this file.

## [1.0.0] - 2026-12-22

### Added
- Initial release of **Moafi_PDF_Writer**, a 100% local, offline Windows desktop PDF toolkit.
- Bilingual **Arabic (RTL)** default interface with live **English (LTR)** toggle.
- Professional **Navy & Gold** design with **Light** and **Dark** themes.
- Non-blocking background worker thread with progress bar and cancel button for large files (100MB+).
- Native Windows drag-and-drop (`WM_DROPFILES` via `ctypes` with Unicode/Arabic path support) onto the application window.
- Non-destructive output path generator (never overwrites original files; saves next to source by default).
- Friendly Arabic and English error handling for corrupted, missing, and password-protected PDFs with fix suggestions.
- Home screen with 15-tool responsive card grid and recent files history.
- Settings screen (language, theme, default output folder, clear history) persisted locally.
- About dialog stating `Moafi_PDF_Writer`, version `1.0.0`, and explicit 100% offline privacy guarantee.
- Complete implementation of all 15 offline tools:
  1. Merge multiple PDFs with drag-to-reorder file list.
  2. Split PDF by page ranges, every N pages, or extract selected pages visually.
  3. Compress PDF with 3 quality levels and before/after size comparison.
  4. Rotate pages (selected or all) by 90°, 180°, or 270°.
  5. Delete pages and reorder visually with paginated drag-and-drop thumbnails.
  6. Add Arabic and English page numbers with position, format, size, and color options.
  7. Add Arabic/English text watermarks and image watermarks with opacity, angle, scale, and tiling.
  8. Password protect (AES-256 + granular permissions) and unlock PDFs.
  9. Extract text to UTF-8 `.txt` preserving Arabic letters cleanly.
  10. Extract embedded images to a folder (with soft-mask alpha support).
  11. Convert multiple images (JPG, PNG, BMP, WEBP, TIFF) to one PDF.
  12. Convert PDF pages to PNG or JPG images at selectable DPI.
  13. Sign PDF with transparent image signature or typed Arabic/English name (with click-to-place preview).
  14. PDF info viewer and metadata editor (Title, Author, Subject, Keywords).
  15. Batch mode (compress, rotate, text watermark, image watermark) with per-file error isolation.
- Bundled Arabic-capable `DejaVuSans` and `DejaVuSans-Bold` fonts and multi-resolution Navy & Gold `icon.ico`.
- Automated `pytest` suite covering all 15 tools, offline AST purity check, i18n parity, and headless GUI smoke test.
- Windows packaging support: `version_info.txt`, `build.bat`, and standalone `--onefile --windowed` `Moafi_PDF_Writer.exe`.
