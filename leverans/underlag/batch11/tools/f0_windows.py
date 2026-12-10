#!/usr/bin/env python3
"""f0_windows.py TAKEDIR -> stretches where the median F0 over 1.5 s stays high (raised voice), per take."""
import json, sys, os, subprocess, numpy as np, librosa
D = sys.argv[1]; SR = 16000; HOP = 160; THR = float(sys.argv[2]) if len(sys.argv) > 2 else 175
tot = 0
for t in range(1, 12):
    p = f'{D}/T{t:02d}.mp3'
    if not os.path.exists(p): continue
    a = np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,np.float32)
    f0, vf, vp = librosa.pyin(a, fmin=70, fmax=320, sr=SR, frame_length=1024, hop_length=HOP)
    ws = [w for w in json.load(open(f'{D}/T{t:02d}.words.json')) if not w['text'].startswith('[')]
    fps = SR / HOP; win = int(1.5 * fps); hits = []
    for i in range(0, len(f0) - win, int(0.25 * fps)):
        v = f0[i:i + win]; v = v[~np.isnan(v)]
        if len(v) > win * 0.3 and np.median(v) > THR: hits.append((i / fps, np.median(v)))
    # merge
    runs = []
    for s, m in hits:
        if runs and s - runs[-1][1] <= 0.3: runs[-1][1] = s + 1.5; runs[-1][2] = max(runs[-1][2], m)
        else: runs.append([s, s + 1.5, m])
    for s, e, m in runs:
        txt = ' '.join(w['text'] for w in ws if w['end'] > s and w['start'] < e)
        print(f"T{t:02d} {s:5.1f}-{e:5.1f}s max {m:4.0f} Hz  {txt[:90]}"); tot += e - s
print(f"totalt {tot:.1f} s över {THR:.0f} Hz")
