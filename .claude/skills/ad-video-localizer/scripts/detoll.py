#!/usr/bin/env python3
"""Remove a repeating bell toll from a music bed, keep the drone under it.
Finds the hits (a jump of >10 dB in the 30-400 Hz band), then for 2.8 s after each hit clamps every
STFT bin to the drone level measured just before the hit and just before the next one (interpolated),
so only the energy the toll adds is taken away. Phase is kept.
Usage: detoll.py IN OUT.wav"""
import sys, numpy as np, librosa, soundfile as sf

src, out = sys.argv[1], sys.argv[2]
y, sr = librosa.load(src, sr=44100, mono=False)
if y.ndim == 1:
    y = np.vstack([y, y])
N, H = 4096, 512
mono = y.mean(0)
S = np.abs(librosa.stft(mono, n_fft=N, hop_length=H))
fr = librosa.fft_frequencies(sr=sr, n_fft=N)
low = 20 * np.log10(S[(fr > 30) & (fr < 400)].sum(0) + 1e-9)
t = np.arange(S.shape[1]) * H / sr
hits = []
for i in range(8, len(low)):
    if low[i] - np.median(low[max(0, i - 40):i - 4]) > 10 and (not hits or t[i] - hits[-1] > 1.5):
        hits.append(t[i])
print(len(hits), 'hits, first', np.round(hits[:8], 2), 'periods', np.round(np.diff(hits[:8]), 2))
REL = 2.8
for ch in range(2):
    X = librosa.stft(y[ch], n_fft=N, hop_length=H)
    M = np.abs(X)
    for k, h in enumerate(hits):
        i0 = np.searchsorted(t, h - 0.06)
        i1 = min(np.searchsorted(t, h + REL), M.shape[1])
        pre = np.median(M[:, max(0, i0 - 30):i0 - 2], axis=1)
        nxt = hits[k + 1] if k + 1 < len(hits) else h + 3.44
        j0 = np.searchsorted(t, min(h + REL, nxt - 0.5)); j1 = np.searchsorted(t, nxt - 0.08)
        post = np.median(M[:, j0:max(j1, j0 + 3)], axis=1) if j1 > j0 else pre
        for i in range(i0, i1):
            a = (t[i] - t[i0]) / max(1e-6, t[i1 - 1] - t[i0])
            ref = (1 - a) * pre + a * post
            cap = np.minimum(M[:, i], 1.1 * ref)
            # fade the clamp out over the last 0.4 s so the tail joins smoothly
            w = 1.0 if t[i] < h + REL - 0.4 else max(0.0, (h + REL - t[i]) / 0.4)
            g = (w * cap + (1 - w) * M[:, i]) / np.maximum(M[:, i], 1e-9)
            X[:, i] *= g
    y[ch] = librosa.istft(X, hop_length=H, length=y.shape[1])
sf.write(out, y.T, sr)
