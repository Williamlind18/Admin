#!/usr/bin/python3
"""Predicted length of each body paragraph (syllables / measured voice rate) vs the Swedish span. usage: bodyfit.py C LANG [scriptfile]"""
import sys, re, json
sys.path.insert(0, '/tmp/claude-0/s/088234394265/scratchpad/nodk7/tools')
import manus
W = '/tmp/claude-0/s/088234394265/scratchpad/nodk7'
RATE = {('no', 'm'): 4.81, ('da', 'm'): 5.46, ('no', 'w'): 4.46, ('da', 'w'): 4.63}
SEX = {'C1': 'm', 'C2': 'm', 'C3': 'm', 'C4': 'w', 'C5': 'w', 'CP': 'm'}
BODY0 = {'C1': 1, 'C2': 2, 'C3': 2, 'C4': 1, 'C5': 1}
def syl(s):
    s = s.lower().replace('-', ' ')
    s = re.sub(r'\d+', lambda m: 'xa' * len(m.group()), s)
    return len(re.findall(r'[aeiouyæøåäöé]+', s))
c, lang = sys.argv[1], sys.argv[2]
if len(sys.argv) > 3: T = [l.strip() for l in open(sys.argv[3], encoding='utf-8') if l.strip()]
else: T = [t for t, s in manus.read(f'{W}/par/{lang}_{c}.manus')][BODY0[c]:]
ref = [l.rstrip('\n').split('\t') for l in open(f'{W}/ref/{c}H1.txt', encoding='utf-8')][1:]
assert len(ref) == len(T), (len(ref), len(T))
S = [float(r[1]) for r in ref]; E = [float(r[2]) for r in ref]; SV = [r[3] for r in ref]
rate = RATE[(lang, SEX[c])]
# paragraphs: break at Swedish pauses > 0.55 s, at 7 sentences, or at ~42 s of speech
paras, cur = [], [0]
for i in range(1, len(T)):
    gap = S[i] - E[i - 1]; span = E[i - 1] - S[cur[0]]
    if len(cur) >= 7 or (gap > 0.55 and len(cur) >= 4) or span > 38: paras.append(cur); cur = [i]
    else: cur.append(i)
paras.append(cur)
tot_p = tot_s = 0
for g, ids in enumerate(paras, 2):
    sv_span = E[ids[-1]] - S[ids[0]]
    pred = sum(syl(T[i]) / rate for i in ids) + 0.25 * (len(ids) - 1)
    tot_p += pred; tot_s += sv_span
    flag = 'LONG' if pred / sv_span > 1.06 else 'SHORT' if pred / sv_span < 0.94 else ''
    print(f'G{g:02d} s{ids[0]+1}-{ids[-1]+1} sv {sv_span:5.1f}s pred {pred:5.1f}s ratio {pred/sv_span:4.2f} {flag}')
    if len(sys.argv) > 4 or flag:
        for i in ids:
            sd = E[i] - S[i]; pd = syl(T[i]) / rate
            print(f'    {i+1:2d} sv {sd:4.1f} pred {pd:4.1f} ({pd/sd:4.2f})  {T[i]}')
print(f'total sv {tot_s:.1f} pred {tot_p:.1f} ratio {tot_p/tot_s:.3f}')
json.dump(paras, open(f'{W}/scripts/paras_{c}_{lang}.json', 'w'))
