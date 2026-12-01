# validate

Written separately from scripts/ and imports nothing from it.

- validate_extension.py `<run-name>`: recomputes every reported value of a run from the raw TSV with csv and numpy, runs 7 corruption tests and writes results/`<run-name>`-validation.json once. Run on extension-main: 24 of 24 checks passed, 7 of 7 corruptions rejected. Not yet run on extension-rerun.
- compare_rerun.py `<first> <rerun> <command>`: compares two run summaries field by field and writes results/rerun.json once. Matched on 14 of 14 fields.
