#!/bin/bash
# one full-length preview per ad (<= ~24 MB, 480 px wide): prev/<NO|DK> C<n> – <svensk annons>.mp4
cd /tmp/claude-0/s/088234394265/scratchpad/nodk4
declare -A M=([1]="b6 C2 H1" [2]="b6 C2 H2" [3]="b6 C2 H3" [4]="b6 C3 H1" [5]="b6 C3 H2" [6]="b6 C4 H2" [7]="b6 C4 H3" [8]="b6 C5 H1" [9]="b6 C5 H2" [10]="b6 C5 H3" [11]="b7 C1 H1" [12]="b7 C1 H2" [13]="b7 C1 H3" [14]="b7 C2 H1" [15]="b7 C2 H2")
for n in "$@"; do for l in no da; do
  T=NO; [ $l = da ] && T=DK
  src="out/$l/Nordvask $T batch 4 - C$n.mp4"; [ -s "$src" ] || continue
  out="prev/$T C$n – ${M[$n]}.mp4"; [ -s "$out" ] && continue
  d=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$src")
  kb=$(/usr/bin/python3 -c "print(int(min(1400, 23.5*8*1024/$d - 96)))")
  nice -n 10 ffmpeg -nostdin -v error -y -i "$src" -vf scale=480:-2 -c:v libx264 -profile:v main -b:v ${kb}k -maxrate $((kb*13/10))k -bufsize $((kb*2))k -preset medium -pix_fmt yuv420p -c:a aac -b:a 96k -movflags +faststart "$out" && echo "$out $(du -m "$out" | cut -f1) MB"
done; done
