# Unslop review

Method: every group in unslop references/signs.md (Damir Sokolovsky, CC BY 4.0, commit 620163e) checked against three QA screenshots: qa/screenshots/desktop-home.png, tablet-text-200.png and phone-text-250.png.

## Signs found and fixed

- Copy, change without a reference: the case comparison showed a per-session "late minus early" value in percentage points beside the cohort mean, which read like a measured effect from one session. Replaced with a plain count ("2 fewer near-duplicate pairs late than early"). The exported case note keeps the value for the checker.

## Signs checked and not present

- Surfaces and color: no gradients, glows, blobs or glass. One neutral ramp per scheme; the accent appears only on near-duplicate links, the selected case rule and the measured chart point.
- Type: headings at weight 600, no uppercase tracked labels, no italics for emphasis, tabular figures in the monospace face.
- Icons: none; the only marks are the ribbon links and the legend keys.
- Spacing: values on a 4px grid; case buttons share one padding and gap.
- Components and visuals: one chart with two series, no badges, no pill shapes, no decorative images.
- Motion: only the user-started pair stepper, nine steps, then stop; hidden under reduced motion.
- Landing: one primary action on the first screen, no social proof, the headline is the study's question.

## Enlarged text

- Tablet at 200%: one column, headings wrap at word boundaries, query cells wrap inside the case view.
- Phone at 250%: one column; the h1 and h2 sizes are capped against the viewport width so no word overflows (the first QA run failed on page width 486 of 390; fixed before the second run).

## Not reviewed

- Dark scheme screenshot (qa/screenshots/desktop-dark.png) was not opened, to keep to three screenshots; axe ran on it and passed, and every dark pair passes in palette.json.
