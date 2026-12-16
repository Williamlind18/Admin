"""whisperize.py IN OUT [gain_db]: make speech fully whispered with the WORLD vocoder - keep the spectral envelope,
set every frame unvoiced (f0 = 0, aperiodicity 1) and resynthesize, so no voiced (pitched) sound is left."""
import sys, numpy as np, soundfile as sf, librosa, pyworld as pw
x, sr = librosa.load(sys.argv[1], sr=44100); x = x.astype(np.float64)
f0, t = pw.harvest(x, sr, frame_period=5.0)
sp = pw.cheaptrick(x, f0, t, sr)
ap = np.ones_like(sp)
y = pw.synthesize(np.zeros_like(f0), sp, ap, sr, frame_period=5.0)
# match loudness of the input (RMS over active parts)
def arms(z):
    h = 441; k = len(z) // h; e = np.sqrt((z[:k*h].reshape(k, h) ** 2).mean(1)); return np.sqrt((e[e > e.max() * 0.05] ** 2).mean())
y = y * (arms(x) / max(1e-9, arms(y))) * 10 ** (float(sys.argv[3]) / 20 if len(sys.argv) > 3 else 0)
y = np.clip(y, -0.99, 0.99)
sf.write(sys.argv[2], y.astype(np.float32), sr)
print('written', sys.argv[2], round(len(y) / sr, 2))
