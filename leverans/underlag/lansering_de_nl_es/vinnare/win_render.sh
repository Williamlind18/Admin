#!/bin/bash
# win_render.sh LANG KEY -> render one winner with its base and QA frames
W=/tmp/claude-0/s/088234394265/scratchpad/launch; cd $W; export PATH=/tmp/claude-0/s/088234394265/scratchpad/bin:$PATH
T=/home/user/Admin/leverans/underlag/textfri_vinnare
L=$1; K=$2
case $K in
 B4C2) B=win/base_B4C2.mp4; Q=3.0,102.2,215.0;;
 B5C2) B=$T/textfri_b5-C2.mp4; Q=163.0,207.0;;
 B51C3) B=win/textfri_b5.1-C3.mp4; Q=21.3,128.8,229.0;;
 B5C5) B=$T/textfri_b5-C5.mp4; Q=16.0,47.0;;
esac
python3 tools/render_ov.py $L $K $B --qa $Q 2>&1 | grep -v -i 'distutils\|Traceback\|addpackage\|Remainder\|frozen site\|_distutils_hack' | grep -v '^$'
