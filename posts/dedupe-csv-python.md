title: Remove Duplicate Rows from a CSV with Python (Keep First or Last)
date: 2026-12-14
description: A standard-library Python script that removes duplicate rows from a CSV, either by whole-row match or by chosen key columns, keeping the first or last occurrence and preserving order.
---
Exports from CRMs, shops and surveys often contain the same record more than once. This script removes duplicates from a CSV using only the standard library. It preserves the original row order, can compare whole rows or just chosen columns, and never modifies the input file.

## The script

Save as `dedupe_csv.py`:

```python
import csv
import sys
from pathlib import Path


def dedupe(src, dst, key_cols=None, keep="first"):
    with Path(src).open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.reader(f)
        header = next(reader, None)
        if header is None:
            sys.exit("The file is empty.")
        rows = list(reader)

    if key_cols:
        missing = [c for c in key_cols if c not in header]
        if missing:
            sys.exit(f"Column(s) not found: {missing}. Available: {header}")
        idx = [header.index(c) for c in key_cols]
    else:
        idx = list(range(len(header)))

    def key(row):
        # Strip spaces and ignore case so "Ann@x.com " equals "ann@x.com"
        return tuple(row[i].strip().lower() if i < len(row) else "" for i in idx)

    if keep == "last":
        rows.reverse()
    seen, kept = set(), []
    for row in rows:
        k = key(row)
        if k not in seen:
            seen.add(k)
            kept.append(row)
    if keep == "last":
        kept.reverse()

    with Path(dst).open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(kept)
    print(f"{len(rows)} rows -> {len(kept)} rows ({len(rows) - len(kept)} duplicates removed)")


if __name__ == "__main__":
    if len(sys.argv) < 3:
        sys.exit("Usage: python dedupe_csv.py INPUT.csv OUTPUT.csv [COLUMNS] [first|last]\n"
                 "  COLUMNS: comma-separated names to compare, or '-' for whole rows")
    cols = None
    if len(sys.argv) > 3 and sys.argv[3] != "-":
        cols = [c.strip() for c in sys.argv[3].split(",")]
    keep = sys.argv[4] if len(sys.argv) > 4 else "first"
    if keep not in ("first", "last"):
        sys.exit("Last argument must be 'first' or 'last'.")
    dedupe(sys.argv[1], sys.argv[2], cols, keep)
```

## Usage

Remove rows that are identical in every column:

```bash
python dedupe_csv.py contacts.csv clean.csv
```

Treat rows with the same email as duplicates, keeping the first one:

```bash
python dedupe_csv.py contacts.csv clean.csv email
```

Compare on two columns and keep the **last** occurrence (useful when later rows are newer):

```bash
python dedupe_csv.py orders.csv clean.csv customer_id,product last
```

## How it works

- Each row is turned into a key. Rows with a key already seen are dropped.
- The key ignores leading and trailing spaces and letter case, so `Ann@x.com ` and `ann@x.com` count as the same.
- For "keep last", the rows are reversed, filtered, then reversed back, so the original order is kept.
- Output uses `utf-8-sig`, so Excel opens it correctly.

## Things to watch

- Case-insensitive matching is convenient for emails, but wrong for case-sensitive IDs. Remove `.lower()` in that case.
- The whole file is read into memory. That is fine for millions of rows on a normal computer; for files larger than your RAM, sort the file first or use a database.
- Always check the count in the output, and keep the original file until you have looked at the result.
