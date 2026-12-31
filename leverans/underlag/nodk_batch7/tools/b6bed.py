"""Rebuild the batch 6 music bed (music120 loop) from 30 finished batch 6 mixes with different voices.
All mixes carry the same music at lag 0; the voices differ. Per STFT bin we take a low-percentile mix value after
per-mix gain normalisation, which keeps the music and drops the (sparse, differing) voices."""
import numpy as np, soundfile as sf, glob, librosa
sr = 22050; L = int(185.7 * sr); NF, HOP = 2048, 512
files = sorted(glob.glob('b6mix/m*.wav')) + ['b6mix/p_no.wav', 'b6mix/p_da.wav']
S = []
for f in files:
    x, _ = sf.read(f, dtype='float32'); x = x[:L]
    if len(x) < L: x = np.pad(x, (0, L - len(x)))
    S.append(librosa.stft(x, n_fft=NF, hop_length=HOP).astype(np.complex64))
S = np.stack(S)                                   # (n, F, T)
A = np.abs(S)
est = np.median(A, 0)
for it in range(3):
    strong = est > np.percentile(est, 70)
    g = np.array([np.percentile((A[i][strong] / (est[strong] + 1e-9)), 30) for i in range(len(S))])
    g /= np.median(g)
    An = A / g[:, None, None]
    est = np.percentile(An, 20, axis=0)
    print('gains', np.round(g, 2))
idx = np.argsort(An, axis=0)[int(0.2 * len(S))]   # mix at the 20th percentile per bin
pick = np.take_along_axis(S / g[:, None, None], idx[None], 0)[0]
y = librosa.istft(pick, hop_length=HOP, length=L)
y = y / (np.abs(y).max() + 1e-9) * 0.9
sf.write('music/bed_b6_rebuilt.wav', y, sr)
print('written', len(y) / sr)
