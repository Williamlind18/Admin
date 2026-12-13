"""Per-concept NO/DA scripts (all hooks first, then the shared body), take plans and per-ad sentence maps."""
import json, re, os
W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(W)
def key(s): return re.sub(r'[^\wåäöéü]', '', s.lower())
tm = {l: json.load(open(f'tm_{l}.json')) for l in ('no', 'da')}
new = {}
for l in open('new_tr.tsv', encoding='utf-8'):
    sv, no, da = l.rstrip('\n').split('\t'); new[key(sv)] = {'no': no, 'da': da}
def tr(sv, lang):
    k = key(sv)
    if k in new: return new[k][lang]
    if k in tm[lang]: return tm[lang][k][1]
    raise SystemExit(f'missing {lang}: {sv}')
C = {'c2': [('01_b6c2h1', 2), ('02_b6c2h2', 2), ('03_b6c2h3', 2)],
     'c3': [('04_b6c3h1', 1), ('05_b6c3h2', 2)],
     'c4': [('06_b6c4h2', 2), ('07_b6c4h3', 1)],
     'c5': [('08_b6c5h1', 2), ('09_b6c5h2', 2), ('10_b6c5h3', 2)],
     'b7c1': [('11_b7c1h1', 2), ('12_b7c1h2', 2), ('13_b7c1h3', 2)],
     'b7c2': [('14_b7c2h1', 1), ('15_b7c2h2', 1)]}
def sv(k): return [l.rstrip('\n').split('\t')[3] for l in open(f'sv/{k}.txt', encoding='utf-8')]
derived, plans, assign = {}, {'no': {}, 'da': {}}, []
for c, ads in C.items():
    lines_sv, hook_idx = [], {}
    for k, n in ads:
        s = sv(k); hook_idx[k] = list(range(len(lines_sv), len(lines_sv) + n)); lines_sv += s[:n]
    body0 = len(lines_sv); body = sv(ads[0][0])[ads[0][1]:]; lines_sv += body
    for k, n in ads:
        derived[k] = {'concept': c, 'idx': hook_idx[k] + list(range(body0, len(lines_sv)))}
        assert [lines_sv[i] for i in derived[k]['idx']] == sv(k)
    # takes: hooks (+ body sentences up to 6) first, then 6-7 per take
    groups, cur = [], list(range(body0))
    i = body0
    while len(cur) < 6 and i < len(lines_sv): cur.append(i); i += 1
    groups.append(cur)
    rest = list(range(i, len(lines_sv)))
    n = max(1, round(len(rest) / 6.5))
    for g in range(n):
        groups.append(rest[round(g * len(rest) / n):round((g + 1) * len(rest) / n)])
    for lang in ('no', 'da'):
        os.makedirs(lang, exist_ok=True)
        L = [tr(s, lang) for s in lines_sv]
        open(f'{lang}/{c}.txt', 'w', encoding='utf-8').write('\n'.join(L) + '\n')
        open(f'{lang}/{c}.sv.txt', 'w', encoding='utf-8').write('\n'.join(lines_sv) + '\n')
        plans[lang][c] = groups
        for g, ids in enumerate(groups, 1):
            assign.append({'lang': lang, 'key': c, 'g': g, 'text': ' '.join(L[j] for j in ids)})
    print(c, len(lines_sv), 'sentences, takes', [len(g) for g in groups])
for lang in plans: json.dump(plans[lang], open(f'takes_plan_{lang}.json', 'w'), indent=1)
json.dump(derived, open('derived.json', 'w'), indent=1)
json.dump(assign, open('assign.json', 'w'), ensure_ascii=False, indent=1)
for lang in ('no', 'da'):
    n = sum(len(a['text']) for a in assign if a['lang'] == lang); print(lang, 'chars', n, 'takes', sum(a['lang'] == lang for a in assign))
