"""Third pass: captions run back to back in the original, so frames in short gaps between OCR segments (the OCR
could not read the caption on white backgrounds) and frames of segments whose box was only estimated from the
text get a wide strip mask. Output fix4.json for lama_inpaint.py (run on lama_fix.mp4)."""
import json
FPS = 2997 / 125; NB = 8643
WIDE = [30, 786, 690, 862]
segs = json.load(open("ocr/segs.json"))
fr = [(int(round(s["start"] * FPS)), min(NB, int(round(s["end"] * FPS)))) for s in segs]

m3 = {int(k): v[0] for k, v in json.load(open("masks3.json")).items()}
sus = set()
for (a0, a1), (b0, b1) in zip(fr, fr[1:]):
    if 0 < b0 - a1 <= int(2.5 * FPS):
        sus.update(range(max(0, a1 - 3), min(NB, b0 + 3)))
# segments without a reliable detection: their box is an estimate
est = json.load(open("est_segments.json"))
for a0, a1 in est:
    sus.update(range(max(0, a0 - 3), min(NB, a1 + 3)))
sus = {f for f in sus if not (7825 <= f <= 7900 or 8433 <= f <= 8615)}   # handled by render65.py
fix = {}
for f in sorted(sus):
    r = m3.get(f)
    u = WIDE if r is None else [min(r[0], WIDE[0]), min(r[1], WIDE[1]), max(r[2], WIDE[2]), max(r[3], WIDE[3])]
    fix[f] = [u]
json.dump(fix, open("fix4.json", "w"))
print("gap+estimated frames to redo:", len(fix))
