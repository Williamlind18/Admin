#!/usr/bin/python3
"""Download finished ElevenLabs generations (audio + word times) named by a {generation_id: name} map.
usage: dl7.py STATUS.json MAP.json  -> takes/<name>.mp3 + takes/<name>.words.json (URLs are never printed)"""
import json, sys, subprocess, os
T = '/tmp/claude-0/s/088234394265/scratchpad/nodk7/takes'
d = json.load(open(sys.argv[1])); mp = json.load(open(sys.argv[2]))
for m in d['media']:
    g = m['generation_id']
    if g not in mp: continue
    n = mp[g]; out = f'{T}/{n}.mp3'
    if not os.path.exists(out):
        r = subprocess.run(['curl', '-s', '-f', '-o', out, m['url']])
        if r.returncode: print('FAILED', n); continue
    json.dump(m['words'], open(f'{T}/{n}.words.json', 'w'), ensure_ascii=False)
    print(n, m['duration_secs'], 's', len([w for w in m['words'] if w.get('type', 'word') == 'word']), 'words')
