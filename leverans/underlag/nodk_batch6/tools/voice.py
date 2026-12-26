#!/usr/bin/env python3
"""Split paragraph takes into sentences (ElevenLabs word times), plan them on the Swedish sentence starts and check the flow.
usage: voice.py LANG KEY [--build] [--gmin 0.15]
Writes work/LANG/KEY/sent/NN.mp3, fused.json, plan.json; prints the gate line and per-sentence fit (natural length vs Swedish slot)."""
import json, os, re, sys, subprocess, argparse
import numpy as np, soundfile as sf, librosa
from scipy.optimize import minimize
W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SK = "/home/user/Admin/.claude/skills/ad-video-localizer/scripts"
SR = 44100
ap = argparse.ArgumentParser(); ap.add_argument("lang"); ap.add_argument("key")
ap.add_argument("--build", action="store_true"); ap.add_argument("--gmin", type=float, default=0.15)
ap.add_argument("--tmin", type=float, default=1.0); ap.add_argument("--tmax", type=float, default=1.075)
ap.add_argument("--quiet", action="store_true")
a = ap.parse_args()
lang, key = a.lang, a.key
L = [l.strip() for l in open(f"{W}/scripts/{lang}/{key}.txt", encoding="utf-8") if l.strip()]
ref = [l.rstrip("\n").split("\t") for l in open(f"{W}/ref/{key}.txt", encoding="utf-8") if l.strip()]
S = np.array([float(r[1]) for r in ref]); E = np.array([float(r[2]) for r in ref])
assert len(L) == len(ref), (len(L), len(ref))
groups = json.load(open(f"{W}/paras.json"))[key]
vdur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f"{W}/sv/{key}.mp4"], capture_output=True, text=True).stdout)
WD = f"{W}/work/{lang}/{key}"; SD = f"{WD}/sent"; os.makedirs(SD, exist_ok=True)
def norm(t): return re.sub(r"[^\w]", "", t.lower())
fused, para_of, warn = [], {}, []
for g, ids in enumerate(groups, 1):
    tk = f"{W}/takes/{lang}_{key}_G{g:02d}"
    y, _ = librosa.load(tk + ".mp3", sr=SR, mono=True)
    words = [w for w in json.load(open(tk + ".words.json")) if w.get("type", "word") == "word"]
    toks = [(j, t) for j, i in enumerate(ids) for t in L[i].split() if norm(t)]
    if len(toks) != len(words): warn.append(f"G{g}: {len(toks)} tokens vs {len(words)} words")
    # sentence word index ranges, matched by count
    pos, ranges = 0, []
    for j, i in enumerate(ids):
        n = sum(1 for t in L[i].split() if norm(t)); ranges.append((pos, pos + n - 1)); pos += n
    hop = int(0.005 * SR)
    rms = librosa.feature.rms(y=y, frame_length=2 * hop, hop_length=hop)[0]
    cuts = [0.0]
    for j in range(len(ids) - 1):
        lw, nw = words[min(ranges[j][1], len(words) - 1)], words[min(ranges[j + 1][0], len(words) - 1)]
        if norm(lw["text"]) != norm(L[ids[j]].split()[-1]) or norm(nw["text"]) != norm(L[ids[j + 1]].split()[0]):
            warn.append(f"G{g} cut {ids[j]}: '{lw['text']}'|'{nw['text']}'")
        t0, t1 = lw["end"], max(nw["start"], lw["end"] + 0.01)
        f0, f1 = int(t0 * SR / hop), max(int(t1 * SR / hop), int(t0 * SR / hop) + 1)
        k = f0 + int(np.argmin(rms[f0:f1 + 1])) if f1 > f0 else f0
        cuts.append(k * hop / SR)
    cuts.append(len(y) / SR)
    for j, i in enumerate(ids):
        c0, c1 = cuts[j], cuts[j + 1]
        seg = y[int(c0 * SR):int(c1 * SR)]
        sf.write(f"{SD}/{i:02d}.wav", seg, SR)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{SD}/{i:02d}.wav", "-b:a", "320k", f"{SD}/{i:02d}.mp3"], check=True)
        os.remove(f"{SD}/{i:02d}.wav")
        ws = [dict(w=w["text"], start=round(max(0, w["start"] - c0), 3), end=round(min(c1, w["end"]) - c0, 3))
              for w in words[ranges[j][0]:ranges[j][1] + 1]]
        if not ws: warn.append(f"no words s{i}"); continue
        # refine bounds with energy: onset/offset within the clip
        r = librosa.feature.rms(y=seg, frame_length=2 * hop, hop_length=hop)[0]
        thr = max(r.max() * 0.06, 1e-4)
        act = np.where(r > thr)[0]
        a0 = min(ws[0]["start"], act[0] * hop / SR) if len(act) else ws[0]["start"]
        a1 = max(ws[-1]["end"], (act[-1] + 1) * hop / SR) if len(act) else ws[-1]["end"]
        a0 = max(a0, ws[0]["start"] - 0.12); a1 = min(a1, ws[-1]["end"] + 0.15)
        pauses = [(ws[k]["end"], ws[k + 1]["start"]) for k in range(len(ws) - 1) if ws[k + 1]["start"] - ws[k]["end"] > 0.30]
        dur = (a1 - a0) - sum((pe - ps) - 0.22 for ps, pe in pauses)
        fused.append(dict(id=i, text=L[i], bounds=[round(a0, 3), round(a1, 3)], words=ws, pauses=pauses, dur_eff=round(dur, 3)))
        para_of[i] = g - 1
