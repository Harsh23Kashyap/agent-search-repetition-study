# Environment setup

Needs macOS or Linux, uv 0.11 or newer, and about 1.3 GB of free disk for the data.

1. Create the environment from the lockfile (uv fetches CPython 3.12 if it is missing):

   ```
   cd environment && uv sync --frozen
   ```

   Pins: numpy 2.2.6, pandas 2.2.3, pyarrow 20.0.0, pytest 8.3.5 (full resolution in uv.lock).

2. Download the released logs at the pinned commit and check the hash:

   ```
   mkdir -p private/data && cd private/data
   curl -sSL -o agentic_search_sessions.tsv "https://huggingface.co/datasets/cx-cmu/deepresearchgym-agentic-search-logs/resolve/185a4bfff3532b9f98b2578ba4534f50a37ae17f/agentic_search_sessions.tsv"
   shasum -a 256 agentic_search_sessions.tsv
   ```

   Expected: 38b5613f4241d19edefc7fb131a4f374fe4d976604ead6189986ab38a430002a, 1,207,199,108 bytes. License CC BY 4.0.

3. Run the tests: `environment/.venv/bin/python -m pytest -q tests`.

4. Scripts (each refuses to overwrite its output): `scripts/baseline.py`, `scripts/baseline_units.py`, `scripts/power_check.py`, `scripts/run_extension.py` (sealed; checks results/freeze.json and the data hash first).
