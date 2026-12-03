# method-sheets

A Claude skill that turns a research project into four short, printable sheets that explain its method, in place of long markdown docs.

| Sheet | Pages |
|---|---|
| Methodology overview: every step as a numbered flowchart, no equations | 1 |
| Equations and values: the equations with the values put in, then direct answers and a glossary | 2 |
| Words and symbols: how to say each symbol and name, and plain meanings | 1 |
| Questions and answers: your questions, each answer with its evidence | about 2 per round |

Everything comes from your own workspace (code, configs, plans, run logs) and is checked against the code. See `examples/look/` for what the pages look like.

## Use

Ask Claude something like: *"Make the method sheets for this project"*, *"Explain my methodology with the equations and values"* or *"Answer these questions about my method, with evidence"*.

## Install

- **Claude Code**: install both skills (the overview is drawn with [methodology-flowchart](https://github.com/ihmorol/methodology-flowchart)):

  ```bash
  git clone https://github.com/ihmorol/method-sheets ~/.claude/skills/method-sheets
  git clone https://github.com/ihmorol/methodology-flowchart ~/.claude/skills/methodology-flowchart
  ```

- **Claude.ai / desktop app**: download `method-sheets.skill` (and `methodology-flowchart.skill`) from [Releases](https://github.com/ihmorol/method-sheets/releases), open it and click **Save skill**.

## Requirements

- Python 3.9+ with `fonttools` and `pymupdf` (`uv` installs them on the fly, or `pip install fonttools pymupdf`).
- Chrome, Chromium or Edge to print the PDFs (set `SHEETS_BROWSER` if it is somewhere unusual).
- Fonts are bundled (STIX).

## License

MIT, see `LICENSE`. Fonts: SIL Open Font License 1.1, see `assets/fonts/OFL.txt`.
