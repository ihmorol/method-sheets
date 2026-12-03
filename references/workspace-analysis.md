# Mining the workspace

The sheets are only as good as the fact inventory behind them. This file says where to look, what to extract and how to record it.

## Where to look, in this order

1. **Rules and status.** AGENTS.md, CLAUDE.md, README, a status or decision log, a TODO. They tell you what is fixed, what is open and what the owner cares about. A dated status log is the fastest map of what has really run.
2. **The problem definition.** Files named like `equations`, `model`, `problem`, `parameters`, `case`, `spec`, the paper draft, the proposal. Collect the governing equations exactly as written, every fixed value with its symbol, every condition (boundary, initial, constraint), and the domain.
3. **Configs.** `configs/`, `*.json`, `*.yaml`, `*.toml`, notebook parameter cells. Each setting with its value and any note on why. Notes often say "pilot value" or "our choice"; keep that marker.
4. **The code path, in run order.** Find the entry point (CLI, `main`, notebook, `run.py`) and follow it: data or points, model, constraints, loss or objective, optimizer or solver, stopping and acceptance rules, evaluation, outputs. Write each step with `path:line`.
5. **Checks.** `tests/`, validation scripts, reference solvers, convergence studies. Each test that backs a claim (for example "conditions hold for random weights") is evidence.
6. **Run records.** Run folders, logs, `metrics.json`, `history.csv`, result tables. Measured numbers with run IDs. Separate pilot runs from final runs, and dry runs from real ones.
7. **Literature notes.** Where a method, default or measure comes from (paper and year). Cite only what the workspace records or what is standard and certain; never invent a citation.

If the project is a plan with no code yet, the same inventory comes from the plan documents; mark every number "planned".

## What to extract

Keep one scratch table:

| Fact | Value | Kind | Source |
|---|---|---|---|
| Pr | 8.8 | fixed | configs/case.json `Pr` |
| training points | 2 000 | pilot | configs/train.json `n_points`; no recorded reason over 1 000 |
| stretch | 5 | untuned choice | points.py:8; pilot P2b not run |
| wall error, seed 0 | 4.3 × 10⁻⁴ | measured | runs/…/metrics.json |
| Adam defaults | 0.9, 0.999, 10⁻⁸ | standard | Kingma and Ba 2015; framework default |

Kinds: **fixed** (given, locked), **derived** (computed from fixed values), **standard** (textbook definition or library default), **pilot or trial**, **untuned choice**, **measured** (with run ID), **planned**, **open** (a decision not yet made).

Also list:

- **The step chain**: each step as verb, object, key number, `path:line`. This becomes the overview's boxes.
- **Symbols**: every symbol the sheets will use, with its meaning in plain words. Each must appear in the terms sheet.
- **Point or data sets**: every set of positions or samples (training, monitor, validation, test grid, solver mesh) with count, how placed and what it is used for. Readers confuse these; a small table settles it.
- **Failures and dead ends** with their run IDs. They are the best evidence for why the method looks as it does ("the loss alone accepted a wrong answer in run E8, so acceptance uses a separate check").
- **Open decisions** with what each would change.

## Verifying

- Put the fixed values into each equation by hand or with SymPy, then evaluate both the reduced form and the code's function at a few random states; record the largest difference.
- Recompute shares, ratios and derived coefficients from their formulas.
- Where one condition feeds another, push the reference value through the chain and check you get the reference's other values.
- Find the test that backs each "always holds" claim and note its name.

Record what you checked; the reply and the status entry should say it.
