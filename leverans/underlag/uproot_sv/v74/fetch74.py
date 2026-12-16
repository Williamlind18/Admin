import json, sys, subprocess
d = json.load(open(sys.argv[1]))
print('all_completed', d.get('all_completed'), 'failures', d.get('has_failures'))
rows = [l.split('|', 1)[1].strip() for l in open('script_v5.txt', encoding='utf-8').read().strip().splitlines()]
W = json.load(open('takes/words.json')) if __import__('os').path.exists('takes/words.json') else {}
for m in d.get('media', []):
    p = m['prompt'].strip()
    if p not in rows: print('no match', p[:40]); continue
    k = f'T{rows.index(p)+1:02d}'
    ws = [{'text': w['text'], 'start': w['start'], 'end': w['end']} for w in m['words'] if w.get('type', 'word') == 'word']
    assert [w['text'] for w in ws] == p.split(), (k, len(ws), len(p.split()))
    W[k] = ws
    r = subprocess.run(['curl', '-sS', '-o', f'takes/{k}.mp3', m['url']])
    print(k, 'ok', m['duration_secs'], 'words', len(ws), 'curl', r.returncode)
json.dump(W, open('takes/words.json', 'w'), ensure_ascii=False)
