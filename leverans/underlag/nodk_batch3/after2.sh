#!/bin/bash
# usage: after2.sh WAITLOG KEY CNUM   wait until WAITLOG has TEXTFRI_DONE, then finish KEY and save its text-free copy
# (bitrate picked so the copy stays under ~90 MB for GitHub)
cd /tmp/claude-0/s/088234394265/scratchpad/nodk
until grep -q TEXTFRI_DONE "$1" 2>/dev/null; do sleep 15; done
k=$2; c=$3
bash tools/finish.sh $k $c > clean/finish_$k.log 2>&1
d=$(ffprobe -v error -show_entries format=duration -of csv=p=0 clean/${k}_clean.mp4)
br=$(python3 -c "print(min(5000, int(88*8*1000/$d)))")k
ffmpeg -nostdin -v error -y -i clean/${k}_clean.mp4 -c:v libx264 -b:v $br -maxrate $br -bufsize 6000k -preset medium -pix_fmt yuv420p -an -movflags +faststart textfri/textfri_$k.mp4
echo TEXTFRI_DONE >> clean/finish_$k.log
