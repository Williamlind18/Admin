#!/bin/bash
# win_audio.sh LANG KEY -> finish_audio with the winner's bed and caption height; b4 C2 hook captions at the top (Swedish 0-9.6 s)
W=/tmp/claude-0/s/088234394265/scratchpad/launch; cd $W; export PATH=/tmp/claude-0/s/088234394265/scratchpad/bin:$PATH
L=$1; K=$2
case $K in B4C2) Y=0.714;; B5C2) Y=0.652;; B51C3) Y=0.645;; B5C5) Y=0.75;; esac
sed -i 's#/usr/bin/python3#python3#g' tools/finish_audio.sh
bash tools/finish_audio.sh $L $K music/$K.mp3 $Y
if [ $K = B4C2 ]; then
python3 - "$W/work/$L/$K/captions.ass" <<'PY'
import re, sys
p = sys.argv[1]; out = []
for line in open(p, encoding="utf-8"):
    if line.startswith("Dialogue:"):
        st = line.split(",")[1]; h, m, s = st.split(":"); t = int(h) * 3600 + int(m) * 60 + float(s)
        if t < 9.6: line = re.sub(r"\\pos\((\d+),(\d+)\)", lambda mm: f"\\pos({mm.group(1)},490)", line)
    out.append(line)
open(p, "w", encoding="utf-8").writelines(out)
PY
fi
