#!/usr/bin/env python3
"""Frontier Lab benchmark runner — stdlib only, runs on the test box.

For every run it records, in the run folder:
  manifest.json  — who/what/when: UTC+local timestamps, host snapshot (CPU,
                   governor, freq, load, RAM, swap), ollama version, model
                   digest + quantization, harness + prompt-set hashes,
                   exact generation options.
  raw/<prompt>.json — the full Ollama /api/generate response (its own
                   eval_count / eval_duration are the speed receipt).
  outputs/<prompt>.txt — the model's text, verbatim.
Nothing is summarised away; summaries are derived files added later.

Usage:
  run_bench.py --model llama3.2:3b --prompts ../prompts/v1 \
               --out ../results/runs --label baseline \
               [--num-thread 4] [--num-predict 256] [--repeat 1]
"""
import argparse, hashlib, json, os, platform, socket, subprocess, sys, time
import urllib.request
from datetime import datetime, timezone

def sh(cmd):
    try:
        return subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=15).stdout.strip()
    except Exception as e:
        return f"<error: {e}>"

def sha256_file(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()

def snapshot():
    return {
        "hostname": socket.gethostname(),
        "uname": platform.uname()._asdict(),
        "cpu_model": sh("grep -m1 'model name' /proc/cpuinfo | cut -d: -f2"),
        "governor": sh("cat /sys/devices/system/cpu/cpu0/cpufreq/scaling_governor 2>/dev/null"),
        "cpu_cur_freq_khz": sh("cat /sys/devices/system/cpu/cpu0/cpufreq/scaling_cur_freq 2>/dev/null"),
        "cpu_max_freq_khz": sh("cat /sys/devices/system/cpu/cpu0/cpufreq/scaling_max_freq 2>/dev/null"),
        "loadavg": sh("cat /proc/loadavg"),
        "meminfo": sh("egrep 'MemTotal|MemAvailable|SwapTotal|SwapFree' /proc/meminfo"),
        "ollama_version": sh("ollama --version 2>/dev/null"),
        "ollama_list": sh("ollama list 2>/dev/null"),
        "disk_free": sh("df -h / | tail -1"),
    }

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True)
    ap.add_argument("--prompts", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--label", default="run")
    ap.add_argument("--num-thread", type=int, default=None)
    ap.add_argument("--num-gpu", type=int, default=None)
    ap.add_argument("--use-mlock", action="store_true")
    ap.add_argument("--think", choices=["true", "false"], default=None,
                    help="Ollama think flag for reasoning models; unset = model default")
    ap.add_argument("--num-ctx", type=int, default=2048)
    ap.add_argument("--num-predict", type=int, default=256)
    ap.add_argument("--temperature", type=float, default=0.0)
    ap.add_argument("--repeat", type=int, default=1)
    a = ap.parse_args()

    prompt_files = sorted(f for f in os.listdir(a.prompts) if f.endswith(".txt"))
    prompt_hashes = {f: sha256_file(os.path.join(a.prompts, f)) for f in prompt_files}
    harness_hash = sha256_file(os.path.abspath(__file__))

    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    run_id = f"{stamp}-{a.label}"
    run_dir = os.path.join(a.out, run_id)
    os.makedirs(os.path.join(run_dir, "raw"), exist_ok=True)
    os.makedirs(os.path.join(run_dir, "outputs"), exist_ok=True)

    manifest = {
        "run_id": run_id,
        "started_utc": datetime.now(timezone.utc).isoformat(),
        "model": a.model,
        "label": a.label,
        "options": {"num_thread": a.num_thread, "num_gpu": a.num_gpu,
                    "use_mlock": a.use_mlock, "think": a.think, "num_ctx": a.num_ctx,
                    "num_predict": a.num_predict, "temperature": a.temperature,
                    "repeat": a.repeat},
        "prompt_set_dir": a.prompts,
        "prompt_sha256": prompt_hashes,
        "harness_sha256": harness_hash,
        "system_before": snapshot(),
        "results": [],
    }

    for pf in prompt_files:
        prompt_text = open(os.path.join(a.prompts, pf)).read()
        for rep in range(a.repeat):
            body = {"model": a.model, "prompt": prompt_text, "stream": False,
                    "options": {"num_ctx": a.num_ctx, "num_predict": a.num_predict,
                                "temperature": a.temperature}}
            if a.think is not None:
                body["think"] = (a.think == "true")
            if a.num_thread is not None:
                body["options"]["num_thread"] = a.num_thread
            if a.num_gpu is not None:
                body["options"]["num_gpu"] = a.num_gpu
            if a.use_mlock:
                body["options"]["use_mlock"] = True
            req = urllib.request.Request("http://127.0.0.1:11434/api/generate",
                                         data=json.dumps(body).encode(),
                                         headers={"Content-Type": "application/json"})
            t0 = time.time()
            with urllib.request.urlopen(req, timeout=3600) as r:
                resp = json.loads(r.read())
            wall = time.time() - t0
            stem = pf[:-4] + (f".r{rep+1}" if a.repeat > 1 else "")
            with open(os.path.join(run_dir, "raw", stem + ".json"), "w") as f:
                json.dump(resp, f, indent=2)
            with open(os.path.join(run_dir, "outputs", stem + ".txt"), "w") as f:
                f.write(resp.get("response", ""))
            if resp.get("thinking"):
                with open(os.path.join(run_dir, "outputs", stem + ".thinking.txt"), "w") as f:
                    f.write(resp["thinking"])
            ev_c, ev_d = resp.get("eval_count", 0), resp.get("eval_duration", 1)
            pe_c, pe_d = resp.get("prompt_eval_count", 0), resp.get("prompt_eval_duration", 1)
            manifest["results"].append({
                "prompt": pf, "repeat": rep + 1, "wall_s": round(wall, 3),
                "eval_count": ev_c, "gen_tok_s": round(ev_c / (ev_d / 1e9), 3) if ev_d else None,
                "prompt_eval_count": pe_c,
                "prompt_tok_s": round(pe_c / (pe_d / 1e9), 3) if pe_d else None,
                "total_duration_s": round(resp.get("total_duration", 0) / 1e9, 3),
                "load_duration_s": round(resp.get("load_duration", 0) / 1e9, 3),
            })
            print(f"{stem}: gen {manifest['results'][-1]['gen_tok_s']} tok/s, wall {wall:.1f}s", flush=True)

    manifest["finished_utc"] = datetime.now(timezone.utc).isoformat()
    manifest["system_after"] = snapshot()
    with open(os.path.join(run_dir, "manifest.json"), "w") as f:
        json.dump(manifest, f, indent=2)
    # Hash every file in the run folder into a receipt anyone can re-verify.
    lines = []
    for root, _, files in os.walk(run_dir):
        for fn in sorted(files):
            p = os.path.join(root, fn)
            lines.append(f"{sha256_file(p)}  {os.path.relpath(p, run_dir)}")
    with open(os.path.join(run_dir, "SHA256SUMS"), "w") as f:
        f.write("\n".join(lines) + "\n")
    print(f"RUN COMPLETE: {run_dir}")

if __name__ == "__main__":
    main()
