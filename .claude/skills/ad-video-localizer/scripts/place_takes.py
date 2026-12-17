#!/usr/bin/env python3
"""Lay whole paragraph takes on a (retimed) picture WITHOUT cutting them into sentences.

Why: eleven_v4 paragraph takes often run sentences together with no real pause, and its word
timestamps can be ~0.1-0.3 s off. Cutting such a take into sentence clips (scribe_split.py,
split_takes.py) then lands some cuts inside words, and the user hears the voice "hacka" (video71:
8 of 82 cuts). Here every take stays one piece: only true silences (by energy) longer than
--max-pause are shortened to --keep (with short crossfades, never touching voice), and each take
gets one atempo factor.

Each paragraph is a block: it starts where its first sentence starts in the original (snapped to a
scene cut within 0.9 s). When the take needs more time than the original block at --tempo, the
block's footage is slowed (<= --smax, applied by retime_compose.py). The last paragraph may run on
over our end still (from --end-card, the original's end card).

Needs WORK/takes/PNN.mp3 + PNN_words.json (eleven_v4 word timestamps, 1:1 with the script's
whitespace tokens), WORK/paras.json ([{"ids": [1..7], "text": ...}]), WORK/script.txt,
WORK/orig_starts.json ({"1": 0.0, ...}), WORK/analysis/info.json (scene cuts).
Writes WORK/vo.wav (exactly the video length), WORK/words_global.json (w/start/end/sent, for
captions) and WORK/timemap.json (for retime_compose.py).

Usage: place_takes.py WORK --end-card 270.0 [--tempo 1.08] [--smax 1.2] [--max-pause 0.40] [--keep 0.28]
       [--allow-drift] [--smax-blocks 21:1.2] [--post-gap 5:2.5] [--post-filter filters.json]
"""
import argparse
import json
import os
import subprocess
import sys

import librosa
import numpy as np
import soundfile as sf

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import ffmpeg_exe  # noqa: E402

SR = 44100
FF = ffmpeg_exe()


def tighten(y, words, max_pause, keep):
    """Shorten silent runs (energy) longer than max_pause to keep; remap word times."""
    hop = int(0.01 * SR)
    rms = librosa.feature.rms(y=y, frame_length=2 * hop, hop_length=hop)[0]
    db = 20 * np.log10(rms + 1e-9)
    thr = np.percentile(db[db > db.max() - 60], 90) - 32     # ~32 dB under loud speech
    sil = db < thr
    runs, i = [], 0
    while i < len(sil):
        if sil[i]:
            j = i
            while j < len(sil) and sil[j]:
                j += 1
            if i > 0 and j < len(sil) and (j - i) * 0.01 > max_pause:
                runs.append((i * 0.01, j * 0.01))
            i = j
        else:
            i += 1
    X = int(0.012 * SR)
    out, removed, last = [], [], 0
    for a, b in runs:
        c0 = a + keep / 2
        c1 = b - keep / 2
        s0, s1 = int(c0 * SR), int(c1 * SR)
        seg = y[last:s0].copy()
        if out:
            f = np.linspace(0, 1, X)
            seg[:X] = seg[:X] * f + out[-1][-X:] * (1 - f)
            out[-1] = out[-1][:-X]
        out.append(seg)
        removed.append((c0, c1 - c0))
        last = s1
    seg = y[last:].copy()
    if out:
        f = np.linspace(0, 1, X)
        seg[:X] = seg[:X] * f + out[-1][-X:] * (1 - f)
        out[-1] = out[-1][:-X]
    out.append(seg)
    y2 = np.concatenate(out)
    xf = X / SR

    def remap(t):
        d = 0.0
        for c0, ln in removed:
            if t >= c0 + ln:
                d += ln + xf
            elif t > c0:
                d += t - c0
        return t - d
    w2 = [dict(w, start=remap(w["start"]), end=remap(w["end"])) for w in words]
    return y2, w2, sum(ln for _, ln in removed)


