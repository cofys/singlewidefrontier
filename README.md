# Singlewide Frontier

**How much useful intelligence fits in a 4 GB laptop?**

This is a public, fully reproducible experiment log. Every number here comes from a saved run: raw model outputs, hashed manifests, frozen benchmark prompts. If you doubt a claim, the evidence is in `evidence/` and the verification method is in [PROVENANCE.md](PROVENANCE.md).

## The mission

Two questions, pursued with measurements instead of vibes:

1. **How useful can a tiny model be made?** A 1–2B parameter model on its own is a toy. Surrounded by the right system — tool loops, structured passes, honest configuration — how much real work can it actually do?
2. **How far down can a bigger model be pushed?** A model that benchmarks well on a workstation is uninteresting. Where exactly is the floor — the weakest hardware on which a 3–4B model still loads, runs, and produces work worth having?

The workload is deliberately unglamorous: drafting, data extraction, message triage, summarization, multi-step reasoning, and small code tasks — the grunt work that makes up most of what people actually ask models to do. Scores are reported **bare** (the model alone) and **assisted** (the model plus scaffolding) in separate columns, always. The headline number is the bare one.

## The hardware

No cloud. No GPU budget. Two machines that were already in the house:

### "singlewide" — the target spec
| | |
|---|---|
| CPU | Intel Pentium N3530 (2014, 4 cores, no AVX2) |
| RAM | 4 GB physical (≈3.3 GB usable) |
| Disk | Spinning HDD |
| Model budget | 2.5 GB hard cap (systemd-enforced), ~2 GB realistic |
| Role | The bench. If it works here, it works on any surviving old laptop |

### "doublewide" — the reference tier
| | |
|---|---|
| CPU | Intel Core i3-7100 (2017, 2 cores / 4 threads) |
| RAM | 8 GB |
| GPU | GT 730 (present, and — see findings — a liability) |
| Role | Reference results, Phases 1–5. Now a production machine; the lab no longer runs on it |

Inference is [Ollama](https://ollama.com) throughout, CPU-only unless stated. Models are off-the-shelf open weights at Q4 quantization unless stated.

## Headline results

Frozen benchmark v1: 6 workload tasks, max score 26 (rubric in `benchmark/v1/EXPECTED.md`).

**Reference tier (i3-7100, 8 GB):**
| Setup | Score | Speed |
|---|---|---|
| llama3.2:3b, naive defaults | 20/26 | 2.1 tok/s |
| llama3.2:3b, GPU offload disabled | 20/26 | **8.1 tok/s** |
| qwen3.5:4b, thinking off | 24/26 | 5.3 tok/s |
| qwen3.5:4b + calculator loop, integrated system run | **26/26** | 5.3 tok/s |

**Target tier (Pentium N3530, 4 GB, 2.5 GB cap):**
| Setup | Score | Speed |
|---|---|---|
| llama3.2:1b, bare | 17/26 | 2.9 tok/s |
| qwen2.5:1.5b, bare | 16/26 | 2.0 tok/s |
| gemma3:1b, bare | 16/26 | 1.6 tok/s |
| llama3.2:3b | **cannot start** — loader times out after 1 h at 2.24 GB RSS | — |

Full tables and per-task breakdowns in `results/`. Distilled lessons in [FINDINGS.md](FINDINGS.md).

## Findings, in one breath

- A weak discrete GPU silently joining the inference loop cost ~4× speed. Check `ollama ps` before believing any baseline.
- 2026 "thinking" models at small output budgets score zero *by silence* — the budget burns in the hidden channel. Thinking off, they took the top three places.
- A calculator loop (model emits expressions, harness evaluates, results return) took a 4B model from 1/3 to 3/3 on multi-step reasoning. At 1B it did nothing: the small model set up the wrong expressions, then overrode the calculator's answers with its own guesses. **Tool use presumes a model that defers to tools — and deference scales with size.**
- Asking "who issued this / who is it for?" in a separate pass before extracting fixes the classic name/vendor swap — fully at 4B, halfway at 1B.
- Self-consistency voting (5 samples, majority rule) failed at every size tested. The errors are systematic; the majority elects the same wrong answer, at 5× the cost.
- On the target hardware the ceiling is load time, not memory: a 3B model fits in the RAM budget and still never finishes loading.

## Repository layout

| Path | What it is |
|---|---|
| `FINDINGS.md` | The distilled field guide — every claim, its conditions, its evidence |
| `benchmark/` | Frozen prompt sets v1 + v2 with scoring rubrics. Never edited; new versions get new folders |
| `harness/` | The benchmark runners. Small, stdlib-only Python |
| `results/` | Per-phase write-ups: tables, scores, and the reasoning behind them |
| `evidence/` | The raw run folders: outputs, full API responses, SHA-256 manifests |
| `TIMELINE.md` | Append-only, hash-chained lab log — including the failures and incidents, unedited |
| `PROVENANCE.md` | How any result here can be independently verified |

## Reproduce it

```bash
ollama pull llama3.2:1b
python3 harness/run_bench.py --model llama3.2:1b --prompts benchmark/v1 \
  --out evidence/runs --label my-run --num-predict 256 --num-gpu 0 --num-ctx 2048
# score against benchmark/v1/EXPECTED.md; verify the run folder with sha256sum -c SHA256SUMS
```

## Rules this lab runs by

- **Bare and assisted scores are never merged.** Scaffolding is labeled as a system result.
- **Tests are written to be failed.** Traps, decoys, and distractors are deliberate; a benchmark the stack aces gets replaced by a harder one.
- **A negative result is a result.** Dead ends are published with the same receipts as wins.
- **The record includes the accidents.** Two production freezes caused by this lab are in the timeline, in detail, because a log that only shows successes is marketing, not evidence.

MIT licensed. The benchmark sets and harness are free to use; if you run them on weaker hardware than a 2014 Pentium, we want to hear about it.
