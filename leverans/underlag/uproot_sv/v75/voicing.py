"""voicing.py FILE [step]: share of voiced frames (pyin) among active frames, per window. Whisper has ~0 voicing."""
import sys, librosa, numpy as np
y, sr = librosa.load(sys.argv[1], sr=16000)
step = float(sys.argv[2]) if len(sys.argv) > 2 else 0.5
f0, vf, vp = librosa.pyin(y, fmin=70, fmax=500, sr=sr, frame_length=1024, hop_length=160)
rms = librosa.feature.rms(y=y, frame_length=1024, hop_length=160)[0]
n = min(len(vf), len(rms)); vf = vf[:n]; rms = rms[:n]; vp = vp[:n]
thr = np.percentile(rms, 90) * 0.12
t = np.arange(n) * 0.01
act = rms > thr
print(f'{sys.argv[1]}: total voiced share {((vf & act).sum() / max(1, act.sum())):.3f}  dur {len(y)/sr:.2f}s')
for s in np.arange(0, t[-1], step):
    m = (t >= s) & (t < s + step)
    a = act[m]
    if a.sum() < 5: continue
    print(f'  {s:5.1f}  voiced {(vf[m] & a).sum() / a.sum():4.2f}  vprob {np.nanmean(vp[m][a]):.2f}')
