#!/bin/bash
cd /tmp/claude-0/s/088234394265/scratchpad/nodk4
for l in no da; do for k in 01_b6c2h1 02_b6c2h2 03_b6c2h3 04_b6c3h1 05_b6c3h2 06_b6c4h2 07_b6c4h3 08_b6c5h1 09_b6c5h2 10_b6c5h3 11_b7c1h1 12_b7c1h2 13_b7c1h3 14_b7c2h1 15_b7c2h2; do
  [ -s work/$l/$k/vo.wav ] && [ -s work/$l/$k/words_global.json ] && continue
  extra=""; [ $l = da ] && extra="--tmin 0.93 --g0 0.25"
  /usr/bin/python3 tools/voice4.py $l $k $extra 2>&1 | grep -E "WARN|ok=|failed|Error"
done; done
echo VOICE_ALL_DONE
