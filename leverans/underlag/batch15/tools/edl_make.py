#!/usr/bin/env python3
"""edl_make.py CONCEPT_DIR -> edl_H1/H2/H3.txt from edl_src.txt (hook lines 'H2.1 off src tin', body lines
'=Start of sentence text | off src tin'), using build/sent_H*.json for the sentence indices."""
import json, sys, os
W = sys.argv[1]
src = [l.rstrip('\n') for l in open(f'{W}/edl_src.txt', encoding='utf-8') if l.strip() and not l.startswith('#')]
takes = json.load(open(f'{W}/takes.json', encoding='utf-8'))
for H in ('H1', 'H2', 'H3'):
    p = f'{W}/build/sent_{H}.json'
    if not os.path.exists(p): continue
    sent = json.load(open(p, encoding='utf-8'))
    nh = sum(1 for s in sent if s.get('label') == H) if 'label' in sent[0] else sum(1 for l in takes[0]['labels'] if l == H)
    out = []; missing = []
    for l in src:
        if l.startswith('H'):
            hk, rest = l.split(None, 1); h, k = hk.split('.')
            if h == H: out.append(f'{int(k)} {rest}')
        elif l.startswith('='):
            key, rest = l[1:].split('|'); key = key.strip()
            idx = [s['i'] for s in sent if s['i'] >= nh and s['text'].startswith(key)]
            if len(idx) != 1: missing.append((key, len(idx))); continue
            out.append(f'{idx[0]} {rest.strip()}')
    body = [s for s in sent if s['i'] >= nh]
    covered = {int(o.split()[0]) for o in out}
    gaps = [s['i'] for s in sent if s['i'] not in covered]
    open(f'{W}/edl_{H}.txt', 'w').write('\n'.join(out) + '\n')
    print(H, len(out), 'rader; saknas', missing, '; meningar utan egen rad', gaps[:40])
