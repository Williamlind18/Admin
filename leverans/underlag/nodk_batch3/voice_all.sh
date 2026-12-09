#!/bin/bash
# build voices for all keys that have no vo.wav yet (resumable)
cd /tmp/claude-0/s/088234394265/scratchpad/nodk
for l in no da; do for k in 04_video29 05_mr9tvattstuga 06_video34 07_video36 08_mr10video37 09_vslenzymer 10_video45 11_video40 12_mr10teknikern 13_b6c1h1 14_b6c1h2 15_b6c1h3; do
  [ -s work/$l/$k/words_global.json ] && [ -s work/$l/$k/vo.wav ] && continue
  [ -s takes/${l}_${k}_G01.mp3 ] || [ -s takes/${l}_13_15_G01.mp3 ] || continue
  extra=""; [ $l = da ] && extra="--tmin 0.93 --g0 0.25"
  /usr/bin/python3 tools/voice_r.py $l $k $extra 2>&1 | grep -E "WARN|ok=|voice built|failed|Error" 
done; done
echo VOICE_ALL_DONE
