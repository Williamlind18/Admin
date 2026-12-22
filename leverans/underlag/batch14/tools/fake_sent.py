#!/usr/bin/env python3
"""fake_sent.py CONCEPT_DIR [rate]: estimated sent_H1/H2/H3.json from seq.json (syllables / rate + 0.2 s gaps), to dry-run plans."""
import json, re, sys, os
W = sys.argv[1]; R = float(sys.argv[2]) if len(sys.argv) > 2 else 5.0
seq = json.load(open(f'{W}/seq.json', encoding='utf-8')); os.makedirs(f'{W}/build', exist_ok=True)
for H in ('H1', 'H2', 'H3'):
    t = 0.1; out = []
    for q in [q for q in seq if q['label'] in (H, 'body')]:
        d = len(re.findall(r'[aeiouyåäö]+', q['text'].lower())) / R + 0.15
        out.append({'i': len(out), 'take': q['take'], 'label': q['label'], 'text': q['text'], 'start': round(t, 3), 'end': round(t + d, 3)}); t += d + 0.22
    json.dump(out, open(f'{W}/build/sent_{H}.json', 'w'), ensure_ascii=False, indent=0)
    print(H, len(out), round(t, 1), 's')
