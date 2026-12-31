#!/usr/bin/python3
"""Cooper: predicted paragraph lengths (calibrated paragraph rates) vs the Swedish; writes paras_CP_LANG.json."""
import sys, re, json
W = '/tmp/claude-0/s/088234394265/scratchpad/nodk7'
lang = sys.argv[1]; RATE = {'no': 4.5, 'da': 5.2}[lang]
def syl(s):
    s = s.lower().replace('-', ' '); s = re.sub(r'\d+', lambda m: 'xa' * len(m.group()), s)
    return len(re.findall(r'[aeiouyæøåäöé]+', s))
T = [l.strip() for l in open(f'{W}/scripts/{lang}/CP.txt', encoding='utf-8') if l.strip()]
ref = [l.rstrip('\n').split('\t') for l in open(f'{W}/ref/CP.txt', encoding='utf-8')]
S = [float(r[1]) for r in ref]; E = [float(r[2]) for r in ref]; assert len(T) == len(ref)
paras, cur = [], [0]
for i in range(1, len(T)):
    gap = S[i] - E[i - 1]; span = E[i - 1] - S[cur[0]]
    if len(cur) >= 8 or (gap > 0.55 and len(cur) >= 4) or span > 38: paras.append(cur); cur = [i]
    else: cur.append(i)
paras.append(cur)
tp = ts = 0
for g, ids in enumerate(paras, 1):
    sv = E[ids[-1]] - S[ids[0]]; gaps = sum(S[i + 1] - E[i] for i in ids[:-1])
    pred = sum(syl(T[i]) / RATE for i in ids) + gaps
    tp += pred; ts += sv
    print(f'G{g:02d} s{ids[0]+1}-{ids[-1]+1} sv {sv:5.1f} pred {pred:5.1f} ratio {pred/sv:4.2f}' + ('  <<' if abs(pred / sv - 1) > 0.05 else ''))
    if len(sys.argv) > 2:
        for i in ids: print(f'   {i+1:2d} sv {E[i]-S[i]:4.1f} p {syl(T[i])/RATE:4.1f} {syl(T[i])/RATE/(E[i]-S[i]):4.2f} | {T[i][:80]}')
print(f'total sv {ts:.1f} pred {tp:.1f} ratio {tp/ts:.3f}')
json.dump(paras, open(f'{W}/scripts/paras_CP_{lang}.json', 'w'))
