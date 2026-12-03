# Writing rules

These sheets are read aloud, printed and shown. Readers have little time and may not share the author's vocabulary. If the project has its own writing rule (AGENTS.md, a style guide), it wins.

## Plain and direct

- The point first, then the support. One idea per sentence.
- The project's own words for its things; a simple common word otherwise ("what is left" for residual on first use, "brake" for damping).
- No heavy or AI-typical words. The builder bans by default: delve, moreover, furthermore, underscore, leverage, utilize, seamless, robust, comprehensive, pivotal, transformative, tapestry, synergy. Add the project's own list in the spec.
- No en or em dashes. Use a period, comma or colon.
- No tortured phrases: "serves as a mechanism to facilitate", "plays a crucial role in ensuring". Say what it does.

| Before | After |
|---|---|
| The monitor set serves to facilitate the detection of overfitting. | 1 000 extra points. They never move a weight. If the training loss falls while theirs rises, the network is fitting the points, not the equations. |
| The asymptotic boundary condition robustly enforces decay. | θ is still 0.068 at η = 20. So we ask for the slope the fading curve has there: θ′ = −mθ/q. |
| Divide by the leading coefficient for normalization purposes. | Divide each equation by the number in front of its highest derivative, so all five errors are in the same unit. Without it Eq. 17's error counts 77 times less. |

## Symbols and numbers

- Name every symbol where it is used, the first time on each sheet.
- Every number has a source or is derived on the page. Mark pilot, untuned and planned values as such.
- Show a worked example whenever a formula matters.
- Keep grouped numbers together (5 205); the builder makes the space non-breaking.

## Who the sheets are for

- No audience words on figures and sheets meant to be shown ("supervisor values", "for your feedback", "for the meeting"). Put such words in `forbid_words` so the builder catches them. Speaking notes may name the audience.
- Do not raise a team's internal open points on the sheets unless the person asks; list them in the speaking notes.

## Markup

`*x*` italic, `**x**` bold, `***x*:**` for a bold italic label, `_{i}` subscript, `^{2}` superscript, `\*` a literal star. Avoid a superscript inside a superscript (write e^{−0.1π²t} with the ² character, or rearrange).
