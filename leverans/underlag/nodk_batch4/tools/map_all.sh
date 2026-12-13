#!/bin/bash
cd /tmp/claude-0/s/088234394265/scratchpad/nodk4
P=/usr/bin/python3
for k in 02_b6c2h2 03_b6c2h3; do $P tools/fmap.py sv/$k.mp4 map/$k.json rel/tf_b4C2.mp4 rel/video22.mp4; done
for k in 04_b6c3h1 05_b6c3h2; do $P tools/fmap.py sv/$k.mp4 map/$k.json rel/video16.mp4; done
for k in 06_b6c4h2 07_b6c4h3; do $P tools/fmap.py sv/$k.mp4 map/$k.json rel/video11.mp4; done
for k in 08_b6c5h1 09_b6c5h2 10_b6c5h3; do $P tools/fmap.py sv/$k.mp4 map/$k.json rel/tf_b4C2.mp4 rel/video2.mp4 rel/video22.mp4; done
for k in 11_b7c1h1 12_b7c1h2 13_b7c1h3; do $P tools/fmap.py sv/$k.mp4 map/$k.json rel/tf_b5C2.mp4; done
for k in 14_b7c2h1 15_b7c2h2; do $P tools/fmap.py sv/$k.mp4 map/$k.json rel/tf_b5C5.mp4; done
echo MAP_ALL_DONE
