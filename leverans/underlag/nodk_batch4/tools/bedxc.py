"""Full-signal cross-correlation of a (tiled) bed against the Swedish ad audio; prints best lag and windowed corr at that lag."""
import subprocess, sys, numpy as np
k, bedp = sys.argv[1], sys.argv[2]; SR = 4000
def load(f):
    a = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", f, "-ac", "1", "-ar", str(SR), "-af", "highpass=f=60,lowpass=f=1800", "-f", "f32le", "-"], capture_output=True).stdout
    return np.frombuffer(a, np.float32).astype(np.float64)
sv = load(f"sv/{k}.mp4"); bed = load(bedp); n = len(sv); L = len(bed)
tiled = np.tile(bed, n // L + 2)
F = np.fft.rfft; N2 = 1 << int(np.ceil(np.log2(len(tiled) + n)))
xc = np.fft.irfft(F(tiled, N2) * np.conj(F(sv, N2)), N2)[:L]
lag = int(np.argmax(xc)); al = tiled[lag:lag + n]
w = []
for t in range(0, n // SR - 10, 15):
    x, y = sv[t * SR:(t + 15) * SR], al[t * SR:(t + 15) * SR]; w.append(f"{x @ y / np.sqrt((x @ x) * (y @ y)):.2f}")
x0 = tiled[0:n]; c0 = sv @ x0 / np.sqrt((sv @ sv) * (x0 @ x0))
print(k, f"lag {lag / SR:.3f}s corr {sv @ al / np.sqrt((sv @ sv) * (al @ al)):.3f} | lag0 corr {c0:.3f} | win", ' '.join(w))
