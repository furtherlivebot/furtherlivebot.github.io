title: Split a Large CSV into Smaller Files with Python (Keeps the Header)
date: 2026-12-12
description: A standard-library Python script that splits a huge CSV into chunks of N rows, repeating the header in every file, without loading the whole file into memory.
---
Excel stops at 1,048,576 rows, and many upload forms and tools reject files above a certain size. If you have a CSV that is too big, you can split it into smaller files. This script uses only the standard library and reads the file one row at a time, so it works even on files larger than your RAM.

## The script

Save as `split_csv.py`:

```python
import csv
import sys
from pathlib import Path


def split_csv(path, rows_per_file, out_dir=None):
    path = Path(path)
    out_dir = Path(out_dir) if out_dir else path.parent / f"{path.stem}_parts"
    out_dir.mkdir(parents=True, exist_ok=True)

    # utf-8-sig removes the BOM that Excel adds; output is written the same way
    with path.open("r", encoding="utf-8-sig", newline="") as src:
        reader = csv.reader(src)
        header = next(reader, None)
        if header is None:
            sys.exit("The file is empty.")

        part, rows, writer, out = 0, 0, None, None
        total = 0
        for row in reader:
            if writer is None or rows >= rows_per_file:
                if out:
                    out.close()
                part += 1
                rows = 0
                target = out_dir / f"{path.stem}_part{part:03d}.csv"
                out = target.open("w", encoding="utf-8-sig", newline="")
                writer = csv.writer(out)
                writer.writerow(header)
            writer.writerow(row)
            rows += 1
            total += 1
        if out:
            out.close()
    print(f"Split {total} rows into {part} file(s) in {out_dir}")


if __name__ == "__main__":
    if len(sys.argv) < 3:
        sys.exit("Usage: python split_csv.py INPUT.csv ROWS_PER_FILE [OUTPUT_FOLDER]")
    split_csv(sys.argv[1], int(sys.argv[2]), *sys.argv[3:4])
```

## Usage

Split `sales.csv` into files of 100,000 rows each:

```bash
python split_csv.py sales.csv 100000
```

The pieces are saved in a new folder next to the original, named `sales_parts`, as `sales_part001.csv`, `sales_part002.csv`, and so on. Every piece starts with the same header row, so each one opens correctly on its own.

## Why this approach

- **Constant memory.** The script processes one row at a time instead of loading everything, unlike `pd.read_csv` on the whole file.
- **Correct quoting.** It uses the `csv` module, so fields that contain commas or line breaks inside quotes are not cut in half. Splitting with a plain "every N lines" tool can break such rows.
- **Original untouched.** Output goes to a separate folder.

## Tips

- Other delimiters: pass `delimiter=";"` to both `csv.reader` and `csv.writer` for semicolon-separated files.
- To join the pieces again later, see [Merge multiple Excel files with Python](/merge-excel-files-python.html) for the same idea with spreadsheets.
- With pandas you can do the same using `pd.read_csv(path, chunksize=N)`, which is shorter if you already use pandas.
