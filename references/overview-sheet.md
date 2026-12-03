# Sheet 1: the one-page overview

Drawn with the `methodology-flowchart` skill. Load that skill and follow its workflow (spec, builder, checks, look). This file adds what that skill does not know: what this overview must say.

## Role

There may already be a compact diagram (a dozen boxes) and long docs. This overview sits between them: every step of the main loop as the code runs it, the numbers that matter, no equations. A reader should be able to say, box by box, what goes in and what comes out.

## Structure that works for research methods

Groups (dashed, with pill tabs), adapted to the project:

1. **Fixed problem**: the fixed case or data, the unknowns (how many inputs, how many outputs), the domain, shared code. Four boxes across the top.
2. **Reference or baseline**: how the comparison answer is made and checked. A lane of its own that feeds only the test, never training; draw it that way, because "the answer key never reaches training" is the point.
3. **Model**: inputs or points, the model, how constraints are imposed, the loss or objective.
4. **Train each run**: the arms or variants × seeds, then each optimizer or solver stage in order, with a diamond for any keep-or-undo rule.
5. **Acceptance**: the checks that judge a run without the reference, a diamond, accepted and rejected (rejected runs stay in the tables).
6. **Test and report**: the comparison, the claim rule as a diamond, the report.
7. **Main run**: how it is executed end to end (notebook, cluster, resumable).

Number boxes in reading order. Diamonds and accept or reject boxes stay unnumbered.

## Subtitles: say what goes in, how many, what happens

Each box: a 2 to 4 word title, two or three short lines. Feedback that shaped this rule: "2 000 packed at the wall and 1 000 monitor points apart does not make sense". Write instead:

- Weak: "2 000 packed at the wall" → Clear: "2 000 values of *η* in [0, 20], denser near the wall"
- Weak: "1 000 monitor apart" → Clear: "+ 1 000 more, only to monitor"
- Weak: "same 4 001-point grid" (read as if training used it) → Clear: "at the reference's 4 001 points"

Check every box by asking: would someone who has not read the code know what this number counts?

## Do not put on the figure

- The audience ("supervisor values", "for the meeting") or a feedback box. The figure is professional and reusable.
- Equations. They go on sheet 2.
- Results that have not run. Mark budgets that are not final in the footer ("the training budgets are pilot values").

## Speaking notes (when presenting)

Markdown, one or two lines per box, grouped like the figure; then "Open points to raise (not on the page)", each with the question and the evidence. The notes may name the audience. Keep the numbers identical to the figure.
