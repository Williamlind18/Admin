#!/bin/bash
# final.sh H  -> build/final_H.mp4 (+ preview)
set -e
W=/tmp/claude-0/s/088234394265/scratchpad/c1; H=$1
PIC=$W/build/pic_$H.mp4; VO=$W/build/vo_$H.wav; ASS=$W/build/cap_$H/captions.ass
BED=/home/user/Admin/leverans/underlag/musik_vinnare/musik_b3-C3.mp3
FONTS=/tmp/claude-0/s/088234394265/scratchpad/fonts
D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 $PIC)
HOOK_END=${HOOK_END:-6.6}; MAN0=${MAN0:-117.73}; MAN1=${MAN1:-127.31}
BEDDB=${BEDDB:--15}
FO=$(python3 -c "print(round($D-2.2,2))")
ffmpeg -v error -y -i $PIC -loop 1 -i $W/gfx/lab_hook_$H.png -loop 1 -i $W/gfx/lab_manual.png -i $VO -i $BED -filter_complex "\
[0:v][1:v]overlay=0:0:enable='lt(t,$HOOK_END)':shortest=1[v1];\
[v1][2:v]overlay=0:0:enable='between(t,$MAN0,$MAN1)':shortest=1[v2];\
[v2]ass=$ASS:fontsdir=$FONTS,format=yuv420p[v];\
[3:a]aresample=48000,apad,atrim=0:$D[vo];\
[4:a]aresample=48000,atrim=0:$D,afade=t=out:st=$FO:d=2.2,volume=${BEDDB}dB[bed];\
[vo][bed]amix=inputs=2:duration=first:normalize=0,${LN:-loudnorm=I=-15:TP=-1.5:LRA=11},aresample=48000[a]" \
 -map "[v]" -map "[a]" -c:v libx264 -preset medium -crf 18 -pix_fmt yuv420p -r 30 -c:a aac -b:a 192k -movflags +faststart -t $D $W/build/final_$H.mp4
ls -la $W/build/final_$H.mp4
