title: Batch Resize and Compress Images with Python (Pillow, Safe Output Folder)
date: 2026-12-12
description: A short Pillow script that shrinks every JPEG and PNG in a folder to a maximum size and saves compressed copies to a separate folder, leaving your originals untouched.
---
Photos straight from a phone are often 4–10 MB each, which is far too large for email, forms, or a website. This script shrinks every image in a folder and saves the results to a **separate output folder**, so your originals are never modified.

## Install

```bash
pip install pillow
```

## The script

Save as `compress_images.py`:

```python
import sys
from pathlib import Path
from PIL import Image, ImageOps

EXTS = {".jpg", ".jpeg", ".png"}


def compress(src_dir, out_dir, max_side=1600, quality=82):
    src_dir, out_dir = Path(src_dir), Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    before = after = count = 0
    for f in sorted(src_dir.iterdir()):
        if f.suffix.lower() not in EXTS or not f.is_file():
            continue
        with Image.open(f) as img:
            img = ImageOps.exif_transpose(img)  # respect phone rotation
            img.thumbnail((max_side, max_side))  # keeps aspect ratio, never upscales
            target = out_dir / f.name
            if f.suffix.lower() == ".png":
                img.save(target, optimize=True)
            else:
                img.convert("RGB").save(target, quality=quality, optimize=True)
        before += f.stat().st_size
        after += target.stat().st_size
        count += 1
        print(f"{f.name}: {f.stat().st_size // 1024} KB -> {target.stat().st_size // 1024} KB")
    if count:
        print(f"Done: {count} files, {before // 1024} KB -> {after // 1024} KB")
    else:
        print("No JPEG/PNG files found.")


if __name__ == "__main__":
    if len(sys.argv) < 3:
        sys.exit("Usage: python compress_images.py INPUT_FOLDER OUTPUT_FOLDER [MAX_SIDE] [QUALITY]")
    args = [int(a) for a in sys.argv[3:]]
    compress(sys.argv[1], sys.argv[2], *args)
```

## Usage

```bash
python compress_images.py photos photos_small
```

Optional arguments set the longest side in pixels and the JPEG quality:

```bash
python compress_images.py photos photos_small 1200 75
```

## How it works

- `ImageOps.exif_transpose` applies the rotation stored in the photo, so images do not come out sideways.
- `thumbnail` shrinks the image so its longest side is at most `max_side`, keeping the aspect ratio. It never enlarges small images.
- JPEGs are re-saved with the chosen `quality` (75–85 is a good balance between size and sharpness).
- PNGs are saved with `optimize=True`, which is lossless.
- Output goes to a different folder, and files are never overwritten in place.

## Notes

- Re-saving a JPEG removes its EXIF metadata (such as GPS location) unless you pass `exif=` to `save`. That is often what you want before sharing photos online.
- Transparent PNGs keep their transparency because they are not converted to RGB.
- For very large batches, you can speed things up with `concurrent.futures.ProcessPoolExecutor`.
