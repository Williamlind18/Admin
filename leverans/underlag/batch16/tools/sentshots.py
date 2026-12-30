"""Skriver ut en vinnares manus mening för mening med tiderna i den svenska filmen och klippen som ligger under varje mening.
Använd: python3 sentshots.py b4C2_video22 textfri_b4-C2 full"""
import json,sys,collections,os
HERE=os.path.dirname(os.path.abspath(__file__)); U=os.path.abspath(os.path.join(HERE,'..','..'))
B=f'{U}/contentbank/bank.jsonl'
rows=[json.loads(l) for l in open(B)]
by=collections.defaultdict(list)
for r in rows: by[r['src']].append(r)
for k in by: by[k].sort(key=lambda r:r['t0'])
st=json.load(open(f'{HERE}/../senttimes.json'))
key,src=sys.argv[1],sys.argv[2]
full=len(sys.argv)>3
for i,(a,b,s) in enumerate(st[key],1):
    sh=[r for r in by[src] if r['t1']>a+0.15 and r['t0']<b-0.15]
    d=' | '.join(f"{r['t0']:.1f}+{r['len']:.1f} {r['motiv']}{'' if r['ren'] else '*'}" for r in sh)
    txt=s if full else ' '.join(s.split()[:9])
    print(f"{i:2d} {a:5.1f}-{b:5.1f} {txt}\n      -> {d}")
