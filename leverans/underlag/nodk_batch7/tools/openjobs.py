#!/usr/bin/python3
"""Mask jobs for the Swedish nb10 openings (frames 0..nV+3): caption band at the parent's caption height."""
import sys, glob, re, subprocess
sys.path.insert(0, '/tmp/claude-0/s/088234394265/scratchpad/nodk7')
from cfg10 import timing, ADS, PAR
CAPY = {'video52': 0.656, 'video22': 0.70, 'b6c4': 0.75, 'video39': 0.71, 'mr9': 0.75}
FPS = {'video52': 30, 'video22': 30000 / 1001, 'b6c4': 30, 'video39': 30, 'mr9': 30}
for f in sorted(glob.glob('/tmp/claude-0/s/088234394265/scratchpad/nodk7/sv/nb10_C*_H*_sv.mp4')):
    m = re.search(r'nb10_(C\d)_(H\d)_', f); key = m.group(1) + m.group(2)
    if key == 'C5H3': continue
    par = ADS[key]['par']; fps = FPS[par]; nV = int(round(timing(key)['Vo'] * fps))
    y = CAPY[par]
    print(key, f, nV + 4, f'{y-0.05:.3f}:{y+0.05:.3f}', fps)
