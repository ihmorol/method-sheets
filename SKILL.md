---
name: method-sheets
description: 'Turns any research workspace (code, configs, plans, notebooks, run logs, papers) into short, polished A4 explainer sheets that replace long markdown: a one-page methodology overview flowchart (via the methodology-flowchart skill), a two-page equations-and-values sheet with direct answers, a one-page words-and-symbols sheet (how to say every symbol and name, plain meanings), and a questions-and-answers file where every answer cites its evidence. Values and equations come from the project and are checked against its code. Use whenever someone wants to understand, present or defend their research method: "explain my methodology", "break down the equations with the values put in", "how do I pronounce these symbols", "answer my questions about the method with evidence", preparing for a supervisor, committee or reviewer meeting, onboarding to a research codebase, or any request for concise sheets instead of long docs.'
---

# Research method sheets

This skill reads a research project and gives its owner four short, printable sheets that explain the method from the project's own material. People ask for these because long markdown explanations are hard to hold in the head, while a page they can print, read aloud and point at in a meeting works. Every rule below comes from a real round of feedback on such sheets: what was unclear, what was missing, what felt like an AI wrote it.

The content is always the current project's. Never carry over equations, values, numbers or wording from an example, including the examples in this skill.

## What you produce

| Sheet | Pages | What it holds | Built with |
|---|---|---|---|
| 1 Overview | 1 | The whole method as 15 to 22 numbered steps, every step of the main loop, the numbers that matter, no equations | `methodology-flowchart` skill |
| 2 Equations and values | 2 | Page 1: fixed values, the equations with the values put in, conditions, inputs, the method's own machinery, loss or objective, algorithm updates, acceptance, test. Page 2: short direct answers and a glossary | `scripts/build_sheets.py` |
| 3 Words and symbols | 1 | How to say every symbol and name (respellings), and every technical word in one or two plain sentences | `scripts/build_sheets.py` |
| 4 Questions and answers | 2 per round | The owner's questions, each answered in a few lines with a grey evidence line. Each new round of questions is a new part of the same file; earlier parts stay as they were | `scripts/build_sheets.py` |

Each sheet ships as PDF, HTML (fonts embedded) and one PNG per page, plus the JSON spec that built it, so later edits are a rebuild, not a redraw. Default: make all four. When the person names only some, make those. If there are no questions yet, build sheet 4 from the questions a careful examiner would ask about each overview box, and say that is what you did.

## Ground rules before you start

- **Read the project's own rules first** (AGENTS.md, CLAUDE.md, CONTRIBUTING, a style guide). They override this skill's style defaults where they differ, such as banned words or a writing rule.
- **The problem is the project's, not yours.** Fixed values, equations and conditions are used exactly as the project states them. If something looks wrong, say so in your reply; never "fix" it on a sheet.
- **Touch only the sheet files, their spec and the docs that link to them.** Do not commit, push or switch branches unless the person says so.
- **Open decisions stay open.** When a choice is the team's own and not yet confirmed (a far-field form, a target branch, a budget), the sheet says "our choice, still to be confirmed". It does not name who must confirm it.

## Workflow

### 1. Mine the workspace into a fact inventory

Read `references/workspace-analysis.md` and follow it. In short: find the fixed inputs (values, data, cases), the governing equations or models, the conditions, every step the code or plan takes in order, the settings with their sources, the checks and tests, the run records with their measured numbers, and the decisions with their dates and reasons. Write each fact as one line with its source (`path:line`, config key, run ID, test name). This inventory is what makes the sheets correct and what gives every answer its evidence, so it is worth the time. Keep it in a scratch file; it is not a deliverable.

Mark every value as **fixed**, **pilot or trial**, **untuned choice** or **measured**. Sheets must keep these apart: a reader who mistakes a pilot setting for a tuned one is misled.

### 2. Verify before you write

Numbers on these sheets get read aloud in meetings, so check them where the project lets you:

