#!/usr/bin/env python3
"""Split the soundtrack into vocals and everything else (music + SFX) with Demucs htdemucs.
Usage: PYTHONPATH=stub separate80.py IN.mp4 OUTDIR  -> OUTDIR/vocals.wav, OUTDIR/rest.wav, OUTDIR/mix.wav (44.1 kHz stereo)"""
import subprocess, sys, os, numpy as np, torch
from demucs.pretrained import get_model
from demucs.apply import apply_model
src, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)
SR = 44100
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", src, "-vn", "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
x = torch.from_numpy(np.frombuffer(raw, np.float32).reshape(-1, 2).T.copy())
torch.set_num_threads(4)
m = get_model("htdemucs"); m.eval()
ref = x.mean(0)
with torch.no_grad():
    y = apply_model(m, ((x - ref.mean()) / ref.std())[None], device="cpu", shifts=1, split=True, overlap=0.25, progress=False)[0]
y = y * ref.std() + ref.mean()
names = m.sources
voc = y[names.index("vocals")]
rest = sum(y[i] for i, n in enumerate(names) if n != "vocals")
def save(t, p):
    a = t.T.contiguous().numpy().astype(np.float32)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", p], input=a.tobytes(), check=True)
save(voc, f"{out}/vocals.wav"); save(rest, f"{out}/rest.wav"); save(x, f"{out}/mix.wav")
print("sources", names, "seconds", x.shape[1] / SR)
