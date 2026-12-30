#!/bin/bash
# run16.sh CONCEPT H... : bild -> undertexter/ljud/kodning -> kontroll; hoppar över hookar med build/done16_H
B=/tmp/claude-0/s/088234394265/scratchpad/b16p; C=$1; shift; cd "$B/${C:?}" || exit 1
for H in "$@"; do
  [ -f build/done16_"${H:?}" ] && { echo "SKIP $C $H"; continue; }
  /usr/bin/python3 $B/tools16/pic16.py $B/$C $H > build/pic16_$H.log 2>&1 || { echo "FEL bild $C $H"; tail -5 build/pic16_$H.log; exit 1; }
  /usr/bin/python3 $B/tools16/finish16.py $B/$C $H > build/finish16_$H.log 2>&1 || { echo "FEL slut $C $H"; tail -5 build/finish16_$H.log; exit 1; }
  rm -f build/pic_"${H:?}".mp4 build/mix_"${H:?}".m4a
  echo "KLAR $C $H | $(tail -1 build/pic16_$H.log) | $(tail -1 build/finish16_$H.log)" | tee build/done16_$H
done
