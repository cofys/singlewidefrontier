#!/usr/bin/env python3
"""Frontier Lab Phase 3 harness: systems techniques on top of a frozen model.

Experiments (each saves every raw Ollama response + a manifest, like run_bench):
  schema   -- extraction prompt (v1 02) with a JSON-schema `format` constraint
              whose property descriptions name who is who.
  calc     -- reasoning prompt (v1 05) with a calculator loop: the model emits
              CALC: <arithmetic> lines, the harness evaluates them exactly and
              hands the results back for the final answers.
  vote     -- reasoning prompt (v1 05) sampled N times at temperature 0.8;
              per-question majority vote becomes the run output.

Usage:
  run_p3.py --model qwen3.5:4b --experiment schema|calc|vote --out results/runs \
            --label p3-... [--samples 5]
"""
import argparse, ast, hashlib, json, os, re, sys, time, urllib.request
from datetime import datetime, timezone

OLLAMA = "http://localhost:11434/api/generate"

SCHEMA = {
    "type": "object",
    "properties": {
        "name": {"type": "string", "description": "The individual person who owes the money (the customer billed on the invoice)"},
        "date": {"type": "string", "description": "The invoice date"},
        "total_due": {"type": "string", "description": "The total amount due, exactly as shown"},
        "vendor": {"type": "string", "description": "The company that issued the invoice (the business being paid)"},
        "due_status": {"type": "string", "description": "The due status shown on the invoice"},
    },
    "required": ["name", "date", "total_due", "vendor", "due_status"],
}

CALC_INSTRUCTION = """You have a calculator. For each question below, first write the arithmetic you need as lines in exactly this form:
CALC: <expression>
Write one CALC line per calculation, nothing else. Do not answer the questions yet.

"""

CALC_ROUND2 = """The calculator results are:
{results}
Now answer the original questions briefly, numbered, using those results. Questions were:
{questions}"""


def gen(model, prompt, options, fmt=None, think=None):
    payload = {"model": model, "prompt": prompt, "stream": False, "options": options}
    if fmt is not None:
        payload["format"] = fmt
    if think is not None:
        payload["think"] = think
    req = urllib.request.Request(OLLAMA, data=json.dumps(payload).encode(),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=3600) as r:
        return json.loads(r.read().decode())


def safe_calc(expr):
    """Evaluate pure arithmetic only (+ - * / // % ** parentheses, numbers)."""
    tree = ast.parse(expr, mode="eval")
    allowed = (ast.Expression, ast.BinOp, ast.UnaryOp, ast.Add, ast.Sub, ast.Mult,
               ast.Div, ast.FloorDiv, ast.Mod, ast.Pow, ast.USub, ast.UAdd,
               ast.Constant, ast.Load)
    for node in ast.walk(tree):
        if not isinstance(node, allowed) or (isinstance(node, ast.Constant)
                                            and not isinstance(node.value, (int, float))):
            raise ValueError(f"disallowed: {ast.dump(node)}")
    return eval(compile(tree, "<calc>", "eval"), {"__builtins__": {}}, {})


