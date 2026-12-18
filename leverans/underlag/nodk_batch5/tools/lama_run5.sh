#!/bin/bash
# usage: lama_run5.sh SRC.mp4 MASKS.json OUT.mp4 NPARTS   (parallel parts, then concat)
cd /tmp/claude-0/s/088234394265/scratchpad/nodk5
SRC=$1; MK=$2; OUT=$3; NP=${4:-2}
N=$(ffprobe -v error -count_packets -select_streams v -show_entries stream=nb_read_packets -of csv=p=0 $SRC)
B=${OUT%.mp4}; rm -f $B.part*.mp4 $B.list
for i in $(seq 0 $((NP-1))); do
  s=$((N*i/NP)); e=$((N*(i+1)/NP))
  LAMA_SMOOTH=2.5 LAMA_THREADS=2 nice -n 8 /usr/bin/python3 tools/lama_fast5.py $SRC $MK $B.part$i.mp4 --model ../lama_model/big-lama.pt --start $s --end $e --crf 14 > $B.part$i.log 2>&1 &
  echo "file '$(basename $B).part$i.mp4'" >> $B.list
done
wait
ffmpeg -nostdin -v error -y -f concat -safe 0 -i $B.list -c copy $OUT && echo "LAMADONE $OUT $(ffprobe -v error -count_packets -select_streams v -show_entries stream=nb_read_packets -of csv=p=0 $OUT) of $N"
