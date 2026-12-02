# Phase 4 — the integrated system run + two-pass extraction (2026-12-01)

## The system run: 26/26 in one sitting

Run `20261201T051339Z-p4-system-qwen3.5_4b`. The full winning stack, all six frozen v1 tasks back-to-back into one run folder under one manifest:

- **Model:** qwen3.5:4b, thinking off, CPU-only (num_gpu=0)
- **Scaffolding:** calculator loop on the reasoning task only; everything else plain single-shot
- **Scores:** blurb 5/5 · extraction 5/5 · triage 4/4 · summary 6/6 · reasoning 3/3 · code 3/3 (verified by execution) = **26/26**

Phase 3's assembled 26/26 is now a single-run 26/26. For scale: the box's original out-of-the-box configuration scored 20/26 at 2.1 tok/s; the bare winning model alone scores 24/26; the *system* — model + two configuration decisions + one tool loop — scores 26/26. That gap between "model" and "system" is the lab's whole thesis, measured.

(Outputs were byte-identical to the per-technique runs — temperature 0 determinism confirmed across sessions.)

## Two-pass extraction: the name/vendor swap is FIXED

Protocol: pass 1 asks only "who issued this invoice, who is billed?" Pass 2 does the extraction with the model's own identification in context and the field roles stated.

| Model | Extraction, plain | Extraction, two-pass |
|---|---|---|
| gemma4:e2b | 3/5 (swapped) | **5/5** |
| ministral-3:3b | 4/5 (name wrong) | **5/5** |

The revealing part: **pass 1 was correct in both cases.** The models always knew who was who — the failure only appeared when mapping roles onto a JSON field literally named "name". Ask "who" first, then fill the form, and the error vanishes. (gemma4:e4b's two-pass run died on the recurring RemoteDisconnected flakiness; it scores 5/5 plain anyway, so the test wasn't needed for it.)

Updated deployment pattern for extraction on small models: **identify roles first, extract second.** Combined with the calculator loop, both systematic Phase 2 failure classes now have a working, measured fix.

## Standing stack (lab reference configuration, end of Phase 4)

qwen3.5:4b · think off · num_gpu=0 · calculator loop for math · two-pass for extraction · no voting · schema optional (no measured effect).
