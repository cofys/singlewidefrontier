# Findings

Distilled claims from the Singlewide Frontier lab. Each entry states the claim, the conditions it was measured under, and where the evidence lives. Scores use the frozen v1 workload benchmark (max 26) unless noted. **Bare** = model alone. **Assisted** = model plus scaffolding, reported separately, never merged.

Hardware shorthand: **DW** = i3-7100 / 8 GB. **SW** = Pentium N3530 / 4 GB, models under a 2.5 GB hard memory cap.

---

## Configuration

**F1 — A weak GPU in the loop is worse than no GPU.**
Ollama silently offloaded ~36% of llama3.2:3b to a GT 730. Same model, same box: 2.1 tok/s with offload, 8.1 tok/s with `num_gpu=0`. Thread count was nearly irrelevant while the GPU was in the loop. Always read `ollama ps` before trusting a baseline.
*Evidence: results/2026-11-30-phase1-config-findings.md*

**F2 — Thinking models at grunt-work budgets score zero by silence.**
At a 256-token output cap, every 2026 thinking model tested (qwen3.5 4b/2b, gemma4 e4b/e2b) spent the entire budget in the hidden thinking channel and returned no answer. With thinking disabled, the same models took the top three places on the board. Rule: thinking off, or a budget sized for the thinking — never the default middle.
*Evidence: results/2026-12-01-phase2-models.md*

**F3 — Configuration errors masquerade as model quality.**
A mislabeled sweep run (a script bug meant the CPU governor was never set) was only caught because each run's manifest records the machine state independently of the run's label. The manifest outranks the label — build that into the harness, not into your discipline.
*Evidence: TIMELINE.md, Phase 1 entries*

## Model selection

**F4 — On DW (8 GB tier), qwen3.5:4b with thinking off is the best small generalist measured: 24/26 at 5.3 tok/s.**
Only model with perfect extraction and a perfect summary. gemma4:e2b is the speed pick: 22/26 at 13.3 tok/s.
*Evidence: results/2026-12-01-phase2-models.md*

**F5 — On SW (4 GB tier), the proven tier is 1–1.7B; llama3.2:1b leads at 17/26 bare, 2.9 tok/s.**
qwen2.5:1.5b and gemma3:1b tie at 16/26. The grunt classes (drafting, extraction, triage, summary) hold up at 1B; reasoning and code fall off.
*Evidence: results/2026-12-01-botnest-round1.md*

**F6 — The SW ceiling is load time, not memory.**
llama3.2:3b at a 1024-token context used 2.24 GB — inside the 2.5 GB cap — but its server process never finished starting within a one-hour timeout, under production-realistic contention. A model that cannot load does not run, regardless of what fits on paper. The practical ceiling on this class is 2B.
*Evidence: results/2026-12-01-botnest-round1.md (ceiling probe addendum)*

**F7 — A dedicated reasoning distill trades everything for reasoning.**
deepseek-r1:1.5b was the only model to score 3/3 on reasoning — and returned empty summary and code outputs even at a 1024-token budget. Specialists are not generalists.
*Evidence: results/2026-12-01-phase2-models.md*

## Systems techniques

**F8 — Calculator loop: large lift at 4B, none at 1B.**
The model emits `CALC: <expression>` lines; the harness evaluates them in a sandboxed arithmetic evaluator and returns results for the final answer. qwen3.5:4b reasoning went 1/3 → 3/3. llama3.2:1b stayed 1/3: it set up wrong expressions (`6*40 + 10` for a two-way route problem), then overrode the returned values with its own guesses (calculator said 250, it answered 280). **A tool loop only helps a model that defers to the tool. Deference is itself a capability, and it scales with model size.**
*Evidence: results/2026-12-01-phase3-systems.md; results/2026-12-01-botnest-round1.md (Addendum 2)*

**F9 — A calculator makes setup errors authoritative.**
On the harder v2 set, a 4B model set up `14 * (3 + 2 − 45/60)` for a loading-time problem — treating a lunch break as negative loading — and reported the faithfully computed wrong answer with full confidence. The loop guarantees arithmetic, not understanding. Assisted v2 score: 33/42.
*Evidence: results/2026-12-01-phase5-v2-partial.md*

**F10 — Two-pass identification fixes role-swap extraction — fully at 4B, halfway at 1B.**
Pass 1 asks only "who issued this / who is it for?"; pass 2 extracts with that identification in context. gemma4:e2b went 3/5 → 5/5 and ministral-3:3b 4/5 → 5/5 on DW. On SW, gemma3:1b's pass 1 was perfect in plain words and pass 2 fixed the field it had blanked — but still mapped the issuer into the `name` field (3/5 → 4/5). Knowledge present in plain language does not fully transfer into structure at 1B.
*Evidence: results/2026-12-01-phase4-system.md; results/2026-12-01-botnest-round1.md (Addendum 3)*

**F11 — Schema constraints alone do not fix role confusion.**
Extraction with a JSON schema and per-field descriptions produced the same name/vendor swap as unconstrained output. The failure is semantic (which party fills which role), not syntactic.
*Evidence: results/2026-12-01-phase3-systems.md*

**F12 — Self-consistency voting does not pay.**
Five samples at temperature 0.8, majority vote: zero gain on both models tested, at 5× the cost. Errors on this workload are systematic — the majority elects the same wrong answer. Clean negative result; do not spend compute here at this scale.
*Evidence: results/2026-12-01-phase3-systems.md*

**F13 — The techniques compose.**
One integrated run — qwen3.5:4b, thinking off, CPU-only, calculator loop on the reasoning task only — scored **26/26 assisted** on v1 in a single sitting, with byte-identical outputs to the per-technique runs (temperature-0 determinism confirmed as a side effect).
*Evidence: results/2026-12-01-phase4-system.md*

## Operations (learned the hard way, published on purpose)

**F14 — On weak shared hardware, containment must cover CPU and disk, not just RAM.**
This lab froze both of its host machines: once by memory pressure (a 6.6 GB model in a 7.3 GB box), once by CPU/disk starvation with zero memory events (back-to-back model loads on a 4-core Pentium left nothing for the OS). Working containment: hard memory cap, no swap, lowest CPU/IO priority weights, idle IO scheduling class, one model at a time, and a load-average check before every run. The full incident record is in TIMELINE.md — unedited, because that's the deal.
*Evidence: TIMELINE.md, 2026-12-01 entries*

**F15 — Measure RSS, not file size.**
The 6.6 GB model file that froze DW ran at 3.85–4.60 GB RSS while other tenants loaded and unloaded around it. File size both over- and under-states footprint depending on context length and runtime state. Budget against measured RSS under your real conditions.
*Evidence: TIMELINE.md; results/2026-12-01-phase5-v2-partial.md*

---

*New findings are appended as runs complete. A finding is only added with a verified run behind it — receipts or it didn't happen.*
