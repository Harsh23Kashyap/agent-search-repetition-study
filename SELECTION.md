# Paper selection: Chenyan Xiong

Speed-first rule (Harsh, 1 Dec): at most 2 candidates, take the first that passes the gate. Gate: verified authorship, open access, artifact with license, public data with license, CPU-only Apple laptop, free pip tools, primary experiment under 30 minutes including its clean rerun (about 15 minutes each, estimated conservatively), and a scale at which the effect still shows. No candidate was named or offered by the professor.

## Candidate 1: What Generative Search Engines Like and How to Optimize Web Content Cooperatively

- Venue and year: arXiv 2510.11438v1, October 2025
- Authors: Yujiang Wu, Shanshan Zhong, Yubin Kim, Chenyan Xiong (Xiong last of 4, per the arXiv API record). Shanshan Zhong is listed as his advisee on the LTI page.
- Open access: https://arxiv.org/abs/2510.11438
- Code: https://github.com/cxcscmu/AutoGEO, LICENSE file read: MIT License, "Copyright (c) 2025 cxcscmu"
- Data: GEO-Bench and two new benchmarks; licenses not checked (gate already failed on compute).
- Gate: authorship pass; access pass; artifact pass; compute fit FAIL. The method prompts frontier LLMs to extract preference rules, rewrites documents with an LLM, and scores traction by running a generative engine over the rewritten documents. That is hundreds of LLM generations per condition, which the card rules out for local CPU runs, and the API route is paid.
- Result: fails the gate. Substance not scored.

## Candidate 2: Agentic Search in the Wild: Intents and Trajectory Dynamics from 14M+ Real Search Requests

- Venue and year: SIGIR 2026 (arXiv comment: "Accepted at SIGIR 2026. DOI: 10.1145/3805712.3809627"); arXiv 2601.17617v3, 28 Apr 2026
- Authors (from the LaTeX author block): Jingjie Ning (CMU), João Coelho (INESC-ID, CMU), Yibo Kong (CMU), Yunfan Long (CMU), Bruno Martins (INESC-ID, IST, University of Lisbon), João Magalhães (NOVA LINCS, NOVA University Lisbon), Jamie Callan (CMU), Chenyan Xiong (CMU; contact email listed in the paper). Xiong is last of 8. João Coelho is listed as his advisee on the LTI page.
- Open access: https://arxiv.org/abs/2601.17617 (PDF 12 pages)
- Code: no analysis code is linked from the paper or the dataset card. The analysis to reproduce is counting and percentiles over a table, which is reimplemented from the paper's text with pandas (free, pip). No third-party code is copied.
- Data: https://huggingface.co/datasets/cx-cmu/deepresearchgym-agentic-search-logs, commit 185a4bfff3532b9f98b2578ba4534f50a37ae17f, license CC BY 4.0 (dataset card front matter and License section), not gated. One file, agentic_search_sessions.tsv, 1,207,199,108 bytes, columns session_id, session_len, query_id, query, time_offset, retrieval_depth.
- Gate:
  - Authorship: pass.
  - Access: pass (arXiv source bundle and PDF downloaded).
  - Artifact: partial. Released sessionized logs, no code; reimplementation is small.
  - Data: pass, CC BY 4.0.
  - Compute fit: pass, estimated. The reproducible results are the Section 5 aggregates (47.77% single-query sessions; 90% of multi-turn sessions at length 10 or less; 56.12% of within-session intervals in 0 to 10 s and 89.21% under one minute; 8.36% of sessions using K outside {1, 5, 10}; 1.35% of sessions varying K) and the Section 3 frequency spectrum (38.38% singleton distinct queries, 53.89% at most three occurrences, top 10 and top 100 queries at 0.59% and 1.51% of requests). These need one pass over 14M rows with group-bys. Estimate: download once (about 1.2 GB), then a pandas or pyarrow pass of a few minutes per run on a 14-core, 48 GB laptop, well under 15 minutes. Not yet timed.
  - Scale: full released data fits; no reduction needed.
  - Not reproducible here: intent and trajectory labels (gpt-5-nano, paid, not released), CTAR (needs re-querying the DRGym retrieval API; retrieved evidence is not in the release), the sessionization model (not released; the release is already sessionized). These stay out of scope.
  - Storage: the shared cache is at its 15 GB cap (du reports 15G on 2026-12-01), so the TSV goes in the package's private/data (1.2 GB, under the 3 GB package limit) unless the orchestrator frees cache space.
- Gate result: pass.
- Substance scores:
  - Scientific value 18 of 30: the reproduced part is descriptive statistics, not a method; its value is checking that the public release supports the paper's headline numbers.
  - Centrality 20 of 25: Section 5 and the release are core contributions 1 and 3 of the paper; CTAR is not reproduced.
  - Headroom 14 of 20: release versus paper drift is checkable (the card says the release is cleaned and may be updated), and the released fields allow follow-ups such as repetition by step using lexical similarity without LLM labels.
  - Scale invariance 15 of 15: full data, no downscaling.
  - Application and fit 9 of 10: information retrieval and agent behavior, matching the IR and agentic search work on both official pages.
  - Total: 76 of 100.

## Chosen paper

Chosen paper: Agentic Search in the Wild: Intents and Trajectory Dynamics from 14M+ Real Search Requests (arXiv 2601.17617v3, SIGIR 2026). It is the first of the 2 candidates to pass the gate. It uses public CC BY 4.0 data, pip tools, and a CPU pass over released logs, which matches the card's preference for re-scoring released outputs over training or model inference. Candidate 1 fails on compute.
