#!/bin/bash
# finish_audio.sh LANG KEY [BED|none] [capy]  -> vo.wav, words, captions, mix.wav
W=/tmp/claude-0/s/088234394265/scratchpad/launch; cd $W
L=$1; K=$2; BED=${3:-none}; Y=${4:-0.75}; WD=work/$L/$K
/usr/bin/python3 tools/voice.py $L $K --quiet --build 2>&1 | grep -E "^$L $K:|wrote|refus|Error" | head -3
cp $WD/words_global.json $WD/words_raw.json
/usr/bin/python3 tools/capnums.py $L $WD/words_global.json > /dev/null
/usr/bin/python3 tools/make_captions.py $WD/words_global.json --video sv/$K.mp4 --out-dir $WD --lang $L --y $Y > /dev/null 2>&1
D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 sv/$K.mp4)
/usr/bin/python3 tools/mix_no.py $WD/vo.wav sv/$K.mp4 $BED $D $WD/mix.wav 2>&1 | grep -v distutils | tail -1
