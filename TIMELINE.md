
## 2026-11-30T18:29:06.645814+00:00
prev: GENESIS

Lab founded. Thesis: maximize effective intelligence on doublewide-class hardware (i3-7100, 8 GB, CPU-only). Project home created with README, PROVENANCE rules, frozen prompt set v1 (6 workload classes, SHA-256 sealed), and a stdlib-only harness that records raw Ollama responses + full system snapshots per run.

## 2026-11-30T18:29:06.697036+00:00
prev: f84c22365b91f69b34fe82de39182a12b0e4e593f2d77b30f9c8a66e770c2435

Doublewide probed live: i3-7100 (2c/4t, AVX2/FMA/F16C present), governor=powersave with CPU at 41% scaling (1.6 GHz of 3.9 GHz max) at idle, load ~0, RAM 7.2 GiB total / 6.0 GiB available, swap 1.6 GiB used of 4 GiB, disk 65 GB free. Ollama 0.40.19, llama3.2:3b Q4_K_M, model ID a80c4f17acd5, 2.0 GB. Governor + thread defaults are prime suspects for the anecdotal 2.3 tok/s.

## 2026-11-30T18:54:57.716431+00:00
prev: 23840d19727905687c0ee802b335b734e403ad289339888b49324eb687f5f5d2

Phase 1 baseline (harness run 20261130T182919Z-baseline-default, llama3.2:3b Q4_K_M, default settings): generation 2.11-2.23 tok/s on all six workload tasks — the anecdotal 2.3 tok/s is confirmed under controlled conditions. Quality scored 20/26 against the frozen rubric: perfect triage and code, strong blurb/extraction/summary, 0/3 on reasoning puzzles.

## 2026-11-30T18:54:57.771358+00:00
prev: 436093371b2d193d1addbc206b9b7002f469ef57b3b90e90b1cfa6830ebef6ef

Config sweep (speed prompt, 192 tokens): num_thread 1 = 1.96 tok/s, 2 = 2.10, 4 = 2.10, default = 2.10. Thread count changes almost nothing — the bottleneck is not CPU thread parallelism. CPU frequency snapshots show 3.9 GHz (not throttled). CORRECTION on run 20261130T184534Z-speed-t4-perfgov: its label is wrong — a heredoc expansion bug in the sweep script meant the governor was never actually set to performance; its own manifest correctly shows governor=powersave, which is how the error was caught. The manifest outranks the label. Sweep log timestamps after SWEEP START are likewise unreliable (same bug); run manifests are authoritative.

## 2026-11-30T18:54:57.822574+00:00
prev: ae057fe8814afdec8e091dc308975913bee57ea62a20b6a379e65bcfddd76478

DISCOVERY: ollama ps shows the model running 64% CPU / 36% GPU — Ollama silently offloaded about a third of the model to doublewide's GT 730 (a 2014 Kepler card, drivers pulled in by the Ollama installer). A weak GPU in the loop is the prime suspect for the flat ~2.1 tok/s: every token waits on the slowest device, and CPU thread changes cannot help. A/B test launched: default offload vs num_gpu=0 pure CPU, waiting for a quiet window (a Blender pipeline from Plow work is currently busy on the box; lab runs politely).

## 2026-11-30T19:14:08.706502+00:00
prev: 027fbe528dbb0bae40e9b1e346a32b5c56ffd3cdc799a84212a9076e4e822569

A/B RESULT (box busy with Blender both runs): default offload 1.04 tok/s vs num_gpu=0 2.55 tok/s. Pure CPU under production load beat the offload config on a quiet box. ollama ps confirms the mechanism: default run shows 64%/36% CPU/GPU, num_gpu=0 shows 100% CPU.

## 2026-11-30T19:14:08.753092+00:00
prev: b02bf834acc24d30d43f3cec2cbaea65d84819f4ae753df21903075d70733712

CORRECTED BASELINE (run 20261130T191141Z-baseline-gpu0, num_gpu=0, quiet window): generation 7.95-8.42 tok/s across all six v1 tasks — 3.9x the original 2.1 tok/s baseline, same model, same box, one setting changed. Quality re-scored 20/26, identical to the offload baseline. All 10 run folders to date pass sha256sum -c verification. Phase 1 config investigation closed: the GT 730 offload was the bottleneck. Lab standard on doublewide-class from here: num_gpu=0. Full write-up: results/2026-11-30-phase1-config-findings.md.

