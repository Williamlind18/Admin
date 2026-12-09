"""Split a script (one sentence per line) into paragraph takes of 5-8 sentences / <= ~800 chars.
usage: groups.py LANG KEY [KEY ...]  -> takes_plan_LANG.json (appends)"""
import json, sys, os
lang = sys.argv[1]; plan_f = f'takes_plan_{lang}.json'
plan = json.load(open(plan_f)) if os.path.exists(plan_f) else {}
for k in sys.argv[2:]:
    L = [l.strip() for l in open(f'{lang}/{k}.txt') if l.strip()]
    groups, cur, n = [], [], 0
    for i, s in enumerate(L):
        if cur and (len(cur) >= 8 or (len(cur) >= 5 and n + len(s) > 800)):
            groups.append(cur); cur, n = [], 0
        cur.append(i); n += len(s) + 1
    if cur:
        if len(cur) < 3 and groups: groups[-1] += cur
        else: groups.append(cur)
    plan[k] = groups
    print(lang, k, len(L), 'sentences ->', len(groups), 'takes', [len(g) for g in groups], 'chars', sum(len(s) for s in L))
json.dump(plan, open(plan_f, 'w'), indent=0)
