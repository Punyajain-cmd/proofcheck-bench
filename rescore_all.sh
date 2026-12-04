#!/bin/bash
# Re-scores every saved prediction file; outputs baselines/score_<name>.json
set -e
cd "$(dirname "$0")"
for p in preds/*.jsonl; do n=$(basename "$p" .jsonl); python3 score.py --items items.jsonl --preds "$p" --out "baselines/score_$n.json" > /dev/null; echo "scored $n"; done
