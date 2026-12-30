#!/bin/bash
# pack.sh IN UT MB: tvåpass utan ljud till ungefär MB megabyte (lägsta prioritet, stör inte renderingen)
in=$1; out=$2; mb=$3
d=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$in")
kb=$(/usr/bin/python3 -c "print(int($mb*8000/$d))" 2>/dev/null)
nice -n 19 ffmpeg -v error -y -i "$in" -an -c:v libx264 -preset medium -b:v ${kb}k -pass 1 -passlogfile "${out}.pl" -f null /dev/null &&
nice -n 19 ffmpeg -v error -y -i "$in" -an -c:v libx264 -preset medium -b:v ${kb}k -pass 2 -passlogfile "${out}.pl" -pix_fmt yuv420p -movflags +faststart "$out" &&
rm -f "${out}.pl"* && echo "$(date +%H:%M) $(basename $out) $(du -m "$out" | cut -f1) MB (${kb} kbps)" >> pack.log
