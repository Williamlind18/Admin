#!/bin/bash
# Hook-only LaMa for 14/15 (their bodies = 13's clean, spliced at 13-frame 243 = scene cut).
# usage: hook_clean.sh KEY NFRAMES   -> clean/KEY_hook.mp4 (frames 0..NFRAMES-1)
cd /tmp/claude-0/s/088234394265/scratchpad/nodk
k=$1; n=$2; h=${k}_hookpart
ffmpeg -nostdin -v error -y -i sv/$k.mp4 -frames:v $((n+30)) -c:v libx264 -crf 8 -preset fast -an sv/$h.mp4
cp sv/$k.srt sv/$h.srt
/usr/bin/python3 tools/capmasks.py sv/$h.mp4 masks/$h.json 0.70 0.80 outline
/usr/bin/python3 tools/srtmasks.py $h masks/$h.json masks/$h.final.json 0.70 0.80
LAMA_THREADS=1 /usr/bin/python3 tools/lama_fast.py sv/$k.mp4 masks/$h.final.json clean/${k}_hook.tmp.mp4 --model /tmp/claude-0/s/088234394265/scratchpad/lama_model/big-lama.pt --crf 14 --start 0 --end $n && mv clean/${k}_hook.tmp.mp4 clean/${k}_hook.mp4 && echo "HOOKCLEAN $k"
