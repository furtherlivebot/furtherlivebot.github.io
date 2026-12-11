title: Convert CSV to JSON in Python (Handling UTF-8 BOM and Type Conversion)
date: 2026-12-11
description: A clean Python script using the standard library to convert CSV files into formatted JSON, handling Excel UTF-8 BOM headers and basic number conversion.
---
*Need a quick conversion without running Python? Try our [free browser CSV ↔ JSON converter](/csv-json-tool.html) — it runs 100% locally in your browser.*

Converting a CSV export into JSON is a common task when preparing data for an API, a web frontend, or a NoSQL database. Python's standard library includes both `csv` and `json`, so you do not need to install any third-party packages.

## The script

Save this as `csv_to_json.py`:

```python
import csv
import json
import sys
from pathlib import Path


def parse_value(val):
    text = val.strip()
    if text == "":
        return None
    if text.lower() in ("true", "false"):
        return text.lower() == "true"
    try:
        return int(text)
    except ValueError:
        pass
    try:
        return float(text)
    except ValueError:
        return val


def convert(csv_path, json_path, convert_types=True):
    # utf-8-sig strips the BOM that Excel adds to CSV exports
    with Path(csv_path).open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        rows = []
        for row in reader:
            if convert_types:
                row = {k: parse_value(v) for k, v in row.items()}
            rows.append(row)

    Path(json_path).write_text(
        json.dumps(rows, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    print(f"Converted {len(rows)} rows -> {json_path}")


if __name__ == "__main__":
    if len(sys.argv) < 3:
        sys.exit("Usage: python csv_to_json.py INPUT.csv OUTPUT.json [--raw]")
    convert(sys.argv[1], sys.argv[2], "--raw" not in sys.argv)
```

## How to run it

By default, numbers, booleans, and empty strings are converted to JSON numbers, booleans, and `null`:

```bash
python csv_to_json.py users.csv users.json
```

If you want to keep every field as a string (useful for ZIP codes or IDs with leading zeros), pass `--raw`:

```bash
python csv_to_json.py users.csv users.json --raw
```

## Why `utf-8-sig` matters

If your CSV was exported from Microsoft Excel as "CSV UTF-8", the file starts with a hidden byte order mark (BOM). Using plain `encoding="utf-8"` leaves `\ufeff` attached to the first column name (for example, `"\ufeffid"` instead of `"id"`). Using `encoding="utf-8-sig"` strips it automatically and still works on normal UTF-8 files without a BOM.

## Common variations

- **Compact output:** Remove `indent=2` from `json.dumps` if the file will be consumed by a machine and you want a smaller file size.
- **Semicolon-delimited files (European Excel exports):** Pass `delimiter=";"` to `csv.DictReader(f, delimiter=";")`.
- **Large files (100 MB+):** Instead of building one giant `rows` list in memory, write JSON Lines (`.jsonl`) by dumping one row per line.
