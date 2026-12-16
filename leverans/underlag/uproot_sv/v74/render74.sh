#!/bin/bash
# render74.sh: cleaned footage (frames 0-6610) + our closing card (147 frames) + pill captions + mix -> final.mp4, preview.mp4
set -e
S=/tmp/claude-0/s/088234394265/scratchpad/v74; FD=/tmp/claude-0/s/088234394265/scratchpad/fonts
cd $S
ffmpeg -v error -y -i clean_0_6610.mp4 -loop 1 -framerate 30 -t 4.9 -i gfx/endcard.png -i mix.wav \
  -filter_complex "[1:v]scale=720:1280:flags=lanczos,fps=30,format=yuv420p,setsar=1[e];[0:v]setsar=1[c];[c][e]concat=n=2:v=1:a=0[p];[p]subtitles=cap/pills.ass:fontsdir=$FD[v]" \
  -map "[v]" -map 2:a -c:v libx264 -crf 21 -preset slow -pix_fmt yuv420p -c:a aac -b:a 192k -shortest -movflags +faststart final.mp4
ffmpeg -v error -y -i final.mp4 -vf scale=540:-2 -c:v libx264 -crf 29 -preset medium -c:a aac -b:a 128k -movflags +faststart preview.mp4
ls -la final.mp4 preview.mp4
