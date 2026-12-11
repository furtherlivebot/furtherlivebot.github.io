title: Find Duplicate Files in a Folder with Python (Fast Size + SHA-256 Check)
date: 2026-12-14
description: A fast, read-only Python script that detects duplicate files in a directory tree by grouping file sizes first and hashing only potential matches with SHA-256.
---
Over time, download folders and photo backups accumulate exact copies of the same files under different names. Computing a cryptographic hash for every file on a large drive is slow, because most files do not share a size with any other file. A two-step approach solves this: group files by size first, then hash only the groups that contain two or more files.

## The script

Save this as `find_duplicates.py`. It is **read-only**: it reports duplicates without deleting anything.

```python
import hashlib
import sys
from collections import defaultdict
from pathlib import Path


def sha256_file(path, chunk_size=65536):
    h = hashlib.sha256()
    with path.open("rb") as f:
        while chunk := f.read(chunk_size):
            h.update(chunk)
    return h.hexdigest()


def find_duplicates(root):
    by_size = defaultdict(list)
    for p in Path(root).rglob("*"):
        if p.is_file() and not p.is_symlink():
            by_size[p.stat().st_size].append(p)

    duplicates = []
    for size, paths in by_size.items():
        if len(paths) < 2:
            continue
        by_hash = defaultdict(list)
        for p in paths:
            try:
                by_hash[sha256_file(p)].append(p)
            except OSError as exc:
                print(f"Skipping {p}: {exc}", file=sys.stderr)
        for digest, group in by_hash.items():
            if len(group) > 1:
                duplicates.append((size, digest, sorted(group)))
    return duplicates


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Usage: python find_duplicates.py FOLDER")
    groups = find_duplicates(sys.argv[1])
    if not groups:
        print("No duplicate files found.")
    for size, digest, paths in groups:
        print(f"\n[{size} bytes | {digest[:12]}]")
        for p in paths:
            print(f"  {p}")
```

## How to run it

```bash
python find_duplicates.py ~/Downloads
```

Sample output:

```text
[248910 bytes | 9f86d081884c]
  Downloads/report.pdf
  Downloads/report (1).pdf
```

## Why it is fast and safe

- **Size pre-filtering:** Two files with different byte sizes can never be identical, so unique-sized files are skipped without reading their contents.
- **Chunked hashing:** Reading 64 KB at a time (`chunk_size=65536`) keeps memory usage flat even on multi-gigabyte video files.
- **Symlinks skipped:** Checking `not p.is_symlink()` avoids counting a symbolic link as a duplicate or looping over directory links.
- **Read-only by default:** Inspect the printed groups before deciding which copy to keep or delete.

## Next steps if you want to clean up

If you want to export the report to a text file for review:

```bash
python find_duplicates.py ~/Downloads > duplicates.txt
```

To estimate wasted disk space, sum `size * (len(paths) - 1)` across every duplicate group.