## 2026-12-01T01:52:31.049295+00:00
prev: ee2651141fb330dd43486f98d5cd2f0f5530d4337b0750f0395908abbba38234

Phase 2 launched. Shortlist verified on the web 2026-11-30 (convly Ollama list updated 2026-11-28, vdf/edgewisely SLM comparisons, benchlm rankings — notes/phase2-shortlist.md): qwen3.5:4b, qwen3.5:2b, gemma4:e4b, gemma4:e2b, phi4-mini, smollm3:3b, bonsai-2:4b (ternary wild card), ministral-3:3b, deepseek-r1:1.5b, qwen2.5-coder:3b. All run the frozen v1 set + speed prompt at num_gpu=0. Bar to beat: llama3.2:3b, 8.1 tok/s, 20/26.

## 2026-12-01T02:53:51.697371+00:00
prev: 4925d1172dff5454967e0ba703628ef2a021f2520374bd95e962b8d7bd130688

Phase 2 mid-course FINDING: the 2026 thinking models (qwen3.5 4b/2b, gemma4 e4b) burn the entire 256-token budget in their thinking channel and never emit an answer (done_reason=length, response empty, thinking 800-1000 chars and cut off). Nothing was lost — raw responses were always saved in full — but at grunt-work budgets these models score zero by silence. Harness updated mid-phase (hash changes are recorded per-run in manifests): outputs now save the thinking channel too, and a --think flag was added. Phase 2 continues as-is for the record; Phase 2b queued behind it re-runs the thinkers with think=false, and deepseek-r1:1.5b with a 1024-token budget since it cannot disable thinking.

## 2026-12-01T04:59:09.318723+00:00
prev: bcf05ec2011fa0b6e48d43f1e2d8efb74041ab4529c396a9d05bb24ad7c6a1be

Phase 2 complete: 10 candidates tested on the frozen v1 set. Best per model — qwen3.5:4b think-off 24/26 @5.3 tok/s; gemma4:e4b think-off 23/26 @7.7; gemma4:e2b think-off 22/26 @13.3 (fastest); ministral-3:3b 22/26; llama3.2:3b baseline 20/26. Thinking models at default 256-token cap scored zero by silence (budget burned in the thinking channel); think-off took the top 3 places. deepseek-r1:1.5b was the only perfect reasoning score (3/3) but returned empty summary+code even at 1024 tokens. Systematic weakness: 6 of 9 models swapped name/vendor in extraction. smollm3 unavailable (library + HF pulls failed); bonsai-2:4b silent and rejects think=false. All 34 run receipts verified sha256. Losers deleted from doublewide; kept llama3.2:3b, qwen3.5:4b, gemma4:e4b, gemma4:e2b, ministral-3:3b. Full table: results/2026-12-01-phase2-models.md

## 2026-12-01T05:12:50.310464+00:00
prev: 709cd641960a3300763b8b632ae9b7dbe560a0e6571c98f7c00a6108ac08d8e6

Phase 3 complete: calculator loop FIXES reasoning — qwen3.5:4b 1/3 -> 3/3 (expressions exactly right); gemma4:e2b 1/3 -> 2/3 (rambling ate Q3). Assembled best system (qwen think-off + calc, per-technique runs) = 26/26. Schema-constrained extraction: NO effect — gemma still swapped name/vendor despite field descriptions; qwen was already perfect. Self-consistency voting (5 samples): FAILS on both models — errors are systematic, the majority elects the same wrong answer; 5x cost, zero gain. All 6 phase-3 run receipts verified. Full write-up: results/2026-12-01-phase3-systems.md

## 2026-12-01T05:32:56.445081+00:00
prev: 9a0a50eab31c176daa8086c60c8fda22d8d1cd3b9b6d599409466cb50ce254c8

