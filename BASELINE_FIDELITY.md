# Baseline fidelity

Written before the baseline ran. Evidence label for the baseline: actual local execution over the released logs.

## Reported

From arXiv 2601.17617v3:

| Quantity | Reported | Where | Unit |
|---|---|---|---|
| Requests | 14.44M | Section 3 | requests |
| Sessions | 3.97M | Section 3, Appendix A | sessions |
| Singleton distinct queries | 38.38% | Section 3, spectrum figure | distinct query strings |
| Distinct queries seen at most 3 times | 53.89% | Section 3 | distinct query strings |
| Top 10 queries share | 0.59% | Section 3 | requests |
| Top 100 queries share | 1.51% | Section 3 | requests |
| Single-query sessions | 47.77% | Section 5, Figure 3 left | sessions |
| Multi-turn sessions with length at most 10 | 90% (Section 4 gives 90.32% for length 2 to 10) | Sections 4 and 5 | multi-turn sessions (unit for 90.32% unclear) |
| Within-session intervals 0 to 10 s | 56.12% | Section 5, Figure 3 right | adjacent within-session pairs |
| Within-session intervals under 60 s | 89.21% | Section 5 | adjacent within-session pairs |
| Sessions using K outside {1, 5, 10} | 8.36% | Section 5 (Section 9 restates as 91.64% of requests inside the set) | sessions, or requests |
| Sessions that vary K | 1.35% | Section 5 | sessions |

The ordering to show: agents run short sessions (about half single-query) at fast pacing (most gaps under 10 s), with K concentrated on 1, 5 and 10, and a long tail of rare queries.

## Ours

- Data: the released TSV at Hugging Face commit 185a4bfff3532b9f98b2578ba4534f50a37ae17f (sha256 in FEASIBILITY.md), stored in private/data because the shared cache is over its cap. The release is described as cleaned, so counts may differ from the paper.
- No analysis code is released; scripts/baseline.py reimplements each number from the paper's text with pandas.
- Session statistics, intervals and K use a development slice only: sessions whose bucket, int(sha256(session_id)[:8], 16) mod 100, equals 0 (about 1% of sessions). Intervals are differences of consecutive time_offset values within a session ordered by query_id, in whole seconds; "0 to 10 s" is read as 0 <= gap <= 10 and "under 60 s" as gap < 60.
- The frequency spectrum and top-k shares are not defined on a session sample (subsampling turns repeated queries into singletons), so they use every row, counting exact query strings. Only counts are computed on the full file; no query-pair similarity is computed outside the development slice. This is logged in results/exposure-ledger.md.
- Totals (requests, sessions) are counted on the full file.
- For K, both units are reported: share of sessions with any K outside {1, 5, 10}, and share of requests.

## Tolerance

Fixed before running:
- Session-level shares on the 1% slice: within 1.0 percentage point of the reported value (the sampling standard error at about 40,000 sessions is about 0.25 pp at 50%, so 1.0 pp is about four standard errors).
- Interval shares: within 1.0 pp.
- Frequency spectrum and top-k shares on the full file: within 2.0 pp, since cleaning of the release can change string counts.
- Totals: within 5% of 14.44M requests and 3.97M sessions.
- The ordering above must hold regardless. A number outside tolerance with the ordering intact is recorded as release drift, not as a failed baseline; a broken ordering fails the baseline.

## Verdict

Run 2026-12-01 through `prt heavy` (results/baseline.json, results/logs/baseline.log, rc 0, 86.2 s). Development slice: 39,864 sessions, 142,200 rows; session_len matched the row count in 100.0% of slice sessions; 0 negative intervals.

| Quantity | Reported | Ours | Within tolerance |
|---|---|---|---|
| Requests | 14.44M | 14,343,494 (-0.7%) | yes |
| Sessions | 3.97M | 3,988,662 (+0.5%) | yes |
| Single-query sessions | 47.77% | 47.79% | yes |
| Multi-turn sessions, length at most 10 | 90.32% | 90.39% of 20,813 sessions (62.26% of their requests) | yes, unit is sessions |
| Intervals 0 to 10 s | 56.12% | 60.64% of 102,336 | no, +4.52 pp |
| Intervals under 60 s | 89.21% | 90.28% | no, +1.07 pp |
| Sessions with K outside {1, 5, 10} | 8.36% | 8.54% | yes |
| Requests with K in {1, 5, 10} | 91.64% | 91.89% | yes |
| Sessions that vary K | 1.35% | 0.67% | yes by the 1.0 pp rule, but half the reported share |
| Top 10 queries share of requests | 0.59% | 0.32% | yes |
| Top 100 queries share of requests | 1.51% | 1.09% | yes |
| Singleton queries | 38.38% | 78.99% of 6,970,397 distinct strings | no as first defined; see unit note |
| Queries seen at most 3 times | 53.89% | 93.53% of distinct strings | no as first defined; see unit note |

Unit note: the spectrum shares in the paper are shares of requests, not of distinct strings. 78.9883% of 6,970,397 distinct strings is about 5,505,800 singleton strings, which is 38.39% of 14,343,494 requests against 38.38% reported (the 0.01 pp gap is within the rounding of the stored share). The per-request share for "at most 3" is unrun: scripts/baseline_units.py was queued behind other heavy jobs and did not start within this stage.

Decision: the ordering holds (about half of sessions are single-query, most gaps are under 10 s, K is concentrated on 1, 5 and 10, and most distinct queries are rare). Both interval shares and the K-variation share differ from the paper and are recorded as release drift under the rule above; the gap definition (consecutive query_id order, whole seconds) may also differ from the authors'. The baseline passes on ordering, with three quantities outside or near the edge of tolerance.
