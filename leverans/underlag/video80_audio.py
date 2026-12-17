#!/usr/bin/env python3
"""Soundtrack for video80: the original audio untouched, except the woman's English line at the start
("That damn stinking washing machine", 0.25-2.5 s). There the Demucs stem without vocals (music + effects) is used
and the Swedish line goes on top at the original voice's level; the original mix fades back in at 2.62-2.86 s.
Usage: audio80.py SRC.mp4 sep/rest.wav TAKE.mp3 OUT.wav [--start 0.22 --tempo 1.05]"""
import argparse, subprocess, numpy as np
ap = argparse.ArgumentParser()
ap.add_argument("src"); ap.add_argument("rest"); ap.add_argument("take"); ap.add_argument("out")
ap.add_argument("--start", type=float, default=0.22); ap.add_argument("--tempo", type=float, default=1.05)
ap.add_argument("--xf0", type=float, default=2.62); ap.add_argument("--xf1", type=float, default=2.86)
a = ap.parse_args()
SR = 48000
def load(p, af=None):
    cmd = ["ffmpeg", "-v", "error", "-i", p] + (["-af", af] if af else []) + ["-ac", "2", "-ar", str(SR), "-f", "f32le", "-"]
    return np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).copy()
mix = load(a.src)
rest = load(a.rest)[:len(mix)]
rest = np.pad(rest, ((0, len(mix) - len(rest)), (0, 0)))
voc_orig = load("sep/vocals.wav")[:len(mix)]
# the new line: trim to the speech, slight speed-up with atempo, level matched to the original voice
take = load(a.take, f"silenceremove=start_periods=1:start_threshold=-45dB,atempo={a.tempo}")
def rms(x):
    x = x.mean(1); x = x[np.abs(x) > 0.01]; return float(np.sqrt((x ** 2).mean()))
s0, s1 = int(0.25 * SR), int(2.5 * SR)
gain = rms(voc_orig[s0:s1]) / rms(take) * 10 ** (2.0 / 20)   # +2 dB so it carries over the lid slam
take *= gain
print(f"take {len(take)/SR:.2f}s after tempo, gain {20*np.log10(gain):+.1f} dB")
t = np.arange(len(mix)) / SR
w = np.clip((t - a.xf0) / (a.xf1 - a.xf0), 0, 1)[:, None]          # 0 = stem without the voice, 1 = original
w = 0.5 - 0.5 * np.cos(np.pi * w)
duck = np.ones(len(mix), np.float32)                                # dip the lid slam 4 dB under the last syllable
dk = np.clip(np.minimum((t - 1.72) / 0.06, (2.32 - t) / 0.08), 0, 1)
duck = 1 - (1 - 10 ** (-4 / 20)) * dk
out = rest * duck[:, None] * (1 - w) + mix * w
i0 = int(a.start * SR)
out[i0:i0 + len(take)] += take[:len(out) - i0]
# gentle look-ahead limiter on the first seconds only (the original already peaks at -0.4 dBFS there)
L = int(3.4 * SR)
pk = np.abs(out[:L]).max(1)
need = np.minimum(1.0, 0.89 / np.maximum(pk, 1e-6))                  # ceiling -1 dBFS
k = int(0.012 * SR)
from numpy.lib.stride_tricks import sliding_window_view
g = sliding_window_view(np.pad(need, (k, k), mode="edge"), 2 * k + 1).min(1)
ker = np.hanning(2 * k + 1); ker /= ker.sum()
g = np.convolve(np.pad(g, (k, k), mode="edge"), ker, mode="valid")
out[:L] *= np.minimum(g, need * 0 + 1)[:, None]
out[:L] = np.clip(out[:L], -0.891, 0.891) if np.abs(out[:L]).max() > 0.891 else out[:L]
print(f"limiter: max reduction {20*np.log10(g.min()):.1f} dB")
end = (i0 + len(take)) / SR
print(f"Swedish line {a.start:.2f}-{end:.2f} s; peak {20*np.log10(np.abs(out).max()):.1f} dBFS")
subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-c:a", "pcm_s16le", a.out],
               input=np.clip(out, -1, 1).astype(np.float32).tobytes(), check=True)
