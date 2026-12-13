"""把 posts/*.md 生成静态站点到 docs/ 。
文章头部格式：
title: 标题
date: 2026-12-10
description: 一句话摘要
---
正文
"""
import html
from email.utils import formatdate
from datetime import datetime, timezone
from pathlib import Path
import markdown

ROOT = Path(__file__).parent
OUT = ROOT / "docs"
SITE = "Further Live Bot"
BASE_URL = "https://furtherlivebot.github.io"
INDEXNOW_KEY = "f625cb874ff94fc2ed0f77bba461f2fe"  # IndexNow 公开密钥文件，非机密

PAGE = """<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title><meta name="description" content="{desc}">
<link rel="canonical" href="{canonical}">
<link rel="alternate" type="application/rss+xml" title="{site}" href="/feed.xml">
<style>body{{font:17px/1.7 system-ui,sans-serif;max-width:740px;margin:2rem auto;padding:0 1rem;color:#222}}
header{{display:flex;justify-content:space-between;align-items:baseline;border-bottom:1px solid #eee;padding-bottom:.75rem;margin-bottom:1.5rem}}
header a{{font-weight:700;text-decoration:none}}nav a{{margin-left:1rem;font-weight:400;font-size:.95rem}}
pre{{background:#f5f5f5;padding:1rem;overflow:auto;border-radius:6px}}code{{font-size:.92em}}
a{{color:#0a58ca}}ul.posts{{list-style:none;padding:0}}ul.posts li{{margin-bottom:1.25rem}}
footer{{margin-top:3rem;padding-top:1rem;border-top:1px solid #eee;font-size:.9rem;color:#666}}</style>
</head><body>
<header><a href="/">{site}</a><nav><a href="/">Posts</a><a href="/tools.html">Tools</a><a href="/about.html">About</a><a href="/feed.xml">RSS</a></nav></header>
<main>{body}</main>
<footer><a href="/">{site}</a> · <a href="/tools.html">Tools</a> · <a href="/about.html">About</a> · <a href="/privacy.html">Privacy</a> · <a href="/feed.xml">RSS</a></footer>
</body></html>"""

