#!/bin/bash
# video42 (Vmake-krediterna tog slut): LaMa direkt på källan, efter att kön med de fyra Vmake-filmerna är klar
cd /tmp/claude-0/s/088234394265/scratchpad/vm
while kill -0 25632 2>/dev/null; do sleep 20; done
[ -s video42_fix.mp4 ] || { LAMA_THREADS=1 nice -n 15 /usr/bin/python3 /tmp/claude-0/s/088234394265/scratchpad/b15/tools/lama_fast_l.py video42.mp4 video42_fixmasks.json video42_fix_tmp.mp4 --model /tmp/claude-0/s/088234394265/scratchpad/lama_model/big-lama.pt --crf 16 > video42_fix.log 2>&1 && mv video42_fix_tmp.mp4 video42_fix.mp4; }
echo "$(date +%H:%M) video42 rensad: $(tail -1 video42_fix.log)" >> fix.log
