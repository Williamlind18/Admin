#!/bin/bash
# NO/DA C2 and C5 parent chunks from the text-free sources (tf/tf_C2 = textfri_37, tf/tf_C5 = textfri_b5-C5)
W=/tmp/claude-0/s/088234394265/scratchpad/nodk7; cd $W
grep -E ' C[25] ' lama_jobs_b.txt | sort -k2,2 -k1,1r | while read l c a b; do
  o=clean/${l}_$c/c$(printf %06d $a).mp4; [ -f $o ] && continue
  /usr/bin/python3 tools/pastetf.py $l $c $a $b </dev/null 2>&1 | grep -E "^(no|da) |Error|Traceback" >> pastetf.log
done
echo ALLDONE >> pastetf.log
