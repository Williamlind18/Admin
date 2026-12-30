#!/usr/bin/python3
"""synccheck.py SEGS.json SENT.json: summan av klippen = filmens längd, och varje rads första bild ligger vid radens start i rösten."""
import json, sys
segs = json.load(open(sys.argv[1])); sent = json.load(open(sys.argv[2], encoding='utf-8'))
end_all = sent[-1]['end'] + 0.30 + 1.6
T = [0.0] + [max(0.0, s['start'] - 0.10) for s in sent[1:]] + [end_all]
tot = sum(s['dur'] for s in segs); worst = 0; bad = []
t = 0.0; first = {}
for s in segs:
    if abs(s['t0'] - t) > 0.011: bad.append(f"t0 {s['t0']:.2f} != {t:.2f} (rad {s['line']})")
    if s['line'] not in first: first[s['line']] = t
    t += s['dur']
for l, t0 in first.items():
    d = t0 - T[l]
    if abs(d) > abs(worst): worst = d
    if abs(d) > 0.75: bad.append(f"rad {l:02d} börjar {d:+.2f} s mot rösten")
print(f"{sys.argv[1]}: summa {tot:.2f} s, röst+slut {end_all:.2f} s, störst förskjutning {worst:+.2f} s" + (' | FEL: ' + '; '.join(bad[:6]) if bad or abs(tot - end_all) > 0.06 else ' | OK'))
