import json, sys, subprocess, os
d = json.load(open(sys.argv[1]))
rows = {l.split('|', 1)[1].strip(): i for i, l in enumerate(open('script_v2.txt', encoding='utf-8').read().strip().splitlines())}
W = json.load(open('takes/words.json')) if os.path.exists('takes/words.json') else {}
for m in d.get('media', []):
    p = m['prompt'].strip()
    if p not in rows: print('no match', p[:50]); continue
    k = f'T{rows[p]+1:02d}'
    ws = [{'text': w['text'], 'start': w['start'], 'end': w['end']} for w in m['words'] if not w['text'].startswith('[')]
    assert [w['text'] for w in ws] == p.split(), (k, len(ws))
    W[k] = ws
    r = subprocess.run(['curl', '-sS', '-o', f'takes/{k}.mp3', m['url']])
    print(k, m['duration_secs'], len(ws), r.returncode)
json.dump(W, open('takes/words.json', 'w'), ensure_ascii=False)
