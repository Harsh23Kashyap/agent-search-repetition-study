# Data and licenses

| Item | Source | Version | License | Use here |
|---|---|---|---|---|
| DeepResearchGym agentic search logs (agentic_search_sessions.tsv) | https://huggingface.co/datasets/cx-cmu/deepresearchgym-agentic-search-logs | commit 185a4bfff3532b9f98b2578ba4534f50a37ae17f, sha256 38b5613f4241d19edefc7fb131a4f374fe4d976604ead6189986ab38a430002a | CC BY 4.0 | All runs. Not redistributed; downloaded by each user. Six sessions appear in results/site-examples.json and website/public/data.json for the case reader, with attribution. |
| Agentic Search in the Wild, arXiv 2601.17617v3 | https://arxiv.org/abs/2601.17617v3 | v3 | arXiv default license (not checked further) | Read for the reported figures and metric definitions. Not redistributed. |
| Code written for this study | this repository | see git history | MIT (LICENSE) | scripts/, tests/, validate/, website/ |
| Python dependencies | PyPI, pinned in environment/uv.lock | numpy 2.2.6, pandas 2.2.3, pyarrow 20.0.0, pytest 8.3.5 | BSD 3-Clause (numpy, pandas), Apache 2.0 (pyarrow), MIT (pytest) | Analysis and tests |
| Site build tools | npm, pinned in website/package-lock.json | vite 7, typescript 5.9 | MIT (vite), Apache 2.0 (typescript) | Build only, not shipped in website/dist/ |

Attribution for the logs: DeepResearchGym agentic search logs, released by the authors of Agentic Search in the Wild, CC BY 4.0. This study is not affiliated with or endorsed by them.
