#!/usr/bin/python3
"""freeze.py cN: skriver de granskade klippvalen (M-val och ersättare) som namngivna B-klipp i manus_src/cN.txt,
så att klipplistan inte ändras när verktyget eller klippurvalet ändras. Kroppen tas ur H1, hookraderna ur var sin hook."""
import json, sys, re
sys.path.insert(0, '/home/user/Admin/leverans/underlag/contentbank/tools'); import taxonomy
NAME = {t[1]: t[2] for t in taxonomy.TAX}
c = sys.argv[1]; p = f'/home/user/Admin/leverans/underlag/batch16/manus_src/{c}.txt'
L = open(p, encoding='utf-8').read().split('\n')
hook = {}; body = []; inh = False
for i, l in enumerate(L):
    if not l.strip() or l.startswith('@'): continue
    if l.startswith('== '): inh = l.startswith('== HOOKS'); continue
    if l.startswith('#H'): cur = l[1:3]; hook[cur] = []; continue
    (hook[cur] if inh else body).append(i)
def ref(i): return L[i].split('|', 1)[1].strip()
def frozen(orig, segs):
    parts = [x.strip() for x in (orig[:-2] if orig.endswith(' !') else orig).split(' + ')]; pp = [x for x in parts if re.match(r'P\d', x)]
    out = []; seen = set(); pdone = False
    for s in segs:
        if s['src'] == 'OFFER': out.append('OFFER'); continue
        if s['src'] == 'HOLE': continue
        k = (s['src'], s['s0'])
        if k in seen: continue
        seen.add(k)
        if s['kind'] == 'P':
            if not pdone: out += pp; pdone = True
            continue
        w = s.get('what', '')
        desc = NAME.get(s.get('motiv'), s.get('motiv', '')).lower() if (s['kind'] == 'ERS' or w.startswith('M ')) else w
        out.append(f"B {s['src']}@{s['in']:.2f} {s['dur']:.1f} {desc}")
    return ' + '.join(out) + (' !' if orig.endswith(' !') else '')
n = 0
for H in ('H1', 'H2', 'H3'):
    segs = json.load(open(f'{c}/build/segs16_{H}.json')); nh = len(hook[H]); idx = hook[H] + body
    lines = range(len(idx)) if H == 'H1' else range(nh)
    for j in lines:
        mine = [s for s in segs if s['line'] == j]
        if not mine or not any(s['kind'] == 'ERS' or s.get('what', '').startswith('M ') for s in mine): continue
        i = idx[j]; o = ref(i); f = frozen(o, mine)
        # samma hänvisning på följande rader i samma grupp
        k = j
        while k < len(idx) and ref(idx[k]) == o and (k == j or o.startswith(('P', 'OFFER'))):
            L[idx[k]] = L[idx[k]].split('|', 1)[0].rstrip() + ' | ' + f; n += 1; k += 1
            if H != 'H1' and k >= nh: break
open(p, 'w', encoding='utf-8').write('\n'.join(L)); print(c, n, 'rader låsta')
