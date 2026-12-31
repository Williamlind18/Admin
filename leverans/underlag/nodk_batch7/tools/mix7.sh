#!/bin/bash
W=/tmp/claude-0/s/088234394265/scratchpad/nodk7; cd $W
: > mix.log
for l in no da; do for k in C1H1 C1H2 C1H3 C2H1 C2H2 C2H3 C3H1 C3H2 C3H3 C4H1 C4H2 C4H3 C5H1 C5H2 CP; do
  d=$(ffprobe -v error -show_entries format=duration -of csv=p=0 sv/$k.mp4 </dev/null)
  echo "$l $k $(/usr/bin/python3 tools/mix_no.py work/$l/$k/vo.wav sv/$k.mp4 music/${k}_aligned.wav $d mix/${l}_$k.wav --fade-out 0.6 </dev/null 2>&1 | tail -1)" >> mix.log
  rm -f mix/${l}_${k}_raw.wav
done; done
echo ALLDONE >> mix.log
