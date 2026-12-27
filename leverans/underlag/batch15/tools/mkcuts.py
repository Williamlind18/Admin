#!/usr/bin/env python3
"""mkcuts.py OUTDIR name... -> OUTDIR/<name>.txt: the shot boundaries of each library source (from index.jsonl)."""
import json, sys, os
rows = [json.loads(l) for l in open('/home/user/Admin/leverans/underlag/broll/index.jsonl')]
for n in sys.argv[2:]:
    b = sorted({round(r['shot_t0'], 3) for r in rows if r['source'] == n} | {round(r['shot_t1'], 3) for r in rows if r['source'] == n})
    b = [x for x in b if x > 0.01]
    open(os.path.join(sys.argv[1], n + '.txt'), 'w').write('\n'.join(f'{x:.3f}' for x in b) + '\n'); print(n, len(b))
