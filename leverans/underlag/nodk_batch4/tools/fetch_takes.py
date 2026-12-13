#!/usr/bin/env python3
"""Download TTS takes from creative_get_flow_run_status result files; label by prompt text (assign.json).
usage: fetch_takes.py STATUS.json [...]"""
import json, sys, subprocess, os
W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
p2l = {a['text'].strip(): f"{a['lang']}_{a['key']}_G{a['g']:02d}" for a in json.load(open(f'{W}/assign.json'))}
for f in sys.argv[1:]:
    d = json.load(open(f))
    print(f, 'all_completed', d.get('all_completed'), 'failures', d.get('has_failures'), 'media', len(d.get('media', [])))
    for m in d.get('media', []):
        lab = p2l.get((m.get('prompt') or '').strip())
        if not lab: print('unknown', m.get('generation_id'), (m.get('prompt') or '')[:60]); continue
        out = f'{W}/takes/{lab}.mp3'
        json.dump(m.get('words', []), open(f'{W}/takes/{lab}.words.json', 'w'), ensure_ascii=False)
        if os.path.exists(out) and os.path.getsize(out) > 1000: print('have', lab); continue
        subprocess.run(['curl', '-sSL', '--retry', '3', '-o', out, m.get('master_url') or m['url']], check=True)
        print('got', lab, m.get('duration_secs'), len(m.get('words', [])), 'words')
