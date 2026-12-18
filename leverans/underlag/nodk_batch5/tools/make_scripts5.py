"""Per-concept NO/DA scripts (all hooks first, then the shared body), take plans and per-ad sentence maps (batch 5).
The shared body is the longest common suffix of the concept's ads; single-ad concepts are all body."""
import json, re, os
W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(W)
def key(s): return re.sub(r'[^\wåäöéü]', '', s.lower())
tm = {l: json.load(open(f'tm_{l}.json')) for l in ('no', 'da')}
new = {}
for l in open('new_tr.tsv', encoding='utf-8'):
    if not l.strip(): continue
    sv, no, da = l.rstrip('\n').split('\t'); new[key(sv)] = {'no': no, 'da': da}
miss = []
def tr(sv, lang):
    k = key(sv)
    if k in new: return new[k][lang]
    if k in tm[lang]: return tm[lang][k][1]
    miss.append((lang, sv)); return '???'
C = {'b7c2': ['01_b7c2h3'], 'b7c3': ['02_b7c3h1', '03_b7c3h2', '04_b7c3h3'], 'b7c4': ['05_b7c4h1', '06_b7c4h2', '07_b7c4h3'],
     'b7c5': ['08_b7c5h1', '09_b7c5h2', '10_b7c5h3'], 'b8c1': ['11_b8c1'], 'b8c2': ['12_b8c2'], 'b8c3': ['13_b8c3'],
     'b8c4': ['14_b8c4'], 'b8c5': ['15_b8c5']}
def sv(k): return [l.rstrip('\n').split('\t')[3] for l in open(f'sv/{k}.txt', encoding='utf-8') if l.strip()]
derived, plans, assign = {}, {'no': {}, 'da': {}}, []
for c, ads in C.items():
    S = {k: sv(k) for k in ads}
    if len(ads) > 1:
        n = 0
        while all(n < len(S[k]) for k in ads) and len({S[k][-1 - n] for k in ads}) == 1: n += 1
        body = S[ads[0]][len(S[ads[0]]) - n:]
    else:
        body = S[ads[0]][1:] if False else S[ads[0]]
    lines_sv, hook_idx = [], {}
    for k in ads:
        h = S[k][:len(S[k]) - len(body)]; hook_idx[k] = list(range(len(lines_sv), len(lines_sv) + len(h))); lines_sv += h
    body0 = len(lines_sv); lines_sv += body
    for k in ads:
        derived[k] = {'concept': c, 'idx': hook_idx[k] + list(range(body0, len(lines_sv)))}
        assert [lines_sv[i] for i in derived[k]['idx']] == S[k]
    groups, cur = [], list(range(body0)); i = body0
    while len(cur) < 6 and i < len(lines_sv): cur.append(i); i += 1
    groups.append(cur)
    rest = list(range(i, len(lines_sv)))
    if rest:
        n = max(1, round(len(rest) / 6.5))
        for g in range(n): groups.append(rest[round(g * len(rest) / n):round((g + 1) * len(rest) / n)])
    for lang in ('no', 'da'):
        os.makedirs(lang, exist_ok=True)
        L = [tr(s, lang) for s in lines_sv]
        open(f'{lang}/{c}.txt', 'w', encoding='utf-8').write('\n'.join(L) + '\n')
        open(f'{lang}/{c}.sv.txt', 'w', encoding='utf-8').write('\n'.join(lines_sv) + '\n')
        plans[lang][c] = groups
        for g, ids in enumerate(groups, 1):
            assign.append({'lang': lang, 'key': c, 'g': g, 'text': ' '.join(L[j] for j in ids)})
    print(c, len(lines_sv), 'sentences, hooks', body0, 'takes', [len(g) for g in groups])
for lang in plans: json.dump(plans[lang], open(f'takes_plan_{lang}.json', 'w'), indent=1)
json.dump(derived, open('derived.json', 'w'), indent=1)
json.dump(assign, open('assign.json', 'w'), ensure_ascii=False, indent=1)
for lang in ('no', 'da'):
    n = sum(len(a['text']) for a in assign if a['lang'] == lang); print(lang, 'chars', n, 'takes', sum(a['lang'] == lang for a in assign))
if miss:
    print('MISSING', len(miss))
    for m in miss: print(' ', m)
