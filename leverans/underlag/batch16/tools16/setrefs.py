#!/usr/bin/python3
"""setrefs.py cN < rader "NN | ny bildhänvisning" (NN = radnummer på kontrollarket för H1; hookrader skrivs H1:0, H2:1 ...)
Byter bildhänvisningen i leverans/underlag/batch16/manus_src/cN.txt."""
import sys, re
c = sys.argv[1]; p = f'/home/user/Admin/leverans/underlag/batch16/manus_src/{c}.txt'
L = open(p, encoding='utf-8').read().split('\n')
hook = {}; body = []; inh = False; cur = None
for i, l in enumerate(L):
    if not l.strip() or l.startswith('@'): continue
    if l.startswith('== '): inh = l.startswith('== HOOKS'); continue
    if l.startswith('#H'): cur = l[1:3]; hook[cur] = []; continue
    (hook[cur] if inh else body).append(i)
nh = len(hook['H1']); n = 0
for l in sys.stdin:
    l = l.rstrip('\n')
    if not l.strip() or l.lstrip().startswith('#'): continue
    k, ref = [x.strip() for x in l.split('|', 1)]
    if k[0] == 'H': h, j = k.split(':'); i = hook[h][int(j)]
    else: i = body[int(k) - nh]
    t = L[i].split('|', 1)[0].rstrip()
    L[i] = f'{t} | {ref}'; n += 1
open(p, 'w', encoding='utf-8').write('\n'.join(L))
print(c, n, 'rader ändrade')
