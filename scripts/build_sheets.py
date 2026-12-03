"""Build concise A4 explainer sheets (equations and values, words and symbols, questions and answers)
from one JSON spec, in the style of the methodology-flowchart skill.

    uv run --no-project --with fonttools --with pymupdf python build_sheets.py SPEC.json --out OUTDIR
    python build_sheets.py SPEC.json --check        # validate text only, no browser

Writes OUTDIR/NAME.html (fonts embedded), NAME.pdf (one sheet per spec page) and NAME-page<k>.png.

It refuses to export when:
  - a page does not fit on exactly one sheet (it names the page that spills);
  - the text uses a banned word or an en or em dash (when the spec forbids them);
  - a character has no glyph in the STIX fonts;
  - a block has an unknown type or tone.
After export it prints how full each page is, so thin pages can be filled and tight ones eased.

Spec format: references/spec-format.md in this skill. Working example: examples/heat-pinn-sheets.json.
"""
from __future__ import annotations

import argparse
import base64
import html as htmllib
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1]
FONT_DIR = Path(os.environ.get("SHEETS_FONT_DIR") or SKILL / "assets" / "fonts")
FONT_FILES = {
    (False, False): "STIX-Regular.otf",
    (True, False): "STIX-Bold.otf",
    (False, True): "STIX-Italic.otf",
    (True, True): "STIX-BoldItalic.otf",
}
DEFAULT_BANNED = ["delve", "moreover", "furthermore", "underscore", "leverage", "utilize", "seamless",
                  "robust", "comprehensive", "pivotal", "transformative", "tapestry", "synergy"]
TONES = {  # fill, stroke, badge
    "peach": ("#fcebe1", "#e3a98a", "#b9532b"),
    "blue": ("#e9effb", "#8ea3dc", "#2f4a9a"),
    "purple": ("#f1ebfa", "#a993d6", "#6b4bb3"),
    "green": ("#e3f3ea", "#82c3a1", "#23735a"),
    "cyan": ("#e4f2f7", "#86bcd0", "#2e6f8e"),
    "gray": ("#f1f2f4", "#a4a9b1", "#4b5361"),
    "orange": ("#fef1e3", "#e2a256", "#c4691b"),
    "red": ("#fbe7e3", "#e2a092", "#b0443a"),
}
PAGES = {"a4-landscape": (297, 210), "a4-portrait": (210, 297),
         "letter-landscape": (279.4, 215.9), "letter-portrait": (215.9, 279.4)}


class SpecError(Exception):
    pass


# ---------------------------------------------------------------- markup

def parse(markup, italic=False, shift=0):
    """Runs of (text, italic, shift). *x* italic, _{x} subscript, ^{x} superscript, \\* a literal star."""
    runs, buffer, i = [], "", 0
    while i < len(markup):
        char = markup[i]
        if char == "\\" and markup[i + 1:i + 2] == "*":
            buffer += "*"
            i += 2
        elif char == "*":
            if buffer:
                runs.append((buffer, italic, shift))
                buffer = ""
            italic = not italic
            i += 1
        elif char in "_^" and markup[i + 1:i + 2] == "{":
            if buffer:
                runs.append((buffer, italic, shift))
                buffer = ""
            depth, j = 1, i + 2
            while depth and j < len(markup):
                depth += {"{": 1, "}": -1}.get(markup[j], 0)
                j += 1
            runs += parse(markup[i + 2:j - 1], italic, 1 if char == "_" else -1)
            i = j
        else:
            buffer += char
            i += 1
    if buffer:
        runs.append((buffer, italic, shift))
    return runs


def keep_numbers(markup):
    """Never split a grouped number such as 5 205 or 10 000 across two lines."""
    return re.sub(r"(\d) (?=\d{3}\b)", "\\1\u00a0", markup)


