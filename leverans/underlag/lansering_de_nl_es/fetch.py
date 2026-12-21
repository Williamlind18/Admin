#!/usr/bin/env python3
"""Download takes from a creative_get_flow_run_status result file; label them by prompt text.
usage: fetch.py STATUS.json [...]  -> takes/LANG_KEY_Gnn.mp3 + .words.json"""
import json, sys, subprocess, os, re
W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = json.load(open(f"{W}/paras.json"))
def norm(t): return re.sub(r"\s+", " ", t.strip())
p2l = {}
for lang in ("de", "nl", "es"):
    for key, groups in P.items():
        f = f"{W}/scripts/{lang}/{key}.txt"
        if not os.path.exists(f): continue
        L = [l.strip() for l in open(f, encoding="utf-8") if l.strip()]
        for g, ids in enumerate(groups, 1):
            if max(ids) < len(L): p2l[norm(" ".join(L[i] for i in ids))] = f"{lang}_{key}_G{g:02d}"
for f in sys.argv[1:]:
    d = json.load(open(f))
    print(f, "all_completed", d.get("all_completed"), "failures", d.get("has_failures"), "media", len(d.get("media", [])))
    for m in d.get("media", []):
        lab = p2l.get(norm(m.get("prompt") or ""))
        if not lab: print("unknown", m.get("generation_id"), (m.get("prompt") or "")[:70]); continue
        out = f"{W}/takes/{lab}.mp3"
        json.dump(m.get("words", []), open(f"{W}/takes/{lab}.words.json", "w"), ensure_ascii=False)
        json.dump({"generation_id": m.get("generation_id"), "duration": m.get("duration_secs")}, open(f"{W}/takes/{lab}.meta.json", "w"))
        if os.path.exists(out) and os.path.getsize(out) > 1000: print("have", lab); continue
        subprocess.run(["curl", "-sSL", "--retry", "3", "-o", out, m.get("master_url") or m.get("url") or m.get("download_url")], check=True)
        print("got", lab, m.get("duration_secs"), len(m.get("words", [])), "words")
