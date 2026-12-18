#!/bin/bash
cd /tmp/claude-0/s/088234394265/scratchpad/nodk5
for k in "$@"; do
  nice -n 5 /usr/bin/python3 tools/render5.py $k both > clean/$k.log 2>&1 && touch clean/$k.done
  for l in no da; do /usr/bin/python3 tools/verify4.py $k $l 2>&1 | grep -v distutils | head -6; done
done
echo RENDERDONE