def rich(markup):
    """Markup as HTML. **bold** (also ***x*:** for a bold italic label), *italic*, _{sub}, ^{sup}."""
    markup = keep_numbers(str(markup))
    # HTML collapses runs of spaces; keep a written gap such as "x = 0,   y = 1" as wide as written
    markup = re.sub(r" {2,}", lambda m: " " + "\u00a0" * (len(m.group()) - 1), markup)
    out = []
    # (?!\*) lets ***x*** close on the last two stars, so a bold italic word works
    for k, part in enumerate(re.split(r"\*\*(.+?)\*\*(?!\*)", markup)):
        h = ""
        for text, italic, shift in parse(part):
            t = htmllib.escape(text)
            if italic:
                t = f"<i>{t}</i>"
            if shift:
                t = f"<sub>{t}</sub>" if shift == 1 else f"<sup>{t}</sup>"
            h += t
        out.append(f"<b>{h}</b>" if k % 2 else h)
    return "".join(out)


# ---------------------------------------------------------------- blocks

def tone(name, where):
    if name not in TONES:
        raise SpecError(f"{where}: unknown tone {name!r}; use one of {', '.join(TONES)}")
    return TONES[name]


def table_html(t, where):
    head = t.get("head") or []
    rows = t.get("rows") or []
    if not rows:
        raise SpecError(f"{where}: table has no rows")
    th = "".join(f"<th>{rich(h)}</th>" for h in head)
    body = "".join("<tr>" + "".join(f"<td>{rich(c)}</td>" for c in r) + "</tr>" for r in rows)
    return f'<table class="tbl">{"<tr>" + th + "</tr>" if th else ""}{body}</table>'


