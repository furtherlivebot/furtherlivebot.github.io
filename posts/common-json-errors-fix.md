title: Common JSON Syntax Errors and How to Fix Them (Trailing Commas, Quotes and More)
date: 2026-12-13
description: The six JSON mistakes that cause most parse errors, with before-and-after examples, plus a short Python snippet that reports the exact line and column of the problem.
---
You paste JSON into a program and get `Unexpected token` or `Expecting property name enclosed in double quotes`. JSON is a strict format, much stricter than JavaScript object syntax. Here are the six mistakes behind most parse errors.

To find the exact spot quickly, paste your text into the [JSON Formatter & Validator](/json-formatter.html). It runs in your browser and shows the line and column of the first error.

## 1. Trailing comma

Not allowed after the last item.

```text
{"a": 1, "b": 2,}      <- wrong
{"a": 1, "b": 2}       <- correct
```

## 2. Single quotes

Keys and strings must use double quotes.

```text
{'name': 'Ann'}        <- wrong
{"name": "Ann"}        <- correct
```

## 3. Unquoted keys

```text
{name: "Ann"}          <- wrong (valid JavaScript, invalid JSON)
{"name": "Ann"}        <- correct
```

## 4. Comments

JSON has no comments. Remove `// ...` and `/* ... */`, or keep notes in a separate field such as `"_note"`.

## 5. Missing or extra commas and brackets

```text
{"a": 1 "b": 2}        <- missing comma between items
[1, 2, 3               <- missing closing bracket
```

An editor that highlights matching brackets helps here.

## 6. Python-style values

`True`, `False`, `None`, `NaN` and `Infinity` are not valid JSON. Use `true`, `false` and `null`. If you print a Python dict and paste it as JSON, you will hit this and the single-quote problem together. Use `json.dumps(data)` to produce correct JSON instead.

## Find the exact position in Python

The standard library tells you where parsing failed:

```python
import json
import sys


def check(text):
    try:
        json.loads(text)
        print("Valid JSON")
    except json.JSONDecodeError as e:
        print(f"Invalid JSON: {e.msg} at line {e.lineno}, column {e.colno}")
        line = text.splitlines()[e.lineno - 1]
        print(line)
        print(" " * (e.colno - 1) + "^")
        return False
    return True


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Usage: python check_json.py FILE.json")
    with open(sys.argv[1], encoding="utf-8-sig") as f:
        sys.exit(0 if check(f.read()) else 1)
```

Run it:

```bash
python check_json.py data.json
```

Example output:

```text
Invalid JSON: Expecting property name enclosed in double quotes at line 3, column 1
}
^
```

The caret points at the place where the parser gave up. The real mistake is often just before it, for example the trailing comma on the previous line.

## A quick checklist

1. Are all keys and strings in double quotes?
2. Is there a comma between every pair of items, and none after the last one?
3. Do all `{` and `[` have a matching `}` and `]`?
4. Are there any comments or Python-style values?
5. Does the file start with a stray character? Use `utf-8-sig` to skip a BOM.
