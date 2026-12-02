#!/bin/bash
cd ~/frontier-lab
exec > ~/frontier-lab/quiet_baseline.log 2>&1
echo "QUIET-BASELINE START $(date -u --iso-8601=seconds)"
QUIET=0
for i in $(seq 1 40); do
  if ! pgrep -x blender >/dev/null && python3 -c "import sys; sys.exit(0 if float(open('/proc/loadavg').read().split()[0]) < 1.0 else 1)"; then QUIET=1; echo "quiet window at try $i: $(cat /proc/loadavg)"; break; fi
  sleep 30
done
[ "$QUIET" = "0" ] && echo "WARNING: no fully quiet window in 20 min, running anyway: $(cat /proc/loadavg)"
nice -n 10 python3 harness/run_bench.py --model llama3.2:3b --prompts prompts/v1 --out results/runs --label baseline-gpu0 --num-predict 256 --num-gpu 0
nice -n 10 python3 harness/run_bench.py --model llama3.2:3b --prompts prompts/speed --out results/runs --label speed-gpu0-t4 --num-predict 192 --num-gpu 0 --num-thread 4
ollama ps
echo "QUIET-BASELINE DONE $(date -u --iso-8601=seconds)"
