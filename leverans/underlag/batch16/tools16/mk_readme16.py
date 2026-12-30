#!/usr/bin/python3
"""mk_readme16.py -> tabeller till leverans/batch16/README.md ur de låsta klipplistorna och kontrolloggen (skrivs till readme_tables.md)."""
import json, re, os
B = '/tmp/claude-0/s/088234394265/scratchpad/b16p'; U = '/home/user/Admin/leverans/underlag/batch16/manus_src'
C = {'c1': ('C1', 'etiketten', 'I4-b8.1C2', 'Etiketten', 'textfri_30_video52'), 'c2': ('C2', 'bortskankes', 'I8-b4C2', 'Bortskänkes', 'textfri_37_b4-C2_forpackningar'),
     'c3': ('C3', 'fel-rad', 'I2-video45', 'Fel råd', 'textfri_10_video45'), 'c4': ('C4', 'varje-sondag', 'I3-b3C3', 'Varje söndag', 'textfri_b3-C3'), 'c5': ('C5', 'fragan', 'I1-b5.1C3', 'Frågan', 'textfri_b5.1-C3')}
qa = {}
for l in open(f'{B}/qa_all16.log', encoding='utf-8'):
    m = re.match(r'(c\d) (H\d): ([\d.]+) s, (\S+) \S+, ([\d.]+) MB \| undertexter (\d+) \(högst (\d) ord\), ord utan undertext (\d+).*\| klipp (\d+), kortast ([\d.]+) s, median ([\d.]+) s, öppning ([\d.]+) s \| svarta partier (\d+)', l)
    if m: qa[(m.group(1), m.group(2))] = m.groups()[2:]
def mmss(s): s = float(s); return f'{int(s // 60)}:{int(s % 60):02d}'
def tm(s): return f'{int(s // 60)}:{s % 60:04.1f}'.replace('.', ',')
out = ['## Annonserna\n', '| Annonsgrupp | Fil (i `C#_<namn>/`) | Längd | Klipp | Kortaste klipp | Öppningsbild | Storlek |', '|---|---|---|---|---|---|---|']
for c, (num, slug, it, name, sp) in C.items():
    for H in ('H1', 'H2', 'H3'):
        q = qa.get((c, H))
        if not q: out.append(f'| ny batch 16 – {num} ({name}) | `nb16_{num}_{H}_{it}_sv.mp4` | (inte klar) | | | | |'); continue
        D, res, mb, ncap, mw, miss, ncl, short, med, opn, blk = q
        out.append(f"| ny batch 16 – {num} ({name}) | `{num}_{slug}/nb16_{num}_{H}_{it}_sv.mp4` | {mmss(D)} | {ncl} | {short.replace('.', ',')} s | {opn.replace('.', ',')} s | {mb.replace('.', ',')} MB |")
out += ['', '## De femton hooksen\n', '| | Hooken (det som sägs) | Öppningsbilden |', '|---|---|---|']
for c, (num, slug, it, name, sp) in C.items():
    hooks = {}; cur = None; inh = False
    for l in open(f'{U}/{c}.txt', encoding='utf-8'):
        l = l.rstrip('\n')
        if l.startswith('== '): inh = l.startswith('== HOOKS'); continue
        if l.startswith('#H'): cur = l[1:3]; hooks[cur] = []; continue
        if inh and cur and '|' in l: hooks[cur].append(l.split('|', 1)[0].strip())
    for H in ('H1', 'H2', 'H3'):
        s = json.load(open(f'{B}/{c}/final/segs16_{H}.json'))[0]
        desc = re.sub(r'^öppningsbild: ', '', s.get('what', '')); desc = desc[:1].upper() + desc[1:]
        out.append(f"| {num} {H} | {' '.join(hooks[H])} | {desc} (`{s['src']}` {tm(s['in'])}, {s['dur']:.1f} s)".replace('.', ',', 0) + ' |')
out += ['', '## Varifrån bilden kommer\n', '| | Klipp | Ur förälderns film | Ur contentbanken | Källfilmer | Medianlängd |', '|---|---|---|---|---|---|']
for c, (num, slug, it, name, sp) in C.items():
    s = json.load(open(f'{B}/{c}/final/segs16_H1.json')); cl = [x for x in s if x['src'] not in ('OFFER', 'HOLE')]
    own = [x for x in cl if x['src'] == sp or (c == 'c2' and x['src'] == 'textfri_b4-C2')]
    ta = sum(x['dur'] for x in cl); to = sum(x['dur'] for x in own); d = sorted(x['dur'] for x in cl)
    out.append(f"| {num} | {len(cl)} | {len(own)} klipp, {to:.0f} s ({100 * to / ta:.0f} %) | {len(cl) - len(own)} klipp, {ta - to:.0f} s | {len({x['src'] for x in cl})} | {d[len(d) // 2]:.1f} s |".replace('.', ','))
open(f'{B}/readme_tables.md', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out[-8:]))
