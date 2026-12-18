#!/bin/bash
# For each b8 ad, once its LaMa output exists: bake overlays, render the NO/DA finals, save the text-free copy,
# move the finals into the repo and delete the big intermediates.  usage: process_b8.sh KEY...
cd /tmp/claude-0/s/088234394265/scratchpad/nodk5
declare -A TF=( [11_b8c1]=21_video55 [12_b8c2]=22_video48 [13_b8c3]=23_video53 [14_b8c4]=24_video54 [15_b8c5]=25_video49 )
R=/home/user/Admin/leverans
for k in "$@"; do
  n=$((10#${k:0:2})); G=g$n
  until grep -q LAMADONE lama/run$n.log 2>/dev/null; do sleep 30; done
  for l in no da; do
    if [ $l = no ]; then name="Nordvask NO batch 5 - C$n"; D=$R/norge_batch5; else name="Nordvask DK batch 5 - C$n"; D=$R/danmark_batch5; fi
    nice -n 5 /usr/bin/python3 tools/overlay_bake.py lama/clean$n.mp4 clean/${k}_$l.mp4 $(cat $G/bake_$l.args) > clean/${k}_bake_$l.log 2>&1 || { echo "BAKEFAIL $l $k"; continue; }
    touch clean/$k.done
    nice -n 5 /usr/bin/python3 tools/render_no.py clean/${k}_$l.mp4 work/$l/$k/mix.wav work/$l/$k/captions.ass "out/$l/$name.mp4" \
      --prev-dir out/$l --prev-name "$name" > out/$l/$k.render.log 2>&1 || { echo "RENDERFAIL $l $k"; continue; }
    cp work/$l/$k/subtitles.srt "out/$l/$name.srt"
    /usr/bin/python3 tools/fastsheet.py "out/$l/$name.mp4" qa/fin${n}_$l.png 2.0 --w 110 > /dev/null 2>&1
    mv -f "out/$l/$name.mp4" "${D:?}/${name:?}.mp4"; cp "out/$l/$name.srt" "${D:?}/${name:?}.srt"
    rm -f "clean/${k:?}_$l.mp4"
    echo "FINAL $l $k $(du -m "$D/$name.mp4" | cut -f1) MB"
  done
  T=$R/underlag/textfri/textfri_${TF[$k]}.mp4
  ffmpeg -nostdin -v error -y -i lama/clean$n.mp4 -an -c:v libx264 -crf 21 -preset medium -pix_fmt yuv420p -movflags +faststart "$T"
  s=$(du -m "$T" | cut -f1); [ $s -gt 92 ] && ffmpeg -nostdin -v error -y -i lama/clean$n.mp4 -an -c:v libx264 -crf 25 -preset medium -pix_fmt yuv420p -movflags +faststart "$T"
  echo "TEXTFRI $k $(du -m "$T" | cut -f1) MB"
  rm -f lama/clean$n.part*.mp4
  echo "DONE $k"
done
echo PROCESSDONE
