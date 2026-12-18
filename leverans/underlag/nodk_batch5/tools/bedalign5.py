"""Find where a (tiled) music bed sits in the Swedish ad (full cross-correlation) and write music/KEY_aligned.wav
(44.1 kHz mono, the tiled bed from that lag, the ad's length). usage: bedalign5.py KEY BED"""
import subprocess, sys, numpy as np, soundfile as sf
k, bedp = sys.argv[1], sys.argv[2]; SR = 4000
def load(f, sr, filt=True):
    af = ["-af", "highpass=f=60,lowpass=f=1800"] if filt else []
    a = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", f, "-ac", "1", "-ar", str(sr)] + af + ["-f", "f32le", "-"], capture_output=True).stdout
    return np.frombuffer(a, np.float32).astype(np.float64)
sv = load(f"sv/{k}.mp4", SR); bed = load(bedp, SR); n = len(sv); L = len(bed)
tiled = np.tile(bed, n // L + 2)
F = np.fft.rfft; N2 = 1 << int(np.ceil(np.log2(len(tiled) + n)))
xc = np.fft.irfft(F(tiled, N2) * np.conj(F(sv, N2)), N2)[:L]
lag = int(np.argmax(xc)); al = tiled[lag:lag + n]
w = []
for t in range(0, max(1, n // SR - 10), 15):
    x, y = sv[t * SR:(t + 15) * SR], al[t * SR:(t + 15) * SR]; w.append(f"{x @ y / np.sqrt((x @ x) * (y @ y) + 1e-12):.2f}")
c = sv @ al / np.sqrt((sv @ sv) * (al @ al))
# write aligned full-band bed
HS = 44100; full = load(bedp, HS, False); Lf = len(full); nf = int(n / SR * HS) + HS
lagf = int(round(lag / SR * HS)); tf = np.tile(full, nf // Lf + 3)[lagf:lagf + nf]
sf.write(f"music/{k}_aligned.wav", tf.astype(np.float32), HS)
print(k, f"lag {lag / SR:.3f}s (bed {L / SR:.1f}s) corr {c:.3f} | win", ' '.join(w))
