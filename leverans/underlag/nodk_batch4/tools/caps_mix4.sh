#!/bin/bash
cd /tmp/claude-0/s/088234394265/scratchpad/nodk4
for k in "$@"; do
  case $k in 11_*|12_*|13_*) Y=0.652;; *) Y=0.749;; esac
  for l in no da; do
    WD=work/$l/$k
    /usr/bin/python3 tools/make_captions_$l.py $WD/words_global.json --video sv/$k.mp4 --out-dir $WD --y $Y --lang $l > $WD/captions.log 2>&1 || echo "CAPFAIL $l $k"
    D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 sv/$k.mp4)
    echo "$l $k $(/usr/bin/python3 tools/mix_no.py $WD/vo.wav sv/$k.mp4 music/${k}_aligned.wav $D $WD/mix.wav 2>/dev/null | tail -1)"
  done
done
