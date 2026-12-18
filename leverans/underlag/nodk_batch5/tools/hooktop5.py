"""Move the captions of the hook sentences to the top (y), as in the Swedish b7 C4 ads.
usage: hooktop5.py KEY LANG YTOP"""
import json, re, sys
k, lang, ytop = sys.argv[1], sys.argv[2], float(sys.argv[3])
D = json.load(open('derived.json'))[k]; c = D['concept']
body0 = min(i for i in D['idx'] if all(i in json.load(open('derived.json'))[o]['idx'] for o, v in json.load(open('derived.json')).items() if v['concept'] == c))
nhook = sum(1 for i in D['idx'] if i < body0)
W = json.load(open(f'work/{lang}/{k}/words_global.json'))
hend = max(w['end'] for w in W if w['sent'] < nhook) + 0.05
p = f'work/{lang}/{k}/captions.ass'; L = open(p, encoding='utf-8').read().split('\n'); H = int(re.search(r'PlayResY: (\d+)', '\n'.join(L)).group(1))
def t2s(t): h, m, s = t.split(':'); return int(h) * 3600 + int(m) * 60 + float(s)
n = 0
for i, l in enumerate(L):
    if l.startswith('Dialogue:'):
        st = t2s(l.split(',')[1])
        if st < hend: L[i] = re.sub(r'\\pos\((\d+),(\d+)\)', lambda m: f'\\pos({m.group(1)},{round(H * ytop)})', l); n += 1
open(p, 'w', encoding='utf-8').write('\n'.join(L))
print(k, lang, 'hook sentences', nhook, 'hook end', round(hend, 2), 'moved', n)
