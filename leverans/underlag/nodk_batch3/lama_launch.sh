#!/bin/bash
# (Re)start the resumable LaMa queue after a container restart: clears stale locks/tmp, starts 2 workers.
W=/tmp/claude-0/s/088234394265/scratchpad/nodk
pgrep -f "^/usr/bin/python3 .*tools/lama_queue.py" >/dev/null && { echo "already running"; exit 0; }
find $W/clean $W/masks -name "*.lock" -type d -exec rmdir {} + 2>/dev/null
find $W/clean -name "*.tmp.mp4" -delete; rm -f $W/masks/*.tmp.json
for i in 1 2; do LAMA_THREADS=2 setsid nohup /usr/bin/python3 $W/tools/lama_queue.py $i >> $W/clean/worker$i.log 2>&1 < /dev/null & done
echo started
