#!/usr/bin/env python3
"""parse_manus14.py MANUS OUT_DIR -> takes.json (narrator takes + take 99 for DANNY lines) and seq.json (script order).
Lines 'DANNY: ...' are spoken by the second voice: left out of the narrator prompt and read in take 99."""
import json, re, sys
L = open(sys.argv[1], encoding='utf-8').read().split('\n')
takes = []; cur = None; hook = None; seq = []; dtake = None
for l in L:
    m = re.match(r'^TAGNING (\d+)', l)
    if m:
        cur = {'take': int(m.group(1)), 'tag': None, 'lines': [], 'labels': [], 'voice': 'N'}; takes.append(cur); hook = None; continue
    if l.startswith('DANNYS REPLIKER'):
        dtake = cur = {'take': 99, 'tag': None, 'lines': [], 'labels': [], 'voice': 'D'}; takes.append(cur); continue
    if re.match(r'^(Bild:|BILD|SKYLTAR|PÅSTÅENDEN|RÖSTREGI|NYA BILDER)', l): cur = None; continue
    if cur is None or not l.strip(): continue
    h = re.match(r'^(H[123]) \(', l)
    if h: hook = h.group(1); continue
    lab = hook if cur['take'] == 1 else 'body'
    if cur['take'] == 99:
        cur['lines'].append(l.strip()); cur['labels'].append('danny'); continue
    if l.startswith('DANNY:'):
        seq.append({'voice': 'D', 'text': l[6:].strip(), 'label': lab, 'take': cur['take']}); continue
    cur['lines'].append(l.strip()); cur['labels'].append(lab)
    seq.append({'voice': 'N', 'text': l.strip(), 'label': lab, 'take': cur['take'], 'k': len(cur['lines']) - 1})
if dtake:
    for s in seq:
        if s['voice'] == 'D':
            s['k'] = dtake['lines'].index(s['text']); s['take'] = 99
for t in takes: t['prompt'] = ' '.join(t['lines'])
json.dump(takes, open(sys.argv[2] + '/takes.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
json.dump(seq, open(sys.argv[2] + '/seq.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
tot = 0
for t in takes:
    tot += len(t['prompt']); print(t['take'], t['voice'], len(t['lines']), len(t['prompt']))
print('tecken', tot, 'meningar i manus', len(seq))
