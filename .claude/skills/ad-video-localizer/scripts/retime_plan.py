"""Plan the voice on a RETIMED picture, for a 1:1 copy whose translation is longer than the original even
at tempo 1.08 (Uproot video71: Swedish ~16 % longer). Each block of sentences (the paragraph takes) starts where
its first original sentence starts (snapped to a scene cut within 0.9 s); a block's footage is slowed by a factor
(<= --smax) when the voice needs more time than the original at --tempo. The original end card is replaced by
our end still, which holds until the voice is done (+1.6 s). Nothing is cut from the script or the footage.
Needs WORK/sent/fused.json, WORK/orig_starts.json ({"1": 0.0, "2": 4.21, ...} original sentence starts, e.g.
from ocr_captions.py) and WORK/paras.json ([{"ids": [1..7]}, ...]) and WORK/analysis/info.json (scene cuts).
Writes WORK/sent/plan.json (for build_voiceover.py) and WORK/timemap.json (for retime_compose.py).
Usage (sentence clips; prefer place_takes.py for eleven_v4 paragraph takes): retime_plan.py WORK --end-card 270.0 [--tempo 1.08] [--smax 1.2] [--blocks 1-7,8-15,...]
Put the offer lines in their own last block: they may run on over the end still."""
import json, sys
W = sys.argv[1]
T = float(sys.argv[sys.argv.index('--tempo') + 1]) if '--tempo' in sys.argv else 1.065
SMAX = float(sys.argv[sys.argv.index('--smax') + 1]) if '--smax' in sys.argv else 1.22
GAP, LEAD, TAIL = 0.18, 0.05, 1.6
END_CARD = float(sys.argv[sys.argv.index('--end-card') + 1])   # original end card starts here
F = {s['id']: s for s in json.load(open(W + '/sent/fused.json'))['sentences']}
o = {int(k): v for k, v in json.load(open(W + '/orig_starts.json')).items()}
cuts = json.load(open(W + '/analysis/info.json')).get('scene_cuts') or []
if '--blocks' in sys.argv:   # e.g. --blocks 1-7,8-15,...,78-80,81-83 (give the offer lines their own block)
    blocks = [tuple(int(x) for x in b.split('-')) for b in sys.argv[sys.argv.index('--blocks') + 1].split(',')]
else:
    blocks = [(p['ids'][0], p['ids'][-1]) for p in json.load(open(W + '/paras.json'))]
def snap(t):
    c = min(cuts, key=lambda c: abs(c - t)) if cuts else t
    return c if abs(c - t) <= 0.9 else t
A = [0.0] + [snap(o[a]) for a, _ in blocks[1:]] + [END_CARD]
segs, items, t_new = [], [], 0.0
for k, (a, b) in enumerate(blocks):
    ids = list(range(a, b + 1))
    need = sum(F[i]['dur_eff'] for i in ids) + GAP * (len(ids) - 1) + (LEAD if k == 0 else GAP)
    L = A[k + 1] - A[k]
    last = k == len(blocks) - 1
    if last:   # offer lines: warehouse shots up to the end card (slowed at most SMAX), then our end still holds
        s = min(SMAX, max(1.0, need / (T * L))) if L > 0 else 1.0
        tempo = 1.0 if need <= L * s + 30 else T
        avail = None
    else:
        s = min(SMAX, max(1.0, need / (T * L)))
        tempo = max(1.0, need / (L * s))
    segs.append({'o0': round(A[k], 3), 'o1': round(A[k + 1], 3), 'n0': round(t_new, 3), 'factor': round(s, 4)})
    t = t_new + (LEAD if k == 0 else 0.0)
    if k > 0 and items:   # never start before the previous sentence ended + gap
        t = max(t, items[-1]['end'] + GAP)
    for i in ids:
        d = F[i]['dur_eff'] / tempo
        items.append({'id': i, 'start': round(t, 3), 'tempo': round(tempo, 4), 'end': round(t + d, 3)})
        t += d + GAP
    t_new += L * s
    print(f'block {a:2d}-{b:2d} orig {A[k]:6.2f}-{A[k+1]:6.2f} ({L:5.2f}s) need {need:5.2f}s  slow x{s:.3f}  tempo x{tempo:.3f}  '
          f'voice {items[-len(ids)]["start"]:6.2f}-{items[-1]["end"]:6.2f}  picture {segs[-1]["n0"]:6.2f}-{t_new:6.2f}')
endcard_start = t_new
video_dur = round(max(items[-1]['end'] + TAIL, endcard_start + 2.0), 2)
json.dump({'video_duration': video_dur, 'items': items, 'max_tempo': max(x['tempo'] for x in items), 'gap': GAP},
          open(W + '/sent/plan.json', 'w'), indent=1)
json.dump({'segments': segs, 'endcard_start': round(endcard_start, 3), 'video_duration': video_dur}, open(W + '/timemap.json', 'w'), indent=1)
late = [(x['id'], round(x['start'] - (segs[[j for j, (a, b) in enumerate(blocks) if a <= x['id'] <= b][0]]['n0'] + (o[x['id']] - A[[j for j, (a, b) in enumerate(blocks) if a <= x['id'] <= b][0]]) * segs[[j for j, (a, b) in enumerate(blocks) if a <= x['id'] <= b][0]]['factor']), 2)) for x in items]
print('end card at %.2f, video %.2f s, max tempo %.3f' % (endcard_start, video_dur, max(x['tempo'] for x in items)))
print('sentence start vs its original moment (new timeline), worst:', sorted(late, key=lambda z: -abs(z[1]))[:8])