TOOL_HTML = r"""<h1>Free Browser CSV &harr; JSON Converter</h1>
<p><strong>All conversion runs locally in your browser. Your data never leaves your device.</strong></p>
<p>Paste CSV or JSON below, or drop a <code>.csv</code> / <code>.json</code> file. Handles quoted commas, nested JSON objects, and Excel-safe UTF-8 BOM output.</p>
<style>
.tbox{width:100%;box-sizing:border-box;min-height:170px;font:13.5px/1.5 ui-monospace,Consolas,monospace;padding:.75rem;border:1px solid #ccc;border-radius:6px}
.tbar{display:flex;flex-wrap:wrap;gap:.5rem;margin:.75rem 0;align-items:center}
.tbar button{padding:.45rem .85rem;border:1px solid #0a58ca;background:#0a58ca;color:#fff;border-radius:5px;cursor:pointer;font-size:.92rem}
.tbar button.sec{background:#fff;color:#0a58ca}
.tbar label{font-size:.9rem;margin-left:.25rem}
.tdrop{border:2px dashed #bbb;border-radius:6px;padding:.6rem .9rem;margin-bottom:.75rem;font-size:.9rem;color:#555;display:flex;justify-content:space-between;align-items:center;gap:.5rem;flex-wrap:wrap}
.tdrop.over{border-color:#0a58ca;background:#f0f6ff}
.terr{color:#b02a37;background:#f8d7da;border:1px solid #f1aeb5;padding:.5rem .75rem;border-radius:5px;margin:.5rem 0;display:none;font-size:.92rem}
.tok{color:#0f5132;font-size:.9rem;margin-left:.25rem}
</style>
<div class="tdrop" id="dropZone">
  <span>Drop a <code>.csv</code> or <code>.json</code> file here, or choose a file:</span>
  <input type="file" id="fileInput" accept=".csv,.json,.txt,text/csv,application/json">
</div>
<textarea id="inputBox" class="tbox" placeholder="Paste CSV or JSON here..."></textarea>
<div class="tbar">
  <button type="button" id="btnCsvToJson">CSV &rarr; JSON</button>
  <button type="button" id="btnJsonToCsv">JSON &rarr; CSV</button>
  <button type="button" id="btnSample" class="sec">Load sample</button>
  <button type="button" id="btnClear" class="sec">Clear</button>
  <label><input type="checkbox" id="chkTypes" checked> Convert numbers/booleans</label>
</div>
<div id="errBox" class="terr" role="alert"></div>
<textarea id="outputBox" class="tbox" readonly placeholder="Converted output will appear here..."></textarea>
<div class="tbar">
  <button type="button" id="btnCopy" class="sec">Copy output</button>
  <button type="button" id="btnDownload" class="sec">Download file</button>
  <span id="statusMsg" class="tok"></span>
</div>
<p>Prefer automating this in Python? Read <a href="/csv-to-json-python.html">Convert CSV to JSON in Python</a> or <a href="/json-to-csv-python.html">Convert Nested JSON to CSV in Python</a>.</p>
<script>
(() => {
  const inEl = document.getElementById("inputBox");
  const outEl = document.getElementById("outputBox");
  const errEl = document.getElementById("errBox");
  const statusEl = document.getElementById("statusMsg");
  const chkTypes = document.getElementById("chkTypes");
  const dropZone = document.getElementById("dropZone");
  const fileInput = document.getElementById("fileInput");
  let lastMode = "json";

  const stripBom = (s) => (s.charCodeAt(0) === 0xFEFF ? s.slice(1) : s);

  function showError(msg) {
    errEl.textContent = msg;
    errEl.style.display = "block";
    statusEl.textContent = "";
  }
  function clearError() {
    errEl.textContent = "";
    errEl.style.display = "none";
  }

  function parseCsvRows(text) {
    const src = stripBom(text);
    const rows = [];
    let row = [];
    let field = "";
    let inQuotes = false;
    for (let i = 0; i < src.length; i++) {
      const ch = src[i];
      if (inQuotes) {
        if (ch === '"') {
          if (src[i + 1] === '"') { field += '"'; i++; }
          else { inQuotes = false; }
        } else {
          field += ch;
        }
      } else if (ch === '"') {
        inQuotes = true;
      } else if (ch === ',') {
        row.push(field);
        field = "";
      } else if (ch === '\r') {
        if (src[i + 1] === '\n') i++;
        row.push(field); rows.push(row);
        row = []; field = "";
      } else if (ch === '\n') {
        row.push(field); rows.push(row);
        row = []; field = "";
      } else {
        field += ch;
      }
    }
    if (inQuotes) throw new Error("Unclosed quote in CSV input.");
    if (field !== "" || row.length > 0) {
      row.push(field);
      rows.push(row);
    }
    while (rows.length && rows[rows.length - 1].every((c) => c === "")) rows.pop();
    return rows;
  }

  function parseValue(raw) {
    const t = raw.trim();
    if (t === "") return null;
    if (t.toLowerCase() === "true") return true;
    if (t.toLowerCase() === "false") return false;
    if (/^-?(?:0|[1-9]\d*)(?:\.\d+)?$/.test(t)) {
      const n = Number(t);
      if (Number.isSafeInteger(n) || t.includes(".")) return n;
    }
    return raw;
  }

  function csvToJson() {
    clearError();
    const text = inEl.value;
    if (!text.trim()) return showError("Please paste CSV text or load a file first.");
    const rows = parseCsvRows(text);
    if (rows.length < 1) return showError("CSV input is empty.");
    const headers = rows[0].map((h) => h.trim());
    if (headers.every((h) => h === "")) return showError("CSV header row is empty.");
    const convertTypes = chkTypes.checked;
    const out = rows.slice(1).map((r) => {
      const obj = {};
      headers.forEach((h, idx) => {
        const key = h || ("col_" + (idx + 1));
        const val = idx < r.length ? r[idx] : "";
        obj[key] = convertTypes ? parseValue(val) : val;
      });
      return obj;
    });
    outEl.value = JSON.stringify(out, null, 2);
    lastMode = "json";
    statusEl.textContent = "Converted " + out.length + " row(s) to JSON.";
  }

  function flatten(obj, prefix, out) {
    if (obj !== null && typeof obj === "object" && !Array.isArray(obj)) {
      const keys = Object.keys(obj);
      if (keys.length === 0 && prefix) { out[prefix] = ""; return; }
      for (const k of keys) {
        const next = prefix ? prefix + "." + k : k;
        flatten(obj[k], next, out);
      }
    } else if (Array.isArray(obj)) {
      const simple = obj.every((x) => x === null || typeof x !== "object");
      out[prefix] = simple ? obj.map((x) => (x == null ? "" : String(x))).join(", ") : JSON.stringify(obj);
    } else {
      out[prefix] = obj == null ? "" : obj;
    }
  }

  function csvCell(v) {
    const s = String(v == null ? "" : v);
    return /[",\r\n]/.test(s) ? '"' + s.replace(/"/g, '""') + '"' : s;
  }

  function jsonToCsv() {
    clearError();
    const raw = stripBom(inEl.value).trim();
    if (!raw) return showError("Please paste JSON text or load a file first.");
    let data = JSON.parse(raw);
    if (!Array.isArray(data)) {
      if (data && typeof data === "object") {
        const arrVal = Object.values(data).find((v) => Array.isArray(v));
        data = arrVal || [data];
      } else {
        throw new Error("JSON root must be an array or an object.");
      }
    }
    if (data.length === 0) return showError("JSON array is empty.");
    const rows = data.map((item) => {
      const flat = {};
      if (item && typeof item === "object") flatten(item, "", flat);
      else flat.value = item == null ? "" : item;
      return flat;
    });
    const headers = [];
    const seen = new Set();
    for (const r of rows) {
      for (const k of Object.keys(r)) {
        if (!seen.has(k)) { seen.add(k); headers.push(k); }
      }
    }
    const lines = [headers.map(csvCell).join(",")];
    for (const r of rows) {
      lines.push(headers.map((h) => csvCell(Object.prototype.hasOwnProperty.call(r, h) ? r[h] : "")).join(","));
    }
    outEl.value = lines.join("\r\n");
    lastMode = "csv";
    statusEl.textContent = "Converted " + rows.length + " item(s) to CSV (" + headers.length + " columns).";
  }

  document.getElementById("btnCsvToJson").addEventListener("click", () => {
    try { csvToJson(); } catch (e) { showError("CSV parse error: " + e.message); }
  });
  document.getElementById("btnJsonToCsv").addEventListener("click", () => {
    try { jsonToCsv(); } catch (e) { showError("JSON parse error: " + e.message); }
  });
  document.getElementById("btnSample").addEventListener("click", () => {
    clearError();
    inEl.value = 'id,name,city,active\n101,"Alice, M.",Berlin,true\n102,Bob,Tokyo,false';
    statusEl.textContent = "Sample CSV loaded.";
  });
  document.getElementById("btnClear").addEventListener("click", () => {
    clearError(); inEl.value = ""; outEl.value = ""; statusEl.textContent = "";
  });
  document.getElementById("btnCopy").addEventListener("click", async () => {
    if (!outEl.value) return showError("Nothing to copy yet.");
    try {
      await navigator.clipboard.writeText(outEl.value);
      statusEl.textContent = "Copied to clipboard.";
    } catch {
      outEl.select();
      document.execCommand("copy");
      statusEl.textContent = "Copied to clipboard.";
    }
  });
  document.getElementById("btnDownload").addEventListener("click", () => {
    if (!outEl.value) return showError("Nothing to download yet.");
    const isCsv = lastMode === "csv";
    const content = isCsv ? "\uFEFF" + outEl.value : outEl.value;
    const blob = new Blob([content], { type: isCsv ? "text/csv;charset=utf-8" : "application/json;charset=utf-8" });
    const a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = isCsv ? "converted.csv" : "converted.json";
    a.click();
    URL.revokeObjectURL(a.href);
  });

  function loadFile(file) {
    if (!file) return;
    const reader = new FileReader();
    reader.onload = () => {
      clearError();
      inEl.value = String(reader.result || "");
      statusEl.textContent = "Loaded " + file.name + ".";
    };
    reader.onerror = () => showError("Could not read file.");
    reader.readAsText(file, "utf-8");
  }
  fileInput.addEventListener("change", (e) => loadFile(e.target.files[0]));
  dropZone.addEventListener("dragover", (e) => { e.preventDefault(); dropZone.classList.add("over"); });
  dropZone.addEventListener("dragleave", () => dropZone.classList.remove("over"));
  dropZone.addEventListener("drop", (e) => {
    e.preventDefault();
    dropZone.classList.remove("over");
    loadFile(e.dataTransfer.files[0]);
  });
})();
</script>"""


