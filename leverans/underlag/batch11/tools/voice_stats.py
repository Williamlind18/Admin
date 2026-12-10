#!/usr/bin/env python3
"""Per-sentence loudness (dB, speech frames), pitch (median F0) and pace (syllables/s) for the takes in a folder.
voice_stats.py TAKEDIR -> table + outliers (|z| > 1.8)"""
import json, sys, os, re, subprocess, numpy as np
D = sys.argv[1]; W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
takes = json.load(open(f'{W}/takes.json', encoding='utf-8'))
SR = 16000
def load(p):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True)
    return np.frombuffer(r.stdout, np.float32)
import librosa
rows = []
for t in [x for x in takes if os.path.exists(f"{D}/T{x['take']:02d}.mp3")]:
    a = load(f'{D}/T{t["take"]:02d}.mp3')
    ws = [w for w in json.load(open(f'{D}/T{t["take"]:02d}.words.json')) if not w['text'].startswith('[')]
    k = 0
    for line in t['lines']:
        n = len(line.split()); g = ws[k:k + n]; k += n
        s, e = g[0]['start'], g[-1]['end']
        seg = a[int(s * SR):int(e * SR)]
        fr = librosa.util.frame(seg, frame_length=400, hop_length=160) if len(seg) > 400 else seg[None, :]
        rms = np.sqrt((fr ** 2).mean(0) + 1e-12); db = 20 * np.log10(rms); sp = db[db > db.max() - 25]
        f0 = librosa.yin(seg, fmin=60, fmax=400, sr=SR, frame_length=1024)
        voiced = f0[(f0 > 65) & (f0 < 380)]
        syl = len(re.findall(r'[aeiouyåäö]+', line.lower()))
        dur = sum(w['end'] - w['start'] for w in g)  # word time, excludes pauses
        rows.append({'take': t['take'], 'text': line, 'db': float(np.mean(sp)), 'f0': float(np.median(voiced)) if len(voiced) else 0,
                     'rate': syl / max(dur, 0.1)})
db = np.array([r['db'] for r in rows]); f0 = np.array([r['f0'] for r in rows]); rt = np.array([r['rate'] for r in rows])
z = lambda x: (x - np.median(x)) / (np.std(x) + 1e-9)
zd, zf, zr = z(db), z(f0), z(rt)
print(f"median: {np.median(db):.1f} dB, F0 {np.median(f0):.0f} Hz, {np.median(rt):.2f} stavelser/s; spridning dB {db.std():.2f}, F0 {f0.std():.1f}, takt {rt.std():.2f}")
for i, r in enumerate(rows):
    flag = abs(zd[i]) > 1.8 or abs(zf[i]) > 1.8 or abs(zr[i]) > 1.8
    if flag or '--all' in sys.argv:
        print(f"T{r['take']:02d} dB {r['db']:6.1f} ({zd[i]:+.1f}) F0 {r['f0']:5.0f} ({zf[i]:+.1f}) takt {r['rate']:4.2f} ({zr[i]:+.1f})  {r['text'][:60]}")
per = {}
for i, r in enumerate(rows): per.setdefault(r['take'], []).append((db[i], f0[i], rt[i]))
print('per tagning: medel dB / F0 / takt')
for k, v in per.items():
    v = np.array(v); print(f"  T{k:02d} {v[:,0].mean():6.1f} {v[:,1].mean():6.0f} {v[:,2].mean():5.2f}")
