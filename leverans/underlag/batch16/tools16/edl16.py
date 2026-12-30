#!/usr/bin/python3
"""edl16.py CONCEPT_DIR MANUS_SRC [H1 H2 H3] [-v] -> build/segs16_<H>.json + chk/edl16_<H>.txt
Klipplista för batch 16. Varje replik har en bildhänvisning i manus_src (P = förälderns mening, S = klipp i
ryggradsfilmen, B = klipp ur contentbanken, OFFER = erbjudandebilden). Verktyget lägger klippen under replikerna:
  - inget klipp kortare än MIN (1,5 s) i bild, öppningsbilden minst 2,5 s
  - ett klipp går aldrig över en klippgräns i källan, och samma film visas aldrig två gånger i en annons
    (räknat på bankens dubblettgrupper, så samma klipp ur en annan fil räknas också)
  - långa tagningar (talande person med infällda bilder) följer förälderns tid, med tempo 0,87–1,15
  - där förälderns egna klipp är för korta (vinnarna klipper ofta 0,4–0,9 s) hämtas ett klipp ur banken som liknar
    just den bild som ligger där i vinnaren (ERS), minst 1,5 s långt och utan text. De granskas på kontrollarken.
  - SAKNAS = ingen bild hittades; då ska raden få ett namngivet klipp i manus_src."""
import json, os, sys, re, collections, numpy as np
W = sys.argv[1].rstrip('/'); MS = sys.argv[2]; HS = [a for a in sys.argv[3:] if a.startswith('H')] or ['H1', 'H2', 'H3']
U = '/home/user/Admin/leverans/underlag'; SRCDIR = os.environ.get('SRCDIR', '/tmp/claude-0/s/088234394265/scratchpad/b16p/src')
MIN = 1.5; MINOPEN = 2.5; LONG = 5.0; LEAD = 0.10; M0, M1 = 0.07, 0.10; SLOW = 0.87; SIMMIN = float(os.environ.get('SIMMIN', '0.74'))
ST = json.load(open(f'{U}/batch16/senttimes.json'))
BANK = [json.loads(l) for l in open(f'{U}/contentbank/bank.jsonl')]
by = collections.defaultdict(list)
for r in BANK: by[r['src']].append(r)
for k in by: by[k].sort(key=lambda r: r['t0'])
IDX = [json.loads(l) for l in open(f'{U}/broll/index.jsonl')]
rowof = {(r['source'], r['tile']): i for i, r in enumerate(IDX)}
E = np.load(f'{U}/broll/emb.npy').astype(np.float32); E /= np.linalg.norm(E, axis=1, keepdims=True)
def emb(r): return E[rowof[(r['src'], r['tile'])]]
LOCAL = {f[:-4] for f in os.listdir(SRCDIR) if f.endswith('.mp4')}
BADMOT = {'slutkort', 'grafik', 'recension', 'ovrigt', 'tecknat', 'maskot', 'produkt', 'nasa', 'labb'}   # hämtas aldrig som ersättare
meta = {}; hooks = collections.OrderedDict(); body = []; inh = False
for l in open(MS, encoding='utf-8'):
    l = l.rstrip('\n')
    if not l.strip(): continue
    if l.startswith('@'):
        k, v = l[1:].split(' ', 1); meta[k] = v; continue
    if l.startswith('== '): inh = l.startswith('== HOOKS'); continue
    if l.startswith('#H'): cur = l[1:3]; hooks[cur] = []; continue
    t, ref = [x.strip() for x in l.split('|', 1)]
    (hooks[cur] if inh else body).append((t, ref))
SP = meta['src']; PS = ST[meta['parentkey']]
AVOID = set()
for l_ in open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'avoid.txt'), encoding='utf-8'):   # klipp med fel i bilden, gäller alla koncept
    if l_.strip(): s_, t_ = l_.split()[0].split('@'); AVOID.add((s_, round(float(t_), 1)))
for a in meta.get('avoid', '').split():                      # @avoid källa@tid ...: klipp som inte får väljas som ersättare
    s, t = a.split('@'); AVOID.add((s, round(float(t), 1)))
