#!/usr/bin/python3
"""srtalign: sentence start times from a caption .srt and the script's sentences (token alignment)."""
import re, difflib
def parse_srt(p):
    out = []
    for b in open(p, encoding='utf-8').read().strip().split('\n\n'):
        L = b.strip().split('\n')
        if len(L) < 3: continue
        m = re.match(r'(\d+):(\d+):(\d+),(\d+) --> (\d+):(\d+):(\d+),(\d+)', L[1])
        if not m: continue
        g = [int(x) for x in m.groups()]
        s = g[0]*3600+g[1]*60+g[2]+g[3]/1000; e = g[4]*3600+g[5]*60+g[6]+g[7]/1000
        out.append((s, e, ' '.join(L[2:])))
    return out
NUM = {'tretti':'30','tredive':'30','trettio':'30','nitten':'19','nitton':'19','tusen':'1000','tusind':'1000'}
def norm(t):
    t = re.sub(r'[^\wæøåäöé%]', '', t.lower()); return NUM.get(t, t)
def toks(s): return [norm(w) for w in s.split() if norm(w)]
def starts(chunks, sentences):
    """returns per sentence (start, end) from caption chunks; end = end of the chunk holding its last token"""
    ct, cid = [], []
    for k, (s, e, tx) in enumerate(chunks):
        for w in toks(tx): ct.append(w); cid.append(k)
    st, sid = [], []
    for j, s in enumerate(sentences):
        for w in toks(s): st.append(w); sid.append(j)
    sm = difflib.SequenceMatcher(None, st, ct, autojunk=False)
    m = {}
    for a, b, n in sm.get_matching_blocks():
        for q in range(n): m[a + q] = b + q
    res = []
    for j in range(len(sentences)):
        idx = [i for i in range(len(st)) if sid[i] == j]
        hit = [m[i] for i in idx if i in m]
        if not hit: res.append(None); continue
        c0, c1 = cid[min(hit)], cid[max(hit)]
        res.append((chunks[c0][0], chunks[c1][1], len(hit) / max(1, len(idx))))
    return res
