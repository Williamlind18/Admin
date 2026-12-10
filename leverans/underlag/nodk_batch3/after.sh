#!/bin/bash
# usage: after.sh WAITLOG KEY CNUM BITRATE   wait until WAITLOG has TEXTFRI_DONE, then finish KEY + save its text-free copy
cd /tmp/claude-0/s/088234394265/scratchpad/nodk
until grep -q TEXTFRI_DONE "$1" 2>/dev/null; do sleep 15; done
k=$2; c=$3; br=${4:-3200k}
bash tools/finish.sh $k $c > clean/finish_$k.log 2>&1
ffmpeg -nostdin -v error -y -i clean/${k}_clean.mp4 -c:v libx264 -b:v $br -maxrate $br -bufsize 8000k -preset medium -pix_fmt yuv420p -an -movflags +faststart textfri/textfri_$k.mp4
echo TEXTFRI_DONE >> clean/finish_$k.log
