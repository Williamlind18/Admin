#!/bin/bash
# wait for the c4 chain, then redo finish+qa for c4 H1 and H2 (their captions were made before fix_caps used the width)
cd /tmp/claude-0/s/088234394265/scratchpad/b15
for i in $(seq 1 150); do [ "$(grep -c DONE c4/build/run_all.log 2>/dev/null)" -ge 3 ] && break; sleep 30; done
cd c4
for H in H1 H2; do
  /usr/bin/python3 tools/finish.py $PWD $H > build/finish_$H.log 2>&1 && /usr/bin/python3 tools/qa_final.py $PWD $H > build/qa_$H.log 2>&1
  rm -f build/final_$H.mp4
  echo "REFINISH c4 $H | $(tail -1 build/finish_$H.log) | $(tail -1 build/qa_$H.log) | $(grep -o '\\fs[0-9]*}' build/cap_$H/captions.ass | sort -u | head -1)"
done
