title: How to Merge Multiple Excel Files into One with Python (pandas)
date: 2026-12-10
description: A short, copy-paste Python script that merges every .xlsx file in a folder into one sheet, with a column showing the source file.
---
If you have a folder full of Excel files with the same columns (monthly reports, exports from a tool, survey results), merging them by hand is slow and error-prone. Here is a short Python script that does it in seconds.

## What you need

- Python 3.9 or newer
- Two libraries: `pandas` and `openpyxl`

```bash
pip install pandas openpyxl
```

## The script

Save this as `merge_excel.py`:

```python
import sys
from pathlib import Path
import pandas as pd


def main(folder, out):
    files = sorted(Path(folder).glob("*.xlsx"))
    if not files:
        sys.exit("No .xlsx files found in the folder")
    frames = []
    for f in files:
        df = pd.read_excel(f)
        df.insert(0, "source_file", f.name)
        frames.append(df)
    pd.concat(frames, ignore_index=True).to_excel(out, index=False)
    print(f"Merged {len(files)} files -> {out}")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("Usage: python merge_excel.py INPUT_FOLDER OUTPUT.xlsx")
    main(sys.argv[1], sys.argv[2])
```

## How to run it

```bash
python merge_excel.py reports merged.xlsx
```

The result is a single sheet. The first column, `source_file`, tells you which file each row came from, which makes it easy to trace a number back to its origin.

## How it works

1. `Path(folder).glob("*.xlsx")` lists every Excel file in the folder.
2. `pd.read_excel` loads each file into a table.
3. `df.insert(0, "source_file", ...)` adds a column with the file name.
4. `pd.concat` stacks all tables on top of each other.
5. `to_excel` writes the combined table to a new file.

## Common problems

- **Columns have different names.** `concat` keeps all columns and fills the gaps with empty cells. Rename columns before merging if they should match.
- **Old `.xls` files.** Change the glob to `*.xls` and install `xlrd`, or re-save them as `.xlsx`.
- **Several sheets per file.** Use `pd.read_excel(f, sheet_name=None)` to load all sheets as a dictionary, then loop over it.
- **Very large files.** Consider saving to CSV instead, which is much faster than Excel.

## Wrap-up

This is about twenty lines of code, and it replaces a repetitive manual job. If you need to automate other spreadsheet tasks, the same pattern (read, transform, write) works for almost all of them.
