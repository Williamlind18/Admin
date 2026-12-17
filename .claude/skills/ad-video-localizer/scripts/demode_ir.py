#!/usr/bin/env python3
"""Take the metallic ring out of an impulse response, keep its echo.
The first 8 ms (direct sound + first reflections) are kept. After that, the reverb is rebuilt from noise with the
SAME colour and decay per band: the IR's STFT magnitude smoothed across frequency (median, ~600 Hz, so resonant
modes are flattened) with random phase. No bin can ring longer than its neighbours, so no tone is left.
Usage: demode_ir.py IN.wav OUT.wav"""
import sys, numpy as np, soundfile as sf, librosa
from scipy.ndimage import median_filter, uniform_filter1d
ir, sr = sf.read(sys.argv[1]); ir = ir if ir.ndim == 1 else ir.mean(1)
N, H = 1024, 128
X = librosa.stft(ir, n_fft=N, hop_length=H)
M = np.abs(X)
k = int(600 / (sr / N)) | 1
Ms = median_filter(M, size=(k, 1), mode='nearest')
Ms = uniform_filter1d(Ms, size=3, axis=1)                       # a little smoothing in time
fr = librosa.fft_frequencies(sr=sr, n_fft=N)                   # the flattened tail came out ~2-3 dB brighter above
tilt_db = np.interp(fr, [0, 3000, 8000, 16000, sr / 2], [0, 0, -2.5, -3.5, -4])   # 4 kHz: match the old colour
Ms *= 10 ** (tilt_db / 20)[:, None]
rng = np.random.default_rng(78)
Y = Ms * np.exp(1j * rng.uniform(0, 2 * np.pi, Ms.shape))
tail = librosa.istft(Y, hop_length=H, length=len(ir))
e = int(0.008 * sr); xf = int(0.004 * sr)
w = np.ones(len(ir)); w[:e] = 0; w[e:e + xf] = np.linspace(0, 1, xf)
y = ir * (1 - w) + tail * w
sf.write(sys.argv[2], y / np.abs(y).max() * np.abs(ir).max(), sr)
