#!/usr/bin/env python3
"""Robust caption masks: a fixed centred caption band (widest caption + margin) whenever the Swedish SRT shows a phrase,
united with the detector's boxes (capmasks.py). Works on light backgrounds where the detector misses text.
usage: srtmasks.py KEY DETECTED.json OUT.json Y0 Y1"""
import json, subprocess, sys, re, numpy as np
k, det_p, out, y0f, y1f = sys.argv[1], sys.argv[2], sys.argv[3], float(sys.argv[4]), float(sys.argv[5])
o = json.loads(subprocess.run(["ffprobe","-v","error","-select_streams","v:0","-show_entries","stream=width,height,r_frame_rate,nb_frames","-of","json",f"sv/{k}.mp4"],capture_output=True,text=True).stdout)["streams"][0]
W, H = o["width"], o["height"]; a, b = o["r_frame_rate"].split("/"); fps = float(a)/float(b)
det = {int(f): r for f, r in json.load(open(det_p)).items()}
band = [r for rs in det.values() for r in rs if y0f*H <= (r[1]+r[3])/2 <= y1f*H and (r[2]-r[0]) < 0.95*W]
yc = float(np.median([(r[1]+r[3])/2 for r in band])); hh = float(np.percentile([r[3]-r[1] for r in band], 90))
ww = float(np.percentile([r[2]-r[0] for r in band], 97))
padx, pady = int(0.02*W), int(0.012*H)
R = [max(0, int(W/2 - ww/2 - padx)), max(0, int(yc - hh/2 - pady)), min(W, int(W/2 + ww/2 + padx)), min(H, int(yc + hh/2 + pady))]
def t(s): h, m, rest = s.split(":"); sec, ms = rest.split(","); return int(h)*3600 + int(m)*60 + int(sec) + int(ms)/1000
ev = re.findall(r"(\d\d:\d\d:\d\d,\d\d\d) --> (\d\d:\d\d:\d\d,\d\d\d)", open(f"sv/{k}.srt", encoding="utf-8").read())
masks = {f: list(r) for f, r in det.items()}
nf = int(o.get("nb_frames") or 0) or int(max(t(e) for _, e in ev) * fps) + 10
for s, e in ev:
    for f in range(max(0, int(t(s)*fps) - 2), min(nf, int(t(e)*fps) + 3)):
        masks.setdefault(f, [])
        if R not in masks[f]: masks[f].append(R)
json.dump({str(f): r for f, r in sorted(masks.items())}, open(out, "w"))
print(k, "band", R, "yc", round(yc), "h90", round(hh), "w97", round(ww), "events", len(ev), "frames", len(masks))
