#!/usr/bin/python3
"""Set up voice.py inputs for each batch 7 ad: scripts/LANG/KEY.txt, paras.json, takes/LANG_KEY_Gnn (hook cut from the
concept's hook take + shared body takes), sv/KEY.mp4 (the Swedish ad, for its length). usage: prep7.py LANG KEY"""
import json, os, re, sys, glob, subprocess
W = '/tmp/claude-0/s/088234394265/scratchpad/nodk7'
lang, key = sys.argv[1], sys.argv[2]; c, h = key[:2], int(key[3])
H = json.load(open(f'{W}/scripts/hooks.json'))
body = [l.strip() for l in open(f'{W}/scripts/{lang}/{c}_body.txt', encoding='utf-8') if l.strip()]
P = json.load(open(f'{W}/scripts/paras_{c}_{lang}.json'))
hook = H[c][lang][h - 1]
open(f'{W}/scripts/{lang}/{key}.txt', 'w', encoding='utf-8').write('\n'.join([hook] + body) + '\n')
pp = json.load(open(f'{W}/paras.json')) if os.path.exists(f'{W}/paras.json') else {}
pp[key] = [[0]] + [[i + 1 for i in g] for g in P]
json.dump(pp, open(f'{W}/paras.json', 'w'))
def norm(t): return re.sub(r'[^\w]', '', t.lower())
ws = [w for w in json.load(open(f'{W}/takes/{lang}_{c}_hooks.words.json')) if w.get('type', 'word') == 'word' and norm(w['text'])]
k = sum(len([t for t in H[c][lang][j].split() if norm(t)]) for j in range(h - 1)); n = len([t for t in hook.split() if norm(t)])
seg = ws[k:k + n]
a = max(0.0, seg[0]['start'] - 0.15, ws[k - 1]['end'] + 0.02 if k else 0.0)
b = seg[-1]['end'] + 0.25
if k + n < len(ws): b = min(b, ws[k + n]['start'] - 0.02)
src = f'{W}/takes/{lang}_{c}_hooks.mp3'; dst = f'{W}/takes/{lang}_{key}_G01'
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{a:.3f}', '-to', f'{b:.3f}', '-i', src, '-b:a', '320k', dst + '.mp3'], check=True)
json.dump([dict(text=w['text'], type='word', start=round(w['start'] - a, 3), end=round(w['end'] - a, 3)) for w in seg], open(dst + '.words.json', 'w'), ensure_ascii=False)
for g in range(2, len(P) + 2):
    for ext in ('.mp3', '.words.json'):
        s = f'{W}/takes/{lang}_{c}_G{g:02d}{ext}'; d = f'{W}/takes/{lang}_{key}_G{g:02d}{ext}'
        if os.path.lexists(d): os.remove(d)
        os.symlink(s, d)
svf = glob.glob(f'{W}/sv/nb10_{c}_H{h}_*_sv.mp4')
if svf and not os.path.lexists(f'{W}/sv/{key}.mp4'): os.symlink(svf[0], f'{W}/sv/{key}.mp4')
print(lang, key, 'hook', round(b - a, 2), 's;', len(body), 'body sentences;', len(P), 'body takes')
