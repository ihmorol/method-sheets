# Sheet 2: equations and values (two pages)

Page 1 is a reference card: numbered panels, mostly symbols and numbers, very few words. Page 2 is the explanation: short direct answers to what page 1 raises, then a glossary. The person asked for "no text on page 1, a few words for reference" and "direct answers" on page 2, and both pages must count.

## Page 1: panels (three columns)

Adapt the list to the project; keep the order of the method. Numbered titles, no Greek letters in titles (they are set in capitals).

1. **Fixed values.** Every fixed value in a grid, then a "gives" grid of the combinations the equations actually use (1 + Δ = 1.5, Pr κ = 1.76, …). Readers check by hand, so show both.
2. **Equations, values put in.** Each equation reduced with the fixed values substituted, one tag per equation. Checked against the code (see workspace-analysis.md). Multi-line equations wrap at a plus or minus.
3. **Conditions.** Grouped by where they apply. Any derived quantity they use, defined right under them.
4. **Inputs or points, and the model input.** How the inputs are made, step by step (step 1, step 2), the formula, three anchor values (s = 0 → 0, s = 0.5 → 1.52, s = 1 → 20), shares (31 % below 0.5), the counts, whether they go in one at a time or all at once (2 000 × 1 in, 2 000 × 5 out), any input map, the model's shape and size.
5. **The method's own machinery** (for example how constraints are built in). Name every symbol on its own row first (N, t, C[N], ψ, u), then the formula, then one worked example with real conditions, then the build order, then a check with numbers.
6. **Loss or objective** as numbered steps (what is computed at a point, how it is normalised and why, the weight, how it is summed), then each variant's extra term, then the monitor.
7. **Algorithms, in order.** Budget and settings in one line, then the update equations with every symbol (g, m, v, w; H, t; r, K, μ, ρ).
8. **Acceptance without the reference.** Each check as a formula with its bar.
9. **Test against the reference.** The error formulas, the grid, what is compared, the reference values, the claim rule.

Footer: where the values and settings come from, the date, and which values are pilot values.

## Page 2: direct answers, then a glossary

Six to eight answers in three columns (flow layout), each a question heading with three or four short bullets:

- What the counts are and where the points sit (and where the placement formula comes from).
- Whether inputs go one at a time or all at once, and what one optimizer step sees.
- How the method's machinery works, with the worked example.
- Why any non-obvious condition looks the way it does (for example why a far condition is not simply zero), with its evidence, and "our choice, still to be confirmed" when it is.
- How the loss is computed, and whether the conditions are in it.
- Why the algorithms run in this order, with the pilot numbers per stage.
- Why acceptance is needed and how it works.
- How runs are tested.

Then a glossary band of 12 to 16 one-line entries: the hard terms of page 1 ("damped Gauss-Newton", "line search", "Jacobian", "branch"). Each entry under one line; the long explanations belong on sheet 3.

## Lessons from feedback

- "What is this shape? What is C? What is N?": a formula whose symbols are named only in the glossary is unreadable. Name them on the panel, in rows, before the formula.
- "Where does this equation come from? I've never heard of it": every formula gets its origin in a few words on page 1 ("common way to pack grid points into a thin wall layer; the 5 is our setting") and in full in sheet 4 if asked.
- Keep page 1 lines short enough not to wrap; a wrapped equation line is hard to read.
