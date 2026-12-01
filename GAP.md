# Gap analysis: Agentic Search in the Wild (arXiv 2601.17617v3)

## Demonstrated

The paper describes 14.44M search requests that external agent clients sent to the DeepResearchGym search API between June and December 2025, grouped into 3.97M sessions by a learned sessionizer (held-out pair accuracy 0.9419). On those logs it reports:

- Query frequency spectrum (Section 3): 38.38% of distinct queries occur once, 53.89% at most three times; the top 10 queries carry 0.59% of requests and the top 100 carry 1.51%.
- Session shape (Section 5): 47.77% of sessions hold one query; 90% of multi-turn sessions have length at most 10.
- Pacing (Section 5): 56.12% of within-session intervals fall in 0 to 10 s and 89.21% under 60 s.
- Retrieval depth (Section 5): 8.36% of sessions use K outside {1, 5, 10}; 1.35% of sessions vary K across steps.
- Trajectory labels from gpt-5-nano (Sections 6 and 7): Repetition pairs have mean Jaccard 81.63%, and the Repetition share for Declarative sessions reaches 42.68% by step 9.

Assumptions: the sessionizer is correct, the LLM labels agree with a second LLM (95.15% on 2000 pairs) and are taken as ground truth, and results from Section 6 onward use a random labeled subset of multi-turn sessions of length 2 to 10.

## Reproducible here

- Sections 3 and 5 aggregates from the released CC BY 4.0 TSV (Hugging Face commit 185a4bfff3532b9f98b2578ba4534f50a37ae17f), which already carries session_id, session_len, query_id, query, time_offset and retrieval_depth. CPU only, pandas.
- Lexical proxies for trajectory dynamics: adjacent-query Jaccard on lowercased word tokens (regex \w+) can be computed for every released pair without labels.
- Not reproducible: intent and trajectory labels (paid LLM, not released), CTAR (needs the retrieved evidence, not released), the sessionizer (not released), and anything split by IP, country or corpus (fields dropped from the release).

## Weakness

- The claim that repetition grows with step index rests on LLM labels over a sample, and the per-step curve mixes sessions of different lengths: step 9 exists only in sessions of length 9 or more, so a rising Repetition share by step could come from long sessions being more repetitive overall rather than from repetition building up within a session. The paper does not separate the two.
- The dataset card says the release was cleaned and may be updated, so the released counts can differ from the paper's 14.44M requests and 3.97M sessions. The paper states some shares per session and restates them per request (8.36% of sessions versus 91.64% of requests for K), which makes a check sensitive to the unit.

## Prior work

The paper itself reports the Repetition share by step for each intent (Section 7, LLM labels) and Repetition pair Jaccard (Table 4). Earlier human query-log work cited in the paper reports 1.7 queries per session and 77.6% single-query sessions; it does not study agents. No later work was searched at quick depth, so I do not know whether a composition-controlled, label-free version of the step curve exists.

## Outcomes

- Useful: within sessions of one fixed length, the near-duplicate rate (Jaccard at least 0.8) of late adjacent pairs differs from that of early pairs, with a session-clustered 95% interval that excludes zero, and the difference disappears when query order is shuffled within each session. That would show the step trend is a within-session effect visible without LLM labels.
- Tie: the late minus early difference sits inside the equivalence margin stated in PROTOCOL.md. The paper's step curve would then be explained by which sessions reach later steps.
- Failure: the analysis cannot be run as registered (data changed, runner error), or the shuffled control shows the same difference as the observed order, which would mean the measure picks up something other than order.
