#!/usr/bin/python3
"""evalpar.py: how far the existing NO/DK parent bodies are from the flow rule (sentence starts vs the Swedish, pauses)."""
import sys, subprocess, numpy as np
sys.path.insert(0, '/tmp/claude-0/s/088234394265/scratchpad/nodk7/tools'); sys.path.insert(0, '/tmp/claude-0/s/088234394265/scratchpad/nodk7')
import srtalign, manus
from cfg10 import timing
from scipy.signal import butter, sosfilt
W = '/tmp/claude-0/s/088234394265/scratchpad/nodk7'
def voiced(path):
    b = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], capture_output=True).stdout
    x = np.frombuffer(b, np.float32); x = sosfilt(butter(4, [300, 3400], 'bandpass', fs=16000, output='sos'), x)
    hop = 160; n = len(x) // hop; r = np.sqrt((x[:n * hop].reshape(n, hop) ** 2).mean(1) + 1e-12); db = 20 * np.log10(r)
    thr = np.percentile(db, 90) - 20
    return db > thr
def ends(starts, v):
    out = []
    for i in range(len(starts)):
        s = starts[i]; e = starts[i + 1] if i + 1 < len(starts) else s + 8
        a, b = int(s * 100), min(len(v), int((e - 0.03) * 100))
        idx = np.where(v[a:b])[0]
        out.append((a + idx[-1] + 1) / 100 if len(idx) else s + 0.5)
    return out
C = {'C1': 'C1H1', 'C2': 'C2H1', 'C3': 'C3H1', 'C4': 'C4H1', 'C5': 'C5H1'}
SVF = {'C1': 'nb10_C1_H1_I1-b8.1C2_sv', 'C2': 'nb10_C2_H1_I4-b4C2_sv', 'C3': 'nb10_C3_H1_I1-b6C4H1_sv', 'C4': 'nb10_C4_H1_I1-b5C6_sv', 'C5': 'nb10_C5_H1_I2-b5C5_sv'}
for c in sys.argv[1:] or ['C1', 'C2', 'C3', 'C4', 'C5']:
    sh = timing(C[c])['shift']
    svchunks = srtalign.parse_srt(f'{W}/sv/{SVF[c]}.srt'); vsv = voiced(f'{W}/sv/{SVF[c]}.mp4')
    for lang in ('no', 'da'):
        m = manus.read(f'{W}/par/{lang}_{c}.manus')
        body_t = [t for t, s in m][1:]; body_s = [s for t, s in m][1:]
        sv = srtalign.starts(svchunks, body_s); tg = srtalign.starts(srtalign.parse_srt(f'{W}/par/{lang}_{c}.srt'), body_t)
        ok = [i for i in range(len(body_t)) if sv[i] and tg[i]]
        S = [sv[i][0] - sh for i in ok]; T = [tg[i][0] for i in ok]
        vt = voiced(f'{W}/par/{lang}_{c}.mp4')
        Te = ends(T, vt); Se = [e - sh for e in ends([s + sh for s in S], vsv)]
        dev = [t - s for t, s in zip(T, S)]
        gaps = [(T[k + 1] - Te[k], S[k + 1] - Se[k]) for k in range(len(T) - 1)]
        bad_dev = sum(abs(d) > 0.5 for d in dev); bad_gap = sum(g > max(0.5, r + 0.25) for g, r in gaps)
        print(f'{lang} {c}: {len(ok)}/{len(body_t)} meningar hittade | max avvikelse {max(abs(d) for d in dev):.2f} s, över 0,5 s: {bad_dev} | '
              f'pauser över gränsen: {bad_gap} (största {max(g for g, r in gaps):.2f} s) | medianpaus {np.median([g for g, r in gaps]):.2f} (sv {np.median([r for g, r in gaps]):.2f})')
