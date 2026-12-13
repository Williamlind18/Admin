#!/bin/bash
# waits for each clean render (.done), checks it for wrong frames (diff > 15), renders NO/DA finals and previews
cd /tmp/claude-0/s/088234394265/scratchpad/nodk4
for k in 04_b6c3h1 05_b6c3h2 06_b6c4h2 07_b6c4h3 08_b6c5h1 09_b6c5h2 10_b6c5h3; do
  n=$((10#${k:0:2}))
  [ -s "out/da/Nordvask DK batch 4 - C$n.mp4" ] && [ -s "out/no/Nordvask NO batch 4 - C$n.mp4" ] && continue
  while [ ! -f clean/$k.done ]; do sleep 30; done
  v=$(nice -n 10 /usr/bin/python3 tools/verify4.py $k no 2>&1)
  big=$(echo "$v" | awk '/max/ {split($0,a,"max "); if (a[2]+0 > 15) c++} END {print c+0}')
  echo "$(echo "$v" | head -1) | ranges over 15: $big"
  if [ "$big" -gt 0 ]; then echo "VERIFY FAIL $k"; echo "$v" | awk '/max/ {split($0,a,"max "); if (a[2]+0 > 15) print}' | head -5; continue; fi
  tools/final4.sh $k
  tools/prev4.sh $n 2>&1 | grep -v distutils
  rm -f clean/${k}_no.mp4 clean/${k}_da.mp4
done
echo FINALS_DONE
