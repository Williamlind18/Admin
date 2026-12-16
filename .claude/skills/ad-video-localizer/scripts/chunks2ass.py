"""Hand-chunked captions when make_captions.py splits badly ("unket gömmer", "på 5 | minuter"):
WORK/chunks.txt has one line per script sentence with 1-3 word chunks split by ' / ' (a long word may be split
with a trailing hyphen, e.g. "pengarna- / tillbaka- / garanti"); WORK/words_cap.json is words_global.json with
caption spellings (digits, "Dr."). Uses the [Script Info]/[V4+ Styles] head of WORK/captions.ass from
make_captions.py. Writes WORK/captions_final.ass at one fixed height (y 0.71 of 1280; edit Y) and, from
ENDCARD_START on, at the top (YTOP) so the end still stays readable, plus a sentence-level .srt.
Usage: chunks2ass.py WORK ENDCARD_START OUT_SRT"""
import json, re, sys
W = sys.argv[1]; EC = float(sys.argv[2]); OUT_SRT = sys.argv[3]
words = json.load(open(W + '/words_cap.json'))
lines = [l.rstrip('\n') for l in open(W + '/chunks.txt', encoding='utf-8') if l.strip()]
WID, HEI, Y, YTOP, BASE = 720, 1280, round(1280 * 0.71), 112, 61
norm = lambda s: re.sub(r'[^0-9a-zåäöé%]', '', s.lower())
def ts(t):
    t = max(0, t); h = int(t // 3600); m = int(t % 3600 // 60); s = t % 60
    return f'{h}:{m:02d}:{s:05.2f}'
def srt_ts(t):
    ms = int(round(t * 1000)); return f'{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}'
chunks, sents = [], []
for si, line in enumerate(lines, 1):
    toks = [w for w in words if w['sent'] == si]
    assert toks, si
    # char stream with times
    cs = []
    for w in toks:
        n = norm(w['w'])
        for k, ch in enumerate(n):
            cs.append((ch, w['start'] + (w['end'] - w['start']) * k / max(1, len(n)), w['start'] + (w['end'] - w['start']) * (k + 1) / max(1, len(n))))
    pos = 0
    parts = [p.strip() for p in line.split(' / ')]
    assert norm(''.join(parts)) == ''.join(c for c, _, _ in cs), (si, norm(''.join(parts)), ''.join(c for c, _, _ in cs))
    for p in parts:
        n = len(norm(p)); t0, t1 = cs[pos][1], cs[pos + n - 1][2]; pos += n
        txt = re.sub(r'[,.;:]+$', '', p)
        chunks.append({'sent': si, 'text': txt, 't0': t0, 't1': t1})
    sents.append((si, toks[0]['start'], toks[-1]['end'], ' '.join(w['w'] for w in toks)))
ass = open(W + '/captions.ass', encoding='utf-8').read().split('[Events]')[0] + '[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n'
for k, c in enumerate(chunks):
    nxt = chunks[k + 1]['t0'] if k + 1 < len(chunks) else c['t1'] + 0.6
    en = nxt if nxt - c['t1'] < 0.6 else c['t1'] + 0.3
    y = YTOP if c['t0'] >= EC - 0.05 else Y
    L = len(c['text']); fs = '' if L <= 15 else '{\\fs%d}' % max(42, round(BASE * 15 / L))
    ass += f"Dialogue: 0,{ts(c['t0'])},{ts(en)},Cap,,0,0,0,,{{\\pos({WID // 2},{y})\\fad(40,0)}}{fs}{c['text']}\n"
open(W + '/captions_final.ass', 'w', encoding='utf-8').write(ass)
def wrap(t, n=42):
    if len(t) <= n: return t
    ws = t.split(); best = None
    for i in range(1, len(ws)):
        a, b = ' '.join(ws[:i]), ' '.join(ws[i:]); sc = max(len(a), len(b))
        if best is None or sc < best[0]: best = (sc, a + '\n' + b)
    return best[1]
with open(OUT_SRT, 'w', encoding='utf-8') as f:
    for i, (si, a, b, t) in enumerate(sents, 1):
        nb = sents[i][1] - 0.02 if i < len(sents) else b + 0.4
        f.write(f'{i}\n{srt_ts(a)} --> {srt_ts(min(b + 0.4, nb))}\n{wrap(t)}\n\n')
print(len(chunks), 'chunks;', sum(1 for c in chunks if len(c['text']) > 15), 'over 15 chars; longest', max(chunks, key=lambda c: len(c['text']))['text'])
