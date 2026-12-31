"""Opening music for ads whose first bed segment starts before bed time 1.0 s (the Swedish nb10 build played a later repeat
of the opening bars there, then cross-faded back at bed time 1.0). Finds that repeat by correlating the Swedish ad's first
seconds with the bed, and rewrites the start of music/KEY_aligned.wav.  usage: fixbed7.py KEY BED OFF"""
import subprocess, sys, numpy as np, soundfile as sf
k, bedp, off = sys.argv[1], sys.argv[2], float(sys.argv[3])
FORCE = float(sys.argv[4]) if len(sys.argv) > 4 else None   # known repeat offset (batch 10 cache)
SR = 4000; HS = 44100


def load(f, sr, filt=True):
    af = ["-af", "highpass=f=60,lowpass=f=1800"] if filt else []
    a = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", f, "-ac", "1", "-ar", str(sr)] + af + ["-f", "f32le", "-"],
                       capture_output=True).stdout
    return np.frombuffer(a, np.float32).astype(np.float64)


bed = load(bedp, SR); L = len(bed) / SR
offl = off - L if off > L / 2 else off          # linear bed time = t + offl
if offl >= 0.0:
    print(k, "no fix needed", offl); sys.exit()
T1 = 1.0 - offl                                  # output time where bed time reaches 1.0
sv = load(f"sv/{k}.mp4", SR)
w = int(max(1.6, T1 + 0.4) * SR); x = sv[:w]
best = (-2, None)
for P in np.arange(2.0, L - 4, 1 / SR * 8):
    j = int((offl + P) * SR)
    if j < 0: continue
    y = bed[j:j + w]
    if len(y) < w: break
    c = x @ y / np.sqrt((x @ x) * (y @ y) + 1e-12)
    if c > best[0]: best = (c, P)
c0, P = best
# fine search
for d in np.arange(-0.01, 0.01, 1 / SR):
    j = int((offl + P + d) * SR); y = bed[j:j + w]
    c = x @ y / np.sqrt((x @ x) * (y @ y) + 1e-12)
    if c > c0: c0, P2 = c, P + d
P = locals().get("P2", P)
if FORCE is not None:
    j = int((offl + FORCE) * SR); y = bed[j:j + w]; c0, P = x @ y / np.sqrt((x @ x) * (y @ y) + 1e-12), FORCE
print(f"{k}: bed starts at {offl:.2f}s, repeat at +{P:.3f}s (corr {c0:.2f}), cross-fade back at out {T1:.2f}s")
full = load(bedp, HS, False); Lf = len(full)
al, sr_ = sf.read(f"music/{k}_aligned.wav")
n = int((T1 + 0.05) * HS)
t = np.arange(n) / HS; tau = t + offl
alt = full[((tau + P) * HS).astype(int) % Lf]
main = al[:n]
wgt = np.clip((tau - 0.6) / 0.4, 0, 1); wgt = 0.5 - 0.5 * np.cos(np.pi * wgt)
al[:n] = alt * (1 - wgt) + main * wgt
sf.write(f"music/{k}_aligned.wav", al.astype(np.float32), HS)
