#!/bin/bash
# Re-render all 15 after the text cleanup. C1/C3/C4 end on the closing still, C2/C5 on footage.
B=/tmp/claude-0/s/088234394265/scratchpad/b14
LIST="${LIST:-c5:H1 c5:H2 c5:H3 c3:H1 c3:H2 c3:H3 c2:H1 c2:H2 c2:H3 c4:H1 c4:H2 c4:H3 c1:H1 c1:H2 c1:H3}"
for j in $LIST; do c=${j%%:*}; H=${j##*:}
  cd $B/$c || exit 1
  [ -f build/done_clean_$H ] && continue
  mkdir build/lock_clean_$H 2>/dev/null || continue
  rm -rf build/seg_$H build/pic_$H.mp4
  if [ $c = c2 ] || [ $c = c5 ]; then E="NO_ENDCARD=1 END_STILL=1.6"; else E="END_STILL=2.5"; fi
  env $E /usr/bin/python3 tools/build_picture.py $H > build/pic_$H.log 2>&1 || { echo "FAIL pic $c $H"; tail -3 build/pic_$H.log; rmdir build/lock_clean_$H; continue; }
  rm -rf build/seg_$H
  /usr/bin/python3 tools/finish.py $B/$c $H > build/finish_$H.log 2>&1 || { echo "FAIL finish $c $H"; tail -3 build/finish_$H.log; rmdir build/lock_clean_$H; continue; }
  /usr/bin/python3 tools/qa_final.py $B/$c $H > build/qa_$H.log 2>&1
  rm -f build/final_$H.mp4 build/pic_$H.mp4 build/p2_$H-0.log*
  echo "DONE $c $H | $(tail -1 build/finish_$H.log) | $(tail -1 build/qa_$H.log)" | tee build/done_clean_$H
  rmdir build/lock_clean_$H
done
