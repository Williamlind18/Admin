#!/usr/bin/python3
"""Swedish reference sentences (idx, start, end, text) on each nb10 ad's own timeline: [hook] + parent body sentences."""
import sys, re, glob, json
sys.path.insert(0, '/tmp/claude-0/s/088234394265/scratchpad/nodk7/tools'); sys.path.insert(0, '/tmp/claude-0/s/088234394265/scratchpad/nodk7')
import srtalign, manus
W = '/tmp/claude-0/s/088234394265/scratchpad/nodk7'
SVH = {}
for c in range(1, 6):
    L = open(f'{W}/sv/manus_b10_c{c}.txt', encoding='utf-8').read().split('\n')
    for i, l in enumerate(L):
        m = re.match(r'^H(\d) \(', l)
        if m: SVH[f'C{c}H{m.group(1)}'] = L[i + 1].strip()
BODY0 = {'C1': 1, 'C2': 2, 'C3': 2, 'C4': 1, 'C5': 1}
out = {}
for f in sorted(glob.glob(f'{W}/sv/nb10_C*_H*_sv.srt')):
    m = re.search(r'nb10_(C\d)_(H\d)_', f); c, h = m.group(1), m.group(2); key = c + h
    body = [s for t, s in manus.read(f'{W}/par/no_{c}.manus')][BODY0[c]:]
    sents = [SVH[key]] + body
    r = srtalign.starts(srtalign.parse_srt(f), sents)
    bad = [i for i, x in enumerate(r) if not x or x[2] < 0.6]
    with open(f'{W}/ref/{key}.txt', 'w', encoding='utf-8') as fo:
        for i, (s, x) in enumerate(zip(sents, r)):
            fo.write(f'{i}\t{x[0]:.3f}\t{x[1]:.3f}\t{s}\n')
    print(key, len(sents), 'sentences, weak matches:', bad, 'hook', r[0][:2], 'next', r[1][:2])
json.dump(SVH, open(f'{W}/ref/sv_hooks.json', 'w'), ensure_ascii=False, indent=1)
