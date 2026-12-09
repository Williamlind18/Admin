"""Run relabel.py for every label in labels/KEY.txt for NO and DA.  usage: labels_run.py KEY ORIG.mp4
Line: name|t0|t1|roi|sv lines...|no lines...|da lines...|ref  — the number of lines per language = number of sv lines,
so the line is split as: name,t0,t1,roi, then 3*n texts, then ref (may be empty)."""
import os, subprocess, sys
W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
k, orig = sys.argv[1], (os.path.abspath(sys.argv[2]) if sys.argv[2] != "none" else None)
for l in ("no", "da"):
    for d in ("vid", "orig"):
        os.makedirs(f"{W}/ovl/{l}/{d}", exist_ok=True)
    for d, s in (("vid", f"{W}/sv/{k}.mp4"), ("orig", orig or f"{W}/sv/{k}.mp4")):
        p = f"{W}/ovl/{l}/{d}/{k}.mp4"
        if not os.path.exists(p): os.symlink(s, p)
for line in open(f"{W}/labels/{k}.txt"):
    if not line.strip() or line.startswith("#"): continue
    f = [x.strip() for x in line.rstrip("\n").split("|")]
    name, t0, t1, roi, rest = f[0], f[1], f[2], f[3], f[4:]
    n = (len(rest) - 1) // 3
    sv, no, da, ref = rest[:n], rest[n:2*n], rest[2*n:3*n], rest[3*n]
    for lang, txt in (("no", no), ("da", da)):
        cmd = [sys.executable, f"{W}/tools/relabel.py", k, name, t0, t1, "--sv", "|".join(sv), "--da", "|".join(txt), "--roi", roi]
        if ref: cmd += ["--ref", ref]
        if orig is None: cmd += ["--nodiff"]
        r = subprocess.run(cmd, cwd=f"{W}/ovl/{lang}", capture_output=True, text=True)
        out = [x for x in (r.stdout + r.stderr).splitlines() if "frames" in x or "warning" in x or "Error" in x]
        print(lang, name, " / ".join(out) if out else (r.stderr[-300:]))
