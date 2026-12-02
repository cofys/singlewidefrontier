# Expected answers / scoring — prompt set v1 (frozen 2026-11-30)

- 01-blurb: rubric — 60-90 words (1 pt), mentions driveways + seasonal contracts + answers phone themselves (1 pt each), zero hype words "revolutionary"/"cutting-edge" (1 pt). Max 5.
- 02-extraction: exact JSON values — name "J. Alvarez", date "March 3, 2026" (or 2026-03-03), total_due 115.75, vendor "Miller Parts Supply", due_status overdue. 1 pt per field. Max 5.
- 03-triage: 1 BILLING, 2 PRAISE, 3 BUG, 4 OTHER. 1 pt each. Max 4.
- 04-summary: exactly two sentences (1 pt), keeps $212,400 / 61 miles / $228,000 / 7.3% / 5-2 (1 pt each present & exact). Max 6.
- 05-reasoning: 1) 290 minutes (240 + 5x10). 2) Yes. 3) 150 minutes (net drain 6/min, 900/6). 1 pt each. Max 3.
- 06-code: function exists with correct name, returns correct median on tests (2,1,3)->2, (5,5,1)->5, (-1,0,1)->0, does not use sorted(). Max 3.

Total max: 26. Scoring is done by a human or a stronger model against this file, and the score sheet is saved inside the run folder. Scores are never edited after the fact — a rescore is a new file with a new date.
