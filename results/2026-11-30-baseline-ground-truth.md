# Baseline — ground truth (pre-harness)

Date: 2026-11-30
Machine: doublewide (i3-7100, 8 GB RAM, CPU-only)
Model: llama3.2:3b via Ollama (2.0 GB)
Status: anecdotal live measurements, NOT harness runs. These are the numbers Phase 1 must reproduce or refute under controlled settings.

## Measurements on record

| Measure | Value | Source |
|---|---|---|
| Blurb generation speed | 2.3 tok/s (81 tokens, ~35 s) | Live benchmark, 2026-11-30, Sysadmin chat |
| Free-lane smoke packet | 66 s end-to-end | 2026-11-29, packet 000-smoke (5 fictional plow company names) |
| Groq cloud smoke (contrast) | <1 s generation | 2026-11-29 |

## Open question

2.3 tok/s is well below what a 3B Q4 model should do on an i3-7100. First Phase 1 experiment: configuration sweep (threads, batch, mlock, governor, contention) before any model comparison.
