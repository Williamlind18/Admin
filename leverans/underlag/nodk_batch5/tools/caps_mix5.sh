#!/bin/bash
cd /tmp/claude-0/s/088234394265/scratchpad/nodk5
for k in "$@"; do
  case $k in 01_*) Y=0.749;; 0[234]_*) Y=0.645;; 0[567]_*) Y=0.711;; 0[89]_*|10_*) Y=0.652;; *) Y=$(cat work/capy_$k 2>/dev/null || echo 0.75);; esac
  for l in no da; do
    WD=work/$l/$k
    /usr/bin/python3 tools/make_captions_$l.py $WD/words_global.json --video sv/$k.mp4 --out-dir $WD --y $Y --lang $l > $WD/captions.log 2>&1 || echo "CAPFAIL $l $k"
    case $k in 0[567]_*) /usr/bin/python3 tools/hooktop5.py $k $l 0.255 2>&1 | grep -v distutils;; esac
    case $k in 12_*) /usr/bin/python3 tools/pill_captions.py $WD/captions.ass $WD/captions.ass lama/m12pill.json 30 830 31 2>&1 | grep -v distutils | tail -1;;
               15_*) /usr/bin/python3 tools/pill_captions.py $WD/captions.ass $WD/captions.ass lama/m15pill.json 30 850 31 2>&1 | grep -v distutils | tail -1;; esac
    [ -f work/capz_$k ] && /usr/bin/python3 tools/capzone5.py $k $l $(cat work/capz_$k)
    D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 sv/$k.mp4)
    echo "$l $k $(/usr/bin/python3 tools/mix_no.py $WD/vo.wav sv/$k.mp4 music/${k}_aligned.wav $D $WD/mix.wav 2>/dev/null | tail -1)"
  done
done
