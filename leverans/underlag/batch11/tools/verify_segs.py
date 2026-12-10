#!/usr/bin/env python3
"""verify_segs.py CONCEPT_DIR H -> removes segment files (and their cache copies) whose frame count is wrong; prints how many."""
import json, subprocess, sys, os
W, H = sys.argv[1], sys.argv[2]
s = json.load(open(f'{W}/build/segments_{H}.json')); bad = 0
for i, g in enumerate(s):
    p = f'{W}/build/seg_{H}/{i:03d}.mp4'
    n = subprocess.run(['ffprobe', '-v', 'error', '-count_frames', '-select_streams', 'v:0', '-show_entries', 'stream=nb_read_frames', '-of', 'csv=p=0', p], capture_output=True, text=True).stdout.strip()
    if n != str(g['frames']):
        bad += 1; os.remove(p) if os.path.exists(p) else None
        key = f"{g['src']}_{g['in']:.3f}_{g['frames']}_{g['speed']:.4f}"; c = f'{W}/build/segcache/{key}.mp4'
        if os.path.exists(c): os.remove(c)
        print('bad', H, i, g['src'], g['in'], n, g['frames'])
print(H, 'felaktiga', bad)
