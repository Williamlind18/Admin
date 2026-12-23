#!/bin/bash
# Resumable LaMa queue over the winners: 300-frame chunks, claimed with mkdir, written as .tmp then renamed.
cd /tmp/claude-0/s/088234394265/scratchpad/b14/win
T=/home/user/Admin/leverans/underlag/textfri_vinnare
JOBS="${JOBS:-b1-C3:8684 b3-C3:7880 b5-C2:6300 b5.1-C3:6915 b5-C5:1581}"
for job in $JOBS; do w=${job%%:*}; n=${job##*:}
  [ -s m_$w.json ] || continue
  for ((s=0; s<n; s+=300)); do
    c=ch/${w}_$(printf %06d $s).mp4
    [ -f "$c" ] && continue
    mkdir ch/${w}_$s.lock 2>/dev/null || continue
    e=$((s+300)); [ $e -gt $n ] && e=$n
    LAMA_THREADS=1 /usr/bin/python3 ../tools/lama_fast_l.py $T/textfri_$w.mp4 m_$w.json ch/tmp_${w}_$s.mp4 --model /tmp/claude-0/s/088234394265/scratchpad/lama_model/big-lama.pt --start $s --end $e >> ch/$w.log 2>&1 && mv ch/tmp_${w}_$s.mp4 $c
    rmdir ch/${w}_$s.lock
  done
done