POOL = [r for r in BANK if r['src'] in LOCAL and r['ren'] and r['len'] >= 1.75 and r['motiv'] not in BADMOT and (r['src'], round(r['t0'], 1)) not in AVOID
        and not (r['src'] == 'textfri_10_video45' and r['t0'] > 35) and r['t1'] < by[r['src']][-1]['t1'] - 4]
PE = np.stack([emb(r) for r in POOL])
POOLM = [r for r in BANK if r['src'] in LOCAL and r['ren'] and r['len'] >= 1.75 and (r['src'], round(r['t0'], 1)) not in AVOID
         and not (r['src'] == 'textfri_10_video45' and r['t0'] > 35) and r['t1'] < by[r['src']][-1]['t1'] - 2]
PME = np.stack([emb(r) for r in POOLM])
QC = '/tmp/claude-0/s/088234394265/scratchpad/b16p/tools16/qcache.json'
_qc = json.load(open(QC)) if os.path.exists(QC) else {}; _clip = []
def qemb(q):
    if q not in _qc:
        os.environ['HF_HUB_OFFLINE'] = '1'
        import torch
        from transformers import CLIPModel, CLIPTokenizer
        if not _clip: _clip.extend([CLIPModel.from_pretrained('openai/clip-vit-base-patch32').eval(), CLIPTokenizer.from_pretrained('openai/clip-vit-base-patch32')])
        with torch.no_grad():
            e = _clip[0].get_text_features(**_clip[1]([q], padding=True, return_tensors='pt')); e = e if torch.is_tensor(e) else e.pooler_output
        e = e[0].numpy(); _qc[q] = (e / np.linalg.norm(e)).tolist(); json.dump(_qc, open(QC, 'w'))
    return np.array(_qc[q], dtype=np.float32)
FAM = collections.Counter()
grp_src = collections.defaultdict(set)
for r in BANK: grp_src[r['dup']].add(r['src'])
for r in by[SP]:
    for s in grp_src[r['dup']]: FAM[s] += 1
FAMILY = {s for s, n in FAM.items() if n >= 15} | set(meta.get('family', '').split())
def shot_at(src, t):
    for r in by[src]:
        if r['t0'] - 0.06 <= t < r['t1'] - 0.02: return r
    raise SystemExit(f'ingen klippgräns i banken för {src}@{t}')
def mk(r, tin, kind, what, nat_end=None, pref=None, pos=0, key=0.0):
    return {'src': r['src'], 's0': r['t0'], 's1': r['t1'], 'tin': tin, 'nat_end': nat_end or r['t1'] - M1, 'kind': kind, 'ren': r['ren'], 'motiv': r['motiv'],
            'long': kind == 'P' and r['len'] >= LONG, 'what': what, 'grp': r['dup'], 'row': r, 'pref': pref, 'pos': pos, 'key': pos * 1e6 + key}
def parse(ref):
    """-> (kandidater, korta förälderklipp som kan få ersättare). Delar: P12 | P12-14 | S tid längd text | B källa@tid längd text |
    M motiv[,motiv][@fam|@källa,källa] [engelsk beskrivning] | OFFER"""
    out = []; micro = []
    for pos, part in enumerate([p.strip() for p in ref.split(' + ')]):
        if part == 'OFFER': out.append({'kind': 'OFFER'}); continue
        if part.startswith('M '):
            f = part.split(' ', 2); mot, _, flt = f[1].partition('@')
            out.append({'kind': 'M', 'motifs': set(mot.split(',')), 'flt': flt, 'q': f[2].strip() if len(f) > 2 else '', 'grp': None, 'pos': pos, 'name': f[1]}); continue
        if part[0] == 'P':
            m = re.match(r'P(\d+)(?:-(\d+))?$', part); a = int(m.group(1)); b = int(m.group(2) or a)
            ps, pe = PS[a - 1][0], PS[b - 1][1]; pn = PS[b][0] if b < len(PS) else pe + 0.3
            for r in by[SP]:
                ov = min(r['t1'], pe) - max(r['t0'], ps)
                if ov < min(0.6, 0.5 * r['len']): continue
                if r['len'] < 1.3 + M0 + M1: micro.append((r, pos)); continue
                lg = r['len'] >= LONG
                tin = max(r['t0'] + M0, ps - (0.0 if lg else 0.15)) if r['t0'] < ps - 0.5 else r['t0'] + M0
                out.append(mk(r, tin, 'P', part, nat_end=min(r['t1'] - M1, pn), pos=pos, key=r['t0']))
        else:
            _, cid, ln, desc = part.split(' ', 3)
            if part[0] == 'S': src, t = SP, float(cid)
            else: src, t = cid.split('@'); t = float(t)
            r = shot_at(src, t)
            out.append(mk(r, max(r['t0'] + M0, t), part[0], desc, pref=float(ln), pos=pos))
    return out, micro
