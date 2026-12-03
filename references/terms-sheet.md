# Sheet 3: words and symbols (one page)

The person's words: "I don't know how to say it out loud… make them easy to understand in short sentences… so that I can easily read it out… Do not make them too large or confusing or AI glossary or tortured phrases." This page is for reading aloud and for understanding, in that order.

## Layout

Left column (narrower): **1 · Symbols** table (write, say, it is) and **2 · Names** table (write, say). Right column (wider): **3 · Words, in plain terms**, in two text columns, grouped by stage of the method (the problem; the model and the conditions; the loss; training; checks).

## 1 · Symbols

Every symbol used on sheets 1, 2 and 4, in the order a reader meets them. Three cells:

- **write**: the symbol as typeset (*η*, *f*″, *f*^{(4)}, ∇*J*, *K*^{T}, 10^{−3}).
- **say**: how to read it aloud. Greek letters with a respelling ("EE-tuh (or AY-tuh)", "THEE-tuh", "fye", "kye", "sye", "myoo", "roh"). Primes ("f prime", "f double prime"). Powers ("ten to the minus three"). Operators ("grad J", "K transpose").
- **it is**: under eight words, in the project's terms ("position, 0 (wall) to 20 (far end)").

## 2 · Names

People, methods and software, with a respelling a newcomer can read straight off the page: "LEV-en-berg MAR-kwart, or just L M", "GOWSS NYOO-tn", "juh-KOH-bee-un", "ROONG-uh KOOT-ah", "SIGH-pie", "PIE-torch", "tanch, or tan H". Use capitals for the stressed syllable. Only names that appear on the sheets.

## 3 · Words, in plain terms

One or two short sentences each: what it is, then what it does or why it matters here. Use a number from the project when it helps.

Good:
- **Miss**: the target minus what the network gives. If N(0) = 0.7 and the target is 1, the miss is 0.3.
- **Shape**: a fixed curve that is 1 at one end and fades to 0 within about 2. It decides where a fix acts.
- **Damping μ**: a brake on the step. High: short, careful steps. Low: the full step.
- **Roll back**: if a stage makes the monitor loss worse, put the weights back as they were.

Bad (do not write like this):
- "Damping is a crucial regularization mechanism that seamlessly balances exploration and exploitation." (heavy words, no meaning)
- "Shape: the basis function ψ_j satisfying C_i[ψ_j] = δ_ij." (correct, but it explains a word with harder words)
- "Residual — the discrepancy…" (dash; "discrepancy" where "what is left" works)

Cover every technical word the sheets use. When the page is full, merge near-duplicates rather than shrinking the font.
