# Query repetition inside agent search sessions

[Study website](https://harsh23kashyap.github.io/agent-search-repetition-study/)

An independent study of the released DeepResearchGym agent search logs from the paper Agentic Search in the Wild (arXiv 2601.17617v3, SIGIR 2026). It reproduces the paper's log statistics from the released file, then tests one new question with a protocol sealed before the run.

## Question

Do near-duplicate queries build up late inside an agent search session?

## Finding

In 24,512 sessions of length 10, 38.87% of early adjacent query pairs (28,587 of 73,536, pairs 1 to 3) were near-duplicates (word-set Jaccard at least 0.8), against 35.67% of late pairs (26,234 of 73,536, pairs 7 to 9). The mean late minus early difference is -3.20 pp, with a 95% session bootstrap interval of -3.70 to -2.68 pp. 13,104 of 24,512 sessions (53.46%) had a nonzero difference.

Control: with each session's queries shuffled, the mean difference is -0.18 pp, interval -0.60 to +0.21 pp, which contains 0.

The registered hypothesis (late above early) is not supported; the registered verdict rule returns opposite. The interval half width is 0.510 pp against a registered floor of 0.5 pp, so the result is inconclusive on precision.

## What was reproduced, extended and built

- Reproduced (released-output replay): 14,343,494 requests and 3,988,662 sessions, within 1% of the paper's 14.44M and 3.97M; 47.79% single-query sessions against 47.77%. Two pacing shares and the K variation share fall outside tolerance (60.64% vs 56.12%, 90.28% vs 89.21%, 0.67% vs 1.35%), recorded as release drift. See BASELINE_FIDELITY.md.
- Extended and measured (actual local execution): the within-session near-duplicate comparison above, its shuffled control and an exact-repeat mechanism check (75.37% early, 73.06% late). See PROTOCOL.md and FINDINGS.md.
- The site (website/) lets a reader open saved sessions, see which adjacent pairs count as near-duplicates and export a case note with provenance that website/tools/check_export.py verifies.

## Install

Needs macOS or Linux, uv 0.11 or newer, Python 3 for the toolkit checks, Node 20 or newer for the site, and about 1.3 GB of disk for the data. Full steps are in environment/README.md.

```
cd environment && uv sync --frozen && cd ..
mkdir -p private/data
curl -sSL -o private/data/agentic_search_sessions.tsv "https://huggingface.co/datasets/cx-cmu/deepresearchgym-agentic-search-logs/resolve/185a4bfff3532b9f98b2578ba4534f50a37ae17f/agentic_search_sessions.tsv"
shasum -a 256 private/data/agentic_search_sessions.tsv
```

Expected hash: 38b5613f4241d19edefc7fb131a4f374fe4d976604ead6189986ab38a430002a.

## Run

- Tests: `environment/.venv/bin/python -m pytest -q tests` (10 of 10 passed here).
- Seal check: `PYTHONPATH=../../toolkit python3 -B -m prt check-seal .`
- Validator on the rerun output (not run yet): `environment/.venv/bin/python -B validate/validate_extension.py extension-rerun`. It writes results/extension-rerun-validation.json and refuses to overwrite an existing file, so results/extension-main-validation.json stays as first written.
- The rerun record results/rerun.json was written once by validate/compare_rerun.py, which also refuses to overwrite.
- A new run needs a new run name, since runners refuse to overwrite results: `environment/.venv/bin/python scripts/run_extension.py <new-run-name>`

## Site

```
cd website && npm ci && npm run build && npm run check && npm run preview
```

The build writes website/dist/. Set SITE_BASE to the path the host serves the site under (default ./).

## Evidence labels

Claims in CLAIMS.md and claims.json carry one label each: released-output replay (C8, C9), actual local execution (C1 to C7), separately implemented local validation (C10), clean rerun (C11), authored diagnostic (C13), proposed (C12).

## Limits

- One session length (10), one similarity measure (word-set Jaccard at 0.8) and one release of the logs.
- Session boundaries come from the authors' sessionizer, which is not released.
- Rephrasings without shared words are not measured, so this does not test the paper's LLM Repetition labels, which are not released.

## Licenses and credits

Our code is under the MIT License (LICENSE). The logs are CC BY 4.0 from the paper's authors. See DATA_AND_LICENSES.md and THIRD_PARTY_NOTICES.md.

Built by Harsh Kashyap.

An independent study of Agentic Search in the Wild; not affiliated with or endorsed by its authors.
