# Phase 2 — candidate models (2026-11-30 / 12-01)

Same frozen v1 set, same rubric (max 26), all runs num_gpu=0 on doublewide.
Scores by Frank against `prompts/v1/EXPECTED.md`; code scores verified by executing the outputs (6 median tests); blurb scores use script word counts. Full outputs in each run folder.

## Results — best configuration per model

| Model | Config | Speed (tok/s) | Quality /26 | Notes |
|---|---|---|---|---|
| **qwen3.5:4b** | think off | 5.3 | **24** | Perfect extraction (only model to get name AND vendor right) and perfect summary. Reasoning 1/3 |
| **gemma4:e4b** | think off | 7.7 | **23** | Perfect extraction; summary dropped the 5-2 vote. Reasoning 1/3 |
| **gemma4:e2b** | think off | **13.3** | **22** | Fastest real model here AND a perfect summary. Extraction swapped name/vendor. Reasoning 1/3 |
| ministral-3:3b | default | 6.3 | 22 | Perfect summary, reasoning 2/3 — but its code answer was a self-contradicting mess (scored 2/3 on rubric components, would fail any human review) |
| llama3.2:3b (Phase 1 champ) | CPU-only | 8.1 | 20 | The baseline everyone had to beat. Reasoning 0/3 |
| phi4-mini | either (identical outputs) | 6.7 | 20 | Reasoning 2/3 — best of the generalists. Blurb too short (51 words), extraction swapped, code used the banned sorted() |
| qwen3.5:2b | think off | 7.5 | 20 | Reasoning 2/3. Blurb 59 words — missed the 60-word floor by one word |
| qwen2.5-coder:3b | default | 8.5 | 17 | Code perfect, everything else mid; triage and summary slips |
| deepseek-r1:1.5b | 1024-token budget | 15.2* | 13 | **Reasoning 3/3 — the only perfect reasoning score.** But summary and code came back empty even at 1024 tokens; it spends everything thinking. *Speed is mostly thinking tokens, not answers |
| bonsai-2:4b | default | 6.3 | 0 | Silent at 256 tokens; think=false request fails outright. Ternary wild card did not pay off |
| smollm3:3b | — | — | — | Not obtainable: Ollama library pull and HuggingFace GGUF pull both returned "file does not exist" |

## The thinking-model lesson

At default settings with a 256-token cap, every 2026 thinking model scored **zero by silence** — the whole budget went into the hidden thinking channel and no answer ever came out (gemma4:e4b managed 9/26, the only partial). With thinking switched off, the same models took the top three places. Deployment rule for grunt work on weak hardware: **thinking off, or a budget sized for the thinking — never the default middle.**

## Patterns across all models

- **Name/vendor swap:** 6 of 9 answering models put the vendor in the `name` field of the extraction. Only the two think-off leaders (qwen3.5:4b, gemma4:e4b) got both right. A systematic small-model weakness worth a Phase 3 systems fix (schema-constrained output / field-by-field extraction).
- **Reasoning is still the weak class:** best generalist score 2/3; only the dedicated reasoning distill hit 3/3, at the cost of everything else.
- Speed and quality are no longer enemies at this size: gemma4:e2b is both fastest and 22/26.

## Kept on the box / deleted

Kept: llama3.2:3b (baseline), qwen3.5:4b, gemma4:e4b, gemma4:e2b, ministral-3:3b.
Deleted (runs preserved in this repo; one `ollama pull` brings any of them back): qwen3.5:2b, phi4-mini, qwen2.5-coder:3b, deepseek-r1:1.5b, bonsai-2:4b.

## Failures recorded honestly

- smollm3:3b — unavailable through either pull path.
- bonsai-2:4b think=false — request fails (RemoteDisconnected / bench failed).
- qwen3.5:2b and gemma4:e2b think=false — first attempts died with RemoteDisconnected; retries succeeded. Server-side flakiness under load, noted, not hidden.
