#!/bin/bash
# Rebuild C1, C3, C4 H1-H3 so they end on the closing still (2.5 s) instead of 1.6 s of footage.
B=/tmp/claude-0/s/088234394265/scratchpad/b14
for c in c3 c4 c1; do for H in H1 H2 H3; do
  cd $B/$c || exit 1
  [ -f build/done_end_$H ] && { echo "SKIP $c $H"; continue; }
  rm -rf build/seg_$H build/pic_$H.mp4
  END_STILL=2.5 /usr/bin/python3 tools/build_picture.py $H > build/pic_$H.log 2>&1 || { echo "FAIL pic $c $H"; tail -5 build/pic_$H.log; exit 1; }
  rm -rf build/seg_$H
  /usr/bin/python3 tools/finish.py $B/$c $H > build/finish_$H.log 2>&1 || { echo "FAIL finish $c $H"; tail -5 build/finish_$H.log; exit 1; }
  /usr/bin/python3 tools/qa_final.py $B/$c $H > build/qa_$H.log 2>&1
  rm -f build/final_$H.mp4 build/pic_$H.mp4 build/p2_$H-0.log*
  echo "DONE $c $H | $(tail -1 build/finish_$H.log) | $(tail -1 build/qa_$H.log)" | tee build/done_end_$H
done; done
