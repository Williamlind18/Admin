#!/usr/bin/env python3
"""fix_segs.py CONCEPT_DIR H SRC:IN [SRC:IN ...] -> deletes segment files whose current segment (by segments_H.json)
starts at that source/in-point (within 0.3 s), so the next build_picture run rebuilds them from the new EDL."""
import json, os, sys
W, H = sys.argv[1], sys.argv[2]
segs = json.load(open(f'{W}/build/segments_{H}.json'))
for spec in sys.argv[3:]:
    s, t = spec.split(':'); t = float(t)
    for i, g in enumerate(segs):
        if g['src'] == s and abs(g['in'] - t) < 0.3:
            p = f'{W}/build/seg_{H}/{i:03d}.mp4'
            if os.path.exists(p): os.remove(p); print('removed', H, i, s, g['in'])
