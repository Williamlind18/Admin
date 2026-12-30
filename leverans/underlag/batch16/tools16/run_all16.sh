#!/bin/bash
# renderar alla återstående annonser en i taget; rensar klippcachen efter varje koncept
B=/tmp/claude-0/s/088234394265/scratchpad/b16p; cd $B
for c in "$@"; do
  bash tools16/run16.sh $c H1 H2 H3 >> run_all16.log 2>&1 || { echo "STOPP $c" >> run_all16.log; exit 1; }
  for h in H1 H2 H3; do /usr/bin/python3 tools16/qa16.py $c $h >> qa_all16.log 2>&1; done
  rm -rf $c/build/segcache
  echo "$(date +%H:%M) $c klart, ledigt $(df -h / | tail -1 | awk '{print $4}')" >> run_all16.log
done
echo "ALLT KLART $(date +%H:%M)" >> run_all16.log
