"""Piecewise bed alignment: for each window of the Swedish ad find the bed offset (circular) with the best correlation,
merge runs with the same offset and write music/KEY_aligned.wav built from those bed slices (30 ms crossfades).
usage: bedalign6.py KEY BED [--win 8] [--hop 4] [--minc 0.08]"""
import subprocess, sys, numpy as np, soundfile as sf
k, bedp = sys.argv[1], sys.argv[2]
def opt(n, d): return float(sys.argv[sys.argv.index(n) + 1]) if n in sys.argv else d
WIN, HOP, MINC = opt("--win", 8), opt("--hop", 4), opt("--minc", 0.08)
SR = 4000
def load(f, sr, filt=True):
    af = ["-af", "highpass=f=60,lowpass=f=1800"] if filt else []
    a = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", f, "-ac", "1", "-ar", str(sr)] + af + ["-f", "f32le", "-"], capture_output=True).stdout
    return np.frombuffer(a, np.float32).astype(np.float64)
sv = load(f"sv/{k}.mp4", SR); bed = load(bedp, SR); n, L = len(sv), len(bed)
bed2 = np.concatenate([bed, bed[:int(WIN * SR) + 10]])
w, h = int(WIN * SR), int(HOP * SR)
cs = np.concatenate([[0], np.cumsum(bed2 ** 2)]); E = np.sqrt(cs[w:w + L] - cs[:L] + 1e-9)
N2 = 1 << int(np.ceil(np.log2(len(bed2) + w))); FB = np.fft.rfft(bed2, N2)
res = []
for s in range(0, max(1, n - w), h):
    x = sv[s:s + w]
    xc = np.fft.irfft(FB * np.conj(np.fft.rfft(x, N2)), N2)[:L]
    c = xc / (E * np.sqrt(x @ x + 1e-9)); j = int(np.argmax(c))
    off = (j - s) % L          # bed index = ad index + off
    res.append((s / SR, off / SR, float(c[j])))
# choose offset per window; keep the previous offset when the new one is not clearly better
offs = []
for t, o, c in res:
    if offs and c < MINC: offs.append(offs[-1]); continue
    offs.append(o)
# merge: snap offsets within 30 ms
segs = []
for (t, o, c), oo in zip(res, offs):
    if segs and abs(((oo - segs[-1][1] + L / SR / 2) % (L / SR)) - L / SR / 2) < 0.03: continue
    segs.append([t, oo])
print(k, "segments:", " | ".join(f"{t:.0f}s off {o:.2f}" for t, o in segs))
print("  win corr:", " ".join(f"{c:.2f}" for _, _, c in res))
HS = 44100; full = load(bedp, HS, False); Lf = len(full); nf = int(n / SR * HS) + HS
out = np.zeros(nf); xf = int(0.03 * HS)
bounds = [int(t * HS) for t, _ in segs] + [nf]; bounds[0] = 0
for i, (t, o) in enumerate(segs):
    a, b = bounds[i], bounds[i + 1]
    a2 = max(0, a - xf)
    idx = (np.arange(a2, b) + int(round(o * HS))) % Lf
    piece = full[idx]
    if i > 0:
        ramp = np.linspace(0, 1, a - a2) if a > a2 else np.array([])
        out[a2:a] = out[a2:a] * (1 - ramp) + piece[:a - a2] * ramp
        out[a:b] = piece[a - a2:]
    else: out[a:b] = piece
sf.write(f"music/{k}_aligned.wav", out.astype(np.float32), HS)
# check
al = load(f"music/{k}_aligned.wav", SR)[:n]
ws = []
for s in range(0, n - SR * 15, SR * 15):
    x, y = sv[s:s + SR * 15], al[s:s + SR * 15]; ws.append(f"{x @ y / np.sqrt((x @ x) * (y @ y) + 1e-12):.2f}")
print("  check 15s:", " ".join(ws))
