#!/bin/bash
# deliver7.sh "MSG" L:K [L:K ...]  -> moves out/L/K.mp4 + cap/L_K/subtitles.srt into leverans/{norge,danmark}_batch7 with
# the batch names, commits, pushes to claude/funny-rubin-truuco, then marks the pushed mp4s skip-worktree and removes the
# working copies (the blobs stay in .git) to keep the disk free.
set -e
W=/tmp/claude-0/s/088234394265/scratchpad/nodk7; R=/home/user/Admin
MSG=$1; shift
declare -A NUM=([CP]=1 [C1H1]=2 [C1H2]=3 [C1H3]=4 [C2H1]=5 [C2H2]=6 [C2H3]=7 [C3H1]=8 [C3H2]=9 [C3H3]=10 [C4H1]=11 [C4H2]=12 [C4H3]=13 [C5H1]=14 [C5H2]=15)
cd $R
added=()
for x in "$@"; do
  L=${x%%:*}; K=${x##*:}; n=${NUM[$K]}
  if [ $L = no ]; then D=leverans/norge_batch7; N="Nordvask NO batch 7 - C$n"; else D=leverans/danmark_batch7; N="Nordvask DK batch 7 - C$n"; fi
  mkdir -p "$D"
  [ -f "$W/out/$L/$K.mp4" ] || { echo "missing $L $K"; exit 1; }
  git update-index --no-skip-worktree "$D/$N.mp4" 2>/dev/null || true
  mv "$W/out/$L/$K.mp4" "$D/$N.mp4"
  cp "$W/cap/${L}_$K/subtitles.srt" "$D/$N.srt"
  git add -f "$D/$N.mp4" "$D/$N.srt"
  added+=("$D/$N.mp4")
done
git commit -q -m "$MSG

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01LqVTCrTmRRhHA15tR27T1d"
for i in 1 2 3 4; do git push -q -u origin claude/funny-rubin-truuco && break || { echo "push retry $i"; sleep $((i * 8)); }; done
for f in "${added[@]}"; do git update-index --skip-worktree "$f"; rm -f "$f"; done
git log --oneline -1
