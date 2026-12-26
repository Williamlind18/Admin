#!/bin/bash
# run a command when the render lock is free: rq.sh LOGFILE CMD...
cd /tmp/claude-0/s/088234394265/scratchpad/nodk6
log=$1; shift
while ! mkdir status/render.lock 2>/dev/null; do sleep 10; done
"$@" > "$log" 2>&1
rmdir status/render.lock
