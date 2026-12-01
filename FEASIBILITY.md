# Feasibility

## Tools

- uv 0.11.31 (Homebrew, aarch64-apple-darwin), CPython 3.12.13 in environment/.venv.
- Pinned in environment/pyproject.toml and environment/uv.lock: numpy 2.2.6, pandas 2.2.3, pyarrow 20.0.0, pytest 8.3.5. `uv lock --check` on 2026-12-01: "Resolved 12 packages", lock current.
- CPU only. Machine: 48 GB RAM, 14 cores. No GPU, no model, no paid API.

## Install commands used

```
cd environment && uv sync --frozen
```

## Pinned input

- Dataset: Hugging Face `cx-cmu/deepresearchgym-agentic-search-logs`, commit 185a4bfff3532b9f98b2578ba4534f50a37ae17f, file agentic_search_sessions.tsv, license CC BY 4.0.
- sha256 38b5613f4241d19edefc7fb131a4f374fe4d976604ead6189986ab38a430002a, 1,207,199,108 bytes, checked with `shasum -a 256` on 2026-12-01.
- Stored in private/data, not in the shared cache/, because cache/ was at its cap when the file was fetched. This breaks the rule that files over 100 MB stay out of the package; it sits under private/, which deployment/PRIVATE_FILES.md marks as never public, and must be left out of any batch or ZIP of this package.
- Columns: session_id, session_len, query_id, query, time_offset, retrieval_depth. Some queries are quoted and span lines (15,475 of 14,358,970 physical lines), so the loader uses csv.QUOTE_MINIMAL. A first attempt with QUOTE_NONE shifted columns and failed (results/logs/power-check-attempt1-quote-none-failed.log).

## Preflight

- Unit tests: `environment/.venv/bin/python -m pytest -q tests` gave 9 passed of 9 on 2026-12-01.
- Data hash matches the value in scripts/common.py.
- Baseline and power check: run through `prt heavy` (results/logs/baseline.log, results/logs/power-check.log); outcomes in BASELINE_FIDELITY.md and PROTOCOL.md.
