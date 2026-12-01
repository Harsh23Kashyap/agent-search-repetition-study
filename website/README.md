# website

Static site for this study, built with Vite and TypeScript.

```
npm ci
npm run build    # runs build/project_data.py, then vite build into dist/
npm run check    # build/check_projection.py compares data.json back to the validated results
npm run preview  # serves dist/ on 127.0.0.1
```

- build/project_data.py builds public/data.json only from validated results and checks the validation passed and the hashes match.
- build/extract_examples.py wrote results/site-examples.json (6 sessions for the case reader).
- tools/check_export.py `<file.json>` checks a case note exported from the page.
- SITE_BASE sets the base path (default ./).
- UI-SPEC.md, palette.json and UNSLOP_REVIEW.md record the design decisions and checks.
