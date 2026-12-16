#!/bin/bash
# lama_q.sh: LaMa on video74 frames 0-6610 in chunks of 700, two workers, skipping finished chunks
S=/tmp/claude-0/s/088234394265/scratchpad/v74; T=$S/tools
M=/tmp/claude-0/s/088234394265/scratchpad/lama_model/big-lama.pt
cd "$S" || exit 1; mkdir -p lama
run() { for c in "$@"; do a=$((c*700)); b=$(((c+1)*700)); [ $b -gt 6611 ] && b=6611
  [ -s lama/c$c.mp4 ] && grep -q DONE lama/c$c.log 2>/dev/null && continue
  LAMA_THREADS=2 /usr/bin/python3 $T/lama_fast.py src/video74.mp4 masks_v74.json lama/c$c.tmp.mp4 --model $M --start $a --end $b --scale 0.5 > lama/c$c.log 2>&1 && mv lama/c$c.tmp.mp4 lama/c$c.mp4 && echo DONE >> lama/c$c.log; done; }
run 0 2 4 6 8 & run 1 3 5 7 9 & wait
echo ALLDONE > lama/all.done
