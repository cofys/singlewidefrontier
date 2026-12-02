# How we prove what happened

This project will be shared publicly and eventually open-sourced. A result
nobody can check is just a claim, so every step is built to be re-verified
by a stranger.

## The rules

1. **Raw first.** The harness saves Ollama's full raw response for every
   generation. Speed numbers come from Ollama's own `eval_count` /
   `eval_duration` fields in that raw file — not from our stopwatch, not
   from memory.
2. **Everything hashed.** Every run folder carries a `manifest.json`
   (model, exact options, system snapshot before/after, SHA-256 of every
   prompt and of the harness itself) and a `SHA256SUMS` over the whole
   folder. Change one byte anywhere and the hashes stop matching.
3. **Frozen prompts.** The prompt set lives in `prompts/vN/` with its own
   `SHA256SUMS`. A changed prompt is a new version folder, never an edit.
   Scores are never edited after the fact — a rescore is a new dated file.
4. **Hash-chained timeline.** `TIMELINE.md` is append-only. Every entry
   includes the SHA-256 of the previous entry, so deleting or rewriting
   history breaks the chain visibly. The chain is verified by
   `harness/verify_timeline.py`.
5. **Git on top.** The whole lab is a git repo; commits give a second,
   independent ordering of events. When the repo goes public, the git
   history + hash chain + run receipts are the audit trail.
6. **Honest labels.** Anecdotes are labelled anecdotes (see
   `results/2026-11-30-baseline-ground-truth.md`). Only harness runs count
   as measurements. Failures and slow results get recorded the same as
   wins — a timeline with only wins in it is marketing, not research.

## What a stranger needs to reproduce a run

The run's manifest (model digest, options, prompt hashes), the prompt set
at that version, the harness at that hash, and hardware in the stated
class. Everything else — governor, load, RAM, swap, Ollama version — is in
the manifest's system snapshots.
