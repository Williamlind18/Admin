#!/bin/bash
cd /tmp/claude-0/s/088234394265/scratchpad/nodk
declare -A Y=([04_video29]=0.639 [05_mr9tvattstuga]=0.766 [06_video34]=0.669 [07_video36]=0.758 [08_mr10video37]=0.708 [09_vslenzymer]=0.651 [10_video45]=0.6255 [11_video40]=0.651 [12_mr10teknikern]=0.749 [13_b6c1h1]=0.749 [14_b6c1h2]=0.749 [15_b6c1h3]=0.749)
declare -A BED=([04_video29]=music/04_video29_aligned.wav [05_mr9tvattstuga]=music/05_mr9tvattstuga_aligned.wav [06_video34]=music/07_video36_aligned.wav [07_video36]=music/07_video36_aligned.wav [08_mr10video37]=music/08_mr10video37_aligned.wav [09_vslenzymer]=music/09_vslenzymer_aligned.wav [10_video45]=music/10_video45_aligned.wav [11_video40]=music/11_video40_aligned.wav [12_mr10teknikern]=music/12_mr10teknikern_aligned.wav [13_b6c1h1]=music/13_b6c1h1_aligned.wav [14_b6c1h2]=music/14_b6c1h2_aligned.wav [15_b6c1h3]=music/15_b6c1h3_aligned.wav)
declare -A LVL=([08_mr10video37]=1 [05_mr9tvattstuga]=1 [06_video34]=1 [10_video45]=1)
for k in "$@"; do for l in no da; do
  W=work/$l/$k
  /usr/bin/python3 tools/make_captions_$l.py $W/words_global.json --video sv/$k.mp4 --out-dir $W --y ${Y[$k]} --lang $l > $W/captions.log 2>&1 || echo "CAPFAIL $l $k"
  D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 sv/$k.mp4)
  extra=""; [ -n "${LVL[$k]}" ] && extra="--level sv/$k.txt"
  echo "$l $k $(/usr/bin/python3 tools/mix_no.py $W/vo.wav sv/$k.mp4 ${BED[$k]} $D $W/mix.wav $extra 2>/dev/null | tail -1)"
done; done
