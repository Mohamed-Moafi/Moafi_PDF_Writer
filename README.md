# Moafi_PDF_Writer

**Version 1.0.0** — A complete offline Windows desktop PDF toolkit with an **Arabic RTL** interface (plus an **English LTR** toggle), styled in a clean **Navy & Gold** theme with **Light** and **Dark** modes.

All PDF processing runs **100% locally** on your machine using `PyMuPDF`, `pypdf`, and `Pillow` only. The application **never makes network calls, never uploads files, and never phones home**.

---

## Features (15 Fully Offline Tools)

1. **Merge PDFs** — Combine multiple PDF files into one with drag-to-reorder file list and page preview.
2. **Split PDF** — Split by page ranges (`1-3, 5, 7-9`), every `N` pages, or extract selected pages visually with thumbnails.
3. **Compress PDF** — Three quality levels (High / Balanced / Max Compression) showing before/after file sizes and savings percentage.
4. **Rotate Pages** — Rotate all or selected pages by 90°, 180°, or 270° with live rotated preview.
5. **Delete & Reorder Pages** — Visually drag page thumbnails to reorder and toggle pages for deletion.
6. **Add Page Numbers** — Stamp searchable Arabic (`صفحة 1 من 5`) or English (`Page 1 of 5`) page numbers with position, start number, font size, and color options.
7. **Watermark** — Add RTL Arabic or English text watermarks or image watermarks (PNG/JPG) with opacity, rotation angle, scale, and tiling controls.
8. **Password & Protection** — Encrypt with AES-256 open/owner passwords and granular permissions (print, copy, modify, annotate), or remove passwords when the correct password is supplied.
9. **Extract Text** — Export UTF-8 (with BOM for Windows Notepad) `.txt` files preserving Arabic letters properly (including presentation-form normalization).
10. **Extract Images** — Extract embedded images (handling soft masks/transparency) to a dedicated folder with a minimum dimension filter.
11. **Images to PDF** — Combine multiple JPG, PNG, BMP, WEBP, or TIFF images into one PDF with page size (`Fit`, `A4`, `Letter`) and orientation controls.
12. **PDF to Images** — Export PDF pages to PNG or JPG at selectable DPI (72–300).
13. **Sign PDF** — Place a signature image (preserving PNG transparency) or typed Arabic/English name (with optional date) on any page by clicking directly on the live preview.
14. **PDF Info & Metadata Editor** — View page count, file size, version, dimensions, encryption status, and edit Title, Author, Subject, and Keywords (saving to a new file).
15. **Batch Mode** — Apply Compress, Rotate, Text Watermark, or Image Watermark to multiple PDFs at once into a chosen output folder with per-file error isolation.

### Additional UX Features
- **Background Threading**: Long operations on large files (100MB+) execute in a background worker thread with a live progress bar and **Cancel** button — the UI never freezes.
- **Native Drag & Drop**: Drag PDFs or images anywhere onto the Windows window (using native Win32 `WM_DROPFILES` with full Unicode/Arabic filename support), plus browse buttons.
- **Non-Destructive Saving**: Original files are **never overwritten**. Outputs are saved next to the source file by default with descriptive suffixes (`_merged`, `_compressed_medium`, `_signed`, etc.), and auto-incremented (`_1`, `_2`, ...) if a file already exists.
- **Recent Files & Settings**: Recent files panel on the Home screen, plus Settings for language (`العربية RTL` / `English LTR`), theme (`Light` / `Dark`), and default output folder.
- **Friendly Errors**: Corrupted, missing, or password-protected PDFs never crash the app; friendly Arabic/English dialogs explain the issue and suggest the fix (including a direct shortcut to Unlock).

---

## Project Structure

