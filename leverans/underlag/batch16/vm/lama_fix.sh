#!/bin/bash
# LaMa på resterna efter Vmake (tunna streck och tomma plattor), en film i taget med låg prioritet
cd /tmp/claude-0/s/088234394265/scratchpad/vm
for n in video38 video65 video26 video24; do
  [ -s ${n}_fix.mp4 ] && continue
  LAMA_THREADS=1 nice -n 15 /usr/bin/python3 /tmp/claude-0/s/088234394265/scratchpad/b15/tools/lama_fast_l.py ${n}_vm.mp4 ${n}_fixmasks.json ${n}_fix_tmp.mp4 --model /tmp/claude-0/s/088234394265/scratchpad/lama_model/big-lama.pt --crf 16 > ${n}_fix.log 2>&1 && mv ${n}_fix_tmp.mp4 ${n}_fix.mp4
  echo "$(date +%H:%M) $n lagad: $(tail -1 ${n}_fix.log)" >> fix.log
done
echo "ALLA LAGADE $(date +%H:%M)" >> fix.log
