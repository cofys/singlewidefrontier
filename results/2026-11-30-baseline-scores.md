# Baseline quality scores — run 20261130T182919Z-baseline-default

Scored 2026-11-30 by Frank against `prompts/v1/EXPECTED.md` (max 26).
This is a derived score sheet, not part of the run folder's SHA256SUMS.

| Task | Score | Notes |
|---|---|---|
| 01-blurb | 5/5 | 75 words (verified by count), all three required mentions, no hype words |
| 02-extraction | 4/5 | `name` wrong — put the vendor ("Miller Parts Supply") instead of the customer (J. Alvarez). Date in ISO form (accepted), total as string "115.75" (value right) |
| 03-triage | 4/4 | Perfect |
| 04-summary | 4/6 | Added a preamble line, breaking "exactly two sentences". Numbers: $212,400 ✓, $228,000 ✓, 7.3% ✓, 5-2 ✓, **61 miles dropped** ✗ |
| 05-reasoning | 0/3 | All three wrong: said 340 (correct 290), No (correct Yes), 180 (correct 150) |
| 06-code | 3/3 | Verified by execution: passes 6/6 median tests, no sorted() |

**Total: 20/26.** Pattern: strong at format-following work (drafting, extraction, triage, code), weak at multi-step reasoning — exactly the class Phase 3 systems techniques (tools, self-consistency) exist to attack.

Speed for this run: generation 2.11–2.23 tok/s across all six tasks (see manifest).