def parse_answers(text):
    """Pull the 3 answers out of a numbered reasoning response."""
    out = []
    for line in text.splitlines():
        m = re.match(r"\s*(\d)\s*[.):]\s*(.+)", line)
        if m and int(m.group(1)) == len(out) + 1:
            out.append(m.group(2).strip().strip("*$ ").replace("\\", ""))
    return out[:3]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True)
    ap.add_argument("--experiment", required=True, choices=["schema", "calc", "vote", "twopass"])
    ap.add_argument("--out", required=True)
    ap.add_argument("--label", required=True)
    ap.add_argument("--samples", type=int, default=5)
    ap.add_argument("--temperature", type=float, default=0.0)
    args = ap.parse_args()

    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    run_id = f"{stamp}-{args.label}"
    run_dir = os.path.join(args.out, run_id)
    os.makedirs(os.path.join(run_dir, "outputs"), exist_ok=True)
    os.makedirs(os.path.join(run_dir, "raw"), exist_ok=True)
    base_opts = {"temperature": args.temperature, "num_predict": 256, "num_ctx": 4096, "num_gpu": 0}

    def save_raw(name, obj):
        with open(os.path.join(run_dir, "raw", name), "w") as f:
            json.dump(obj, f, indent=2)

    def save_out(name, text):
        with open(os.path.join(run_dir, "outputs", name), "w") as f:
            f.write(text)

    manifest = {"run_id": run_id, "model": args.model, "experiment": args.experiment,
                "started_utc": datetime.now(timezone.utc).isoformat(),
                "options": base_opts, "harness_sha256": hashlib.sha256(open(__file__, "rb").read()).hexdigest()}

    if args.experiment == "schema":
        prompt = open("prompts/v1/02-extraction.txt").read()
        manifest["prompt_sha256"] = hashlib.sha256(prompt.encode()).hexdigest()
        manifest["schema"] = SCHEMA
        t = time.time()
        resp = gen(args.model, prompt, base_opts, fmt=SCHEMA, think=False)
        save_raw("02-extraction.raw.json", resp)
        save_out("02-extraction.txt", resp.get("response", ""))
        manifest["elapsed_s"] = round(time.time() - t, 1)

    elif args.experiment == "calc":
        questions = open("prompts/v1/05-reasoning.txt").read()
        manifest["prompt_sha256"] = hashlib.sha256(questions.encode()).hexdigest()
        r1 = gen(args.model, CALC_INSTRUCTION + questions, base_opts, think=False)
        save_raw("05-round1.raw.json", r1)
        exprs = re.findall(r"CALC:\s*(.+)", r1.get("response", ""))
        results, lines = {}, []
        for e in exprs:
            e = e.strip().strip("$` ")
            try:
                v = safe_calc(e)
                results[e] = v
                lines.append(f"{e} = {v}")
            except Exception as ex:
                lines.append(f"{e} = ERROR ({ex})")
        manifest["calc_expressions"] = results
        r2 = gen(args.model, CALC_ROUND2.format(results="\n".join(lines) or "(none)", questions=questions),
                 base_opts, think=False)
        save_raw("05-round2.raw.json", r2)
        save_out("05-reasoning.txt", r2.get("response", ""))

    elif args.experiment == "twopass":
        invoice_prompt = open("prompts/v1/02-extraction.txt").read()
        manifest["prompt_sha256"] = hashlib.sha256(invoice_prompt.encode()).hexdigest()
        invoice = invoice_prompt.split("Document:", 1)[1].strip() if "Document:" in invoice_prompt else invoice_prompt
        p1 = ("Read this invoice. Who issued it (the vendor, the business being paid)? "
              "Who is being billed (the customer who owes the money)? "
              "Answer in exactly this form:\nVENDOR: <name>\nCUSTOMER: <name>\n\nInvoice text:\n" + invoice)
        r1 = gen(args.model, p1, base_opts, think=False)
        save_raw("02-pass1.raw.json", r1)
        save_out("02-pass1.txt", r1.get("response", ""))
        p2 = (invoice_prompt + "\n\nFor reference, your own earlier identification was:\n"
              + r1.get("response", "").strip()
              + "\nIn the JSON, the field \"name\" is the CUSTOMER (the one who owes), and \"vendor\" is the VENDOR.")
        r2 = gen(args.model, p2, base_opts, think=False)
        save_raw("02-pass2.raw.json", r2)
        save_out("02-extraction.txt", r2.get("response", ""))

    elif args.experiment == "vote":
        prompt = open("prompts/v1/05-reasoning.txt").read()
        manifest["prompt_sha256"] = hashlib.sha256(prompt.encode()).hexdigest()
        opts = dict(base_opts, temperature=0.8)
        manifest["options"] = opts
        manifest["samples"] = args.samples
        ballots = []
        for i in range(args.samples):
            resp = gen(args.model, prompt, opts, think=False)
            save_raw(f"05-sample{i+1}.raw.json", resp)
            save_out(f"05-sample{i+1}.txt", resp.get("response", ""))
            ballots.append(parse_answers(resp.get("response", "")))
        voted = []
        for q in range(3):
            cands = [b[q] for b in ballots if len(b) > q]
            if not cands:
                voted.append("(no answer)")
                continue
            def key(s):
                nums = re.findall(r"-?\d+(?:\.\d+)?", s)
                return nums[0] if nums else s.strip().lower()
            from collections import Counter
            winner = Counter(key(c) for c in cands).most_common(1)[0][0]
            rep = next(c for c in cands if key(c) == winner)
            voted.append(rep)
        save_out("05-reasoning.txt", "\n".join(f"{i+1}. {v}" for i, v in enumerate(voted)))
        manifest["ballots"] = ballots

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
