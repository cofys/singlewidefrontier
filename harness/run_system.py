#!/usr/bin/env python3
"""Frontier Lab integrated system run: the winning stack, end to end, one sitting.

Stack under test (from Phases 2-3): qwen3.5:4b, thinking OFF, num_gpu=0,
calculator loop applied to the reasoning task only, everything else plain
single-shot. All six frozen v1 tasks run sequentially into ONE run folder
with ONE manifest — this is the honest version of the assembled 26/26 claim.

Usage: run_system.py --model qwen3.5:4b --out results/runs --label p4-system-qwen
"""
import argparse, hashlib, json, os, sys, time
from datetime import datetime, timezone

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from run_p3 import gen, safe_calc, CALC_INSTRUCTION, CALC_ROUND2
import re

import glob as _g


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--label", required=True)
    ap.add_argument("--prompts", default="prompts/v1")
    args = ap.parse_args()

    TASKS = sorted(os.path.basename(p)[:-4] for p in _g.glob(f"{args.prompts}/*.txt"))
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    run_id = f"{stamp}-{args.label}"
    run_dir = os.path.join(args.out, run_id)
    os.makedirs(os.path.join(run_dir, "outputs"), exist_ok=True)
    os.makedirs(os.path.join(run_dir, "raw"), exist_ok=True)
    opts = {"temperature": 0.0, "num_predict": 256, "num_ctx": 4096, "num_gpu": 0}
    manifest = {"run_id": run_id, "model": args.model, "experiment": "system",
                "stack": "think=false, num_gpu=0, calculator loop on 05-reasoning only",
                "started_utc": datetime.now(timezone.utc).isoformat(), "options": opts,
                "harness_sha256": hashlib.sha256(open(__file__, "rb").read()).hexdigest(),
                "results": []}

    def save_raw(name, obj):
        with open(os.path.join(run_dir, "raw", name), "w") as f:
            json.dump(obj, f, indent=2)

    def save_out(name, text):
        with open(os.path.join(run_dir, "outputs", name), "w") as f:
            f.write(text)

    for task in TASKS:
        prompt = open(f"{args.prompts}/{task}.txt").read()
        entry = {"task": task, "prompt_sha256": hashlib.sha256(prompt.encode()).hexdigest()}
        t0 = time.time()
        if task == "05-reasoning":
            r1 = gen(args.model, CALC_INSTRUCTION + prompt, opts, think=False)
            save_raw("05-round1.raw.json", r1)
            lines = []
            for e in re.findall(r"CALC:\s*(.+)", r1.get("response", "")):
                e = e.strip().strip("$` ")
                try:
                    lines.append(f"{e} = {safe_calc(e)}")
                except Exception as ex:
                    lines.append(f"{e} = ERROR ({ex})")
            entry["calc_lines"] = lines
            resp = gen(args.model, CALC_ROUND2.format(results="\n".join(lines) or "(none)", questions=prompt),
                       opts, think=False)
            save_raw("05-round2.raw.json", resp)
        else:
            resp = gen(args.model, prompt, opts, think=False)
            save_raw(f"{task}.raw.json", resp)
        save_out(f"{task}.txt", resp.get("response", ""))
        ec = resp.get("eval_count", 0)
        ed = resp.get("eval_duration", 0)
        entry["gen_tok_s"] = round(ec / (ed / 1e9), 2) if ed else None
        entry["elapsed_s"] = round(time.time() - t0, 1)
        manifest["results"].append(entry)
        print(f"{task}: {entry['gen_tok_s']} tok/s", flush=True)

    manifest["finished_utc"] = datetime.now(timezone.utc).isoformat()
    with open(os.path.join(run_dir, "manifest.json"), "w") as f:
        json.dump(manifest, f, indent=2)
    sums = []
    for root, _, files in os.walk(run_dir):
        for fn in sorted(files):
            p = os.path.join(root, fn)
            rel = os.path.relpath(p, run_dir)
            if rel != "SHA256SUMS":
                sums.append(f"{hashlib.sha256(open(p,'rb').read()).hexdigest()}  {rel}")
    with open(os.path.join(run_dir, "SHA256SUMS"), "w") as f:
        f.write("\n".join(sorted(sums)) + "\n")
    print(f"RUN COMPLETE: {run_dir}")


if __name__ == "__main__":
    main()
