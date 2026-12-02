# Phase 3 — systems techniques on the winners (2026-12-01)

Phase 2 ended with smart-enough models that still failed in patterned ways. Phase 3 tests whether *scaffolding around the model* fixes the patterns — same frozen v1 prompts, same rubric, techniques applied to qwen3.5:4b (quality champ) and gemma4:e2b (speed champ). Harness: `harness/run_p3.py`; every exchange saved raw.

## Calculator loop for reasoning — WORKS

Protocol: model writes `CALC: <expression>` lines instead of answering; the harness evaluates them exactly (sandboxed arithmetic only) and hands the results back; model then answers.

| Model | Reasoning, plain | Reasoning, with calculator |
|---|---|---|
| qwen3.5:4b | 1/3 | **3/3** |
| gemma4:e2b | 1/3 | 2/3 |

Qwen's expressions were exactly right (`40 * 6 + 10 * (6 - 1)` = 290; `900 / (15 - 9)` = 150). Gemma wrote sloppier expressions (it computed `900 / 15`, ignoring the refill) yet still corrected its Q1 to 290 in round two — then rambled and hit the token cap before finishing Q3. Lesson inside the lesson: the loop fixes arithmetic, but output discipline still matters.

**Assembled best system so far:** qwen3.5:4b, thinking off, calculator loop for math — blurb 5/5, extraction 5/5, triage 4/4, summary 6/6, reasoning 3/3, code 3/3 = **26/26 across the per-technique runs** (each cell is a separate verified run, not one single session — stated plainly so the claim stays honest).

## Schema-constrained extraction — NO EFFECT

Ollama's structured-output `format` with a JSON schema whose field descriptions spell out who is who ("name: the individual person who owes the money", "vendor: the company that issued the invoice"):

- qwen3.5:4b: 5/5 — but it was already 5/5 without the schema. No change.
- gemma4:e2b: 3/5 — **still swapped name and vendor**, descriptions notwithstanding.

The swap is not a format problem and not a description problem. Next candidate (Phase 4): two-pass extraction — ask for the fields one at a time.

## Self-consistency voting — FAILS, and instructively

Five samples at temperature 0.8, majority vote per question:

- qwen3.5:4b: voted 240 / Yes / 30 → **1/3** (same as single-shot)
- gemma4:e2b: voted 250 / Yes / 12 → **1/3** (same as single-shot)

Voting only helps when errors are random noise. These models' errors are *systematic* — the same wrong answer (forgetting the breaks; dividing by the gross rate) is the mode of the distribution, so the majority confidently elects the mistake. Recorded as a clean negative result: **do not spend 5× compute on voting for this workload class.**

## Cost notes

- Calculator loop: 2 generations instead of 1, both short — roughly 2× the reasoning task's cost, still seconds.
- Schema: free (same single generation).
- Voting: 5× cost for zero gain here.