def tidy(segs):
    """täpper glapp och lagar klipp under MIN utan att ändra filmens längd: grannklipp spelar längre, börjar tidigare eller går lite
    saktare (aldrig under tempo 0,85). Ett för kort klipp ändras bara om hela lagningen går; annars lämnas det och rapporteras."""
    segs = [dict(x) for x in segs]
    def clip(x): return x is not None and x['src'] not in ('OFFER', 'HOLE')
    def room_after(x): return max(0.0, (x['s1'] - M1) - (x['in'] + x['dur'] * x['speed'])) / x['speed']
    def room_before(x): return max(0.0, x['in'] - (x['s0'] + M0)) / x['speed']
    def slow_room(x, lim=SLOW): return max(0.0, x['dur'] * x['speed'] / lim - x['dur']) if not x.get('long') else 0.0
    def same(a, b): return clip(a) and clip(b) and a['src'] == b['src'] and a.get('s0') == b.get('s0')
    def minlen(i): return MINOPEN if i == 0 else MIN
    def retime():
        t = 0.0
        for y in segs: y['t0'] = t; t += y['dur']
    def slow(y, r): y['speed'] = round(y['speed'] * y['dur'] / (y['dur'] + r), 4); y['dur'] += r
    def close(i, need, lim=SLOW):
        """låter grannarna till segs[i] ta över need sekunder; -> det som inte gick att täcka. Ändrar grannarna."""
        p = segs[i - 1] if i > 0 else None; n = segs[i + 1] if i + 1 < len(segs) else None
        pp = segs[i - 2] if i > 1 else None; nn = segs[i + 2] if i + 2 < len(segs) else None; n3 = segs[i + 3] if i + 3 < len(segs) else None
        if clip(p) and not same(p, n):
            r = min(need, room_after(p))
            if r > 0.01: p['dur'] += r; need -= r
        if need > 0.01 and clip(n) and not same(p, n) and not any(y is not n and same(y, n) for y in segs[:i]):
            r = min(need, room_before(n))
            if r > 0.01: n['in'] -= r * n['speed']; n['dur'] += r; need -= r
        if need > 0.01 and clip(n) and not same(n, nn):
            r = min(need, room_after(n))
            if r > 0.01: n['dur'] += r; need -= r
        if need > 0.01 and clip(p):
            r = min(need, slow_room(p, lim))
            if r > 0.01: slow(p, r); need -= r
        if need > 0.01 and clip(n):
            r = min(need, slow_room(n, lim))
            if r > 0.01: slow(n, r); need -= r
        if need > 0.01 and clip(p) and clip(pp) and not same(pp, p):
            r = min(need, room_after(pp))
            if r > 0.01: pp['dur'] += r; need -= r
            if need > 0.01:
                r = min(need, slow_room(pp, lim))
                if r > 0.01: slow(pp, r); need -= r
        if need > 0.01 and clip(n) and clip(nn) and not same(n, nn) and not same(nn, n3):
            r = min(need, room_after(nn))
            if r > 0.01: nn['dur'] += r; need -= r
        return need
    for _ in range(600):
        retime(); done = False
        for i, x in enumerate(segs):                                # 1) för korta klipp
            if not clip(x) or x['dur'] >= minlen(i) - 0.02 or i == len(segs) - 1: continue
            need = minlen(i) - x['dur']; ra = room_after(x)
            p = segs[i - 1] if i > 0 else None; n = segs[i + 1] if i + 1 < len(segs) else None
            hi = next((j for j in range(i + 1, min(len(segs), i + 5)) if segs[j]['src'] == 'HOLE'), None)
            if hi is not None and all(clip(segs[j]) for j in range(i + 1, hi)) and ra > 0.02:      # ett glapp längre fram: klippet spelar längre
                r = min(need, segs[hi]['dur'], ra); x['dur'] += r; segs[hi]['dur'] -= r
                if segs[hi]['dur'] <= 0.011: segs.pop(hi)
                done = True; break
            hj = next((j for j in range(i - 1, max(-1, i - 5), -1) if segs[j]['src'] == 'HOLE'), None)
            if hj is not None and all(clip(segs[j]) for j in range(hj + 1, i)) and ra > 0.02:      # ett glapp före: klippet börjar tidigare och spelar längre
                r = min(need, segs[hj]['dur'], ra); x['dur'] += r; segs[hj]['dur'] -= r
                if segs[hj]['dur'] <= 0.011: segs.pop(hj)
                done = True; break
            if clip(n) and not same(x, n) and n['dur'] - need >= MIN - 0.001 and ra >= need:       # nästa klipp lämnar tid
                x['dur'] += need; n['in'] += need * n['speed']; n['dur'] -= need; done = True; break
            if clip(p) and not same(p, x) and p['dur'] - need >= minlen(i - 1) - 0.001:            # klippet före lämnar tid
                if room_before(x) >= need: p['dur'] -= need; x['in'] -= need * x['speed']; x['dur'] += need; done = True; break
                if ra >= need: p['dur'] -= need; x['dur'] += need; done = True; break
            if i > 0:                                                # annars: grannarna tar över hela klippets tid (bara om det går helt)
                keep = [dict(y) for y in segs]
                left = close(i, x['dur'])
                if left <= 0.011: segs.pop(i); done = True; break
                segs[:] = keep
        if done: continue
        for i, x in enumerate(segs):                                # 2) glapp
            if x['src'] != 'HOLE': continue
            before = x['dur']; left = close(i, x['dur'])
            if left > 0.01 and left <= 0.2: left = close(i, left, 0.85)
            if left <= 0.011: segs.pop(i); done = True; break
            if left < before - 0.01: x['dur'] = left; done = True; break
        if not done: break
    retime()
    return segs
