#!/bin/bash
# remaining Swedish openings (lama7c stopped after C1H1: the loop's stdin was eaten by the tools); 2 at a time
W=/tmp/claude-0/s/088234394265/scratchpad/nodk7; cd $W
MODEL=/tmp/claude-0/s/088234394265/scratchpad/lama_model/big-lama.pt
one() { key=$1; read k f n band fps < <(grep "^$key " open_jobs.txt)
  o=clean/open/$key.mp4; [ -f $o ] && return
  srt=${f%.mp4}.srt
  [ -f masks/open_$key.json ] || { /usr/bin/python3 tools/capmask7.py $f masks/open_$key.raw.json 0 $n $band </dev/null && /usr/bin/python3 tools/srtclip.py masks/open_$key.raw.json $srt $fps masks/open_$key.json </dev/null; }
  LAMA_THREADS=2 /usr/bin/python3 tools/lama_fast.py $f masks/open_$key.json $o.tmp.mp4 --model $MODEL --start 0 --end $n --scale 0.5 </dev/null > /dev/null 2>&1 && mv $o.tmp.mp4 $o
  echo "open $key" >> lama_f.log; }
export -f one; export W MODEL
printf "%s\n" C1H2 C1H3 C2H1 C2H2 C2H3 C5H1 C5H2 C3H1 C3H2 C3H3 | xargs -P 2 -I{} bash -c 'one {}'
echo ALLDONE >> lama_f.log
