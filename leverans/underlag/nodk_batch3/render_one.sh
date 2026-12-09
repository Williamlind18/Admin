#!/bin/bash
# usage: render_one.sh LANG KEY CNUM CLEAN.mp4 [--ov=png:t0:t1 ...]
cd /tmp/claude-0/s/088234394265/scratchpad/nodk
l=$1; k=$2; c=$3; clean=$4; shift 4
if [ $l = no ]; then name="Nordvask NO batch 3 - C$c"; else name="Nordvask DK batch 3 - C$c"; fi
/usr/bin/python3 tools/render_no.py "$clean" work/$l/$k/mix.wav work/$l/$k/captions.ass "out/$l/$name.mp4" "$@" --prev-dir out/$l --prev-name "$name" && cp work/$l/$k/subtitles.srt "out/$l/$name.srt" && echo "RENDERED $l $k"
