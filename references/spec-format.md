# Sheet spec format (build_sheets.py)

One JSON file per sheet. Complete working example: `examples/heat-pinn-sheets.json` (three pages: an equations page, a words-and-symbols page, a questions page with a table, a computed plot and a band).

## Top level

```json
{
  "name": "proj-methodology-explained",
  "title": "Proj: equations and how the training works",
  "caption": "One sentence: what the sheet holds. Goes into the PDF metadata.",
  "page": "a4-landscape",
  "base_pt": 9,
  "writing": {"forbid_dashes": true, "banned_words": [], "forbid_words": ["supervisor"], "default_banned": true},
  "pages": [ ... ]
}
```

`page`: `a4-landscape` (default), `a4-portrait`, `letter-landscape`, `letter-portrait`. Each entry of `pages` prints on exactly one sheet; the builder refuses otherwise and names the page.

## A page

```json
{"heading": "Equations, values and settings",
 "columns": [[block, block], {"flex": 1.4, "blocks": [block]}, [block]],
 "after": [block],
 "foot": "Values: configs/case.json. Budgets are pilot values."}
```

- `columns`: fixed columns of panels (sheet 2 page 1, sheet 3). A column is a list of blocks, or `{"flex": n, "blocks": [...]}` to make it wider or narrower.
- `flow` instead of `columns`: a list of blocks that runs down `flow_cols` text columns (default 3), for answers (sheet 2 page 2, sheet 4).
- `after`: full-width blocks under the columns (a glossary, a "how it connects" band).
- `foot`: one grey line at the bottom right.

## Blocks

| type | Fields | Use |
|---|---|---|
| `panel` | `title`, `tone`, `rows`: `["tag", "markup"]` or `{"tag": "values", "cells": [...], "cols": 4}` | Numbered reference panels on sheet 2 page 1 |
| `qa` | `number`, `question`, `tone`, `items`, `evidence` | One answer. Items are markup strings, or `{"table": {"head": [...], "rows": [[...]]}}`, `{"plot": {...}}`, `{"svg_file": "path.svg"}` |
| `say` | `title`, `tone`, `head` (default write, say, it is), `rows` | Symbol and name tables on sheet 3 |
| `words` | `title`, `tone`, `cols`, `groups`: `[{"name": "...", "items": [["term", "meaning"]]}]` | Plain meanings on sheet 3 |
| `glossary` | `title`, `cols`, `items`: `[["term", "one line"]]` | Glossary band |
| `band` | `title`, `text` | A full-width paragraph, such as how the steps connect |
| `table` | `title`, `tone`, `head`, `rows` | A standalone table panel |

Tones: peach, blue, purple, green, cyan, gray, orange, red. Use them consistently with the overview: the same stage gets the same tone on every sheet.

## Plot item

```json
{"plot": {"x": [0, 4], "y": [0, 1.1], "xticks": [0, 1, 2, 3, 4], "yticks": [0.7, 1], "xlabel": "η", "alt": "the patch",
  "series": [
    {"points": [[0, 0.7], [0.1, 0.68]], "color": "gray", "style": "dashed", "label": "*N*, the network", "label_at": [1.9, 0.47]},
    {"points": [[0, 0.3], [0.1, 0.25]], "color": "orange", "fill": true, "label": "0.3*ψ*_{0}: the patch", "label_at": [0.6, 0.16]},
    {"points": [[0, 1.0], [0.1, 0.93]], "color": "blue", "dots": [[0, 1]], "label": "*u* = *N* + 0.3*ψ*_{0}", "label_at": [0.55, 0.93]}]}}
```

Compute the points with a short script from the real formulas (50 to 200 points per series). Colors: blue, gray, orange, green, red, purple, or a hex value. Place labels where they do not touch a curve, then check the PNG.

## Build

```bash
uv run --no-project --with fonttools --with pymupdf python build_sheets.py SPEC.json --out OUTDIR
python build_sheets.py SPEC.json --check     # text checks only
```

Outputs `NAME.html`, `NAME.pdf`, `NAME-page<k>.png`. After export it prints how far down each page reaches. Fix spills by shortening words, moving a block to a page with room, shortening a question that wraps onto two lines, or splitting the page; not by lowering the font.