- Substitute the fixed values into each equation and compare the reduced form with the code's own residual at a few random states (largest difference near rounding).
- Recompute derived numbers (coefficients, shares, ratios) instead of copying them.
- Run one worked chain end to end where conditions feed each other, and check it reproduces the project's reference numbers.
- Run the project's relevant tests if they are cheap.
- When a question needs evidence that does not exist and a short run can produce it, run it outside the project's run folders, report its limits (one seed, short budget), and change no setting. Ask first if it would take more than a few minutes.

### 3. Sheet 1: the overview

Read `references/overview-sheet.md`, then use the `methodology-flowchart` skill to draw it (its spec format, builder and checks). This overview is the detailed sibling of a compact diagram: 15 to 22 numbered boxes are fine when the layout checks pass. Subtitles say concretely what goes in, how many and what happens to it. If a later question shows a box was misread, fix that box's wording and rebuild it.

If the person is presenting it, also write short speaking notes in markdown: one or two lines per box, then open points to raise. The notes may name the audience; the figure never does.

### 4. Sheet 2: equations and values

Read `references/equations-sheet.md`. Page 1 is mostly symbols and numbers in numbered panels, minimal words. Page 2 answers, in short paragraphs, the questions a newcomer would have after page 1, then gives a glossary of the hard terms.

### 5. Sheet 3: words and symbols

Read `references/terms-sheet.md`. Three parts: symbols (write, say, it is), names (write, say), words in plain terms grouped by stage. Respellings must be readable aloud by someone who has never heard the word.

### 6. Sheet 4: questions and answers

Read `references/answers-sheet.md`. Answer the person's questions in their order, keyed to the box or panel number they asked about. Every answer: the point first, short sentences, every symbol named, then one grey **Evidence** line. When a concept is hard to picture, draw it (a computed plot). When the honest answer is "not tested" or "no recorded reason", say exactly that.

When the person sends a new round of questions, add it as **Part 2** (then 3, …) of the same file, with its own page headings. Do not reword or drop earlier parts unless they ask.

### 7. Build, look, fix

Look once at `examples/look/*.png` for the target density and look (style only; never copy their content). Write one JSON spec per sheet (format: `references/spec-format.md`; working example: `examples/heat-pinn-sheets.json`) and build:

```bash
uv run --no-project --with fonttools --with pymupdf python <skill>/scripts/build_sheets.py SPEC.json --out OUTDIR
```

Without `uv`: `pip install fonttools pymupdf`. It needs Chrome, Chromium or Edge for the PDF (set `SHEETS_BROWSER` if unusual); `--check` validates the text without a browser.

The builder refuses to export when a page spills past one sheet (and names the page), when the text has a banned word, an en or em dash or a word listed in `forbid_words`, or when a glyph is missing from STIX. Fix the spec: shorten, move a block, split a page. Never weaken a check. After export it prints how far down each page the content reaches; under 60 % means the page is thin.

Then **look at every page PNG**. The checks prove nothing spills; only looking shows a bullet hanging alone, a table behind a stray bullet, a label colliding with a curve, a heading that wraps, a column far shorter than its neighbours. Fix and rebuild until each page reads cleanly. Keep the specs in the project (for example `docs/<area>/sheets/`) so they can be rebuilt later.

### 8. Deliver

Send the PDFs. If the project keeps a docs index, a methodology page or a status log, link the sheets there and add a dated entry saying what was built and what was checked. In your reply, list what the sheets leave out on purpose, every value marked pilot or untuned, and anything you could not verify. Ask before committing.

## Writing rules (summary)

Full rules with before-and-after examples: `references/writing-rules.md`. The ones that matter most:

- Plain, short sentences, point first. Use the project's own words for its things.
- Name every symbol in place, in plain words, the first time it appears on a sheet.
- Say where every formula and number comes from: derived (show the two lines), standard (name it and its source), the project's own choice (say so, and whether it was tested).
- No audience words ("supervisor", "committee", "for your feedback") on figures and sheets meant to be shown.
- No em or en dashes, none of the banned words, no stacked jargon, no "AI glossary" voice.
- Keep grouped numbers together (5 205, 10 000); the builder does this for you.
