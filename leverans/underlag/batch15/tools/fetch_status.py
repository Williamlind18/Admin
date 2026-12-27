#!/usr/bin/env python3
"""fetch_status.py STATUS_FILE [concept ...] -> <concept>/takes/Tnn.mp3 + Tnn.words.json, matched by prompt text.
STATUS_FILE is a saved creative_get_flow_run_status result (JSON, or text that contains it)."""
import json, sys, os, subprocess, re
S = '/tmp/claude-0/s/088234394265/scratchpad/'
raw = open(sys.argv[1], encoding='utf-8').read()
try: d = json.loads(raw)
except Exception:
    i = raw.index('{'); d = json.loads(raw[i:raw.rindex('}') + 1])
if isinstance(d, list):  # harness may wrap as [{"type":"text","text":"..."}]
    d = json.loads(d[0]['text'])
args = [a for a in sys.argv[2:] if not a.startswith('--')]; concepts = args or ['c2', 'c3', 'c4', 'c5']
TD = next((a.split('=')[1] for a in sys.argv if a.startswith('--dir=')), 'takes')
p2 = {}
for c in concepts:
    for t in json.load(open(f'{S}{c}/takes.json', encoding='utf-8')):
        p2[t['prompt'].strip()] = (c, t['take'], t['prompt'].split())
GENS = next((a.split('=')[1].split(',') for a in sys.argv if a.startswith('--gens=')), None)
for m in d.get('media', []):
    if GENS and m['generation_id'] not in GENS: continue
    key = (m.get('prompt') or '').strip()
    if key not in p2: print('okänd', m['generation_id'], key[:50]); continue
    c, k, toks = p2[key]
    ws = [w for w in m.get('words', []) if w.get('type', 'word') == 'word' and not w['text'].startswith('[')]
    if len(ws) != len(toks):
        print(f'{c} T{k:02d}: {len(ws)} ord mot {len(toks)} i prompten, kontrollera'); 
    words = [{'text': t, 'start': w['start'], 'end': w['end']} for t, w in zip(toks, ws)] if len(ws) == len(toks) else \
            [{'text': w['text'], 'start': w['start'], 'end': w['end']} for w in ws]
    os.makedirs(f'{S}{c}/{TD}', exist_ok=True)
    json.dump(words, open(f'{S}{c}/{TD}/T{k:02d}.words.json', 'w'), ensure_ascii=False)
    out = f'{S}{c}/{TD}/T{k:02d}.mp3'
    with open(f'{S}{c}/{TD}/gens.txt', 'a') as f: f.write(f"T{k:02d} {m['generation_id']}\n")
    if os.path.exists(out) and os.path.getsize(out) > 1000 and '--force' not in sys.argv: print('har', c, k); continue
    subprocess.run(['curl', '-sSL', '--retry', '3', '-o', out, m.get('master_url') or m['url']], check=True)
    print('hämtad', c, f'T{k:02d}', m.get('duration_secs'), os.path.getsize(out))
