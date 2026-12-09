#!/usr/bin/env python3
"""NO/DA voice for one ad from paragraph takes: cut sentences with ElevenLabs' own word timings
(takes/<lang>_<key>_Gnn.words.json, delivered by creative_get_flow_run_status -> media[].words),
split, trim breaths, align words, plan each sentence on the Swedish sentence timing, build vo.wav.
usage (from nodk/): voice_r.py LANG KEY [--tmin 1.0 --gmax 1.2]
"""
import json, os, re, subprocess, sys, shutil
W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SK = "/home/user/Admin/.claude/skills/ad-video-localizer/scripts"
lang, k = sys.argv[1], sys.argv[2]
extra = sys.argv[3:]
os.chdir(W)


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        print(r.stdout[-3000:], r.stderr[-3000:]); raise SystemExit(f"failed: {' '.join(cmd[:3])}")
    return r.stdout + r.stderr


def norm(t):
    return re.sub(r"[^\wæøåäöé]", "", t.lower())


DERIVED = {"13_b6c1h1": [0, 1], "14_b6c1h2": [2], "15_b6c1h3": [3, 4]}  # hooks of 13_15; body = 5..


def split_key(k, SD):
    plan = json.load(open(f"takes_plan_{lang}.json"))[k]
    lines = [l.strip() for l in open(f"{lang}/{k}.txt", encoding="utf-8") if l.strip()]
    if os.path.exists(SD): shutil.rmtree(SD)
    os.makedirs(SD)
    for i, t in enumerate(lines):
        open(f"{SD}/{i:02d}.txt", "w", encoding="utf-8").write(t + "\n")
    log = []
    for g, ids in enumerate(plan, 1):
        take = f"takes/{lang}_{k}_G{g:02d}.mp3"
        words = [w for w in json.load(open(f"takes/{lang}_{k}_G{g:02d}.words.json")) if w.get("type", "word") == "word"]
        toks = []  # (sentence index within group, token)
        for j, i in enumerate(ids):
            toks += [(j, t) for t in lines[i].split()]
        if len(toks) != len(words):
            # fall back: greedy match on normalised text
            print(f"WARN {lang} {k} G{g}: {len(toks)} tokens vs {len(words)} words")
        cuts = []
        wi = 0
        for j in range(len(ids) - 1):
            n_tok = sum(1 for s, _ in toks if s <= j)
            last = words[n_tok - 1]; nxt = words[n_tok]
            if norm(last["text"]) != norm(toks[n_tok - 1][1]) or norm(nxt["text"]) != norm(toks[n_tok][1]):
                print(f"WARN {lang} {k} G{g} cut {j}: '{last['text']}'|'{nxt['text']}' vs '{toks[n_tok-1][1]}'|'{toks[n_tok][1]}'")
            cuts.append(round((last["end"] + nxt["start"]) / 2, 3))
            log.append(f"G{g} s{ids[j]:02d} end {last['end']:.2f} next {nxt['start']:.2f} gap {nxt['start']-last['end']:.2f}")
        sid = [f"{i:02d}" for i in ids]
        out = run([sys.executable, f"{W}/tools/split_takes.py", take, SD] + sid + (["--cuts", ",".join(map(str, cuts))] if cuts else []))
        log.append(out)
    open(f"{os.path.dirname(SD)}/split.log", "w").write("\n".join(log) + "\n")
    return lines


WD = f"work/{lang}/{k}"; SD = f"{WD}/sent"
if k in DERIVED:
    SRC = f"work/{lang}/13_15/sent"
    if not os.path.exists(f"{SRC}/62.mp3"):
        split_key("13_15", SRC)
    nsrc = len([f for f in os.listdir(SRC) if re.fullmatch(r"\d\d\.txt", f)])
    idx = DERIVED[k] + list(range(5, nsrc))
    if os.path.exists(SD): shutil.rmtree(SD)
    os.makedirs(SD)
    for j, i in enumerate(idx):
        for ext in ("txt", "mp3"):
            shutil.copy(f"{SRC}/{i:02d}.{ext}", f"{SD}/{j:02d}.{ext}")
    lines = [open(f"{SD}/{j:02d}.txt").read().strip() for j in range(len(idx))]
else:
    lines = split_key(k, SD)

run([sys.executable, f"{W}/tools/trim_breaths.py", SD])
for c in ("cache", ".cache"):
    shutil.rmtree(f"{SD}/{c}", ignore_errors=True)
alog = run([sys.executable, f"{SK}/align_words.py", SD, "--lang", "nb" if lang == "no" else "da"])
open(f"{WD}/align.log", "w").write(alog)
dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f"sv/{k}.mp4"],
                           capture_output=True, text=True).stdout)
args = dict(tmin="1.0", tmax="1.08", gmin="0.2", gmax="1.2", g0="0.3")
for a in range(0, len(extra), 2):
    args[extra[a].lstrip("-")] = extra[a + 1]
cmd = [sys.executable, f"{SK}/plan_on_reference.py", SD, f"sv/{k}.txt", "--video-duration", f"{dur:.3f}"]
for a, v in args.items():
    cmd += [f"--{a}", v]
pout = run(cmd)
open(f"{WD}/plan.log", "w").write(pout)
print(lang, k, pout.strip().splitlines()[-1] if pout.strip() else "")
run([sys.executable, f"{SK}/build_voiceover.py", SD, "--out", f"{WD}/vo.wav"])
shutil.copy(f"{SD}/../words_global.json" if os.path.exists(f"{SD}/../words_global.json") else f"{WD}/words_global.json",
            f"{WD}/words_global_raw.json")
run([sys.executable, f"{W}/tools/numbers_{lang}.py", f"{WD}/words_global.json"])
print(lang, k, "voice built", f"{dur:.2f}")
