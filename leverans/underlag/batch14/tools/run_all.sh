#!/bin/bash
# run_all.sh CONCEPT_DIR H... : picture -> finish -> QA -> cleanup, per hook; skips hooks with build/done_H
D=$1; shift; cd "${D:?}" || exit 1
for H in "$@"; do
  [ -f build/done_"${H:?}" ] && { echo "SKIP $(basename "$D") $H"; continue; }
  if [ ! -s build/pic_$H.mp4 ] || ! grep -q tempo build/pic_$H.log 2>/dev/null; then
    rm -rf build/seg_"${H:?}"
    NO_ENDCARD=1 END_STILL=1.6 /usr/bin/python3 tools/build_picture.py $H > build/pic_$H.log 2>&1 || { echo "FAIL pic $H"; tail -5 build/pic_$H.log; exit 1; }
  fi
  rm -rf build/seg_"${H:?}"
  /usr/bin/python3 tools/finish.py "$D" $H > build/finish_$H.log 2>&1 || { echo "FAIL finish $H"; tail -5 build/finish_$H.log; exit 1; }
  /usr/bin/python3 tools/qa_final.py "$D" $H > build/qa_$H.log 2>&1
  rm -f build/final_"${H:?}".mp4
  echo "DONE $(basename "$D") $H | $(tail -1 build/finish_$H.log) | $(tail -1 build/qa_$H.log)" | tee build/done_$H
done
