#!/bin/bash
# 14/15 = own cleaned hook + 13's clean from 13-frame 243 (scene cut). 14 hook = frames 0..203, 15 hook = 0..253.
cd /tmp/claude-0/s/088234394265/scratchpad/nodk
for kn in 14_b6c1h2:204 15_b6c1h3:254; do k=${kn%%:*}; n=${kn##*:}
  [ -f clean/${k}_clean.mp4 ] && continue
  ffmpeg -nostdin -v error -y -i clean/${k}_hook.mp4 -i clean/13_b6c1h1_clean.mp4 -filter_complex \
    "[0:v]trim=end_frame=$n,setpts=PTS-STARTPTS[a];[1:v]trim=start_frame=243,setpts=PTS-STARTPTS[b];[a][b]concat=n=2:v=1:a=0,fps=30[v]" \
    -map "[v]" -c:v libx264 -crf 14 -preset medium -pix_fmt yuv420p clean/${k}_clean.tmp.mp4 && mv clean/${k}_clean.tmp.mp4 clean/${k}_clean.mp4
  echo "$k $(ffprobe -v error -count_packets -select_streams v:0 -show_entries stream=nb_read_packets -of csv=p=0 clean/${k}_clean.mp4) frames (sv $(ffprobe -v error -count_packets -select_streams v:0 -show_entries stream=nb_read_packets -of csv=p=0 sv/$k.mp4))"
done
