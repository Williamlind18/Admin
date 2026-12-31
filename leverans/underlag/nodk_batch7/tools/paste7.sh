#!/bin/bash
# DA parent chunks from the cleaned NO chunks (pastechunk.py) as soon as each NO chunk exists; lama7b skips existing outputs
W=/tmp/claude-0/s/088234394265/scratchpad/nodk7; cd $W
while true; do
  left=0
  while read l c a b; do
    [ "$l" = da ] && { [ "$c" = C1 ] || [ "$c" = C3 ]; } || continue   # C2/C5 (29.97 fps / text-free source) go through pastetf.py
    o=clean/da_$c/c$(printf %06d $a).mp4; [ -f $o ] && continue
    [ -f $o.tmp.mp4 ] && continue          # lama7b got there first
    left=1; mkdir -p clean/da_$c
    [ -f clean/no_$c/c$(printf %06d $a).mp4 ] || continue
    /usr/bin/python3 tools/pastechunk.py $c $a $b </dev/null >> paste.log 2>&1 || echo "FAIL $c $a" >> paste.log
  done < <(cat lama_jobs_b.txt lama_jobs_c3.txt)
  [ $left = 0 ] && break
  sleep 30
done
echo ALLDONE >> paste.log
