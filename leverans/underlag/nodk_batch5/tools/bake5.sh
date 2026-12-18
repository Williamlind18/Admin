#!/bin/bash
# usage: bake5.sh KEY   (b8 ads) LaMa clean video + overlays -> clean/KEY_{no,da}.mp4, touches clean/KEY.done
cd /tmp/claude-0/s/088234394265/scratchpad/nodk5
for k in "$@"; do
  n=$((10#${k:0:2})); G=g$n
  [ -s lama/clean$n.mp4 ] || { echo "NO LAMA $k"; continue; }
  ok=1
  for l in no da; do
    a=$(cat $G/bake_$l.args 2>/dev/null)
    nice -n 5 /usr/bin/python3 tools/overlay_bake.py lama/clean$n.mp4 clean/${k}_$l.mp4 $a > clean/${k}_bake_$l.log 2>&1 || { ok=0; echo "BAKEFAIL $l $k"; }
  done
  [ $ok = 1 ] && touch clean/$k.done && echo "BAKED $k"
done