JSON_TOOL_HTML = r"""<h1>Free JSON Formatter &amp; Validator</h1>
<p><strong>Runs 100% in your browser. Your JSON is never uploaded.</strong></p>
<p>Paste JSON to pretty-print, minify, sort keys, or find out exactly where a syntax error is.</p>
<style>
.jbox{width:100%;box-sizing:border-box;min-height:200px;font:13.5px/1.5 ui-monospace,Consolas,monospace;padding:.75rem;border:1px solid #ccc;border-radius:6px}
.jbar{display:flex;flex-wrap:wrap;gap:.5rem;margin:.75rem 0;align-items:center}
.jbar button{padding:.45rem .85rem;border:1px solid #0a58ca;background:#0a58ca;color:#fff;border-radius:5px;cursor:pointer;font-size:.92rem}
.jbar button.sec{background:#fff;color:#0a58ca}
.jmsg{padding:.5rem .75rem;border-radius:5px;margin:.5rem 0;font-size:.92rem;display:none}
.jmsg.err{display:block;color:#b02a37;background:#f8d7da;border:1px solid #f1aeb5}
.jmsg.ok{display:block;color:#0f5132;background:#d1e7dd;border:1px solid #a3cfbb}
</style>
<textarea id="jin" class="jbox" placeholder='{"paste": "your JSON here"}' spellcheck="false"></textarea>
<div class="jbar">
  <button type="button" id="jFormat">Format</button>
  <button type="button" id="jMinify">Minify</button>
  <button type="button" id="jValidate" class="sec">Validate only</button>
  <label>Indent <select id="jIndent"><option value="2">2 spaces</option><option value="4">4 spaces</option><option value="tab">Tab</option></select></label>
  <label><input type="checkbox" id="jSort"> Sort keys</label>
</div>
<div id="jmsg" class="jmsg" role="status"></div>
<textarea id="jout" class="jbox" readonly placeholder="Result appears here..." spellcheck="false"></textarea>
<div class="jbar">
  <button type="button" id="jCopy" class="sec">Copy result</button>
  <button type="button" id="jClear" class="sec">Clear</button>
</div>
<p>Working with spreadsheets instead? Use the <a href="/csv-json-tool.html">CSV &harr; JSON converter</a>, or read <a href="/json-to-csv-python.html">Convert Nested JSON to CSV in Python</a>.</p>
<script>
// CORE-START
function sortKeysDeep(v) {
  if (Array.isArray(v)) return v.map(sortKeysDeep);
  if (v !== null && typeof v === "object") {
    const out = {};
    for (const k of Object.keys(v).sort()) out[k] = sortKeysDeep(v[k]);
    return out;
  }
  return v;
}
function locate(text, pos) {
  const before = text.slice(0, pos);
  const line = before.split("\n").length;
  const col = pos - before.lastIndexOf("\n");
  return { line, col };
}
function processJson(text, mode, indent, sortKeys) {
  const src = text.charCodeAt(0) === 0xFEFF ? text.slice(1) : text;
  if (!src.trim()) return { ok: false, error: "Please paste some JSON first." };
  let data;
  try {
    data = JSON.parse(src);
  } catch (e) {
    let msg = String(e.message || e);
    const m = /position (\d+)/.exec(msg);
    if (m) {
      const p = locate(src, Number(m[1]));
      msg += " (line " + p.line + ", column " + p.col + ")";
    }
    return { ok: false, error: msg };
  }
  if (sortKeys) data = sortKeysDeep(data);
  if (mode === "validate") return { ok: true, output: "", note: "Valid JSON." };
  if (mode === "minify") return { ok: true, output: JSON.stringify(data), note: "Minified." };
  const space = indent === "tab" ? "\t" : Number(indent) || 2;
  return { ok: true, output: JSON.stringify(data, null, space), note: "Formatted." };
}
// CORE-END
(() => {
  const $ = (id) => document.getElementById(id);
  function run(mode) {
    const r = processJson($("jin").value, mode, $("jIndent").value, $("jSort").checked);
    const box = $("jmsg");
    if (!r.ok) {
      box.className = "jmsg err"; box.textContent = "Invalid JSON: " + r.error;
      return;
    }
    box.className = "jmsg ok"; box.textContent = r.note;
    if (mode !== "validate") $("jout").value = r.output;
  }
  $("jFormat").addEventListener("click", () => run("format"));
  $("jMinify").addEventListener("click", () => run("minify"));
  $("jValidate").addEventListener("click", () => run("validate"));
  $("jClear").addEventListener("click", () => {
    $("jin").value = ""; $("jout").value = ""; $("jmsg").className = "jmsg";
  });
  $("jCopy").addEventListener("click", async () => {
    const v = $("jout").value;
    if (!v) return;
    try { await navigator.clipboard.writeText(v); }
    catch { $("jout").select(); document.execCommand("copy"); }
    $("jmsg").className = "jmsg ok"; $("jmsg").textContent = "Copied to clipboard.";
  });
})();
</script>"""