```text
Moafi_PDF_Writer/
├── main.py                    # Entry point (DPI awareness + --smoke-test mode)
├── app/
│   ├── __init__.py            # App name & version constants
│   ├── resources.py           # PyInstaller _MEIPASS & asset path resolver
│   ├── config.py              # Persistent settings.json & recent files
│   ├── i18n.py                # Complete Arabic RTL & English LTR strings
│   ├── theme.py               # Navy & Gold light/dark themes & ttk styles
│   ├── worker.py              # Thread-safe background runner & cancellation
│   ├── dnd.py                 # Native Win32 ctypes WM_DROPFILES hook
│   ├── pdf_engine/            # Pure offline PDF engine (PyMuPDF, pypdf, Pillow)
│   ├── ui/                    # Home, Settings, About, MainWindow, reusable widgets
│   └── tools/                 # Base screen + all 15 individual tool screens
├── assets/
│   ├── fonts/                 # Bundled DejaVuSans & DejaVuSans-Bold (Arabic TTF)
│   ├── icon.ico               # Multi-resolution Windows icon (16..256px)
│   └── icon_64.png            # Window & About dialog icon
├── scripts/generate_icon.py   # Icon generator script
├── tests/                     # Automated pytest suite covering all 15 tools
├── version_info.txt           # Windows PE FileDescription / ProductName metadata
├── build.bat                  # One-click Windows PyInstaller rebuild script
├── requirements.txt           # Runtime deps: PyMuPDF, pypdf, Pillow
├── requirements-dev.txt       # Dev deps: pytest, pyinstaller, pefile
├── README.md
└── CHANGELOG.md
```

---

## Running from Source

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
python main.py
```

### Running the Automated Tests

```bash
pip install -r requirements-dev.txt
pytest -v
# On headless Linux:
xvfb-run -a pytest -v
```

---

## Building `Moafi_PDF_Writer.exe`

### Option A: Rebuild on Windows with `build.bat`
Double-click `build.bat` (or run it in Command Prompt). It installs requirements and outputs:
`dist\Moafi_PDF_Writer.exe`

### Option B: Exact PyInstaller Command
```bat
pyinstaller --noconfirm --clean --onefile --windowed ^
  --name Moafi_PDF_Writer ^
  --icon assets\icon.ico ^
  --version-file version_info.txt ^
  --add-data "assets;assets" ^
  --collect-all pymupdf ^
  --hidden-import pypdf ^
  --hidden-import PIL._tkinter_finder ^
  main.py
```

The resulting `Moafi_PDF_Writer.exe` requires:
- **NO installation**
- **NO Python** on the target Windows machine
- **NO internet connection**
- **NO administrator rights**

---

## Known Limitations

- **Scanned / Image-only PDFs (No OCR)**: Because all processing is strictly offline with `PyMuPDF`, `pypdf`, and `Pillow` only (no external OCR engine like Tesseract), `Extract Text` cannot read text baked into scanned page images.
- **Tkinter RTL Widget Ordering**: Tkinter does not natively mirror OS-level window chrome or `ttk.Scale` direction; `Moafi_PDF_Writer` explicitly reverses grid columns, pack sides, text alignment, and anchor points for Arabic RTL throughout the app.
- **Visual Signatures vs. Cryptographic PKCS#7 Signatures**: Tool 13 places a crisp visual signature image or typed Arabic/English name (with optional date) onto the PDF page; it does not perform certificate-authority cryptographic PKCS#7/PAdES signing.
- **PDF Compression Gains**: Already-compressed or text-only PDFs will see modest reductions because image downsampling only rewrites embedded raster images when the result is strictly smaller than the original stream.
- **Startup Time**: Single-file `--onefile` PyInstaller executables unpack bundled libraries (`PyMuPDF` + `Pillow` + fonts) to `%TEMP%` on launch, so cold startup typically takes 1–3 seconds.
- **SmartScreen Warning**: Because the executable is unsigned (no paid EV code-signing certificate), Windows Defender SmartScreen may show a generic "Unknown publisher" prompt on first launch; click *More info → Run anyway*.
