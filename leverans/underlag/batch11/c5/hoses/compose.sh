#!/bin/bash
# Builds source F for C5: [0, 5.067) both hoses side by side (split 2 of video32, captions/labels removed),
# [5.067, 10.967) the left hose alone (split 1, left half). 1080x1920, 30 fps.
S=/tmp/claude-0/s/088234394265/scratchpad/v32/work
ffmpeg -nostdin -v error -y -i $S/clip2_clean.mp4 -filter_complex \
 "[0:v]split[a][b];[a]crop=360:900:0:0,scale=768:1920,crop=540:1920:120:0[l];[b]crop=360:900:360:0,scale=768:1920,crop=540:1920:140:0[r];[l][r]hstack,drawbox=x=536:y=0:w=8:h=1920:color=white:t=fill,fps=30,format=yuv420p[v]" \
 -map "[v]" -c:v libx264 -crf 12 -preset medium $S/F_split.mp4
ffmpeg -nostdin -v error -y -i $S/clip1_clean.mp4 -vf "crop=360:640:0:0,scale=1080:1920,fps=30,format=yuv420p" -c:v libx264 -crf 12 -preset medium $S/F_left.mp4
printf "file '%s'\nfile '%s'\n" $S/F_split.mp4 $S/F_left.mp4 > $S/F_list.txt
ffmpeg -nostdin -v error -y -f concat -safe 0 -i $S/F_list.txt -c copy $S/../F_hoses.mp4
ffprobe -v error -count_frames -select_streams v:0 -show_entries stream=nb_read_frames,width,height -of csv=p=0 $S/../F_hoses.mp4
