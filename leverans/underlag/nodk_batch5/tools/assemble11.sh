#!/bin/bash
cd /tmp/claude-0/s/088234394265/scratchpad/nodk5
until grep -q "^done" lama/c11_a.log && grep -q "^done" lama/c11_b.log && grep -q "^done" lama/c11_c.log; do sleep 20; done
ffmpeg -nostdin -v error -y -i rec/part0.mp4 -i lama/c11_a.mp4 -i lama/c11_c.mp4 -i rec/part1.mp4 -i lama/c11_b.mp4 -filter_complex \
 "[0:v]trim=end_frame=2400,setpts=PTS-STARTPTS[a];[1:v]setpts=PTS-STARTPTS[b];[2:v]setpts=PTS-STARTPTS[c];[3:v]trim=end_frame=2401,setpts=PTS-STARTPTS[d];[4:v]setpts=PTS-STARTPTS[e];[a][b][c][d][e]concat=n=5:v=1:a=0,setpts=N/30/TB[v]" \
 -map "[v]" -r 30 -c:v libx264 -crf 16 -preset medium -pix_fmt yuv420p lama/clean11.mp4 && echo "LAMADONE lama/clean11.mp4 $(ffprobe -v error -count_packets -select_streams v -show_entries stream=nb_read_packets -of csv=p=0 lama/clean11.mp4)" > lama/run11.log
cat lama/run11.log
