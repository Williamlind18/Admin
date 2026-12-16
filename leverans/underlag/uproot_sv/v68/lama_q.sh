#!/bin/bash
# lama_q.sh: run LaMa on video68 in chunks of 420 frames, two workers, skipping finished chunks
S=/tmp/claude-0/s/088234394265/scratchpad/v68; T=/tmp/claude-0/s/088234394265/scratchpad/v68/tools
M=/tmp/claude-0/s/088234394265/scratchpad/lama_model/big-lama.pt
cd "$S" || exit 1; mkdir -p lama
run() { for c in "$@"; do a=$((c*420)); b=$(((c+1)*420)); [ $b -gt 2028 ] && b=2028
  [ -s lama/c$c.mp4 ] && grep -q DONE lama/c$c.log 2>/dev/null && continue
  LAMA_THREADS=2 /usr/bin/python3 $T/lama_fast.py src/video68.mp4 masks_v68.json lama/c$c.tmp.mp4 --model $M --start $a --end $b --scale 0.5 > lama/c$c.log 2>&1 && mv lama/c$c.tmp.mp4 lama/c$c.mp4 && echo DONE >> lama/c$c.log; done; }
run 0 2 4 & run 1 3 & wait
echo ALLDONE > lama/all.done
