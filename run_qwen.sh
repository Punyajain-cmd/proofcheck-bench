#!/bin/bash
# waits until >=4 GB RAM is available (box is shared), then runs the resumable baseline as first OOM victim
cd /workspace/evals-research/proofcheck_bench_v1
for i in $(seq 1 360); do
  av=$(awk '/MemAvailable/{print int($2/1024)}' /proc/meminfo)
  [ "$av" -ge 4000 ] && break
  sleep 10
done
echo "starting with MemAvailable=${av}MB at $(date)" 
echo 1000 > /proc/self/oom_score_adj
exec nice -n 10 python3 run_baseline_qwen.py
