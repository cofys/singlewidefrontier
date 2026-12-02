# Botnest bench — round 1: the 1–2B class (2026-12-01)

Bench: botnest (Pentium N3530, 3.3 GB RAM), Ollama under the Sysadmin caps. Frozen v1 set, bare, num_ctx 2048. Max 26.

| Model | Speed | Score /26 | Notes |
|---|---|---|---|
| llama3.2:1b | 2.9 tok/s | **17** | Blurb perfect 5/5. Extraction 4/5 (put the invoice number in `name`). Reasoning 1/3, code 1/3 (used banned sorted(), logic broken anyway) |
| qwen2.5:1.5b | 2.0 tok/s | 16 | Summary content strong (4 numbers) but 3 sentences. Reasoning 0/3 — answered the yes/no question with a number. Code: returned (a+b+c)/2 |
| gemma3:1b | 1.6 tok/s | 16 | Answered the blurb task with multiple options and follow-up questions. Vendor "Unknown". Reasoning 1/3 (nailed the tank problem, blew the route problem) |
| smollm2:1.7b | — | **did not finish** | Its load at 02:42 EST is the run the box stopped responding under (see incident note). Per the tempo rule: not retried. Recorded as a bench result: this load pattern is wrong for this bench |

Reference points: llama3.2:3b on doublewide scored 20/26 at 8.1 tok/s. The 1B sibling on a netbook-class Pentium scores 17/26 at 2.9 tok/s. The grunt classes (blurb, extraction, triage, summary) hold up at 1B; reasoning and code fall off the cliff, same shape as every tier so far.

## Incident note (also in TIMELINE)

Round 1's back-to-back loads starved botnest on CPU/disk (no memory event — the caps held; the kernel log is empty). The box froze in the same outward shape as doublewide and Cofy power-cycled it at ~10:34 EST. Sysadmin rebuilt the fence (CPUQuota 300%→150%, CPU/IO weights at floor, idle IO class) and the lab adopted the tempo rule: one run at a time, load-average check before each run (wait if 1-min load > 2), breather between loads, and a box that stops responding mid-run ends that line of experiments — logged, not retried.

## Still queued (tempo rules, when the box is quiet)

- qwen3.5:2b think-off (the 2026 2B — the real hope for this tier)
- llama3.2:3b at num_ctx 1024 (the ceiling probe: does a lean 3B live inside 2.5 GB?)

## Addendum — the ceiling probe (same day, 16:08–17:09 EST)

llama3.2:3b at num_ctx 1024 **does not run on botnest** — and the reason is not memory. The model was relayed from doublewide's library (botnest's DNS is down, so the registry is unreachable; the blobs are content-addressed and the main blob's sha256 verified after transfer). Under the caps it used 2.24 GB of the 2.5 GB ceiling — inside the fence — but llama-server never finished starting: Ollama's journal records "timed out waiting for llama-server to start" after the harness's one-hour request timeout expired, with zero tasks completed. On this chip and disk, a 3B load is a >1-hour event, which is the same as not running. **The bench's measured ceiling: 2B class is the frontier, 1–1.7B is the proven tier.** The 3B was removed from botnest's library; its record stands here.

## Addendum 2 — the calculator at 1B (same day)

llama3.2:1b with the calculator loop on reasoning: **1/3 — identical to its bare score**, but the failure mode is new. At 4B the model set up expressions and trusted the answers. At 1B it did neither reliably: Q1 it set up `6*40 + 10` (wrong problem), got 250 back, and answered 280 anyway. Q3 it set up `900/15 - 900/9`, got −40 back, and answered 60. Only the logic question improved (bare: already Yes; calc round confirmed it). **Lesson: a tool loop only helps a model that will defer to the tool — and deference itself scales with size.** The scaffolding that produced 26/26 at 4B is not free capability at 1B; the system has to be designed for the model's discipline level, not just its knowledge.

## Addendum 3 — two-pass extraction at 1B (same day)

gemma3:1b extraction, bare 3/5 → two-pass **4/5**. Pass 1 identified both parties perfectly in plain words ("VENDOR: Miller Parts Supply / CUSTOMER: J. Alvarez"), and pass 2 fixed the vendor field (bare answer was "Unknown") — but still put the vendor in `name`. At 4B this technique scored a full 5/5: the identification transferred into the JSON completely. At 1B it half-transfers — the field whose label matches the plain word ("vendor") gets fixed; the field whose meaning has to be inferred ("name" = the customer being billed) does not. Same family of limit as the calculator result: the knowledge is present, the follow-through into structure is what thins out at 1B.