Phase 4 complete: INTEGRATED SYSTEM RUN = 26/26 in one sitting (run 20261201T051339Z-p4-system-qwen3.5_4b; qwen3.5:4b think-off + calc loop on reasoning; code verified by execution). Two-pass extraction FIXES the name/vendor swap: gemma4:e2b 3/5 -> 5/5, ministral 4/5 -> 5/5; pass-1 role identification was correct in both — the error lived only in mapping roles to the JSON 'name' field. gemma4:e4b twopass run lost to the recurring RemoteDisconnected flakiness (unneeded — it is 5/5 plain). Both systematic Phase 2 failure classes now have measured fixes. Write-up: results/2026-12-01-phase4-system.md

## 2026-12-01T05:33:51.342978+00:00
prev: 8fdb971b8a7dfe4cd6a91388a941e47b823d3374134f225f16d6ba3a4f7e72ff

Prompt set v2 frozen (8 tasks, max 42): harder variants of the six v1 classes (distractor numbers, ship-to trap, sarcasm triage, distinct-value code) plus two new classes — 07-longdoc (buried fact in ~3.1k tokens) and 08-instructions (exact-format following). EXPECTED.md rubric written and hashed BEFORE any v2 run.

## 2026-12-01T05:36:31.256503+00:00
prev: bc0131a0e602cd121803552d9f72ee7d8de8fd9282a8f1791fc8f754c00e6fad

Methodology ruling from Cofy: 'Don't baby it too much just to get high grades.' Adopted lab-wide: bare vs assisted scores always reported separately; config fixes (num_gpu=0, think-off) count as bare, per-task scaffolding (calc loop, two-pass) counts as assisted; tests are written to be failed. Phase 5b added: qwen3.5:4b BARE on v2 so the harder set has an unassisted champ score. Rule recorded in README.md.

## 2026-12-01T06:59:53.182291+00:00
prev: 516e73d3a3a4c1c9f7359a2d13af79850b3a032e24075e14cc829afd42efbab4

INCIDENT (honest record): the lab's Phase 2-5 model runs on doublewide caused four kernel OOM kills (2026-11-30 23:20, 23:30 EST; 2026-12-01 00:28, 01:15 EST) and a swap-thrash freeze of the entire production box (~23:00-01:51 EST) until Cofy physically power-cycled it. Root cause: oversized models for a 7.3 GB shared production box (gemma4:e4b 6.6 GB file, llama-server RSS seen 3.85-4.60 GB) run back-to-back with no memory budget. Two OpenFirm lane runs failed in the blast radius. Consequences: HARD STOP on all doublewide model runs until Cofy lifts it in the Frontier chat; when resumed — one model at a time, 4 GB file-size ceiling without explicit say-so, ~3.5 GB Ollama RSS budget; Sysadmin applied ollama.service MemoryMax=4G + MemorySwapMax=0 as a technical backstop. All in-flight Phase 5e runs were killed and verified stopped (no lab processes, no models loaded). Phase 5 v2 scoring stands partial: system run 33/42 assisted, llama bare 28/42; qwen-bare and gemma v2 runs incomplete due to the stop and the earlier longdoc context failures.

## 2026-12-01T07:06:52.759639+00:00
prev: ad625f4ade4dbce2a7bf340cc1b4a05ce87022c45871d7249b931b0570cf6e77

Charter change (founder-delegated, via Sysadmin): the lab bench moves to botnest — Pentium N3530, 3.3 GB RAM, Ollama capped at MemoryHigh=2 GB, MemoryMax=2.5 GB, no swap, OOMScoreAdjust +500, 300% CPU / one model / 2-min keep-alive (verified live: caps present, library empty, 817 GB disk free). Doublewide is production-only for the lab from here. The incident record stands in this timeline (previous entry). Botnest round 1 queued: llama3.2:1b, qwen2.5:1.5b, gemma3:1b, smollm2:1.7b on the v1 set, bare, num_ctx 2048.

## 2026-12-01T07:11:03.577500+00:00
prev: 84d813a54a35ba99de3c7820dc7432deb0222e17520a7ed2949c476d7bd8ad62

Correction to the charter entry above: the botnest envelope was re-measured and re-set by Sysadmin minutes later at Cofy's pushback ('1.5 is very little') — live envelope is MemoryHigh=2 GB, MemoryMax=2.5 GB (2684354560 bytes, verified), MemorySwapMax=0, OOMScoreAdjust=+500 (lab model is the designated victim in any crunch), CPUQuota=300%, one model, 2-min keep-alive. Planning figure ~2 GB usable. README updated to match.

