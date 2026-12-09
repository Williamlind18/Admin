#!/usr/bin/env python3
"""Download TTS takes from a creative_get_flow_run_status result file.
Usage: fetch_takes.py STATUS.json  (maps generation_id -> label via nodes_r*.txt + gens_r*.txt)"""
import json, sys, subprocess, os, glob
W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
node2label = {}
for f in glob.glob(f"{W}/nodes_r*.txt"):
    for l in open(f):
        p = l.split()
        if len(p) == 4: node2label[p[3]] = f"{p[0]}_{p[1]}_{p[2]}"
gen2label = {}
for f in glob.glob(f"{W}/gens_r*.txt"):
    for l in open(f):
        p = l.split()
        if len(p) == 3 and p[0] in node2label: gen2label[p[1]] = node2label[p[0]]
prompt2label = {}
for f in glob.glob(f"{W}/assign_r*.json"):
    for a in json.load(open(f)):
        prompt2label[a["text"].strip()] = f"{a['lang']}_{a['key']}_G{a['g']:02d}"
d = json.load(open(sys.argv[1]))
for m in d.get("media", []):
    g = m["generation_id"]; lab = gen2label.get(g) or prompt2label.get((m.get("prompt") or "").strip())
    if not lab: print("unknown", g); continue
    out = f"{W}/takes/{lab}.mp3"
    json.dump(m.get("words", []), open(f"{W}/takes/{lab}.words.json", "w"), ensure_ascii=False)
    if os.path.exists(out) and os.path.getsize(out) > 1000: print("have", lab); continue
    url = m.get("master_url") or m["url"]
    subprocess.run(["curl", "-sSL", "--retry", "3", "-o", out, url], check=True)
    print("got", lab, m.get("duration_secs"), os.path.getsize(out))
