#!/bin/bash
# render queue for NO/DK batch 7 b10 ads: waits for each ad's cleaned opening and cleaned parent body, joins finished LaMa
# chunks into clean/L_C_body.mp4 (stream copy), composes the ad, runs QA. Resumable; log in render.log.
W=/tmp/claude-0/s/088234394265/scratchpad/nodk7; cd $W
join_body() {  # L C -> clean/L_C_body.mp4 from chunk files once every chunk of that body is done
  local L=$1 C=$2 o=clean/${1}_${2}_body.mp4
  [ -f $o ] && return 0
  local list=clean/${L}_${C}.concat; : > $list
  while read l c a b; do
    [ "$l" = "$L" ] && [ "$c" = "$C" ] || continue
    f=clean/${L}_${C}/c$(printf %06d $a).mp4
    [ -f $f ] || return 1
    echo "file '$W/$f'" >> $list
  done < <(cat lama_jobs_b.txt lama_jobs_c3.txt)
  ffmpeg -nostdin -v error -y -f concat -safe 0 -i $list -c copy $o.tmp.mp4 && mv $o.tmp.mp4 $o && rm -f $list
  [ $L = da ] && rm -rf clean/da_${C}     # the NO chunks stay until the DA paste is done (removed by hand)
  echo "joined $L $C $(ffprobe -v error -count_packets -select_streams v:0 -show_entries stream=nb_read_packets -of csv=p=0 $o </dev/null) frames" >> render.log
}
KEYS="C3H1 C3H2 C3H3 C4H1 C4H2 C4H3 C5H1 C5H2 C1H1 C1H2 C1H3 C2H1 C2H2 C2H3"
while true; do
  left=0
  for K in $KEYS; do for L in no da; do
    C=${K:0:2}; out=out/$L/$K.mp4
    [ -f $out ] && continue
    left=1
    [ -f clean/open/$K.mp4 ] || continue
    join_body $L $C || continue
    nice -n 5 /usr/bin/python3 tools/compose7.py $L $K </dev/null >> render.log 2>&1 || { echo "FAIL $L $K" >> render.log; continue; }
    /usr/bin/python3 tools/qa7.py $L $K </dev/null >> render.log 2>&1
  done; done
  [ $left = 0 ] && break
  sleep 60
done
echo ALLDONE >> render.log
