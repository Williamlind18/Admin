#!/usr/bin/env python3
"""NO/DA voice for one ad: split the concept's paragraph takes into sentences with ElevenLabs word timings,
pick this ad's sentences (derived.json), trim breaths, align words, plan on the Swedish sentence timing, build vo.wav.
usage (any cwd): voice4.py LANG AD [--tmin 1.0 --gmax 1.2 ...]"""
import json, os, re, subprocess, sys, shutil
W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SK = "/home/user/Admin/.claude/skills/ad-video-localizer/scripts"
PY = sys.executable
lang, ad = sys.argv[1], sys.argv[2]; extra = sys.argv[3:]
os.chdir(W)
def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        print(r.stdout[-3000:], r.stderr[-3000:]); raise SystemExit(f"failed: {' '.join(cmd[:3])}")
    return r.stdout + r.stderr
def norm(t): return re.sub(r"[^\wæøåäöé]", "", t.lower())
D = json.load(open("derived.json"))[ad]; c = D["concept"]
CS = f"work/{lang}/{c}/sent"
def split_concept():
    plan = json.load(open(f"takes_plan_{lang}.json"))[c]
    lines = [l.strip() for l in open(f"{lang}/{c}.txt", encoding="utf-8") if l.strip()]
    if os.path.exists(CS): shutil.rmtree(CS)
    os.makedirs(CS)
    for i, t in enumerate(lines): open(f"{CS}/{i:02d}.txt", "w", encoding="utf-8").write(t + "\n")
    log = []
    for g, ids in enumerate(plan, 1):
        take = f"takes/{lang}_{c}_G{g:02d}.mp3"
        words = [w for w in json.load(open(f"takes/{lang}_{c}_G{g:02d}.words.json")) if w.get("type", "word") == "word"]
        toks = [(j, t) for j, i in enumerate(ids) for t in lines[i].split()]
        if len(toks) != len(words): print(f"WARN {lang} {c} G{g}: {len(toks)} tokens vs {len(words)} words")
        cuts = []
        for j in range(len(ids) - 1):
            n = sum(1 for s, _ in toks if s <= j); last, nxt = words[n - 1], words[n]
            if norm(last["text"]) != norm(toks[n - 1][1]) or norm(nxt["text"]) != norm(toks[n][1]):
                print(f"WARN {lang} {c} G{g} cut {j}: '{last['text']}'|'{nxt['text']}' vs '{toks[n-1][1]}'|'{toks[n][1]}'")
            cuts.append(round((last["end"] + nxt["start"]) / 2, 3))
            log.append(f"G{g} s{ids[j]:02d} gap {nxt['start']-last['end']:.2f}")
        out = run([PY, f"{W}/tools/split_takes.py", take, CS] + [f"{i:02d}" for i in ids] + (["--cuts", ",".join(map(str, cuts))] if cuts else []))
        log.append(out)
    open(f"work/{lang}/{c}/split.log", "w").write("\n".join(log) + "\n")
nsent = len([l for l in open(f"{lang}/{c}.txt", encoding="utf-8") if l.strip()])
if not os.path.exists(f"{CS}/{nsent-1:02d}.mp3"): split_concept()
WD = f"work/{lang}/{ad}"; SD = f"{WD}/sent"
if os.path.exists(WD): shutil.rmtree(WD)
os.makedirs(SD)
for j, i in enumerate(D["idx"]):
    for ext in ("txt", "mp3"): shutil.copy(f"{CS}/{i:02d}.{ext}", f"{SD}/{j:02d}.{ext}")
run([PY, f"{W}/tools/trim_breaths.py", SD])
alog = run([PY, f"{SK}/align_words.py", SD, "--lang", "nb" if lang == "no" else "da"])
open(f"{WD}/align.log", "w").write(alog)
dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f"sv/{ad}.mp4"],
                           capture_output=True, text=True).stdout)
args = dict(tmin="1.0", tmax="1.08", gmin="0.2", gmax="1.2", g0="0.3")
for a in range(0, len(extra), 2): args[extra[a].lstrip("-")] = extra[a + 1]
cmd = [PY, f"{SK}/plan_on_reference.py", SD, f"sv/{ad}.txt", "--video-duration", f"{dur:.3f}"]
for a, v in args.items(): cmd += [f"--{a}", v]
pout = run(cmd); open(f"{WD}/plan.log", "w").write(pout)
print(lang, ad, pout.strip().splitlines()[-1] if pout.strip() else "")
run([PY, f"{SK}/build_voiceover.py", SD, "--out", f"{WD}/vo.wav"])
wg = f"{SD}/../words_global.json" if os.path.exists(f"{SD}/../words_global.json") else f"{WD}/words_global.json"
shutil.copy(wg, f"{WD}/words_global_raw.json")
run([PY, f"{W}/tools/numbers_{lang}.py", f"{WD}/words_global.json"])
print(lang, ad, "voice built", f"{dur:.2f}")
