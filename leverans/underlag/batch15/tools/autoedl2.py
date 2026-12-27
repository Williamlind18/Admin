#!/usr/bin/env python3
"""autoedl2.py DIR -> DIR/edl_src.txt from DIR/plan.txt, where each line lists CANDIDATE shots in order of preference.
  H1.0 | A 12.3, V 4.9, ...       hook sentence H<n>.<index>
  =Start of sentence | A 12.3, E 44.1, ...
  =Start of sentence |-0.28| OFFER 0
For each line the tool takes candidates in order, skipping any source shot already used in that video, until the line's
time (sentence start to next line) is covered. Each shot runs at most to its scene cut (speed down to MIN_SPEED) and at
most CAP s. Body lines are shared by all hooks, so the body is filled first and hooks pick from what is left.
Shots shorter than MIN_SHOT are merged into the previous one when possible. Prints GAP when candidates run out."""
import json, sys, os, bisect
W = sys.argv[1].rstrip('/')
SJ = json.load(open(f'{W}/sources.json'))
cuts = {k: sorted(float(x) for x in open(f"{W}/cuts/{v['cuts']}.txt") if x.strip()) for k, v in SJ.items()}
import subprocess as _sp
SDUR = {k: float(_sp.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', v['path']], capture_output=True, text=True).stdout or 0) for k, v in SJ.items()}
MAXT = {'K': 385.0, 'Q': 90.0, 'V': 186.0, 'L': 249.0}
END_STILL = float(os.environ.get('END_STILL', '1.6')); CAP = float(os.environ.get('CAP', '3.4'))
MIN_SPEED = 0.88; MIN_SHOT = 1.06
sents = {H: json.load(open(f'{W}/build/sent_{H}.json', encoding='utf-8')) for H in ('H1', 'H2', 'H3')}
takes = json.load(open(f'{W}/takes.json', encoding='utf-8'))
nh = {H: (sum(1 for s in sents[H] if s.get('label') == H) if 'label' in sents[H][0] else sum(1 for l in takes[0]['labels'] if l == H)) for H in sents}
import numpy as np
BR = '/home/user/Admin/leverans/underlag/broll'
ROWS = [json.loads(l) for l in open(f'{BR}/index.jsonl', encoding='utf-8')]
EMB = np.load(f'{BR}/emb.npy').astype(np.float32); EMB /= np.linalg.norm(EMB, axis=1, keepdims=True) + 1e-9
name2key = {}
for k, v in SJ.items(): name2key.setdefault(v.get('lib', v['cuts']), k)
byname = {}
for i, r in enumerate(ROWS):
    if r['source'] in name2key: byname.setdefault(r['source'], []).append(i)
def row_of(src, tin):
    n = SJ[src].get('lib', SJ[src]['cuts']) if src in SJ else None
    if n not in byname: return None
    c = [i for i in byname[n] if ROWS[i]['shot_t0'] - 0.05 <= tin < ROWS[i]['shot_t1'] - 0.05]
    if not c: c = byname[n]
    return min(c, key=lambda i: abs(ROWS[i]['t'] - tin))
CLEANROWS = np.array([i for n in byname for i in byname[n]])
SIM = float(os.environ.get('SIM', '0.93'))
SAME_SIM = float(os.environ.get('SAME_SIM', '0.975')); SAME_THUMB = float(os.environ.get('SAME_THUMB', '0.97'))
def neighbours(src, tin, k=14):
    r = row_of(src, tin)
    if r is None: return []
    s = EMB[CLEANROWS] @ EMB[r]; o = np.argsort(-s); out = []; seen = set()
    for j in o:
        R = ROWS[CLEANROWS[j]]; key = (R['source'], round(R['shot_t0'], 2))
        if key in seen: continue
        seen.add(key); out.append((name2key[R['source']], round(R['shot_t0'] + 0.05, 2)))
        if len(out) >= k: break
    return out
def shot_id(src, tin):
    if src not in cuts: return (src, 0)
    s = (src, bisect.bisect_right(cuts[src], tin + 0.02))
    return GROUP.get(s, s)
def avail(src, tin):
    if src not in cuts: return 99.0
    C = cuts[src]; j = bisect.bisect_right(C, tin + 0.02)
    return (C[j] if j < len(C) else 9999) - tin - 0.04
used_emb = {}; used_thumb = {}
THUMB = np.load('/tmp/claude-0/s/088234394265/scratchpad/b15/broll_thumbs.npy')
def rows_of(src, tin):
    n = SJ[src].get('lib', SJ[src]['cuts']) if src in SJ else None
    if n not in byname: return []
    return [i for i in byname[n] if ROWS[i]['shot_t0'] - 0.05 <= tin < ROWS[i]['shot_t1'] - 0.05]
GROUP = {}; FORCE = set(); BANNED = set()
PRIOR_COUNT = {}
def load_prior():
    import re as _re
    for d in [x for x in os.environ.get('PRIOR', '').split(',') if x]:
        seen = set()
        for l in open(f'/tmp/claude-0/s/088234394265/scratchpad/{d}/edl_src.txt', encoding='utf-8'):
            l = l.split('#')[0].strip()
            if not l: continue
            t = (l.split('|', 1)[1] if l.startswith('=') else l).split()
            if l.startswith('='): src, tin = t[1], t[2]
            else: src, tin = t[2], t[3]
            if src == 'OFFER' or src not in SJ: continue
            seen.add(shot_id(src, float(tin)))
        for s in seen: PRIOR_COUNT[s] = PRIOR_COUNT.get(s, 0) + 1
lines = []
for raw in open(f'{W}/plan.txt', encoding='utf-8'):
    raw = raw.rstrip('\n'); l = raw.split('#')[0].strip()
    if not l: continue
    if l.startswith('!avoid'):
        for x in l[6:].split(','):
            a, b = x.split(); BANNED.add(shot_id(a, float(b)))
        continue
    if l.startswith('!same'):
        g = [x.split() for x in l[5:].split(',')]
        ids = [shot_id(a, float(b)) for a, b in g]
        for i in ids: GROUP[i] = ids[0]
        continue
    parts = [p.strip() for p in l.split('|')]
    key = parts[0]; off = float(parts[1]) if len(parts) == 3 else 0.0
    shots = [s.split() for s in parts[-1].split(',') if s.strip()]
    cm = raw.split('#', 1)[1].strip() if '#' in raw else ''
    cl = []
    for s in shots:
        if '-' in s[1][1:]:   # 'SRC a-b' (or '!SRC a-b'): every shot of at least 0.95 s that starts in [a, b]
            fo = s[0].startswith('!'); src = s[0].lstrip('!'); a, b = (float(x) for x in s[1].split('-'))
            C = cuts[src]; st = [a] + [c + 0.03 for c in C if a < c < b]
            cl += [(src, t, fo) for t in st if avail(src, t) >= 0.95]
            continue
        def _snap(src, t):
            if src in cuts:
                nx = [c for c in cuts[src] if t < c <= t + 0.12]
                if nx: return round(nx[0] + 0.03, 3)
            return t
        if s[0].startswith('~'): cl += [(a, b, 'N') for a, b in neighbours(s[0][1:], _snap(s[0][1:], float(s[1])))]
        elif s[0].startswith('!'): cl.append((s[0][1:], _snap(s[0][1:], float(s[1])), True))
        else: cl.append((s[0], _snap(s[0], float(s[1])), False))
    lines.append((key, off, cl, cm))
def sstart(sent, key, H):
    if key.startswith('H'):
        h, k = key.split('.'); return sent[int(k)]['start']
    m = [s for s in sent[nh[H]:] if s['text'].startswith(key[1:].strip())]
    assert len(m) == 1, (key, len(m)); return m[0]['start']
def fallback(cands):
    """Extra candidates when a line runs short: library neighbours of the first candidate, then unused shots of at
    least 0.95 s from the same source within 25 s of the listed ones (never shots another line lists)."""
    base = [(a, b) for a, b, f in cands if a != 'OFFER']
    if not base: return []
    out = []
    try: out += [(a, b, 'N') for a, b in neighbours(base[0][0], base[0][1])]
    except Exception: pass
    for src, t in base[:3]:
        if src not in cuts: continue
        C = cuts[src]; st = [0.0] + C
        near = sorted((c + 0.03 for c in st if abs(c - t) < 25), key=lambda x: abs(x - t))
        out += [(src, x, 'N') for x in near if avail(src, x) >= 0.95]
    return out
def fill(D, cands, used, tag, _fb=True):
    """returns [(dur_on_screen, src, tin)], warnings"""
    out = []; tot = 0.0; warn = []
    for s, tin, forced in cands:
        if s == 'OFFER': return [(D, s, tin)], warn
        if s in SDUR and (tin > SDUR[s] - 1.0 or tin > MAXT.get(s, 1e9)): continue
        if tot >= D: break
        if out and tot / MIN_SPEED >= D and D - tot < MIN_SHOT: break
        sid = shot_id(s, tin)
        DBG = os.environ.get('DEBUG') and os.environ['DEBUG'] in tag
        if DBG: print('  cand', s, tin, sid, 'used' if sid in used else '', 'banned' if sid in BANNED else '', 'reserved' if sid in RESERVED else '', 'avail', round(avail(s, tin), 2) if s in cuts else '-')
        if sid in used or sid in BANNED or any(o[3] == sid for o in out): continue
        if PRIOR_COUNT.get(sid, 0) >= 2 and not forced: continue
        if sid in RESERVED and forced is not True: continue
        if forced == 'N' and sid in EXPLICIT: continue
        if forced == 'N': forced = False
        NOSIM = set(x for x in os.environ.get('NOSIM', '').split(',') if x)
        r = row_of(s, tin) if (s in SJ and s not in NOSIM) else None
        U = list(used_emb.get(id(used), [])) + [row_of(o[1], o[2]) for o in out if o[1] in SJ]
        U = [u for u in U if u is not None]
        if r is not None and U and not forced:
            sims = EMB[np.array(U)] @ EMB[r]
            same = np.array([ROWS[u]['source'] == ROWS[r]['source'] for u in U])
            if DBG: print('    clip other', round(float(sims[~same].max()),3) if (~same).any() else '-', 'same', round(float(sims[same].max()),3) if same.any() else '-')
            if (sims[~same] > SIM).any() or (sims[same] > SAME_SIM).any(): continue
        rr = rows_of(s, tin) if s not in NOSIM else []; UU = [j for o in out for j in rows_of(o[1], o[2])] + used_thumb.get(id(used), [])
        if rr and UU and not forced:
            T = THUMB[rr] @ THUMB[UU].T
            same = np.array([ROWS[u]['source'] == ROWS[rr[0]]['source'] for u in UU])
            if DBG: print('    thumb other', round(float(T[:, ~same].max()),3) if (~same).any() else '-', 'same', round(float(T[:, same].max()),3) if same.any() else '-')
            if (T[:, ~same] > 0.88).any() or (T[:, same] > SAME_THUMB).any(): continue
        a = min(avail(s, tin), CAP)
        if a < (0.3 if forced else 0.95): continue
        out.append([a, s, tin, sid]); tot += a
    if _fb and tot / MIN_SPEED < D:
        extra = [c for c in fallback(cands) if c[:2] not in [(o[1], o[2]) for o in out]]
        if extra:
            return fill(D, cands + extra, used, tag, _fb=False)
    if not out: return [], [f'{tag} GAP no candidates']
    if tot < D:
        if tot / MIN_SPEED < D: warn.append(f'{tag} GAP {D - tot / MIN_SPEED:.2f}s missing (have {tot:.2f} of {D:.2f})')
        k = min(D / tot, 1 / MIN_SPEED); out = [[a * k, s, t, i] for a, s, t, i in out]
        if D / tot > k: out[-1][0] += D - sum(o[0] for o in out)
    else:
        out[-1][0] -= tot - D
        if out[-1][0] < MIN_SHOT and len(out) > 1:
            need = MIN_SHOT - out[-1][0]
            for o in out[:-1][::-1]:
                take = min(need, o[0] - MIN_SHOT)
                if take > 0: o[0] -= take; out[-1][0] += take; need -= take
                if need <= 1e-6: break
            if out[-1][0] < MIN_SHOT - 1e-6:
                rest = sum(o[0] for o in out[:-1]); full = sum(min(avail(o[1], o[2]), CAP) for o in out[:-1])
                if full / MIN_SPEED >= D:
                    out.pop(); k = D / full
                    out = [[min(avail(o[1], o[2]), CAP) * k, o[1], o[2], o[3]] for o in out]
    for o in out:
        if o[0] < MIN_SHOT and len(out) > 1: warn.append(f'{tag} SHORT {o[0]:.2f}s {o[1]} {o[2]}')
        used.add(o[3])
        r = row_of(o[1], o[2]) if o[1] in SJ else None
        if r is not None: used_emb.setdefault(id(used), []).append(r)
        used_thumb.setdefault(id(used), []).extend(rows_of(o[1], o[2]))
    return [(d, s, t) for d, s, t, _ in out], warn
load_prior()
RESERVED = {shot_id(s, t) for k, o, sh, cm in lines for s, t, fo in sh if fo is True}
EXPLICIT = {shot_id(s, t) for k, o, sh, cm in lines for s, t, fo in sh if fo != 'N' and s != 'OFFER'}
out_body = []; out_hook = []; warns = []
# body (shared): use H1 timing
H = 'H1'; sent = sents[H]; vo_end = sent[-1]['end'] + 0.30
body = [x for x in lines if not x[0].startswith('H')]
bt = [sstart(sent, k, H) + o for k, o, sh, cm in body] + [vo_end + END_STILL]
used_body = set()
for i, (k, o, sh, cm) in enumerate(body):
    D = bt[i + 1] - bt[i]
    picks, w = fill(D, sh, used_body, f'{k[:34]:34s}'); warns += w; acc = 0.0
    for d, s, tin in picks:
        out_body.append(f"{k} | {o + acc:.2f} {s} {tin:.2f}  # {cm}"); acc += d
for H in ('H1', 'H2', 'H3'):
    sent = sents[H]; used = set(used_body); used_emb[id(used)] = list(used_emb.get(id(used_body), [])); used_thumb[id(used)] = list(used_thumb.get(id(used_body), []))
    hl = [x for x in lines if x[0].split('.')[0] == H]
    first_body = sstart(sent, body[0][0], H) + body[0][1]
    ht = [sstart(sent, k, H) + o for k, o, sh, cm in hl] + [first_body]; ht[0] = 0.0
    for i, (k, o, sh, cm) in enumerate(hl):
        D = ht[i + 1] - ht[i]
        picks, w = fill(D, sh, used, f'{k:34s}'); warns += w; acc = 0.0
        base = ht[i] - sstart(sent, k, H)
        for j, (d, s, tin) in enumerate(picks):
            off = -0.10 if (i == 0 and j == 0) else base + acc
            out_hook.append(f"{k} {off:.2f} {s} {tin:.2f}  # {cm}"); acc += d
open(f'{W}/edl_src.txt', 'w', encoding='utf-8').write('# generated by autoedl2.py from plan.txt\n' + '\n'.join(out_hook + out_body) + '\n')
for w in warns: print(w)
print(len(out_hook) + len(out_body), 'edl lines')
