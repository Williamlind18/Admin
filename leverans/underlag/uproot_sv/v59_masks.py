"""LaMa masks for video59's Vmake output: the caption band (from v59_diff.json), the POV shield icon and the
$800/$20 price graphic. usage: v59_masks.py diff.json OUT.json"""
import sys, json
d = {int(k): v for k, v in json.load(open(sys.argv[1])).items()}
SKIP = range(5858, 5980)        # offer card, covered by our own card
END = 6318                      # end still, covered by our end card
M = {}
def add(f, r):
    if f < 0 or f >= END or f in SKIP: return
    M.setdefault(f, []).append([max(0, r[0]), max(0, r[1]), min(720, r[2]), min(1280, r[3])])
for f, v in d.items():
    for g in (f - 1, f, f + 1):
        add(g, [v[0] - 16, 756, v[2] + 16, 842])
# merge overlapping band boxes per frame into one
for f in M:
    L = M[f]; M[f] = [[min(q[0] for q in L), 756, max(q[2] for q in L), 842]]
for f in range(84, 153):        # shield icon left after the POV title
    add(f, [156, 54, 204, 110])
for f in range(6032, 6128):     # red $800 + strike
    add(f, [96, 432, 381, 585])
for f in range(6056, 6128):     # green $20 circle
    add(f, [414, 516, 684, 788])
json.dump({str(k): v for k, v in sorted(M.items())}, open(sys.argv[2], 'w'))
print('frames', len(M))
