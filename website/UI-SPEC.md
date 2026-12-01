# UI spec: does query repetition build up inside agent search sessions?

## Audience and job

A reader from information retrieval (the paper's authors' field) who has a few minutes. The page has one job: show what the paper measured in released agent search logs, what we checked against it, the one question we added, and let the reader open real sessions and see the measure work on them.

## Research object and direction

The object is a search log: rows of queries an agent sent, grouped into sessions, in order. The visual direction is a query-log printout. Queries are set in a monospace face as they appear in the TSV, prose is set in a book serif, and the page stays on a cool off-white like printer paper with one blue taken from search result links.

- Character: exact, patient, a little dry.
- World: a printed query log with a ruler laid along it.
- Moment: the session ribbon in the case reader. It is the only place the accent is used heavily.

## Type pairing

- Headings and body: Iowan Old Style, then Palatino, then Georgia (system stacks, no downloads).
- Queries, figures and code: Menlo, then SF Mono, then Consolas, with tabular figures.
- Sizes on a 1.25 scale from 1rem: 0.8, 1, 1.25, 1.563, 1.953, 2.441 rem. Weights 400 and 600 only.

## Palette and contrast

Every pair is in palette.json and checked by `prt contrast`.

- Light: page #f6f7f5, card #ffffff, ink #1c232d (14.72 on page), muted #4d5765 (6.82), link and button #005a9e (6.61), accent mark #0077cc (4.66 on card, used for near-duplicate links and the chart's measured point), plain link mark #7d8792 (3.65, for pairs that are not near-duplicates).
- Dark: page #141a21, card #1c242d, ink #e4e8ed (14.23), muted #a9b3bf (8.24), link #7cbcf2 (8.61), accent mark #4aa3ea (5.76 on card), plain mark #6f7a86 (3.59).

## Spacing

A 4px grid. Steps 4, 8, 12, 16, 24, 32, 48, 64. Card padding 24, page edge 24 on phones and 32 above. Reading measure caps at 68ch.

## Layout archetype

Query-log printout split. First screen: the question, what the paper showed, our finding with its denominator and the control, one saved example session drawn as a ribbon, and one action (open the case reader). Below it, five disclosures in order: the paper and what we reproduced, our extension, the case reader (application), methods and limits, evidence and sources. On wide screens the first screen is two columns (text 7 parts, ribbon 5 parts); it stacks at 60rem.

## Signature visualisation

The session ribbon: ten query cells in order, joined by nine links. A near-duplicate link (word-set Jaccard at least 0.8) is a solid accent bar; any other link is a thin grey hairline. Pairs 1 to 3 and 7 to 9 carry brackets labelled early and late. This is the endpoint drawn on one session, so a reader sees what "early" and "late" mean before reading a number.

The one measured chart is a dot-and-interval plot on a shared axis in percentage points: the late minus early mean with its 95% interval, and the shuffled control with its interval, against a zero line. Values come from data.json, which comes from claims.json and the validated results.

## Control states

- Case buttons: idle (card with hairline), hover (surface step, inside a hover media query), focus (3px outline in the link color), pressed (aria-pressed true, accent left rule).
- Play, pause and reset for stepping through the nine pairs: play disables while playing; status text reads playing, paused or done.
- Export button: idle and focus only; the download starts at once.
- Loading: status line with aria-busy. Error: one sentence and a Retry button.

## Motion

Only the user-started pair stepper moves: nine steps, 700 ms each, then it stops. It pauses when the tab is hidden. Under reduced motion the play button is hidden and the whole session is shown at once. No load animations.

## Copy tone

Plain statements with denominators. The first screen leads with the question and the paper's result. Our different result sits in the study section and is framed as a difference in setup (fixed length 10, lexical measure, no labels), not as an error in the paper.

## References used

1. The released TSV itself (Hugging Face, cx-cmu/deepresearchgym-agentic-search-logs): decided the monospace query cells and that each case shows raw query text and second offsets.
2. Edward Tufte's dot-and-interval displays in The Visual Display of Quantitative Information: decided one axis, a zero line and no bars for the measured chart.
3. unslop by Damir Sokolovsky, references/signs.md (CC BY 4.0, commit 620163e): decided sentence-case labels, one accent used in two places only, no gradients or glows, hairline borders.
4. The /ui skill's design-lead method: decided the single signature (the ribbon) and keeping the chrome quiet around it.
