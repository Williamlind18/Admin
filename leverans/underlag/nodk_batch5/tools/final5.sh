#!/bin/bash
# usage: final5.sh KEY...   NO and DA finals + previews from clean/KEY_LANG.mp4, mix and captions (overlays: ovl/KEY_LANG.args)
cd /tmp/claude-0/s/088234394265/scratchpad/nodk5
for k in "$@"; do
  c=$((10#${k:0:2}))
  for l in no da; do
    [ -s clean/${k}_$l.mp4 ] && [ -f clean/$k.done ] || { echo "SKIP $l $k (no clean)"; continue; }
    if [ $l = no ]; then name="Nordvask NO batch 5 - C$c"; else name="Nordvask DK batch 5 - C$c"; fi
    ov=$(cat ovl/${k}_$l.args 2>/dev/null)
    nice -n 5 /usr/bin/python3 tools/render_no.py clean/${k}_$l.mp4 work/$l/$k/mix.wav work/$l/$k/captions.ass "out/$l/$name.mp4" $ov \
      --prev-dir out/$l --prev-name "$name" > out/$l/$k.render.log 2>&1 && cp work/$l/$k/subtitles.srt "out/$l/$name.srt" && echo "RENDERED $l $k $(head -1 out/$l/$k.render.log | awk '{print $(NF-3), $(NF-2)}')" || echo "FAIL $l $k"
  done
done
