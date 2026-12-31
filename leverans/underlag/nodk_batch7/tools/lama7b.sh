#!/bin/bash
# masks + chunked LaMa for the C3/C4 parent bodies (NO, DA); resumable
W=/tmp/claude-0/s/088234394265/scratchpad/nodk7; cd $W
SK=/home/user/Admin/.claude/skills/ad-video-localizer/scripts
MODEL=/tmp/claude-0/s/088234394265/scratchpad/lama_model/big-lama.pt
for L in no da; do
  [ -f masks/${L}_C1.json ] || { /usr/bin/python3 tools/capmask7.py par/${L}_C1.mp4 masks/${L}_C1.raw.json 198 8493 0.60:0.71 && /usr/bin/python3 tools/srtclip.py masks/${L}_C1.raw.json par/${L}_C1.srt 30 masks/${L}_C1.json; }
  [ -f masks/${L}_C2.json ] || { /usr/bin/python3 tools/capmask7.py par/${L}_C2.mp4 masks/${L}_C2.raw.json 270 6825 0.66:0.77 && /usr/bin/python3 tools/srtclip.py masks/${L}_C2.raw.json par/${L}_C2.srt 29.97 masks/${L}_C2.json; }
  [ -f masks/${L}_C5.json ] || { /usr/bin/python3 tools/capmask7.py par/${L}_C5.mp4 masks/${L}_C5.raw.json 117 1581 0.70:0.80 && /usr/bin/python3 tools/srtclip.py masks/${L}_C5.raw.json par/${L}_C5.srt 30 masks/${L}_C5.json; }
done
JOBS=$W/lama_jobs_b.txt; : > $JOBS
for L in no da; do for K in C1:198:8493 C2:270:6825 C5:117:1581; do IFS=: read k s e <<< "$K"
  mkdir -p clean/${L}_$k
  for ((a=s; a<e; a+=450)); do b=$((a+450)); [ $b -gt $e ] && b=$e; echo "$L $k $a $b" >> $JOBS; done
done; done
run() { L=$1; k=$2; a=$3; b=$4; o=$W/clean/${L}_$k/c$(printf %06d $a).mp4
  [ -f $o ] && return; LAMA_THREADS=2 /usr/bin/python3 $W/tools/lama_fast.py $W/par/${L}_$k.mp4 $W/masks/${L}_$k.json $o.tmp.mp4 --model $MODEL --start $a --end $b --scale 0.5 > /dev/null 2>&1 && mv $o.tmp.mp4 $o; echo "done $L $k $a" >> $W/lama_b.log; }
export -f run; export W SK MODEL
cat $JOBS | xargs -P 2 -L 1 bash -c 'run $0 $1 $2 $3'
echo ALLDONE >> $W/lama_b.log
