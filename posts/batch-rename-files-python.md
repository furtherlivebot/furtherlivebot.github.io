title: Python: Batch Rename Files in a Folder (Safe, with Dry Run)
date: 2026-12-11
description: A safe Python script to batch rename files with a prefix, numbering or text replacement, with a dry-run mode so you can preview changes first.
---
Renaming hundreds of files by hand is tedious. A short Python script can do it, but a bad rename can be hard to undo. This script has a **dry run** mode that prints what it would do without touching anything.

## The script

Save as `rename_files.py`:

```python
import sys
from pathlib import Path


def main(folder, old, new, apply):
    for f in sorted(Path(folder).iterdir()):
        if not f.is_file() or old not in f.name:
            continue
        target = f.with_name(f.name.replace(old, new))
        if target.exists():
            print(f"SKIP (target exists): {target.name}")
            continue
        print(f"{f.name} -> {target.name}")
        if apply:
            f.rename(target)


if __name__ == "__main__":
    if len(sys.argv) < 4:
        sys.exit("Usage: python rename_files.py FOLDER OLD NEW [--apply]")
    main(sys.argv[1], sys.argv[2], sys.argv[3], "--apply" in sys.argv)
```

## Usage

Preview first:

```bash
python rename_files.py photos IMG_ holiday_
```

If the list looks right, run it for real:

```bash
python rename_files.py photos IMG_ holiday_ --apply
```

## Why it is safe

- Nothing changes unless you pass `--apply`.
- It never overwrites an existing file; it skips and tells you.
- It only touches files, not sub-folders.

## Variations

- **Add a prefix to everything:** change the target to `f.with_name("2026_" + f.name)`.
- **Number files:** loop with `enumerate` and build names like `f"{i:03d}{f.suffix}"`.
- **Lowercase extensions:** use `f.suffix.lower()`.

Always run the dry run first, and keep a backup of important folders.
