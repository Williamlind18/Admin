#!/usr/bin/env python3
"""Fill short holes in a LaMa masks.json before inpainting.

Caption detection misses frames at caption changes and over busy backgrounds (a label full of
small print). lama_inpaint.py leaves an unmasked frame untouched, so each hole flashes the old
English caption for 1-15 frames. In video69 every hole of up to 45 frames between two masked
frames held a caption (42 holes, 179 frames).

For each hole of at most --max-gap frames this gives every frame in it the boxes of the masked
frames on both sides, merged per caption row and widened by --pad px (12 px for holes of 1-3 frames).

  bridge_masks.py masks.json --width 720 --height 900 --out masks_bridged.json
  bridge_masks.py masks.json --width 720 --height 900 --only-gaps --out gapmasks.json
      (only the hole frames: run lama_inpaint.py on an already cleaned video to patch it)
Then look at a frame from the middle of each listed hole in the source to confirm.
"""
import argparse, json

ap = argparse.ArgumentParser()
ap.add_argument("masks"); ap.add_argument("--out", required=True)
ap.add_argument("--width", type=int, required=True); ap.add_argument("--height", type=int, required=True)
ap.add_argument("--max-gap", type=int, default=45)
ap.add_argument("--pad", type=int, default=30)
ap.add_argument("--only-gaps", action="store_true")
a = ap.parse_args()

m = {int(k): v for k, v in json.load(open(a.masks)).items() if v}
last = max(m)
gaps, f = [], min(m)
while f <= last:
    if f not in m:
        g = f
        while g not in m:
            g += 1
        if g - f <= a.max_gap:
            gaps.append((f, g))
        f = g
    else:
        f += 1

out = {} if a.only_gaps else dict(m)
for s, e in gaps:
    groups = []
    for r in sorted(m[s - 1] + m[e], key=lambda r: r[1]):
        if groups and r[1] - max(q[3] for q in groups[-1]) < 40:
            groups[-1].append(r)
        else:
            groups.append([r])
    pad = a.pad if e - s > 3 else 12
    boxes = [[max(0, min(r[0] for r in g) - pad), max(0, min(r[1] for r in g) - 6),
              min(a.width, max(r[2] for r in g) + pad), min(a.height, max(r[3] for r in g) + 6)] for g in groups]
    for f in range(s, e):
        out[f] = boxes
    print(f"hole {s}-{e - 1} ({e - s} frames, {s / 30:.2f}s at 30 fps)")
json.dump({str(k): v for k, v in sorted(out.items())}, open(a.out, "w"))
print(f"{len(gaps)} holes, {sum(e - s for s, e in gaps)} frames filled -> {a.out}")
