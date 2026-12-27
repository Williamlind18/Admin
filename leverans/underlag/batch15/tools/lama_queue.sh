#!/bin/bash
# Resumable LaMa queue: chunks of 300 frames; a worker claims a chunk with mkdir, writes .tmp then renames.
cd /tmp/claude-0/s/088234394265/scratchpad/b14/src
JOBS="video61:1040 video39:3266 video52:8400"
for job in $JOBS; do v=${job%%:*}; n=${job##*:}
  for ((s=0; s<n; s+=300)); do
    c=lama/ch/${v}_$(printf %06d $s).mp4
    [ -f "$c" ] && continue
    mkdir lama/ch/${v}_$s.lock 2>/dev/null || continue
    e=$((s+300)); [ $e -gt $n ] && e=$n
    LAMA_THREADS=1 nice -n 5 /usr/bin/python3 /tmp/claude-0/s/088234394265/scratchpad/b14/tools/lama_fast_l.py $v.mp4 m_$v.json lama/ch/tmp_${v}_$s.mp4 --model /tmp/claude-0/s/088234394265/scratchpad/lama_model/big-lama.pt --start $s --end $e >> lama/ch/${v}.log 2>&1       && mv lama/ch/tmp_${v}_$s.mp4 $c
    rmdir lama/ch/${v}_$s.lock
  done
done
