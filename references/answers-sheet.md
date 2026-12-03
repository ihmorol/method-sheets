# Sheet 4: questions and answers, with evidence

The owner asks about the sheets ("in 7 you chose one of two branches, why?", "what the fuck is this shape?", "why 2 000 and 1 000?"). This file answers each question so they can follow it and defend it, and so a sceptical listener can check it.

## Structure

- **Parts.** Each round of questions is a part: "Part 1 · Questions on the overview, boxes 3 to 12", "Part 2 · Questions on the equations sheet, panels 4 and 5". New rounds are added; earlier parts stay word for word unless the person asks. One file, one PDF.
- **Keyed to the source.** The badge number is the box or panel the question is about. Keep each part's numbering to one source sheet and say which in the page footer ("Numbers in circles are the box numbers of the overview").
- **Order.** The person's order within each number. Split a compound question into two blocks when the answers differ.
- **Size.** About two pages per round; three for a long round. "Don't make the file too large": cut words before adding pages.
- **Last band (part 1).** "How the boxes connect": one paragraph walking the chain of the overview and saying why the order is what it is.

## One answer

```
(badge) Question in the person's words, short
• The answer first, in one sentence.
• Then two to four short bullets: the mechanism, a number, an example.
Evidence. run ID / test name / path:line / measured number / paper and year.
```

- **Name every symbol** in the answer itself.
- **Work an example with real numbers** whenever a formula is involved ("N(0) = 0.7, target 1, miss 0.3; at η = 2 the patch adds only 0.005").
- **Show where a formula comes from**: derived (two lines the reader can redo on paper), standard (name, author, year), the project's own choice (and whether it was tested). For a formula used elsewhere in the project, say so ("the reference grid uses the same formula").
- **Back up a claimed property** with the one-line reason and the test that checks it (for example: apply the condition to u; the shapes are 1 for their own condition and 0 for the others, so C_i[u] = t_i for any N; test `…_hold_for_random_weights`).
- **Draw what is hard to picture.** A small computed plot (network, patch, result) beats a paragraph. Compute the points; never sketch by hand.
- **Explain why not the alternative** the person suggested ("why not one point at a time?", "why not march from the wall?", "why not a learning rate of 0.1?"), with the concrete failure or cost.
- **Use small tables** for real comparisons: point sets (count, how placed, used for), settings tried (stretch 2, 5, 10 with their shares).
- **Use analogies only when they are exact**: Newton's step checked on x² = 2 is exact; a vague metaphor is not.

## Evidence line

Grey, one to three lines, specific: "run E8: unscaled loss 2.3 × 10⁻⁴, yet θ(0) was 0.091 against 0.250 (IMPLEMENTATION_NOTES 7.1)". Prefer, in order: a measured number with its run ID, a test name, a `path:line`, a recorded decision with its date, a paper with author and year.

## Honesty markers (use them exactly when true)

- "pilot value, not tuned"; "our choice, not tested"; "our choice, still to be confirmed"
- "The records give no measured reason for 2 000 over 1 000."
- "Only dry runs so far, so there is no result for them yet."
- "One seed and a short budget: a signal, not a tuning result."
- "Both changes came together, so their shares are not separated."

## When evidence is missing

If a short run can answer it (minutes, not hours), run it outside the project's result folders, report the setup and the numbers, state its limits, change no setting, and log it in the project's status record. Example: three learning rates for 2 000 steps from the same start: 0.1 jumped from 9.1 to 5 × 10⁶, 10⁻² ended at 5.89, 10⁻³ at 5.85.

## When a question shows a sheet was unclear

Fix the source sheet too (a box subtitle, a panel row) and rebuild it, then say so in the reply. The question was a symptom.
