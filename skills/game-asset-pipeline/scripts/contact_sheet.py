"""Tile thumbnails into one labelled contact sheet.

    python <skill>/scripts/contact_sheet.py <thumb_dir> <out.png> [columns] [name ...]
With names, only those thumbnails (by stem) are used, in that order; otherwise all, sorted.
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


def main():
    thumb_dir, out = Path(sys.argv[1]), Path(sys.argv[2])
    cols = int(sys.argv[3]) if len(sys.argv) > 3 else 8
    names = sys.argv[4:]
    files = [thumb_dir / f"{n}.png" for n in names] if names else sorted(thumb_dir.glob("*.png"))
    files = [f for f in files if f.exists()]
    tile, tile_h = Image.open(files[0]).size
    label_h = 22
    rows = (len(files) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * tile, rows * (tile_h + label_h)), (255, 255, 255))
    draw = ImageDraw.Draw(sheet)
    try:
        font = ImageFont.truetype("arial.ttf", 13)
    except OSError:
        font = ImageFont.load_default()
    for i, f in enumerate(files):
        x, y = (i % cols) * tile, (i // cols) * (tile_h + label_h)
        sheet.paste(Image.open(f).convert("RGB"), (x, y))
        draw.text((x + 4, y + tile_h + 3), f.stem[:32], fill=(40, 40, 40), font=font)
    out.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out)
    print(f"[sheet] {len(files)} tiles -> {out}")


main()
