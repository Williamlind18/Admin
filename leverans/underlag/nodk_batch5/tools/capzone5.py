"""Move caption events whose start time is in [T0, T1) to height Y (fraction of the frame).
usage: capzone5.py KEY LANG T0 T1 Y [T0 T1 Y ...]"""
import re, sys
k, lang = sys.argv[1], sys.argv[2]; z = [float(v) for v in sys.argv[3:]]; Z = [z[i:i + 3] for i in range(0, len(z), 3)]
p = f'work/{lang}/{k}/captions.ass'; L = open(p, encoding='utf-8').read().split('\n'); H = int(re.search(r'PlayResY: (\d+)', '\n'.join(L)).group(1))
def t2s(t): h, m, s = t.split(':'); return int(h) * 3600 + int(m) * 60 + float(s)
n = 0
for i, l in enumerate(L):
    if l.startswith('Dialogue:'):
        st = t2s(l.split(',')[1])
        for a, b, y in Z:
            if a <= st < b and y < 0:
                L[i] = None; n += 1; break
            if a <= st < b:
                L[i] = re.sub(r'\\pos\((\d+),(\d+)\)', lambda m: f'\\pos({m.group(1)},{round(H * y)})', l); n += 1; break
open(p, 'w', encoding='utf-8').write('\n'.join(l for l in L if l is not None)); print(k, lang, 'moved', n)
