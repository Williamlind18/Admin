#!/bin/bash
# usage: do6.sh KEY CNUM BASE.mp4 "OVARGS with {L}" "CAPARGS" "RENDERARGS" "MIXARGS" [langs]
# captions (captions6.py), mix (mix_no.py) and render (render_no.py) for NO and DA.
cd /tmp/claude-0/s/088234394265/scratchpad/nodk6
k=$1; c=$2; base=$3; ov=$4; capa=$5; rend=$6; mixa=$7; langs=${8:-"no da"}
D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 sv/$k.mp4)
for l in $langs; do
  if [ $l = no ]; then name="Nordvask NO batch 6 - C$c"; else name="Nordvask DK batch 6 - C$c"; fi
  [ "$capa" = "skip" ] || /usr/bin/python3 tools/captions6.py $l $k $capa 2>&1 | grep -v distutils
  bed=music/${k}_aligned.wav; [ -f $bed ] || bed=none
  echo "$l $k mix $(/usr/bin/python3 tools/mix_no.py work/$l/$k/vo.wav sv/$k.mp4 $bed $D work/$l/$k/mix.wav $mixa 2>/dev/null | tail -1)"
  o=${ov//\{L\}/$l}
  b=${base//\{L\}/$l}; nice -n 5 /usr/bin/python3 tools/render_no.py $b work/$l/$k/mix.wav work/$l/$k/captions.ass "out/$l/$name.mp4" $o $rend \
     --prev-dir out/$l --prev-name "$name" 2>&1 | grep -v distutils | head -3
  cp work/$l/$k/subtitles.srt "out/$l/$name.srt"
done
