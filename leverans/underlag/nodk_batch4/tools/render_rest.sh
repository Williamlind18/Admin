#!/bin/bash
cd /tmp/claude-0/s/088234394265/scratchpad/nodk4
printf "%s\n" 05_b6c3h2 06_b6c4h2 07_b6c4h3 08_b6c5h1 09_b6c5h2 10_b6c5h3 | xargs -P 2 -I{} sh -c '[ -f clean/{}.done ] || { /usr/bin/python3 tools/render4.py {} both > clean/{}.log 2>&1 && touch clean/{}.done; tail -1 clean/{}.log; }'
echo RENDER_REST_DONE
