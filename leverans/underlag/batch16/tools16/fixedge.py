#!/usr/bin/python3
"""fixedge.py cN SRC OLD_IN NEW_IN: flyttar ett klipps startpunkt i de låsta listorna (final/segs16_H*.json) förbi rester av ett
annat klipp. Slutet ligger kvar om klippet räcker, annars saktas klippet (aldrig under 0,85)."""
import json, sys
B = '/tmp/claude-0/s/088234394265/scratchpad/b16p'; c, src, old, new = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4])
for H in ('H1', 'H2', 'H3'):
    p = f'{B}/{c}/final/segs16_{H}.json'; S = json.load(open(p)); n = 0
    for g in S:
        if g['src'] == src and abs(g['in'] - old) < 0.015:
            end = g['in'] + g['dur'] * g['speed']; lim = max(end, min(g.get('s1', end) - 0.07, new + g['dur'] * g['speed']))
            sp = round((lim - new) / g['dur'], 4)
            if sp < 0.85: print('FÖR KORT', c, H, 'rad', g['line'], 'tempo', sp, 'klippet', g.get('s0'), g.get('s1')); sys.exit(1)
            g['in'] = new; g['speed'] = min(sp, g['speed'] if g['speed'] > 1 else 1.0) if sp > 1 else sp; n += 1
            e = f'{B}/{c}/final/edl16_{H}.txt'; t = open(e, encoding='utf-8').read()
            t2 = t.replace(f'{src}@{old:.2f}', f'{src}@{new:.2f}'); open(e, 'w', encoding='utf-8').write(t2)
            print(c, H, 'rad', g['line'], f"in {old} -> {new}, tempo {g['speed']}, slut {new + g['dur'] * g['speed']:.2f} (klippet slutar {g.get('s1')})")
    if n: json.dump(S, open(p, 'w'), ensure_ascii=False)
    else: print(c, H, 'ingen träff')
