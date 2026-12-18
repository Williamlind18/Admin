#!/bin/bash
# Lane A: after the LaMa queue, re-clean the frames whose caption mask grew (temporal dilation) and mark each ad ready.
cd /tmp/claude-0/s/088234394265/scratchpad/nodk5
until grep -q QUEUEDONE lama/queue3.log; do sleep 30; done
touch lama/ready15
for n in 14 13 12 11; do
  k=$(ls sv | grep "^${n}_" | grep mp4 | sed 's/.mp4//')
  LAMA_SMOOTH=2.5 LAMA_THREADS=3 nice -n 8 /usr/bin/python3 tools/lama_fast5.py lama/clean$n.mp4 lama/d$n.json lama/clean${n}r.mp4 --model ../lama_model/big-lama.pt --crf 16 > lama/rep$n.log 2>&1 \
    && mv -f lama/clean${n}r.mp4 lama/clean$n.mp4 && touch lama/ready$n && echo "REPAIRED $n"
done
echo REPAIRDONE
