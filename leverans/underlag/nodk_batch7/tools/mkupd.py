#!/usr/bin/python3
"""Assign free flow nodes to body paragraph takes and write the update batches (label, prompt, voice, language)."""
import json, sys
W = '/tmp/claude-0/s/088234394265/scratchpad/nodk7'
free = open(f'{W}/takes/free_nodes.txt').read().split()
V = {('no', 'm'): 'iWsqLB1KXhKYZqry79ma', ('no', 'w'): 'wmWNq8zv8Au6slnVf0MZ', ('da', 'm'): 'Fc1E2eP0cRA7NC70Jdgt', ('da', 'w'): 'B1bvPObPV34zuzdnfbgb'}
SEX = {'C1': 'm', 'C2': 'm', 'C3': 'm', 'C4': 'w', 'C5': 'w'}
plan, k = [], 0
for c in ['C1', 'C2', 'C3', 'C4', 'C5']:
    for lang in ['no', 'da']:
        L = [l.strip() for l in open(f'{W}/scripts/{lang}/{c}_body.txt', encoding='utf-8') if l.strip()]
        P = json.load(open(f'{W}/scripts/paras_{c}_{lang}.json'))
        for g, ids in enumerate(P, 2):
            name = f'{lang}_{c}_G{g:02d}'
            plan.append(dict(node=free[k], name=name, ids=ids, text=' '.join(L[i] for i in ids), voice=V[(lang, SEX[c])], lang=lang)); k += 1
json.dump(plan, open(f'{W}/takes/body_plan.json', 'w'), ensure_ascii=False, indent=0)
ups = [dict(node_id=p['node'], label=p['name'], prompt=p['text'], model_parameters=dict(voice_id=p['voice'], language_code=p['lang'], output_format='mp3_44100_128')) for p in plan]
for b in range(0, len(ups), 36):
    json.dump(ups[b:b + 36], open(f'{W}/takes/upd_{b // 36}.json', 'w'), ensure_ascii=False)
print(len(plan), 'takes;', sum(len(p['text']) for p in plan), 'chars; max', max(len(p['text']) for p in plan))
print('free left:', free[k:])