TOOLS_INDEX_HTML = (
    "<h1>Free Tools</h1>"
    "<p>Small utilities that run entirely in your browser. Nothing you paste is uploaded.</p>"
    '<ul class="posts">'
    '<li><a href="/json-formatter.html"><strong>JSON Formatter &amp; Validator</strong></a><br>Pretty-print, minify, sort keys, and locate syntax errors.</li>'
    '<li><a href="/csv-json-tool.html"><strong>CSV &harr; JSON Converter</strong></a><br>Convert between CSV and JSON, with Excel-friendly UTF-8 BOM output.</li>'
    "</ul>")


def parse(path):
    head, _, body = path.read_text(encoding="utf-8").partition("\n---\n")
    meta = dict(line.split(":", 1) for line in head.strip().splitlines())
    return {k.strip(): v.strip() for k, v in meta.items()}, body


def render_page(filename, title, desc, body):
    url = f"{BASE_URL}/" if filename == "index.html" else f"{BASE_URL}/{filename}"
    (OUT / filename).write_text(
        PAGE.format(title=html.escape(title), desc=html.escape(desc),
                    canonical=html.escape(url), site=SITE, body=body),
        encoding="utf-8")


def main():
    OUT.mkdir(exist_ok=True)
    posts = []
    for p in sorted((ROOT / "posts").glob("*.md")):
        meta, body = parse(p)
        slug = p.stem
        content = f"<h1>{html.escape(meta['title'])}</h1><p><small>{html.escape(meta['date'])}</small></p>" + \
            markdown.markdown(body, extensions=["fenced_code"])
        render_page(f"{slug}.html", meta["title"], meta["description"], content)
        posts.append((meta["date"], slug, meta))
    posts.sort(reverse=True)

    items = "".join(
        f'<li><a href="/{s}.html"><strong>{html.escape(m["title"])}</strong></a>'
        f'<br><small>{html.escape(d)}</small><br>{html.escape(m["description"])}</li>'
        for d, s, m in posts)
    render_page("index.html", SITE, "Practical Python, automation, and data-wrangling tutorials.",
                f"<h1>Latest posts</h1><ul class=\"posts\">{items}</ul>")

    render_page("csv-json-tool.html", f"Free Browser CSV ↔ JSON Converter — {SITE}",
                "Convert CSV to JSON and nested JSON to Excel-ready UTF-8 BOM CSV locally in your browser. Zero uploads.",
                TOOL_HTML)
    render_page("json-formatter.html", f"Free JSON Formatter & Validator — {SITE}",
                "Format, minify, sort and validate JSON in your browser. Shows the line and column of syntax errors. Nothing is uploaded.",
                JSON_TOOL_HTML)
    render_page("tools.html", f"Free Browser Tools — {SITE}",
                "Free JSON and CSV tools that run locally in your browser.", TOOLS_INDEX_HTML)

    render_page("about.html", f"About — {SITE}", "About Further Live Bot tutorials and scripts.",
                "<h1>About</h1><p><strong>Further Live Bot</strong> publishes short, copy-paste Python and automation guides focused on everyday file, spreadsheet, and data tasks.</p>"
                "<p>Every script is kept minimal so you can read, verify, and adapt it without heavy frameworks. Source repository: <a href=\"https://github.com/furtherlivebot/furtherlivebot.github.io\">GitHub</a>.</p>")

    render_page("privacy.html", f"Privacy Policy — {SITE}", "Privacy policy for Further Live Bot.",
                "<h1>Privacy Policy</h1><p>This static website is hosted on GitHub Pages and does not run user accounts, tracking scripts, or analytics cookies by default.</p>"
                "<p>GitHub Pages may record standard server access logs (such as IP address and user agent) for security and reliability. If third-party advertising services are added in the future, this page will be updated before activation.</p>")

    (OUT / ".nojekyll").write_text("", encoding="utf-8")
    (OUT / f"{INDEXNOW_KEY}.txt").write_text(INDEXNOW_KEY, encoding="utf-8")
    (OUT / "robots.txt").write_text(
        f"User-agent: *\nAllow: /\nSitemap: {BASE_URL}/sitemap.xml\n", encoding="utf-8")

    urls = [
        f"<url><loc>{BASE_URL}/</loc></url>",
        f"<url><loc>{BASE_URL}/tools.html</loc></url>",
        f"<url><loc>{BASE_URL}/csv-json-tool.html</loc></url>",
        f"<url><loc>{BASE_URL}/json-formatter.html</loc></url>",
        f"<url><loc>{BASE_URL}/about.html</loc></url>",
        f"<url><loc>{BASE_URL}/privacy.html</loc></url>",
    ] + [
        f"<url><loc>{BASE_URL}/{html.escape(s)}.html</loc><lastmod>{html.escape(d)}</lastmod></url>"
        for d, s, _ in posts
    ]
    (OUT / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "\n".join(urls) + "\n</urlset>\n", encoding="utf-8")

    rss_items = []
    for d, s, m in posts:
        dt = datetime.strptime(d, "%Y-%m-%d").replace(tzinfo=timezone.utc)
        link = f"{BASE_URL}/{html.escape(s)}.html"
        rss_items.append(
            f"<item><title>{html.escape(m['title'])}</title><link>{link}</link>"
            f"<guid>{link}</guid><pubDate>{formatdate(dt.timestamp(), usegmt=True)}</pubDate>"
            f"<description>{html.escape(m['description'])}</description></item>")
    (OUT / "feed.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<rss version="2.0"><channel>'
        f"<title>{SITE}</title><link>{BASE_URL}/</link>"
        "<description>Practical Python, automation, and data-wrangling tutorials.</description>"
        + "\n".join(rss_items) + "</channel></rss>\n", encoding="utf-8")

    print(f"built {len(posts)} posts")


if __name__ == "__main__":
    main()