def atempo(y, f):
    if abs(f - 1) < 1e-4:
        return y
    tmp_in, tmp_out = "/tmp/_pt_in.wav", "/tmp/_pt_out.wav"
    sf.write(tmp_in, y, SR)
    subprocess.run([FF, "-v", "error", "-y", "-i", tmp_in, "-af", f"atempo={f:.5f}", tmp_out], check=True)
    z, _ = sf.read(tmp_out)
    return z


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("work")
    ap.add_argument("--end-card", type=float, required=True)
    ap.add_argument("--tempo", type=float, default=1.08)
    ap.add_argument("--smax", type=float, default=1.2)
    ap.add_argument("--max-pause", type=float, default=0.40)
    ap.add_argument("--keep", type=float, default=0.28)
    ap.add_argument("--lead", type=float, default=0.05)
    ap.add_argument("--tail", type=float, default=1.6)
    ap.add_argument("--gap", type=float, default=0.25, help="pause between two paragraphs")
    ap.add_argument("--post-filter", help="JSON {take number: ffmpeg audio filter}, applied after placing the take, "
                                          "e.g. an echo whose tail may ring into the next pause")
    ap.add_argument("--smax-blocks", default="", help="per-take limits for the footage slow-down, e.g. 15:1.4,16:1.6 "
                                                       "(1-based take numbers) where a line must end before a moment")
    ap.add_argument("--post-gap", default="", help="extra time after a take, inside its own block, e.g. 3:1.05,5:2.5 "
                                                   "(1-based): room for a sound effect such as a laugh or a cry")
    ap.add_argument("--allow-drift", action="store_true",
                    help="never speed a take beyond --tempo: a block that still does not fit runs on into the next "
                         "block (dialogue with many short lines), and the next block's footage is slowed to catch up")
    a = ap.parse_args()
    W = a.work
    paras = json.load(open(f"{W}/paras.json"))
    script = [x.strip() for x in open(f"{W}/script.txt", encoding="utf-8") if x.strip()]
    o = {int(k): v for k, v in json.load(open(f"{W}/orig_starts.json")).items()}
    cuts = json.load(open(f"{W}/analysis/info.json")).get("scene_cuts") or []

    def snap(t):
        c = min(cuts, key=lambda c: abs(c - t)) if cuts else t
        return c if abs(c - t) <= 0.9 else t
    A = [0.0] + [snap(o[p["ids"][0]]) for p in paras[1:]] + [a.end_card]
    post = json.load(open(a.post_filter)) if a.post_filter else {}
    smax_b = {int(x.split(":")[0]): float(x.split(":")[1]) for x in a.smax_blocks.split(",") if x}
    post_g = {int(x.split(":")[0]): float(x.split(":")[1]) for x in a.post_gap.split(",") if x}
    takes = []
    for i, p in enumerate(paras):
        y, _ = librosa.load(f"{W}/takes/P{i + 1:02d}.mp3", sr=SR, mono=True)
        words = [w for w in json.load(open(f"{W}/takes/P{i + 1:02d}_words.json")) if w.get("type", "word") == "word"]
        ntok = [len(script[j - 1].split()) for j in p["ids"]]
        if len(words) != sum(ntok):
            raise SystemExit(f"P{i + 1}: {len(words)} words vs {sum(ntok)} script tokens")
        sent = [sid for sid, n in zip(p["ids"], ntok) for _ in range(n)]
        words = [dict(w, sent=s) for w, s in zip(words, sent)]
        # trim leading/trailing silence
        idx = np.where(np.abs(y) > 10 ** (-50 / 20))[0]
        s0, s1 = max(0, idx[0] - int(0.02 * SR)), min(len(y), idx[-1] + int(0.08 * SR))
        y = y[s0:s1].copy()
        nf = int(0.01 * SR)
        y[:nf] *= np.linspace(0, 1, nf)
        y[-nf:] *= np.linspace(1, 0, nf)
        words =[dict(w, start=max(0.0, w["start"] - s0 / SR), end=w["end"] - s0 / SR) for w in words]
        y, words, cut = tighten(y, words, a.max_pause, a.keep)
        takes.append((y, words, cut))
    track = np.zeros(int((A[-1] * a.smax + 60) * SR))
    segs, words_out, t_new, prev_end = [], [], 0.0, 0.0
    for k, (y, words, cut) in enumerate(takes):
        L = A[k + 1] - A[k]
        need = len(y) / SR + (a.lead if k == 0 else a.gap)
        last = k == len(takes) - 1
        start = max(t_new + (a.lead if k == 0 else 0.0), prev_end + a.gap if k else 0.0)
        late = max(0.0, start - t_new) if a.allow_drift else 0.0
        smax = smax_b.get(k + 1, a.smax)
        pg = post_g.get(k + 1, 0.0)
        s = min(smax, max(1.0, (late + need) / (a.tempo * L) + pg / L))
        f = 1.0 if last and need <= L * s + 20 else max(1.0, min(a.tempo, need / (L * s)))
        if not last:
            f = max(1.0, (late + need) / max(0.1, L * s - pg))
            if a.allow_drift:
                f = min(a.tempo, f)
        z = atempo(y, f)
        o0 = int(start * SR)
        zz = z
        spec = post.get(str(k + 1), "")
        if spec.startswith("ir:"):      # ir:PATH:WET_DB[:GAIN_DB] - convolution reverb mixed under the dry take
            from scipy.signal import fftconvolve
            parts = spec.split(":")
            ir, _ = librosa.load(parts[1], sr=SR, mono=True)
            wet = fftconvolve(z, ir)
            wet *= 10 ** (float(parts[2]) / 20) * np.sqrt((z ** 2).mean()) / max(1e-9, np.sqrt((wet ** 2).mean()))
            zz = np.r_[z, np.zeros(len(wet) - len(z))] + wet
            if len(parts) > 3:
                zz *= 10 ** (float(parts[3]) / 20)
        elif spec:
            tin, tout = "/tmp/_pt_pf_in.wav", "/tmp/_pt_pf_out.wav"
            sf.write(tin, np.r_[z, np.zeros(int(0.8 * SR))], SR)
            subprocess.run([FF, "-v", "error", "-y", "-i", tin, "-af", spec, tout], check=True)
            zz, _ = sf.read(tout)
            zz = zz if zz.ndim == 1 else zz.mean(1)
        track[o0:o0 + len(zz)] += zz
        for w in words:
            words_out.append({"w": w["text"], "start": round(start + w["start"] / f, 3),
                              "end": round(start + w["end"] / f, 3), "sent": w["sent"]})
        prev_end = start + len(z) / SR + pg
        segs.append({"o0": round(A[k], 3), "o1": round(A[k + 1], 3), "n0": round(t_new, 3), "factor": round(s, 4)})
        print(f"P{k + 1:02d} orig {A[k]:6.2f}-{A[k + 1]:6.2f} ({L:5.2f}s) take {len(y) / SR:5.2f}s (-{cut:.2f}s pauses)  "
              f"slow x{s:.3f}  tempo x{f:.3f}  voice {start:6.2f}-{prev_end:6.2f}  picture {t_new:6.2f}-{t_new + L * s:6.2f}")
        t_new += L * s
    dur = round(max(prev_end + a.tail, t_new + 2.0), 2)
    track = track[:int(dur * SR)]
    pk = np.abs(track).max()
    if pk > 0.99:
        track *= 0.99 / pk
    sf.write(f"{W}/vo.wav", track, SR)
    json.dump(words_out, open(f"{W}/words_global.json", "w"), ensure_ascii=False, indent=0)
    json.dump({"segments": segs, "endcard_start": round(t_new, 3), "video_duration": dur},
              open(f"{W}/timemap.json", "w"), indent=1)
    print(f"end card at {t_new:.2f}, video {dur:.2f}s, voice ends {prev_end:.2f}s")


if __name__ == "__main__":
    main()