fused.sort(key=lambda s: s["id"])
json.dump({"sentences": fused}, open(f"{SD}/fused.json", "w"), ensure_ascii=False, indent=1)
n, P = len(fused), len(groups)
d = np.array([s["dur_eff"] for s in fused]); pidx = np.array([para_of[i] for i in range(n)])
allowed = np.array([max(0.5, (S[i + 1] - E[i]) + 0.25) - 0.03 for i in range(n - 1)])
def unpack(x): return x[:n], x[n:]
def obj(x):
    s, T = unpack(x)
    return ((s - S) ** 2).sum() + 0.5 * ((T - T.mean()) ** 2).sum()
cons = []
for i in range(n - 1):
    cons.append({"type": "ineq", "fun": lambda x, i=i: x[i + 1] - x[i] - d[i] / x[n + pidx[i]] - a.gmin})
    cons.append({"type": "ineq", "fun": lambda x, i=i: allowed[i] - (x[i + 1] - x[i] - d[i] / x[n + pidx[i]])})
for p in range(P - 1):
    cons.append({"type": "ineq", "fun": lambda x, p=p: 0.025 - (x[n + p + 1] - x[n + p])})
    cons.append({"type": "ineq", "fun": lambda x, p=p: 0.025 + (x[n + p + 1] - x[n + p])})
cons.append({"type": "ineq", "fun": lambda x: vdur - 0.15 - (x[n - 1] + d[n - 1] / x[n + P - 1])})
bounds = [(0.0, vdur)] * n + [(a.tmin, a.tmax)] * P
x0 = np.concatenate([S, np.full(P, 1.03)])
best = None
# exact start: bounded linear least squares on (s0, gaps) for one fixed tempo; SLSQP alone can stall far from the optimum
from scipy.optimize import lsq_linear
def lsq_start(T0):
    A = np.tril(np.ones((n, n)))
    lo = np.concatenate([[0.0], d[:-1] / T0 + a.gmin]); hi = np.concatenate([[vdur], d[:-1] / T0 + allowed])
    hi = np.maximum(hi, lo + 1e-6)
    g = lsq_linear(A, S, bounds=(lo, hi)).x
    return np.concatenate([np.cumsum(g), np.full(P, T0)])
for T0 in (1.0, 1.03, 1.06):
    xs = lsq_start(T0)
    viol = sum(max(0, -c["fun"](xs)) for c in cons)
    if best is None or (round(viol, 6), obj(xs)) < best[0]: best = ((round(viol, 6), obj(xs)), xs)
    r = minimize(obj, xs, method="SLSQP", bounds=bounds, constraints=cons, options=dict(maxiter=600, ftol=1e-9))
    viol = sum(max(0, -c["fun"](r.x)) for c in cons)
    if (round(viol, 6), r.fun) < best[0]: best = ((round(viol, 6), r.fun), r.x)
for T0 in (1.0, 1.03, 1.06):
    x0[n:] = T0
    r = minimize(obj, x0, method="SLSQP", bounds=bounds, constraints=cons, options=dict(maxiter=600, ftol=1e-9))
    viol = sum(max(0, -c["fun"](r.x)) for c in cons)
    if (round(viol, 6), r.fun) < best[0]: best = ((round(viol, 6), r.fun), r.x)
s, T = unpack(best[1])
items = []
for i in range(n):
    t = float(T[pidx[i]]); items.append(dict(id=i, start=round(float(s[i]), 3), tempo=round(t, 4), end=round(float(s[i] + d[i] / t), 3)))
json.dump({"video_duration": vdur, "items": items}, open(f"{SD}/plan.json", "w"), indent=1)
open(f"{WD}/ref.txt", "w").write("".join("\t".join(r) + "\n" for r in ref))
out = subprocess.run([sys.executable, f"{SK}/check_vo_flow.py", SD, f"{WD}/ref.txt", "--label", f"{lang} {key}"], capture_output=True, text=True).stdout
print(out.strip())
for w_ in warn: print("WARN", w_)
if not a.quiet:
    print(" i  slot   nat  ratio  start-dev  tempo  | text")
    for i in range(n):
        slot = (S[i + 1] - S[i] - 0.2) if i + 1 < n else (E[i] - S[i])
        sv = E[i] - S[i]
        print(f"{i:2d} {sv:5.2f} {d[i]:5.2f} {d[i]/sv:5.2f}  {s[i]-S[i]:+6.2f}   {T[pidx[i]]:.3f} | {L[i][:70]}")
    print(f"total natural {d.sum():.1f} s vs Swedish speech {(E-S).sum():.1f} s, ratio {d.sum()/(E-S).sum():.3f}")
if a.build and out.startswith(f"{lang} {key}: OK"):
    r = subprocess.run([sys.executable, f"{SK}/build_voiceover.py", SD, "--out", f"{WD}/vo.wav"], capture_output=True, text=True)
    print(r.stdout.strip(), r.stderr.strip()[-500:])
