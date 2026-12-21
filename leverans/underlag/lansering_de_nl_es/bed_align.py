#!/usr/bin/env python3
"""Loop/align a music bed to a Swedish ad's soundtrack.
Tiles the bed (if shorter than the ad), then finds the lag (0..len(bed)) that best matches the Swedish audio in the gaps
between sentences (sv/KEY.txt timings). Writes OUT.wav of the ad's length and prints the correlation.
usage: bed_align.py KEY BED OUT.wav [--search S]   (S = max lag in seconds to search, default = bed length)"""
import subprocess, sys, numpy as np, soundfile as sf
k, bedp, out = sys.argv[1], sys.argv[2], sys.argv[3]
SR = 8000
def load(f, sr=SR):
    a = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", f, "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"], capture_output=True).stdout
    return np.frombuffer(a, np.float32).astype(np.float64)
sv = load(f"sv/{k}.mp4"); bed = load(bedp)
n = len(sv); L = len(bed)
S = [tuple(map(float, l.split("\t")[1:3])) for l in open(f"ref/{k}.txt") if l.strip()]
mask = np.zeros(n, bool)
for (a, b), (c, d) in zip(S, S[1:]):
    if c - b > 0.12:
        mask[int((b + 0.04) * SR):int((c - 0.04) * SR)] = True
mask[: max(0, int((S[0][0] - 0.05) * SR))] = True
mask[int((S[-1][1] + 0.05) * SR):] = True
if "--full" in sys.argv: mask[:] = True
reps = int(np.ceil((n + L) / L)) + 1
tiled = np.tile(bed, reps)
maxlag = int(float(sys.argv[sys.argv.index("--search") + 1]) * SR) if "--search" in sys.argv else L
xm = np.where(mask, sv, 0.0)
seg = tiled[: n + maxlag]
N = 1 << int(np.ceil(np.log2(len(seg) + n)))
F = np.fft.rfft
num = np.fft.irfft(F(seg, N) * np.conj(F(xm, N)), N)[:maxlag]          # sum_t xm[t] * seg[t+lag]
en = np.fft.irfft(F(seg ** 2, N) * np.conj(F(mask.astype(float), N)), N)[:maxlag]  # sum_t mask[t] * seg[t+lag]^2
corr = num / (np.sqrt(np.maximum(en, 1e-12) * (xm @ xm)) + 1e-12)
lag = int(np.argmax(corr)); best = (float(corr[lag]), lag)
c, lag = best
print(f"{k}: best corr {c:.3f} at lag {lag / SR:.3f} s (bed {L / SR:.1f} s, ad {n / SR:.1f} s, gap secs {mask.sum() / SR:.1f})")
# write at 44.1 kHz with the same lag
SR2 = 44100
bed2 = load(bedp, SR2); n2 = int(n / SR * SR2); L2 = len(bed2)
t2 = np.tile(bed2, int(np.ceil((n2 + L2) / L2)) + 1)
lag2 = int(round(lag / SR * SR2))
sf.write(out, t2[lag2:lag2 + n2].astype(np.float32), SR2)
