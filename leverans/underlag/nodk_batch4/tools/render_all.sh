#!/bin/bash
cd /tmp/claude-0/s/088234394265/scratchpad/nodk4
ls sv/*.mp4 | xargs -n1 basename | sed 's/.mp4//' | while read k; do
  [ -s clean/${k}_no.mp4 ] && [ -s clean/${k}_da.mp4 ] && [ -f clean/${k}.done ] && continue
  echo $k
done | xargs -P 2 -I{} sh -c '/usr/bin/python3 tools/render4.py {} both > clean/{}.log 2>&1 && touch clean/{}.done; tail -1 clean/{}.log'
echo RENDER_ALL_DONE
