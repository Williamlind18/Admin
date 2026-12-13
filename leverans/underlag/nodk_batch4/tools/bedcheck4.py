import subprocess, sys, numpy as np
k, bedp = sys.argv[1], sys.argv[2]; SR = 8000
def load(f):
    a = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", f, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
    return np.frombuffer(a, np.float32).astype(np.float64)
sv = load(f"sv/{k}.mp4"); bed = load(bedp); n = min(len(sv), len(bed))
S = [tuple(map(float, l.split("\t")[1:3])) for l in open(f"sv/{k}.txt") if l.strip()]
mask = np.zeros(n, bool)
for (a, b), (c, d) in zip(S, S[1:]):
    if c - b > 0.12: mask[int((b + 0.04) * SR):int((c - 0.04) * SR)] = True
out = []
for t in range(0, n // SR, 15):
    m = mask[t * SR:(t + 15) * SR]; x = sv[t * SR:(t + 15) * SR][m]; y = bed[t * SR:(t + 15) * SR][m]
    out.append(f"{t}:{(x @ y / np.sqrt((x @ x) * (y @ y) + 1e-12)):.2f}" if m.sum() > SR // 4 else f"{t}:-")
print(k, ' '.join(out))
