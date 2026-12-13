#!/bin/bash
# usage: final4.sh KEY...   renders NO and DA finals + previews from clean/KEY_LANG.mp4, mix, captions
cd /tmp/claude-0/s/088234394265/scratchpad/nodk4
for k in "$@"; do
  c=$((10#${k:0:2}))
  for l in no da; do
    [ -s clean/${k}_$l.mp4 ] && [ -f clean/$k.done ] || { echo "SKIP $l $k (no clean)"; continue; }
    if [ $l = no ]; then name="Nordvask NO batch 4 - C$c"; else name="Nordvask DK batch 4 - C$c"; fi
    ov=""
    case $k in 11_*|13_*) ov="--ov=ovl/fe_$l.png:162.633:165.533";; 12_*) ov="--ov=ovl/fe_$l.png:162.833:165.733";; esac
    nice -n 5 /usr/bin/python3 tools/render_no.py clean/${k}_$l.mp4 work/$l/$k/mix.wav work/$l/$k/captions.ass "out/$l/$name.mp4" $ov \
      --prev-dir out/$l --prev-name "$name" > out/$l/$k.render.log 2>&1 && cp work/$l/$k/subtitles.srt "out/$l/$name.srt" && echo "RENDERED $l $k $(head -1 out/$l/$k.render.log | awk '{print $(NF-3), $(NF-2)}')" || echo "FAIL $l $k"
  done
done
