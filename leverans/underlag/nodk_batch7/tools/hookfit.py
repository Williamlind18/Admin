#!/usr/bin/python3
"""Hook lengths in the takes vs the Swedish hook slots, plus each voice's syllable rate."""
import json, re, sys
sys.path.insert(0, '/tmp/claude-0/s/088234394265/scratchpad/nodk7'); from cfg10 import timing
W = '/tmp/claude-0/s/088234394265/scratchpad/nodk7'
H = json.load(open(f'{W}/scripts/hooks.json'))
def norm(t): return re.sub(r'[^\w]', '', t.lower())
def syl(s): return len(re.findall(r'[aeiouyæøåäöé]+', s.lower()))
rates = {}
for c in ['C1', 'C2', 'C3', 'C4', 'C5']:
    for lang in ['no', 'da']:
        ws = [w for w in json.load(open(f'{W}/takes/{lang}_{c}_hooks.words.json')) if w.get('type', 'word') == 'word' and norm(w['text'])]
        k = 0
        for h, line in enumerate(H[c][lang]):
            n = len([t for t in line.split() if norm(t)])
            seg = ws[k:k + n]; k += n
            d = seg[-1]['end'] - seg[0]['start']
            key = f'{c}H{h+1}'
            sv = timing(key)['V'] if key in ('C5H3',) or True else None
            try: V = timing(key)['V']
            except Exception: V = float('nan')
            ok = 'OK' if d / 1.075 <= V + 0.30 and d >= V - 0.45 else ('LONG' if d / 1.075 > V + 0.30 else 'SHORT')
            print(f'{lang} {key}: take {d:5.2f} s  sv {V:5.2f}  ratio {d/V:4.2f}  {ok}  first/last: {seg[0]["text"]} .. {seg[-1]["text"]}')
            rates.setdefault(lang + ('_w' if c in ('C4', 'C5') else '_m'), []).append((syl(line), d))
for k, v in rates.items():
    print(k, 'syll/s', round(sum(a for a, b in v) / sum(b for a, b in v), 2))