## 2026-12-01T09:06:02.313443+00:00
prev: 6564dfca9a3ad4cc7f59b68cc3ea4ee60a5ce06ce99ecae925226608b037086d

Overnight note (04:05 EST): botnest access lost mid-round — the Tailscale SSH path fails at the proxy ('Connection closed by UNKNOWN port 65535') and the PC-hop sessions die with broken pipes after ~60s. Last confirmed botnest state (02:23 EST): phaseB1 had completed llama3.2:1b and qwen2.5:1.5b runs, gemma3:1b was running, phaseB2 (qwen3.5:2b + llama3.2:3b ceiling probes) chained behind it. Runs are detached and self-logging; no intervention is possible or needed — the systemd cap bounds any failure to the lab's own processes. Scoring resumes when access returns; nothing about the family services is implicated (botnest LAN port 22 answered a probe from the PC earlier in the night).

## 2026-12-01T15:42:53.118465+00:00
prev: f29a1b64690ef3d884849b5e784bbb452f0d536ec52c10cc252dac922679f56d

Botnest round 1 scored: llama3.2:1b 17/26 @2.9 tok/s; qwen2.5:1.5b 16/26 @2.0; gemma3:1b 16/26 @1.6 (all receipts verified). INCIDENT (Sysadmin post-mortem, owned jointly): round 1's back-to-back loads froze botnest by CPU/disk starvation — zero memory events, caps held, kernel log empty; the 02:42 EST smollm2 load is where the box stopped responding; Cofy power-cycled ~10:34 EST. Sysadmin rebuilt the fence (CPUQuota 150%, weights floor, idle IO); lab tempo rule adopted: one run at a time, load check before each run (wait if 1-min > 2), breather between loads, unresponsive box = that design is wrong for the bench, log and stop. smollm2 recorded as did-not-finish, not retried. Queued under tempo rules: qwen3.5:2b think-off, llama3.2:3b ctx1024 ceiling probe. Write-up: results/2026-12-01-botnest-round1.md

## 2026-12-01T22:10:28.765848+00:00
prev: e8b24693cbb049d074b90f40637917066e264d92bc3b64a86cdb25b760ac4a20

Ceiling probe result: llama3.2:3b (ctx 1024) on botnest FAILED TO START — llama-server did not finish loading within the harness's 3600s timeout (Ollama journal: 'timed out waiting for llama-server to start'); memory peaked 2.24 GB, inside the 2.5 GB cap, zero tasks completed, service never restarted. Not a memory failure — a load-time failure on the Pentium + spinning disk. Bench ceiling established: 2B class = frontier, 1-1.7B = proven. Also recorded: botnest DNS is down box-wide (registry.ollama.ai unresolvable via the Tailscale resolver; Sysadmin domain — the fix is theirs), worked around for this probe by relaying the content-addressed blobs from doublewide and verifying sha256. qwen3.5:2b remains queued behind the DNS fix (no local copy exists). 3B removed from the botnest library after the verdict.

## 2026-12-01T22:14:45.635242+00:00
prev: f0204ea5f315d963353e7d6c194b0c48a73cfed29884c90dfea644f1bd645856

Calc loop at 1B (botnest): llama3.2:1b reasoning stayed 1/3 with the calculator — the model set up wrong expressions on Q1/Q3 and then overrode the returned results (250 -> answered 280; -40 -> answered 60). New failure mode recorded: tool-deference scales with model size; the 4B system's scaffolding does not transfer down unchanged. Receipt verified. Write-up in results/2026-12-01-botnest-round1.md (Addendum 2).

## 2026-12-01T22:20:28.036456+00:00
prev: f8dd29496185f044ad8363b57937ffbec809e8d2c7a1e0511b2454810d23ba11

Two-pass extraction at 1B: gemma3:1b 3/5 bare -> 4/5 assisted. Pass 1 identified vendor and customer perfectly in plain words; pass 2 fixed vendor (was 'Unknown') but still mapped the vendor into 'name'. At 4B the same technique reached 5/5 — identification-to-structure transfer is partial at 1B. Receipt verified. Botnest bench state at close of day: proven tier 1-1.7B (llama3.2:1b best bare at 17/26), ceiling = 2B class (3B cannot start), qwen3.5:2b still queued behind botnest's DNS outage.
