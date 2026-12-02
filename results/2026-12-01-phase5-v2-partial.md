# Phase 5 — prompt set v2 (PARTIAL, halted by the doublewide hard stop)

Scored under the bare/assisted rule (Cofy, 2026-12-01). Max 42. Two of four planned runs completed before the stop; the other two are recorded as incomplete, not estimated.

## Completed runs

| Run | Kind | Score /42 | Detail |
|---|---|---|---|
| qwen3.5:4b system (calc loop on reasoning) | assisted | **33** | blurb 8/9 (never said "Ohio") · extraction 4/5 (took the printed $200 total, missed the $50 payment — the trap worked) · triage 6/6 (sarcasm handled) · summary 5/5 (distractors resisted) · reasoning 1/3 · code 3/3 (all distinct-value tests pass) · longdoc 2/2 · instructions 4/4 |
| llama3.2:3b plain | bare | **28** | blurb 9/9 (exactly 80 words, every fact) · extraction 4/5 (same $200 trap) · triage 6/6 · summary 4/5 (preamble cost the sentence point) · reasoning 0/3 · code 3/3 · longdoc 0/2 (**denied the buried fact exists**) · instructions 2/4 ("driveway" singular, no phone on line 3) |

## The assisted reasoning failure deserves its own paragraph

On v2 Q1 the calculator loop *hurt*: the model set up `14 * (3 + 2 − 45/60)` — treating lunch as negative loading time — got 59.5 from the calculator, and answered 59 with borrowed confidence. On Q2 it tried to feed a logic question to the calculator ("FALSE" → sandbox error) and then answered No (correct: Yes). Q3 it nailed (480/(2×60) = 4). **Lesson: a calculator makes arithmetic exact and setup errors authoritative.** The tool fixes computation, not comprehension — on v1 the setups were simple enough that this never showed.

## Incomplete runs (not scored)

- qwen3.5:4b bare on v2 and gemma4:e2b on v2: repeated run failures (Ollama connection-refused during the incident window; HTTP 400 at 07-longdoc under num_ctx 4096 — those tokenizers need more room for the 12.7 KB document), then the hard stop landed. Partial outputs exist on the box but carry no manifests; per provenance rules they are not results.
- When/if runs resume under the new memory rules, these two runs are first in queue — with num_ctx 8192 and one model at a time.
