# Phase 1 — configuration findings (2026-11-30)

Model for all runs: llama3.2:3b Q4_K_M (digest a80c4f17acd5), Ollama 0.40.19, doublewide.
All numbers from harness run manifests in `results/runs/`; every run folder's SHA256SUMS verified OK on 2026-11-30.

## The headline

| Configuration | Generation speed | Run |
|---|---|---|
| Default (Ollama auto-offload, 64% CPU / 36% GPU) | **2.10–2.23 tok/s** | 20261130T182919Z-baseline-default |
| num_thread 1 / 2 / 4 (still offloading) | 1.96 / 2.10 / 2.10 tok/s | speed-t1 / t2 / t4 |
| Default offload, box busy (Blender pipeline) | 1.04 tok/s | 20261130T190335Z-speed-gpu-default |
| **num_gpu=0 (100% CPU), box busy** | **2.55 tok/s** | 20261130T190637Z-speed-gpu0 |
| **num_gpu=0 (100% CPU), quiet window** | **7.95–8.42 tok/s** | 20261130T191141Z-baseline-gpu0 |

**Ollama was silently offloading ~36% of the model to the GT 730** — a 2014 entry-level card the Ollama installer had set up drivers for. Every generated token waited on that card. Turning the offload off (num_gpu=0) made the same model, on the same box, **~3.9× faster** (2.1 → ~8.1 tok/s average). Thread count was nearly irrelevant while the GPU was in the loop.

Quality did not change: baseline-gpu0 scored the same **20/26** as baseline-default on the frozen v1 rubric (see 2026-11-30-baseline-scores.md; the blurb's wording differs slightly — CPU/GPU floating-point divergence — but scores identically).

## Exonerated suspects

- **CPU frequency / governor:** snapshots during runs show 3.9 GHz; the powersave governor ramps fine under load on this box.
- **Thread count:** 1 → 4 threads moved speed by ~7% while GPU offload was active.
- **Contention alone:** production load hurts (2.10 → 1.04 with offload on), but pure CPU under the same load (2.55) still beat offload on a quiet box.

## Lessons that generalise

1. On heterogeneous old hardware, **the default "use the GPU" behaviour can be a trap**: a GPU much weaker than the CPU turns offload into a bottleneck. Always check `ollama ps` PROCESSOR split before benchmarking anything.
2. **The manifest caught a mislabelled run** (speed-t4-perfgov never actually changed the governor — script bug; its own system snapshot proved it). Record the machine's state, not your intentions.

## Still open

- mlock / memory behaviour (swap was 1.6 GB used; page-fault theory untested — speed is no longer pathological, so this dropped in priority).
- A true performance-governor run (the first attempt was void, see TIMELINE correction).
- Phase 2: other models, same harness, num_gpu=0 as the lab standard on this box.