def plot_svg(pl, where):
    """A small computed line plot: series of [x, y] points the agent computed, optional fill and labels."""
    x0, x1 = pl.get("x", [0, 1])
    y0, y1 = pl.get("y", [0, 1])
    W, H, L, B, T, R = 300, pl.get("height", 122), 34, 18, 8, 8
    sx = lambda x: L + (W - L - R) * (x - x0) / (x1 - x0)
    sy = lambda y: H - B - (H - B - T) * (y - y0) / (y1 - y0)
    parts = [f'<line x1="{L}" y1="{H - B}" x2="{W - R}" y2="{H - B}" stroke="#4b5361"/>',
             f'<line x1="{L}" y1="{H - B}" x2="{L}" y2="{T}" stroke="#4b5361"/>']
    for tx in pl.get("xticks", []):
        parts.append(f'<line x1="{sx(tx):.1f}" y1="{H - B}" x2="{sx(tx):.1f}" y2="{H - B + 3}" stroke="#4b5361"/>'
                     f'<text x="{sx(tx):.1f}" y="{H - B + 13}" font-size="9.5" text-anchor="middle" fill="#4b5361">{tx:g}</text>')
    for ty in pl.get("yticks", []):
        parts.append(f'<text x="{L - 5}" y="{sy(ty) + 3:.1f}" font-size="9" text-anchor="end" fill="#4b5361">{ty:g}</text>')
    if pl.get("xlabel"):
        parts.append(f'<text x="{W - R - 4}" y="{H - B - 6}" font-size="10" font-style="italic" fill="#4b5361">'
                     f'{htmllib.escape(pl["xlabel"])}</text>')
    colors = {"blue": "#2f4a9a", "gray": "#6b7280", "orange": "#c46a1c", "green": "#23735a", "red": "#b0443a",
              "purple": "#6b4bb3"}
    for k, s in enumerate(pl.get("series", [])):
        pts = s.get("points") or []
        if len(pts) < 2:
            raise SpecError(f"{where}: plot series {k} needs at least two [x, y] points")
        c = colors.get(s.get("color", "blue"), s.get("color", "#2f4a9a"))
        line = " ".join(f"{sx(x):.1f},{sy(y):.1f}" for x, y in pts)
        if s.get("fill"):
            parts.append(f'<polygon points="{sx(pts[0][0]):.1f},{sy(y0):.1f} {line} {sx(pts[-1][0]):.1f},{sy(y0):.1f}" '
                         f'fill="{c}" fill-opacity="0.18" stroke="none"/>')
        dash = ' stroke-dasharray="4 3"' if s.get("style") == "dashed" else ""
        parts.append(f'<polyline points="{line}" fill="none" stroke="{c}" stroke-width="{s.get("width", 1.6)}"{dash}/>')
        for px, py in s.get("dots", []):
            parts.append(f'<circle cx="{sx(px):.1f}" cy="{sy(py):.1f}" r="2.5" fill="{c}"/>')
        if s.get("label"):
            lx, ly = s.get("label_at", pts[len(pts) // 3])
            parts.append(f'<text x="{sx(lx):.1f}" y="{sy(ly):.1f}" font-size="10" fill="{c}">{svg_text(s["label"])}</text>')
    return f'<svg class="pic" viewBox="0 0 {W} {H}" role="img" aria-label="{htmllib.escape(pl.get("alt", "plot"))}">{"".join(parts)}</svg>'


def svg_text(markup):
    out = ""
    for text, italic, shift in parse(markup):
        t = htmllib.escape(text)
        style = ' font-style="italic"' if italic else ""
        if shift:
            dy = 2.5 if shift == 1 else -3.5
            out += f'<tspan dy="{dy}" font-size="7.5"{style}>{t}</tspan><tspan dy="{-dy}"></tspan>'
        else:
            out += f"<tspan{style}>{t}</tspan>"
    return out


def item_html(item, where):
    if isinstance(item, str):
        return f"<li>{rich(item)}</li>"
    if "table" in item:
        return f'<li class="bare">{table_html(item["table"], where)}</li>'
    if "plot" in item:
        return f'<li class="bare">{plot_svg(item["plot"], where)}</li>'
    if "svg_file" in item:
        return f'<li class="bare"><div class="pic">{Path(item["svg_file"]).read_text()}</div></li>'
    raise SpecError(f"{where}: an item must be text, or have 'table', 'plot' or 'svg_file'")


def block_html(b, where):
    kind = b.get("type")
    if kind == "panel":
        fill, stroke, _ = tone(b.get("tone", "blue"), where)
        rows = ""
        for r in b.get("rows", []):
            if isinstance(r, dict) and "cells" in r:
                cols = r.get("cols", 3)
                inner = (f'<div class="cells" style="grid-template-columns:repeat({cols},1fr)">'
                         + "".join(f"<span>{rich(c)}</span>" for c in r["cells"]) + "</div>")
                rows += f'<div class="eq"><span class="tag">{rich(r.get("tag", ""))}</span>{inner}</div>'
            else:
                tag, text = (r[0], r[1]) if isinstance(r, list) else ("", r)
                rows += f'<div class="eq"><span class="tag">{rich(tag)}</span><span>{rich(text)}</span></div>'
        return (f'<section class="panel" style="background:{fill};border-color:{stroke}">'
                f'<h2>{htmllib.escape(b["title"].upper())}</h2>{rows}</section>')
    if kind == "qa":
        _, stroke, badge = tone(b.get("tone", "blue"), where)
        lis = "".join(item_html(i, where) for i in b.get("items", []))
        ev = f'<p class="ev"><b>Evidence.</b> {rich(b["evidence"])}</p>' if b.get("evidence") else ""
        num = f'<span class="badge" style="background:{badge}">{htmllib.escape(str(b["number"]))}</span>' if "number" in b else ""
        return (f'<section class="qa" style="border-color:{stroke}"><h3>{num}<span>{rich(b["question"])}</span></h3>'
                f'<ul>{lis}</ul>{ev}</section>')
    if kind == "say":
        fill, stroke, _ = tone(b.get("tone", "peach"), where)
        head = b.get("head", ["write", "say", "it is"])
        n = len(head)
        cols = " ".join(["auto"] * (n - 1) + ["1fr"])
        cells = "".join(f'<span class="hd">{htmllib.escape(h)}</span>' for h in head)
        for r in b.get("rows", []):
            if len(r) != n:
                raise SpecError(f"{where}: say row {r!r} needs {n} cells")
            cells += "".join(f"<span>{rich(c)}</span>" for c in r)
        return (f'<section class="panel" style="background:{fill};border-color:{stroke}">'
                f'<h2>{htmllib.escape(b["title"].upper())}</h2>'
                f'<div class="say" style="grid-template-columns:{cols}">{cells}</div></section>')
    if kind == "words":
        fill, stroke, _ = tone(b.get("tone", "green"), where)
        inner = ""
        for g in b.get("groups", []):
            inner += f'<h4>{rich(g["name"])}</h4>' + "".join(
                f"<p><b>{rich(t)}</b>: {rich(d)}</p>" for t, d in g["items"])
        return (f'<section class="panel" style="background:{fill};border-color:{stroke}">'
                f'<h2>{htmllib.escape(b["title"].upper())}</h2>'
                f'<div class="words" style="columns:{b.get("cols", 2)}">{inner}</div></section>')
    if kind == "glossary":
        items = "".join(f"<div><b>{rich(t)}</b>: {rich(d)}</div>" for t, d in b.get("items", []))
        return (f'<section class="band"><h2>{htmllib.escape(b.get("title", "Glossary").upper())}</h2>'
                f'<div class="gl" style="columns:{b.get("cols", 4)}">{items}</div></section>')
    if kind == "band":
        return (f'<section class="band"><h2>{htmllib.escape(b["title"].upper())}</h2>'
                f'<p class="chain">{rich(b["text"])}</p></section>')
    if kind == "table":
        fill, stroke, _ = tone(b.get("tone", "gray"), where)
        return (f'<section class="panel" style="background:{fill};border-color:{stroke}">'
                f'<h2>{htmllib.escape(b["title"].upper())}</h2>{table_html(b, where)}</section>')
    raise SpecError(f"{where}: unknown block type {kind!r} (panel, qa, say, words, glossary, band, table)")


def page_html(p, k, total, spec):
    where = f"page {k}"
    if "columns" in p:
        cols = ""
        for c, col in enumerate(p["columns"]):
            blocks, flex = (col["blocks"], col.get("flex", 1)) if isinstance(col, dict) else (col, 1)
            cols += (f'<div class="col" style="flex:{flex}">'
                     + "".join(block_html(b, f"{where}, column {c + 1}") for b in blocks) + "</div>")
        body = f'<div class="cols">{cols}</div>'
    elif "flow" in p:
        body = (f'<div class="flow" style="columns:{p.get("flow_cols", 3)}">'
                + "".join(block_html(b, where) for b in p["flow"]) + "</div>")
    else:
        raise SpecError(f"{where}: give 'columns' (fixed panels) or 'flow' (answers that run down the columns)")
    body += "".join(block_html(b, f"{where}, after") for b in p.get("after", []))
    if p.get("foot"):
        body += f'<p class="foot">{rich(p["foot"])}</p>'
    return (f'<div class="page"><header><h1>{rich(p["heading"])}</h1><span>{htmllib.escape(spec["title"])} · '
            f'page {k} of {total}</span></header>{body}</div>')


# ---------------------------------------------------------------- checks, fonts, export

def visible_text(markup_html):
    return htmllib.unescape(re.sub(r"<[^>]+>", " ", markup_html))


def check_writing(text, spec):
    w = spec.get("writing", {})
    errors = []
    banned = list(DEFAULT_BANNED if w.get("default_banned", True) else []) + w.get("banned_words", [])
    for word in banned:
        if re.search(rf"\b{re.escape(word)}", text, re.I):
            errors.append(f"banned word: {word!r}")
    if w.get("forbid_dashes", True) and ("—" in text or "–" in text):
        errors.append("en or em dash found; use a period, comma or colon")
    for word in w.get("forbid_words", []):  # words that must not appear at all, such as an audience name
        if re.search(rf"\b{re.escape(word)}\b", text, re.I):
            errors.append(f"word not allowed on these pages: {word!r}")
    return errors


def check_glyphs(text):
    try:
        from fontTools.ttLib import TTFont
    except ImportError:
        return ["fontTools missing: install fonttools (uv run --with fonttools ...)"]
    cmap = TTFont(FONT_DIR / FONT_FILES[(False, False)]).getBestCmap()
    missing = sorted({c for c in text if not c.isspace() and ord(c) not in cmap})
    return ["glyphs missing from STIX: " + " ".join(f"{c!r} U+{ord(c):04X}" for c in missing)] if missing else []


def font_css(text):
    from fontTools import subset
    chars = "".join(set(text)) + "0123456789 .,:;()"
    rules = []
    for (bold, italic), name in FONT_FILES.items():
        options = subset.Options()
        options.flavor = "woff"
        options.layout_features = ["*"]
        font = subset.load_font(str(FONT_DIR / name), options)
        sub = subset.Subsetter(options)
        sub.populate(text=chars)
        sub.subset(font)
        buf = io.BytesIO()
        subset.save_font(font, buf, options)
        data = base64.b64encode(buf.getvalue()).decode()
        rules.append(f"@font-face{{font-family:'Sheet Serif';src:url(data:font/woff;base64,{data}) format('woff');"
                     f"font-weight:{700 if bold else 400};font-style:{'italic' if italic else 'normal'}}}")
    return "\n".join(rules)


CSS = """
@page { size: %(w)smm %(h)smm; margin: 0 }
:root { color-scheme: light }
html, body { margin: 0; background: #fff; color: #1f2328; font-family: 'Sheet Serif', STIX, serif; font-size: %(base)spt }
.page { width: %(w)smm; height: %(h)smm; box-sizing: border-box; padding: 5.5mm 7mm 3mm; break-after: page; overflow: hidden; position: relative }
.page:last-child { break-after: auto }
header { display: flex; justify-content: space-between; align-items: baseline; margin: 0 1mm 3.6mm }
header h1 { font-size: 13pt; margin: 0; color: #2f5d46 }
header span { font-size: 8.5pt; color: #4b5361 }
.cols { display: flex; gap: 3mm; align-items: flex-start }
.col { flex: 1; display: flex; flex-direction: column; gap: 4.6mm; min-width: 0 }
.panel { position: relative; border: 1.1px solid; border-radius: 7px; padding: 3.8mm 2.2mm 1.4mm; break-inside: avoid; margin: 0 0 4.6mm }
.col .panel { margin: 0 }
.panel h2, .band h2 { position: absolute; top: -2.5mm; left: 3mm; margin: 0; font-size: 7.4pt; letter-spacing: 0.6px;
  background: #2f5d46; color: #fff; border-radius: 3mm; padding: 0.45mm 2.3mm }
.eq { display: grid; grid-template-columns: 12.5mm 1fr; column-gap: 1.6mm; font-size: 8.1pt; line-height: 1.38 }
.tag { font-weight: bold; font-size: 7.4pt; color: #2f4a9a; text-align: right; white-space: nowrap }
.cells { display: grid; column-gap: 2mm }
sub, sup { font-size: 70%%; line-height: 0 }
.flow { column-gap: 6mm; column-fill: balance }
.qa { border-left: 2.4px solid; padding: 0 0 0 2.4mm; margin: 0 0 3mm; break-inside: auto }
.qa h3 { display: flex; align-items: center; gap: 1.6mm; font-size: 9.6pt; margin: 0 0 0.8mm; break-after: avoid }
.badge { display: inline-flex; justify-content: center; align-items: center; min-width: 4.4mm; height: 4.4mm; padding: 0 0.6mm;
  border-radius: 2.2mm; color: #fff; font-size: 7.8pt; flex: none; box-sizing: border-box }
.qa ul { margin: 0; padding-left: 3.4mm; font-size: 8.5pt; line-height: 1.27 }
.qa li { margin: 0 0 0.55mm; break-inside: avoid }
.qa li.bare { list-style: none; margin-left: -3.4mm }
.qa .ev { margin: 0.4mm 0 0; font-size: 7.7pt; line-height: 1.24; color: #4b5361 }
.tbl { border-collapse: collapse; font-size: 7.7pt; line-height: 1.22; margin: 0.6mm 0 0.4mm; width: 100%% }
.tbl th { text-align: left; font-size: 7.2pt; color: #2f4a9a; padding: 0 1.4mm 0.3mm 0 }
.tbl td { padding: 0.2mm 1.4mm 0.2mm 0; border-top: 0.6px solid #d0d4da; vertical-align: top }
.band { position: relative; border: 1.1px dashed #3d7a58; border-radius: 7px; padding: 3.4mm 2.6mm 1mm; margin-top: 4.5mm; break-inside: avoid }
.gl { column-gap: 5mm; font-size: 7.9pt; line-height: 1.22 }
.gl div { margin: 0 0 0.5mm; break-inside: avoid }
.chain { margin: 0; font-size: 8.3pt; line-height: 1.3 }
.say { display: grid; column-gap: 3mm; font-size: 8.2pt; line-height: 1.3 }
.say .hd { font-weight: bold; font-size: 7.4pt; color: #2f4a9a; letter-spacing: 0.4px }
.words { column-gap: 6mm; font-size: 8.2pt; line-height: 1.27 }
.words h4 { margin: 0 0 0.8mm; font-size: 8.6pt; color: #23735a; break-after: avoid }
.words h4:not(:first-child) { margin-top: 2mm }
.words p { margin: 0 0 0.9mm; break-inside: avoid }
.pic { display: block; width: 100%%; height: auto; margin: 0.4mm 0 0.6mm; font-family: 'Sheet Serif', STIX, serif }
.foot { position: absolute; bottom: 3mm; right: 8mm; margin: 0; font-size: 7.6pt; color: #4b5361; text-align: right }
@media screen { body { background: #e9ebef } .page { margin: 0 auto 16px; background: #fff; box-shadow: 0 0 0 1px #d0d4da } }
"""


def render(spec, pages=None):
    """The whole document, or only the listed page numbers (for finding which page spills)."""
    all_pages = spec["pages"]
    keep = pages or range(1, len(all_pages) + 1)
    body = "".join(page_html(all_pages[k - 1], k, len(all_pages), spec) for k in keep)
    return body


def document(spec, body, with_fonts=True):
    w, h = PAGES[spec.get("page", "a4-landscape")]
    css = CSS % {"w": w, "h": h, "base": spec.get("base_pt", 9)}
    text = visible_text(body) + spec["title"]
    fonts = font_css(text) if with_fonts else ""
    return (f'<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n'
            f'<meta name="viewport" content="width=device-width, initial-scale=1">\n'
            f'<title>{htmllib.escape(spec["title"])}</title>\n'
            f'<!-- Generated by the method-sheets skill from {htmllib.escape(spec.get("name", ""))}.json. '
            f'Edit the spec, not this file. -->\n<style>\n{fonts}\n{css}\n</style>\n</head>\n<body>\n{body}\n</body>\n</html>\n')


def find_browser():
    env = os.environ.get("SHEETS_BROWSER") or os.environ.get("DIAGRAM_BROWSER")
    if env:
        return env
    for name in ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "microsoft-edge", "msedge"):
        if shutil.which(name):
            return shutil.which(name)
    for path in ("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
                 "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
                 "/Applications/Chromium.app/Contents/MacOS/Chromium",
                 r"C:\Program Files\Google\Chrome\Application\chrome.exe",
                 r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
                 r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"):
        if Path(path).exists():
            return path
    return None


def print_pdf(browser, html_path, pdf_path):
    with tempfile.TemporaryDirectory() as profile:
        run = subprocess.run([browser, "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                              f"--user-data-dir={profile}", "--virtual-time-budget=5000",
                              f"--print-to-pdf={pdf_path}", html_path.resolve().as_uri()],
                             capture_output=True, text=True)
    if run.returncode != 0 or not pdf_path.exists():
        raise SpecError(f"browser export failed: {run.stderr[-800:]}")


def spills(browser, spec, outdir):
    """Page numbers whose content does not fit one sheet. Each page is printed alone, unclipped."""
    import pymupdf
    bad = []
    for k in range(1, len(spec["pages"]) + 1):
        with tempfile.TemporaryDirectory(dir=outdir) as tmp:
            html_path = Path(tmp) / "one.html"
            pdf_path = Path(tmp) / "one.pdf"
            doc = document(spec, render(spec, [k])).replace("overflow: hidden;", "").replace(
                "height: %smm;" % PAGES[spec.get("page", "a4-landscape")][1], "min-height: 0;")
            html_path.write_text(doc)
            print_pdf(browser, html_path, pdf_path)
            if pymupdf.open(pdf_path).page_count > 1:
                bad.append(k)
    return bad


def fill_report(pdf):
    """How far down each page the content reaches (foot line and header excluded)."""
    notes = []
    for k, page in enumerate(pdf, 1):
        blocks = [b for b in page.get_text("blocks") if b[4].strip()]
        h = page.rect.height
        body = [b for b in blocks if 0.06 * h < b[1] < 0.95 * h]
        if body:
            reach = max(b[3] for b in body) / h
            notes.append(f"page {k}: content reaches {reach:.0%} of the height"
                         + ("  (thin: add content or merge pages)" if reach < 0.6 else ""))
    return notes


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("spec")
    ap.add_argument("--out", default=None, help="output folder (default: next to the spec)")
    ap.add_argument("--check", action="store_true", help="validate the text only; no browser, no files")
    args = ap.parse_args(argv)
    spec_path = Path(args.spec)
    spec = json.loads(spec_path.read_text())
    spec.setdefault("name", spec_path.stem)
    if "title" not in spec or not spec.get("pages"):
        raise SpecError("the spec needs 'title' and at least one entry in 'pages'")
    if spec.get("page", "a4-landscape") not in PAGES:
        raise SpecError(f"unknown page size; use one of {', '.join(PAGES)}")
    body = render(spec)
    text = visible_text(body) + spec["title"]
    errors = check_writing(text, spec) + check_glyphs(text)
    if errors:
        raise SpecError("\n  ".join(["check failed:"] + errors))
    if args.check:
        print(f"{spec['name']}: text checks pass ({len(spec['pages'])} page(s)); run without --check to export")
        return
    outdir = Path(args.out or spec_path.parent)
    outdir.mkdir(parents=True, exist_ok=True)
    html_path = outdir / f"{spec['name']}.html"
    html_path.write_text(document(spec, body))
    browser = find_browser()
    if not browser:
        print(f"wrote {html_path}; no Chrome, Chromium or Edge found (set SHEETS_BROWSER), so no PDF or PNG")
        return
    bad = spills(browser, spec, outdir)
    if bad:
        raise SpecError(f"page(s) {', '.join(map(str, bad))} do not fit on one sheet: shorten text, move a block "
                        "to another page, or split the page. The HTML was written for a look.")
    import pymupdf
    pdf_path = html_path.with_suffix(".pdf")
    print_pdf(browser, html_path, pdf_path)
    pdf = pymupdf.open(pdf_path)
    if pdf.page_count != len(spec["pages"]):
        raise SpecError(f"{pdf_path.name}: expected {len(spec['pages'])} pages, got {pdf.page_count}")
    pdf.set_metadata({"title": spec["title"], "subject": spec.get("caption", ""),
                      "creator": "method-sheets skill", "producer": "Chrome and PyMuPDF"})
    pdf.saveIncr()
    for k, page in enumerate(pdf, 1):
        zoom = 2400 / page.rect.width
        page.get_pixmap(matrix=pymupdf.Matrix(zoom, zoom), alpha=False).save(str(outdir / f"{spec['name']}-page{k}.png"))
    print(f"built {pdf_path} ({pdf.page_count} page(s)) and PNG previews")
    for note in fill_report(pdf):
        print("  " + note)


if __name__ == "__main__":
    try:
        main()
    except SpecError as e:
        sys.exit(f"error: {e}")
