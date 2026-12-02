#!/bin/bash
# A/B test: default GPU offload vs num_gpu=0 (pure CPU).
# Waits for a quiet window (no blender process, load < 1.5) so production
# work on doublewide is neither starved nor polluting the measurement.
cd ~/frontier-lab
exec > ~/frontier-lab/ab_gpu.log 2>&1
echo "AB START $(date -u --iso-8601=seconds)"
for i in $(seq 1 30); do
  if ! pgrep -x blender >/dev/null && python3 -c "import sys; sys.exit(0 if float(open('/proc/loadavg').read().split()[0]) < 1.5 else 1)"; then
    echo "quiet window found at try $i: $(cat /proc/loadavg)"
    break
  fi
  sleep 20
done
pgrep -x blender >/dev/null && echo "WARNING: blender still running, proceeding anyway after wait budget"
nice -n 10 python3 harness/run_bench.py --model llama3.2:3b --prompts prompts/speed --out results/runs --label speed-gpu-default --num-predict 128 --num-thread 4
ollama ps
nice -n 10 python3 harness/run_bench.py --model llama3.2:3b --prompts prompts/speed --out results/runs --label speed-gpu0 --num-predict 128 --num-thread 4 --num-gpu 0
ollama ps
echo "AB DONE $(date -u --iso-8601=seconds)"
