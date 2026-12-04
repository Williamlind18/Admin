"""LaMa masks for removing Uproot's text from the video59 SOURCE (no Vmake): caption pills (extent from where Vmake
changed the band, v59_diff.json, padded to the pill edge, plus the white-pill detections), the red title banner, the
POV title, a one-frame pill at the top (3636) and the $800/$20 price graphic. The offer card (5859-5977) and the end
still (6318-) are covered by our own cards. usage: v59_masks_src.py diff.json srcpills.json OUT.json"""
import sys, json
d = {int(k): v for k, v in json.load(open(sys.argv[1])).items()}
sp = {int(k): [q for q in v if 740 <= q[1] <= 860] for k, v in json.load(open(sys.argv[2])).items()}
CARD = range(5859, 5978); END = 6318
Y0, Y1, PAD = 752, 846, 22
band = {}
for f, v in d.items():
    if f >= END or f in CARD: continue
    band[f] = [v[0] - PAD, v[2] + PAD]
for f, v in sp.items():
    if not v or f >= END or f in CARD: continue
    x0, x1 = min(q[0] for q in v) - 6, max(q[2] for q in v) + 6
    band[f] = [min(band.get(f, [x0, x1])[0], x0), max(band.get(f, [x0, x1])[1], x1)]
# fill short gaps (cut frames where neither detector fired) with the union of the neighbours
ks = sorted(band)
for a, b in zip(ks, ks[1:]):
    if 1 < b - a <= 7:
        u = [min(band[a][0], band[b][0]), max(band[a][1], band[b][1])]
        for g in range(a + 1, b):
            if g not in CARD: band[g] = u
M = {}
def add(f, r):
    M.setdefault(f, []).append([max(0, r[0]), max(0, r[1]), min(720, r[2]), min(1280, r[3])])
for f in sorted(band):
    u = list(band[f])
    for g in (f - 1, f + 1):  # pills change on cuts; cover the neighbour's extent too
        if g in band: u = [min(u[0], band[g][0]), max(u[1], band[g][1])]
    add(f, [u[0], Y0, u[1], Y1])
for f in range(0, 148):
    add(f, [110, 446, 610, 580])          # red title banner (our box is drawn over it)
for f in range(89, 148):
    add(f, [90, 2, 624, 62]); add(f, [156, 56, 570, 114])   # POV title, two lines
add(3636, [196, 271, 525, 345])          # one-frame pill near the top
for f in range(6036, 6126):
    add(f, [96, 432, 381, 589])          # red $800 + scribble
for f in range(6059, 6126):
    add(f, [414, 516, 684, 788])         # green $20 + ring
json.dump({str(k): v for k, v in sorted(M.items())}, open(sys.argv[3], 'w'))
print('frames', len(M), 'band frames', len(band))
