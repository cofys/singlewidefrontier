#!/usr/bin/env python3
"""Append a hash-chained entry to TIMELINE.md. Usage: log_timeline.py "text"
Each entry stores the SHA-256 of the previous entry's block, so any later
edit to history breaks the chain. Genesis entry has prev = GENESIS."""
import hashlib, sys
from datetime import datetime, timezone
from pathlib import Path

p = Path(__file__).resolve().parent.parent / "TIMELINE.md"
text = " ".join(sys.argv[1:]).strip()
if not text:
    sys.exit("usage: log_timeline.py <entry text>")
existing = p.read_text() if p.exists() else "# Frontier Lab — Timeline\n\nAppend-only. Each entry chains to the previous entry's SHA-256.\n"
prev_hash = "GENESIS"
if "## " in existing:
    last_block = existing.rstrip().split("\n## ")[-1]
    prev_hash = hashlib.sha256(("## " + last_block).encode()).hexdigest()
now = datetime.now(timezone.utc).isoformat()
entry = f"\n## {now}\nprev: {prev_hash}\n\n{text}\n"
with open(p, "a") as f:
    f.write(entry)
block = entry.strip()
print(f"logged at {now}")
print(f"entry_sha256: {hashlib.sha256(block.encode()).hexdigest()}")
