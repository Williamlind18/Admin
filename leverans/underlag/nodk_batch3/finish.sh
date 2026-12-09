#!/bin/bash
# usage: finish.sh KEY CNUM [langs...]   clean/KEY_clean.mp4 -> overlays (ovargs/KEY_LANG.txt) -> fixed texts (fixed/KEY_LANG.txt) -> render_one.sh
cd /tmp/claude-0/s/088234394265/scratchpad/nodk
k=$1; c=$2; shift 2; langs=${@:-no da}
for l in $langs; do
  base=clean/${k}_clean.mp4; [ -f clean/${k}_base_$l.mp4 ] && base=clean/${k}_base_$l.mp4
  [ -f "$base" ] || { echo "NOCLEAN $k"; exit 1; }
  if [ -f ovargs/${k}_$l.txt ]; then
    args=$(sed "s/\$l/$l/g" ovargs/${k}_$l.txt | tr '\n' ' ')
    /usr/bin/python3 tools/overlay_bake.py $base clean/${k}_ov_$l.mp4 $args || { echo "BAKEFAIL $l $k"; exit 1; }
    base=clean/${k}_ov_$l.mp4
  fi
  if [ -f fixed/${k}_$l.txt ]; then /usr/bin/python3 tools/add_ass_text.py work/$l/$k/captions.ass fixed/${k}_$l.txt; fi
  bash tools/render_one.sh $l $k $c $base || echo "RENDERFAIL $l $k"
done
