#!/usr/bin/env python3
"""parse_manus.py MANUS OUT_DIR -> OUT_DIR/takes.json (take, tag, lines, labels, prompt), same shape as C1."""
import json, re, sys
L = open(sys.argv[1], encoding='utf-8').read().split('\n')
takes = []; cur = None; hook = None
for l in L:
    m = re.match(r'^TAGNING (\d+)', l)
    if m:
        cur = {'take': int(m.group(1)), 'tag': None, 'lines': [], 'labels': []}; takes.append(cur); hook = None; continue
    if re.match(r'^(BILD|SKYLTAR|PÅSTÅENDEN|RÖSTREGI|NYA BILDER|Ur materialet)', l): cur = None; continue
    if cur is None or not l.strip(): continue
    h = re.match(r'^(H[123]) \(', l)
    if h: hook = h.group(1); continue
    cur['lines'].append(l.strip()); cur['labels'].append(hook if cur['take'] == 1 else 'body')
for t in takes: t['prompt'] = ' '.join(t['lines'])
json.dump(takes, open(sys.argv[2] + '/takes.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
for t in takes: print(t['take'], len(t['lines']), len(t['prompt']), t['labels'][:7] if t['take'] == 1 else '')
