#!/bin/bash
# bake overlay sequences into a base per language: bake6.sh KEY BASE "SPECKEYS" [langs]  -> clean/KEY_LANG.mp4
cd /tmp/claude-0/s/088234394265/scratchpad/nodk6
k=$1; base=$2; sks=$3; langs=${4:-"no da"}
for l in $langs; do
  args=""; for s in $sks; do args="$args --spec ovl/$l/ov/$s/spec.json"; done
  nice -n 5 /usr/bin/python3 tools/overlay_bake.py $base clean/${k}_$l.mp4 $args 2>&1 | grep -v distutils | tail -1
done
