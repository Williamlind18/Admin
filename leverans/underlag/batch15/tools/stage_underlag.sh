#!/bin/bash
# copies the small production files of batch 15 into leverans/underlag/batch15 (no video)
set -e
S=/tmp/claude-0/s/088234394265/scratchpad/b15; D=/home/user/Admin/leverans/underlag/batch15
mkdir -p $D/tools $D/cuts
cp $S/tools/*.py $S/tools/*.sh $D/tools/
cp $S/cuts/*.txt $D/cuts/
cp $S/prompts.txt $S/dark_runs.json $S/src_dur.json $D/
for c in c1 c2 c3 c4 c5; do
  mkdir -p $D/$c/takes $D/$c/gfx $D/$c/edl
  cp $S/$c/plan.txt $S/$c/sources.json $S/$c/finish.json $S/$c/capfix.json $S/$c/seq.json $S/$c/takes.json $S/$c/edl_src.txt $D/$c/
  cp $S/$c/edl_H*.txt $D/$c/edl/
  cp $S/$c/takes/* $D/$c/takes/
  cp $S/$c/gfx/*.png $D/$c/gfx/
  sed -i "s#/tmp/claude-0/s/088234394265/scratchpad/b15/#<b15>/#g" $D/$c/sources.json $D/$c/finish.json
done
du -sh $D
