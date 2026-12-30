#!/usr/bin/python3
"""fixedge2.py cN SRC OLD_IN NEW_IN [SPEED]: som fixedge.py, men för klipp som blir för korta när resten av ett annat klipp
skärs bort: klippet börjar senare i filmen och klippet före ligger kvar lika mycket längre. Filmens längd ändras inte."""
import json, sys
B = '/tmp/claude-0/s/088234394265/scratchpad/b16p'; c, src, old, new = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4])
SP = float(sys.argv[5]) if len(sys.argv) > 5 else 0.87
for H in ('H1', 'H2', 'H3'):
    p = f'{B}/{c}/final/segs16_{H}.json'; S = json.load(open(p)); n = 0
    for i, g in enumerate(S):
        if g['src'] == src and abs(g['in'] - old) < 0.015:
            nd = (g['s1'] - 0.07 - new) / SP; d = g['dur'] - nd; pv = S[i - 1]
            assert 0 < d < 1.2 and nd >= 1.5 and pv['src'] not in ('OFFER', 'HOLE'), (c, H, d, nd, pv['src'])
            room = pv['s1'] - 0.05 - (pv['in'] + pv['dur'] * pv['speed'])            # källmaterial kvar i klippet före
            if room >= d * pv['speed']: pv['dur'] += d
            else:
                sp = (pv['s1'] - 0.05 - pv['in']) / (pv['dur'] + d); assert sp >= 0.85, (c, H, 'klippet före räcker inte', sp)
                pv['speed'] = round(sp, 4); pv['dur'] += d
            g['t0'] += d; g['dur'] = nd; g['in'] = new; g['speed'] = SP; n += 1
            e = f'{B}/{c}/final/edl16_{H}.txt'; t = open(e, encoding='utf-8').read()
            open(e, 'w', encoding='utf-8').write(t.replace(f'{src}@{old:.2f}', f'{src}@{new:.2f}'))
            print(c, H, 'rad', g['line'], f"klippet börjar {d:.2f} s senare, längd {nd:.2f} s, tempo {SP}; klippet före ({pv['src']}@{pv['in']:.2f}) är nu {pv['dur']:.2f} s, tempo {pv['speed']}")
    if n: json.dump(S, open(p, 'w'), ensure_ascii=False)
    else: print(c, H, 'ingen träff')
