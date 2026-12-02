#!/usr/bin/env python3
"""Verify TIMELINE.md's hash chain. Exit 0 = chain intact."""
import hashlib, re, sys
from pathlib import Path

p = Path(__file__).resolve().parent.parent / "TIMELINE.md"
content = p.read_text()
blocks = re.split(r"\n(?=## )", content)
entries = [b for b in blocks if b.startswith("## ")]
prev = None
for i, b in enumerate(entries):
    m = re.search(r"^prev: (\S+)$", b, re.M)
    if not m:
        print(f"entry {i}: MISSING prev line"); sys.exit(1)
    claimed = m.group(1)
    if prev is None:
        if claimed != "GENESIS":
            print(f"entry {i}: first entry does not start at GENESIS"); sys.exit(1)
    elif claimed != hashlib.sha256(prev.encode()).hexdigest():
        print(f"entry {i}: CHAIN BROKEN — prev hash does not match previous entry"); sys.exit(1)
    prev = b.rstrip()
print(f"OK — {len(entries)} entries, chain intact")