SIMDUP = float(os.environ.get('SIMDUP', '0.92'))
from taxonomy_prompts import PROMPT
def build(H):
    sent = json.load(open(f'{W}/build/sent_{H}.json', encoding='utf-8'))
    lines = hooks[H] + body; nh = len(hooks[H])
    assert len(lines) == len(sent), (H, len(lines), len(sent))
    for (t, _), s in zip(lines, sent): assert t == s['text'], (t, s['text'])
    end_all = sent[-1]['end'] + 0.30 + float(os.environ.get('END_STILL', '1.6'))
    T = [0.0] + [max(0.0, s['start'] - LEAD) for s in sent[1:]] + [end_all]
    groups = []
    for i, (t, ref) in enumerate(lines):
        if groups and groups[-1]['ref'] == ref and ref.startswith(('P', 'OFFER')): groups[-1]['i1'] = i; groups[-1]['texts'].append(t)
        else: groups.append({'i0': i, 'i1': i, 'ref': ref, 'texts': [t]})
    refgrp = set(); RES = []
    for g in groups:
        g['noers'] = g['ref'].endswith(' !')                      # "!" sist i hänvisningen: inga ersättare på den här raden
        g['c'], g['micro'] = parse(g['ref'][:-2] if g['noers'] else g['ref'])
        for c in g['c']:
            if c['kind'] not in ('OFFER', 'M'): refgrp.add(c['grp']); RES.append(emb(c['row']))
    for hh, hl in hooks.items():                                   # de andra hookarnas klipp är också upptagna
        for t, ref in hl:
            for c in parse(ref[:-2] if ref.endswith(' !') else ref)[0]:
                if c['kind'] not in ('OFFER', 'M'): refgrp.add(c['grp']); RES.append(emb(c['row']))
    RES = np.stack(RES); usedE = []
    cursor = {}; usedgrp = set(); lastkey = None; segs = []; rep = []
    tmpE = []
    def toosim(r):
        e = emb(r); U_ = usedE + tmpE
        return float((RES @ e).max()) >= SIMDUP or (U_ and float((np.stack(U_) @ e).max()) >= SIMDUP)
    def avail(c):
        k = (c['src'], c['s0'])
        if k in cursor:
            if lastkey == k: return cursor[k], c['s1'] - M1 - cursor[k]
            if c.get('long'):                                       # en lång tagning (talande person) får fortsätta efter ett inklipp, längre fram i tagningen
                t_ = max(cursor[k] + 0.4, c['tin']); return t_, c['s1'] - M1 - t_
            return cursor[k], -1
        if c['grp'] in usedgrp: return c['tin'], -1               # samma film redan visad ur en annan fil
        return c['tin'], c['s1'] - M1 - c['tin']
    def substitutes(g, taken):
        """klipp ur banken som liknar förälderns bild under raden; -> kandidater i förälderns ordning"""
        qs = [(r, pos) for r, pos in g['micro']] or [(c['row'], c['pos']) for c in g['c'] if c['kind'] not in ('OFFER', 'M')]
        res = []
        for q, pos in qs:
            sim = PE @ emb(q); order = np.argsort(-sim)
            for j in order[:400]:
                r = POOL[j]; s = float(sim[j]) + (0.03 if r['src'] in FAMILY else 0) + (0.02 if r['motiv'] == q['motiv'] else 0)
                if s < SIMMIN: break
                if r['dup'] in usedgrp or r['dup'] in refgrp or r['dup'] in taken or r['dup'] == q['dup']: continue
                if (r['src'], r['t0']) in cursor or toosim(r): continue
                res.append((pos * 1e6 + q['t0'], s, r, q)); taken.add(r['dup']); tmpE.append(emb(r)); break
        return res
    def mpick(mc, need_each, picked):
        """bästa lediga klipp för en M-hänvisning"""
        ok = [j for j, r in enumerate(POOLM) if (r['motiv'] in mc['motifs'] or '*' in mc['motifs']) and r['dup'] not in usedgrp and r['dup'] not in refgrp
              and r['dup'] not in picked and (r['src'], r['t0']) not in cursor
              and (not mc['flt'] or (r['src'] in FAMILY if mc['flt'] == 'fam' else any(f in r['src'] for f in mc['flt'].split(','))))]
        if not ok: return None
        minlen = need_each * SLOW - 0.04 if need_each < 3.0 else 1.3   # ett klipp som ensamt ska fylla raden måste räcka till
        ok2 = [j for j in ok if POOLM[j]['len'] - M0 - M1 >= minlen and not toosim(POOLM[j])]
        if ok2: ok = ok2
        q = mc['q'] or PROMPT.get(sorted(mc['motifs'])[0], '')
        sc = (PME[ok] @ qemb(q)) if q else np.zeros(len(ok), dtype=np.float32)
        sc = sc + np.array([(0.012 if POOLM[j]['src'] in FAMILY else 0) + 0.045 * min(1.0, (POOLM[j]['len'] - M0 - M1) / max(1.5, need_each * SLOW)) for j in ok])
        for x in np.argsort(-sc):
            r = POOLM[ok[x]]
            if not toosim(r): return r
        return None
    for gi, g in enumerate(groups):
        t0 = T[g['i0']]; D = T[g['i1'] + 1] - t0; label = f"{'H' if g['i0'] < nh else ''}{g['i0']:02d}"
        if g['c'] and g['c'][0]['kind'] == 'OFFER':
            if segs and segs[-1]['src'] == 'OFFER': segs[-1]['dur'] += D
            else: segs.append({'t0': t0, 'dur': D, 'src': 'OFFER', 'in': 0, 'speed': 1.0, 'line': g['i0'], 'kind': 'OFFER', 'what': 'erbjudandebilden'})
            lastkey = None; continue
        C = []
        fixed = [c for c in g['c'] if c['kind'] != 'M']; msel = [c for c in g['c'] if c['kind'] == 'M']
        for c in fixed:
            tin, av = avail(c)
            if av >= 1.3 or (lastkey == (c['src'], c['s0']) and av >= 0.5): C.append([c, tin, av, c['key']])
        tot = sum(x[2] / (1.0 if x[0]['long'] else SLOW) for x in C)
        if msel and tot < D - 0.05:
            need = D - sum(x[2] for x in C); n = max(len(msel), int(np.ceil(need / 3.3))); picked = set(); k = 0; got = 0.0; tries = 0
            while (k < n or got < need - 0.05) and tries < 8:
                mc = msel[tries % len(msel)]; tries += 1
                r = mpick(mc, need / n, picked)
                if r is None: rep.append(f"MTOM  {label}: inget ledigt klipp för M {mc['name']}"); continue
                picked.add(r['dup']); tmpE.append(emb(r)); c = mk(r, r['t0'] + M0, 'B', f"M {mc['name']} {mc['q']}", pos=mc['pos'], key=k)
                C.append([c, c['tin'], c['s1'] - M1 - c['tin'], c['key']]); got += C[-1][2]; k += 1
            tot = sum(x[2] / (1.0 if x[0]['long'] else SLOW) for x in C)
        named = any(x[0]['kind'] in ('B', 'S') for x in C)
        if tot < D - (0.35 if named else 0.05) and not g['noers']:
            taken = set()
            for key, s_, r, q in sorted(substitutes(g, taken), key=lambda x: -x[1]):
                if tot >= D + 0.3: break
                c = mk(r, r['t0'] + M0, 'ERS', f"liknar förälderns bild {q['t0']:.1f} s ({q['motiv']}), likhet {s_:.2f}")
                C.append([c, c['tin'], c['s1'] - M1 - c['tin'], key]); tot += C[-1][2]
        C.sort(key=lambda x: x[3]); del tmpE[:]
        kmax = max(1, int(D // MIN)); ksoft = max(1, int(D // 1.72))
        def cap(x): return x[2] / (1.0 if x[0]['long'] else SLOW)
        def rank(x):                                               # vad som släpps först: ersättare, M-val, namngivna klipp, förälderns klipp
            k_ = x[0]['kind']; return 0 if k_ == 'ERS' else 1 if x[0].get('what', '').startswith('M ') else 3 if k_ == 'P' else 2
        while len(C) > ksoft:                                      # hellre färre och längre klipp, så länge resten fyller raden
            idx = list(range(1 if gi == 0 else 0, len(C)))
            def rest(j): return sum(cap(x) for k_, x in enumerate(C) if k_ != j)
            ok = [j for j in idx if rank(C[j]) <= 1 and rest(j) >= D + 0.02]
            if ok: C.pop(min(ok, key=lambda j: (rank(C[j]), C[j][2]))); continue
            if len(C) > kmax and idx:
                ok = [j for j in idx if rest(j) >= D + 0.02]
                keep = [j for j in idx if rank(C[j]) >= 2 and cap(C[j]) >= D - 0.6]      # ett namngivet klipp som nästan fyller raden behålls
                if keep and len(C) == 2: C.pop([j for j in range(len(C)) if j != keep[0]][0]); continue
                C.pop(min(ok, key=lambda j: (rank(C[j]), C[j][2])) if ok else min(idx, key=lambda j: C[j][2])); continue
            break
        if os.environ.get('DBG') == label: print('DBG', label, 'D', round(D, 2), [(x[0]['kind'], x[0]['src'], round(x[0]['s0'], 1), round(x[2], 2)) for x in C], 'kmax', kmax, ksoft)
        rem = D; t = t0; use = []
        for j, (c, tin, av, _) in enumerate(C):
            mx = av / (1.0 if c['long'] else SLOW)
            later = sum(x[2] / (1.0 if x[0]['long'] else SLOW) for x in C[j + 1:]); n_left = len(C) - j
            if c['long']:
                nat = max(0.5, min(c['nat_end'], c['s1'] - M1) - tin)
                d = rem if j == len(C) - 1 else min(rem - MIN * (n_left - 1), max(MIN, nat))
                d = max(0.0, min(d, av / SLOW)); sp = min(1.15, max(SLOW, min(nat, av) / d)) if d > 0 else 1.0
                if d * sp > av: sp = av / d
            else:
                first = MINOPEN if (gi == 0 and j == 0) else MIN
                d = min(mx, max(rem / n_left, first))
                if rem - d > later: d = min(mx, rem - later)
                if j == len(C) - 1: d = min(mx, rem)
                elif 0 < rem - d < MIN: d = rem if mx >= rem else max(first, rem - MIN)
                d = min(d, rem); sp = 1.0 if d <= av else av / d
            if d < 0.3: continue
            use.append({'t0': t, 'dur': d, 'src': c['src'], 'in': tin, 'speed': round(sp, 4), 'line': g['i0'], 'kind': c['kind'], 'what': c.get('what', ''),
                        's0': c['s0'], 's1': c['s1'], 'long': c['long'], 'ren': c['ren'], 'motiv': c['motiv'], 'grp': c['grp']})
            t += d; rem -= d
            cursor[(c['src'], c['s0'])] = tin + d * sp; lastkey = (c['src'], c['s0']); usedgrp.add(c['grp']); usedE.append(emb(c['row']))
        if rem > 0.05:
            if use and rem <= 0.45 and use[-1]['speed'] * use[-1]['dur'] / (use[-1]['dur'] + rem) >= SLOW - 0.02:
                u = use[-1]; u['speed'] = round(u['speed'] * u['dur'] / (u['dur'] + rem), 4); u['dur'] += rem; rem = 0
            else:
                rep.append(f"SAKNAS {label} {rem:.1f}s av {D:.1f}s: {g['texts'][0][:64]} | {g['ref'][:40]}")
                use.append({'t0': t, 'dur': rem, 'src': 'HOLE', 'in': 0, 'speed': 1.0, 'line': g['i0'], 'kind': 'SAKNAS', 'what': ''}); lastkey = None
        for u in use:
            if u['kind'] == 'ERS': rep.append(f"ERS   {label} {u['dur']:.1f}s {u['src']}@{u['s0']:.1f} ({u['motiv']}) {u['what'][:60]}: {g['texts'][0][:44]}")
        segs += use
    out = []
    for s in segs:
        p = out[-1] if out else None
        if p and p['src'] == s['src'] and s['src'] not in ('OFFER', 'HOLE') and p.get('s0') == s.get('s0') and abs(p['in'] + p['dur'] * p['speed'] - s['in']) < 0.12 and abs(p['speed'] - s['speed']) < 0.04:
            p['dur'] += s['dur']; p.setdefault('lines', [p['line']]).append(s['line'])
        else: out.append(dict(s))
    out = tidy(out)
    tsum = sum(x['dur'] for x in out)
    if abs(tsum - end_all) > 0.06: rep.append(f"SYNK  klippens summa {tsum:.2f} s men filmen ska vara {end_all:.2f} s")
    seen_l = set()
    for x in out:
        for l_ in x.get('lines', [x['line']])[1:]: seen_l.add(l_)
        if x['line'] not in seen_l:
            seen_l.add(x['line'])
            if abs(x['t0'] - T[x['line']]) > 0.75: rep.append(f"SYNK  rad {x['line']:02d} börjar {x['t0'] - T[x['line']]:+.2f} s mot rösten")
    clips = [s for s in out if s['src'] not in ('OFFER', 'HOLE')]
    short = [s for s in clips if s['dur'] < MIN - 0.02]
    slow = [s for s in clips if s['speed'] < 0.85 - 0.004]
    dup = []
    for i, x in enumerate(clips):
        for y in clips[i + 1:]:
            if x['grp'] != y['grp']: continue
            if x['src'] != y['src'] or (min(x['in'] + x['dur'] * x['speed'], y['in'] + y['dur'] * y['speed']) - max(x['in'], y['in']) > 0.15): dup.append(f"{x['src']}@{x['s0']:.1f} rad {x['line']:02d} och {y['line']:02d}")
    rows = {(r['src'], r['t0']): r for r in BANK}
    for i, x in enumerate(clips):
        for y in clips[i + 1:]:
            if (x['src'], x['s0']) == (y['src'], y['s0']): continue
            sm = float(emb(rows[(x['src'], x['s0'])]) @ emb(rows[(y['src'], y['s0'])]))
            if sm >= 0.93: rep.append(f"LIK   {sm:.2f} rad {x['line']:02d} {x['src']}@{x['s0']:.1f} ({x['kind']}) och rad {y['line']:02d} {y['src']}@{y['s0']:.1f} ({y['kind']})")
    os.makedirs(f'{W}/chk', exist_ok=True)
    json.dump([{k: v for k, v in x.items() if k != 'row'} for x in out], open(f'{W}/build/segs16_{H}.json', 'w'), ensure_ascii=False, indent=0)
    with open(f'{W}/chk/edl16_{H}.txt', 'w', encoding='utf-8') as f:
        for s in out:
            f.write(f"{s['t0']:7.2f} {s['dur']:5.2f}s  {s['kind']:6s} {s['src']}@{s['in']:.2f} x{s['speed']:.2f}  rad {s['line']:02d}  {lines[s['line']][0][:70]}\n")
        f.write('\n'.join(rep) + '\n')
    nsub = sum(1 for s in clips if s['kind'] == 'ERS')
    print(f"{os.path.basename(W)} {H}: {len(out)} klipp, {end_all:.1f} s, snitt {sum(s['dur'] for s in clips) / max(1, len(clips)):.2f} s, kortast {min(s['dur'] for s in clips):.2f} s, "
          f"öppning {out[0]['dur']:.2f} s | under {MIN}: {len(short)} | två gånger: {len(dup)} | tempo under {SLOW}: {len(slow)} | ersättare: {nsub} ({sum(s['dur'] for s in clips if s['kind'] == 'ERS'):.0f} s) | saknas: {sum(1 for r in rep if r.startswith('SAKNAS'))} | M utan klipp: {len(set(r for r in rep if r.startswith('MTOM')))}")
    rep = [r for r in rep if not r.startswith('SAKNAS')] + [f"SAKNAS rad {x['line']:02d} {x['dur']:.1f}s: {lines[x['line']][0][:64]} | {lines[x['line']][1][:40]}" for x in out if x['src'] == 'HOLE']
    with open(f'{W}/chk/edl16_{H}.txt', 'a', encoding='utf-8') as f: f.write('\n'.join(r for r in rep if r.startswith('SAKNAS')) + '\n')
    print('   saknas efter hoptäppning:', sum(1 for x in out if x['src'] == 'HOLE'), '| kortast', round(min(x['dur'] for x in clips), 2))
    return rep, short, dup
allrep = collections.OrderedDict()
for H in HS:
    rep, short, dup = build(H)
    for r in rep: allrep.setdefault(r, []).append(H)
    for s in short: allrep.setdefault(f"KORT  {s['dur']:.2f}s {s['src']}@{s['in']:.1f} rad {s['line']:02d}", []).append(H)
    for k in dup: allrep.setdefault(f"DUBBEL {k}", []).append(H)
if '-v' in sys.argv:
    for r, hs in allrep.items():
        if not r.startswith('ERS') or '-vv' in sys.argv: print('  ', '/'.join(hs), r)
