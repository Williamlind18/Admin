#!/bin/bash
# final plan + voice track for every batch 7 ad that passes the gate (gate lines to gates.txt)
W=/tmp/claude-0/s/088234394265/scratchpad/nodk7; cd $W
: > gates.txt
for l in no da; do for k in C1H1 C1H2 C1H3 C2H1 C2H2 C2H3 C3H1 C3H2 C3H3 C4H1 C4H2 C4H3 C5H1 C5H2 CP; do
  [ "$k" != CP ] && /usr/bin/python3 tools/prep7.py $l $k > /dev/null
  /usr/bin/python3 tools/voice.py $l $k --gmin 0.10 --tmax 1.08 --quiet --build > work/$l/$k/voice.log 2>&1
  head -1 work/$l/$k/voice.log >> gates.txt
done; done
echo ALLDONE >> gates.txt
