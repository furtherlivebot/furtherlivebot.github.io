title: Convert Nested JSON to CSV in Python (Excel-Ready UTF-8 BOM)
date: 2026-12-11
description: A standard-library Python script that flattens nested JSON objects into clean CSV columns and writes UTF-8 with BOM so Excel opens non-ASCII text properly.
---
*Want an instant conversion in your browser? Use our [free local CSV ↔ JSON tool](/csv-json-tool.html) — nothing is uploaded.*

API responses and log exports usually arrive as nested JSON, while spreadsheets expect flat rows and columns. If you need to go the other way, see [Convert CSV to JSON in Python](/csv-to-json-python.html). Here is a short, zero-dependency script that flattens nested dictionaries and writes a CSV file that opens cleanly in Excel.

## The script

Save this as `json_to_csv.py`:

```python
import csv
import json
import sys
from pathlib import Path


def flatten(obj, prefix=""):
    flat = {}
    if isinstance(obj, dict):
        for k, v in obj.items():
            key = f"{prefix}.{k}" if prefix else str(k)
            flat.update(flatten(v, key))
    elif isinstance(obj, list):
        if all(not isinstance(item, (dict, list)) for item in obj):
            flat[prefix] = ", ".join(str(x) for x in obj)
        else:
            flat[prefix] = json.dumps(obj, ensure_ascii=False)
    else:
        flat[prefix] = "" if obj is None else obj
    return flat


def convert(json_path, csv_path):
    data = json.loads(Path(json_path).read_text(encoding="utf-8"))
    if isinstance(data, dict):
        # Support wrapper objects like {"items": [...]}
        for v in data.values():
            if isinstance(v, list):
                data = v
                break
        else:
            data = [data]

    rows = [flatten(item) for item in data]
    headers = list(dict.fromkeys(k for row in rows for k in row))

    # utf-8-sig adds a BOM so Excel displays UTF-8 text without garbled characters
    with Path(csv_path).open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=headers, restval="")
        writer.writeheader()
        writer.writerows(rows)

    print(f"Converted {len(rows)} rows ({len(headers)} columns) -> {csv_path}")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("Usage: python json_to_csv.py INPUT.json OUTPUT.csv")
    convert(sys.argv[1], sys.argv[2])
```

## Example input and output

Input `orders.json`:

```json
[
  {
    "id": 101,
    "customer": {"name": "Alice", "city": "Berlin"},
    "tags": ["vip", "express"]
  },
  {
    "id": 102,
    "customer": {"name": "Bob"},
    "total": 49.5
  }
]
```

Run it:

```bash
python json_to_csv.py orders.json orders.csv
```

Resulting columns: `id`, `customer.name`, `customer.city`, `tags`, `total`. Missing fields on individual objects become empty cells instead of crashing.

## Design details

- **Preserves column order:** `dict.fromkeys(...)` collects every field seen across all rows in first-appearance order, without sorting alphabetically.
- **Handles wrapper objects:** If an API returns `{"data": [...], "count": 2}` instead of a top-level list, the script automatically extracts the list.
- **Excel-safe encoding:** Writing `utf-8-sig` ensures Excel recognizes UTF-8 characters (accents, CJK text, symbols) on double-click.

## When to use `pandas` instead

For multi-hundred-megabyte files or when you need to explode nested lists into multiple rows, `pandas.json_normalize()` is faster and more flexible. For small to medium exports where you want no external dependencies, this script works out of the box.
