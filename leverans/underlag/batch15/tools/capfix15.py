#!/usr/bin/env python3
"""capfix15.py CONCEPT_DIR -> capfix.json from chk/capfix.txt (capsplit.py), merging a lone short word into the next
chunk when the result is still at most three words and 20 characters (so 'Jag|skruvade bort den,' becomes one chunk)."""
import json, sys, re
W = sys.argv[1]; out = {}
for line in open(f'{W}/chk/capfix.txt', encoding='utf-8'):
    ch = [c for c in line.strip().split('|') if c]
    if not ch: continue
    i = 0
    while i < len(ch) - 1:
        a, b = ch[i], ch[i + 1]
        if len(a.split()) == 1 and not re.search(r'[,.?!:]$', a) and len((a + ' ' + b).split()) <= 3 and len(a + ' ' + b) <= 20:
            ch[i:i + 2] = [a + ' ' + b]; continue
        i += 1
    out[' '.join(' '.join(ch).split())] = '|'.join(ch)
json.dump(out, open(f'{W}/capfix.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
print(W, len(out))
