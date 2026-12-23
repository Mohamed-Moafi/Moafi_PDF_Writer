"""Generate crisp multi-resolution Navy & Gold icons for Moafi_PDF_Writer."""

from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

NAVY_DARK = (7, 19, 38, 255)
NAVY = (11, 29, 58, 255)
NAVY_LIGHT = (24, 52, 96, 255)
GOLD = (212, 175, 55, 255)
GOLD_BRIGHT = (232, 200, 92, 255)
CREAM = (248, 249, 252, 255)


def render_icon(size: int = 512) -> Image.Image:
    """Render a high-resolution master icon for clean downsampling."""
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    pad = int(size * 0.04)
    radius = int(size * 0.20)
    # Outer gold border rounded square
    draw.rounded_rectangle(
        [pad, pad, size - pad, size - pad],
        radius=radius,
        fill=NAVY_DARK,
        outline=GOLD,
        width=max(2, int(size * 0.032)),
    )

    inner_pad = int(size * 0.095)
    draw.rounded_rectangle(
        [inner_pad, inner_pad, size - inner_pad, size - inner_pad],
        radius=int(size * 0.15),
        fill=NAVY,
        outline=(212, 175, 55, 90),
        width=max(1, int(size * 0.01)),
    )

    # Stylized PDF document sheet in center
    doc_l = int(size * 0.25)
    doc_r = int(size * 0.75)
    doc_t = int(size * 0.17)
    doc_b = int(size * 0.83)
    fold = int(size * 0.15)

    sheet_pts = [
        (doc_l, doc_t),
        (doc_r - fold, doc_t),
        (doc_r, doc_t + fold),
        (doc_r, doc_b),
        (doc_l, doc_b),
    ]
    draw.polygon(sheet_pts, fill=CREAM, outline=GOLD_BRIGHT)
    draw.line(sheet_pts + [sheet_pts[0]], fill=GOLD, width=max(2, int(size * 0.012)))

    # Corner fold triangle
    fold_pts = [
        (doc_r - fold, doc_t),
        (doc_r - fold, doc_t + fold),
        (doc_r, doc_t + fold),
    ]
    draw.polygon(fold_pts, fill=GOLD_BRIGHT)

    # Gold header ribbon inside the document
    band_t = int(size * 0.36)
    band_b = int(size * 0.56)
    band_l = int(size * 0.18)
    band_r = int(size * 0.82)
    draw.rounded_rectangle(
        [band_l, band_t, band_r, band_b],
        radius=int(size * 0.03),
        fill=GOLD,
        outline=NAVY_DARK,
        width=max(1, int(size * 0.01)),
    )

    # "PDF" lettering in dark navy on gold ribbon
    font_path = Path(__file__).resolve().parent.parent / "assets" / "fonts" / "DejaVuSans-Bold.ttf"
    font_size = int(size * 0.145)
    try:
        font = ImageFont.truetype(str(font_path), font_size)
    except OSError:
        font = ImageFont.load_default()

    label = "PDF"
    bbox = draw.textbbox((0, 0), label, font=font)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]
    tx = (size - tw) / 2 - bbox[0]
    ty = band_t + (band_b - band_t - th) / 2 - bbox[1]
    draw.text((tx, ty), label, font=font, fill=NAVY_DARK)

    # Decorative navy text lines below ribbon
    line_h = max(3, int(size * 0.032))
    for i, frac in enumerate((0.42, 0.36, 0.25)):
        y = int(size * (0.63 + i * 0.06))
        x1 = int(size * 0.32)
        x2 = int(x1 + size * frac)
        draw.rounded_rectangle([x1, y, x2, y + line_h], radius=line_h // 2, fill=NAVY_LIGHT)

    # Small golden nib/pen accent dot at top-left of sheet
    dot_r = int(size * 0.035)
    dot_cx = int(size * 0.35)
    dot_cy = int(size * 0.26)
    draw.ellipse([dot_cx - dot_r, dot_cy - dot_r, dot_cx + dot_r, dot_cy + dot_r], fill=GOLD)

    return img


def main() -> None:
    assets_dir = Path(__file__).resolve().parent.parent / "assets"
    assets_dir.mkdir(parents=True, exist_ok=True)
    master = render_icon(512)

    # Multi-resolution Windows .ico
    sizes = [(16, 16), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)]
    ico_path = assets_dir / "icon.ico"
    master.save(ico_path, format="ICO", sizes=sizes)

    # 64x64 PNG for Tk window iconphoto & About dialog
    png_path = assets_dir / "icon_64.png"
    master.resize((64, 64), Image.Resampling.LANCZOS).save(png_path, format="PNG")

    print(f"Generated {ico_path} ({ico_path.stat().st_size} bytes)")
    print(f"Generated {png_path} ({png_path.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
