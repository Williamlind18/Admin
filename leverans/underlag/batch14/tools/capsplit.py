"""capsplit.py CONCEPT_DIR -> chk/capfix.txt proposal: each sentence split into 1-3 word chunks at natural Swedish breaks."""
import json, sys, re
W = sys.argv[1]
BREAK_BEFORE = {'och','men','som','att','i','på','för','till','med','när','om','eller','så','från','av','efter','innan','utan','där','då','fast','bara','inte','varje','hur','vad','varför','mellan','bakom','under','över','inom','ur','sa'}
PARTICLE = {'ut','ner','upp','bort','in','fast','kvar','tillbaka','loss','till'}
def split(text):
    ws = text.split()
    # candidate cut positions with costs
    n = len(ws); best = [(0, [])] + [(1e9, None)] * n
    for i in range(n):
        if best[i][1] is None: continue
        for L in (1, 2, 3):
            j = i + L
            if j > n: break
            chunk = ws[i:j]; c = 0.0
            if L == 1: c += 2.5 if ws[i].lower().strip('.,?!') in BREAK_BEFORE else 1.2
            if i > 0 and ws[i].lower().strip('.,?!') in PARTICLE and not re.search(r'[.,?!:]$', ws[i-1]): c += 2.2
            if L == 2: c += 0.3
            last = chunk[-1]
            if j < n:
                nxt = ws[j].lower().strip('.,?!')
                if re.search(r'[.,?!:]$', last): c -= 1.0
                elif nxt in BREAK_BEFORE: c -= 0.4
                else: c += 0.6
                if any(re.search(r'[,.?!]$', w) for w in chunk[:-1]): c += 3
            else:
                if any(re.search(r'[,.?!]$', w) for w in chunk[:-1]): c += 3
            if len(' '.join(chunk)) > 20: c += 2
            tot = best[i][0] + c
            if tot < best[j][0]: best[j] = (tot, best[i][1] + [' '.join(chunk)])
    return '|'.join(best[n][1])
sents = []
for H in ('H1', 'H2', 'H3'):
    for s in json.load(open(f'{W}/build/sent_{H}.json', encoding='utf-8')):
        if s['text'] not in sents: sents.append(s['text'])
open(f'{W}/chk/capfix.txt', 'w', encoding='utf-8').write('\n'.join(split(t) for t in sents) + '\n')
print(len(sents))
