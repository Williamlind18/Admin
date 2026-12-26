#!/bin/bash
# sequential side LaMa jobs: sidelama.sh SRC MASKS OUT START END  (waits while another side job runs)
cd /tmp/claude-0/s/088234394265/scratchpad/nodk6
while ! mkdir status/sidelama.lock 2>/dev/null; do sleep 15; done
LAMA_THREADS=2 nice -n 2 /usr/bin/python3 tools/lama_fast.py "$1" "$2" "$3.tmp.mp4" --model ../lama_model/big-lama.pt --start $4 --end $5 --crf 14 > "$3.log" 2>&1 && mv "$3.tmp.mp4" "$3" && echo "DONE $3" >> status/sidelama.txt || echo "FAIL $3" >> status/sidelama.txt
rmdir status/sidelama.lock
