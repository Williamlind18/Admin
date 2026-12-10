#!/usr/bin/env python3
"""save_takes.py MODULE -> takes/Tnn.mp3 + Tnn.words.json (words from the prompt, times from MODULE.W)"""
import json, sys, os, subprocess, importlib.util
W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
spec = importlib.util.spec_from_file_location("m", sys.argv[1]); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
takes = {t['take']: t for t in json.load(open(f"{W}/takes.json", encoding="utf-8"))}
for k, s in m.W.items():
    toks = ' '.join(takes[k]['lines']).split()
    nums = [float(x) for x in s.split()]
    assert len(nums) == 2 * len(toks), (k, len(nums) // 2, len(toks))
    words = [{"text": t, "start": nums[2*i], "end": nums[2*i+1]} for i, t in enumerate(toks)]
    for a, b in zip(words, words[1:]): assert b['start'] >= a['start'], (k, a, b)
    json.dump(words, open(f"{W}/takes/T{k:02d}.words.json", "w"), ensure_ascii=False)
    out = f"{W}/takes/T{k:02d}.mp3"
    if not (os.path.exists(out) and os.path.getsize(out) > 1000):
        subprocess.run(["curl", "-sSL", "--retry", "3", "-o", out, m.URL[k]], check=True)
    print(f"T{k:02d}", len(words), "ord, slut", words[-1]['end'])
