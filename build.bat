@echo off
setlocal enabledelayedexpansion

title Building Moafi_PDF_Writer.exe
echo ======================================================
echo   Moafi_PDF_Writer - Windows Single-File Builder
echo ======================================================

where python >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python 3 is not installed or not in PATH.
    pause
    exit /b 1
)

echo [1/3] Installing dependencies...
python -m pip install --upgrade pip
python -m pip install -r requirements.txt pyinstaller
if errorlevel 1 (
    echo [ERROR] Failed to install required Python packages.
    pause
    exit /b 1
)

echo [2/3] Generating icon if missing...
if not exist "assets\icon.ico" (
    python scripts\generate_icon.py
)

echo [3/3] Building dist\Moafi_PDF_Writer.exe with PyInstaller...
pyinstaller --noconfirm --clean --onefile --windowed ^
  --name Moafi_PDF_Writer ^
  --icon assets\icon.ico ^
  --version-file version_info.txt ^
  --add-data "assets;assets" ^
  --collect-all pymupdf ^
  --hidden-import pypdf ^
  --hidden-import PIL._tkinter_finder ^
  main.py

if errorlevel 1 (
    echo [ERROR] PyInstaller build failed.
    pause
    exit /b 1
)

echo.
echo [SUCCESS] Built: dist\Moafi_PDF_Writer.exe
for %%I in ("dist\Moafi_PDF_Writer.exe") do echo Size: %%~zI bytes
pause
