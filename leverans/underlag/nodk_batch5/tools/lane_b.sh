#!/bin/bash
cd /tmp/claude-0/s/088234394265/scratchpad/nodk5
for k in 14_b8c4 13_b8c3 12_b8c2 11_b8c1 15_b8c5; do
  n=$((10#${k:0:2}))
  until [ -f lama/ready$n ]; do sleep 30; done
  bash tools/process_b8.sh $k | grep -v PROCESSDONE
done
echo LANEBDONE
