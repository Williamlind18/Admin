#!/usr/bin/env python3
"""Cut the paragraph takes into sentences at the pauses (ElevenLabs word timings + RMS), assemble one hook
version with short pauses, write vo_<H>.wav, words_<H>.json (global word times) and sent_<H>.json.
usage: build_vo.py H1|H2|H3"""
import json, sys, os, subprocess, numpy as np
W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
H = sys.argv[1]
SR = 44100
takes = json.load(open(f"{W}/takes.json", encoding="utf-8"))

def load(p):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True)
    return np.frombuffer(r.stdout, np.float32).copy()

def rms_db(x, hop=0.01):
    n = int(SR * hop); m = len(x) // n
    r = np.sqrt((x[:m * n].reshape(m, n) ** 2).mean(1) + 1e-12)
    return 20 * np.log10(r), hop

sentences = []   # dicts: take, idx, label, text, audio, words(rel to clip)
for t in takes:
    a = load(f"{W}/takes/T{t['take']:02d}.mp3")
    words = json.load(open(f"{W}/takes/T{t['take']:02d}.words.json"))
    db, hop = rms_db(a)
    thr = np.percentile(db, 95) - 32          # silence threshold relative to loud speech
    quiet = db < thr
    counts = [len(l.split()) for l in t['lines']]
    assert sum(counts) == len(words), (t['take'], sum(counts), len(words))
    bounds = []  # (speech_start, speech_end) per sentence
    wi = 0
    groups = []
    for c in counts:
        groups.append(words[wi:wi + c]); wi += c
    # cut points between sentences: longest quiet run in [last.start, next.start + 0.05]
    cuts = []
    for g0, g1 in zip(groups, groups[1:]):
        lo, hi = int(g0[-1]['start'] / hop), int((g1[0]['start'] + 0.06) / hop)
        best = None; i = lo
        while i < hi:
            if quiet[i]:
                j = i
                while j < hi and quiet[j]: j += 1
                if best is None or (j - i) > (best[1] - best[0]): best = (i, j)
                i = j
            else:
                i += 1
        if best is None:
            # no silence found: cut at the boundary between the words
            m = (g0[-1]['end'] + g1[0]['start']) / 2
            cuts.append((m, m))
        else:
            cuts.append((best[0] * hop, best[1] * hop))
    # first start / last end
    nz = np.where(~quiet)[0]
    first = max(groups[0][0]['start'] - 0.06, nz[nz * hop >= max(0, groups[0][0]['start'] - 0.15)][0] * hop)
    last = nz[-1] * hop + hop
    starts = [first] + [c[1] for c in cuts]
    ends = [c[0] for c in cuts] + [last]
    for k, (s, e, g, line, lab) in enumerate(zip(starts, ends, groups, t['lines'], t['labels'])):
        s0 = max(0, s - 0.03); e0 = min(len(a) / SR, e + 0.06)
        clip = a[int(s0 * SR):int(e0 * SR)]
        rw = [{'text': w['text'], 'start': max(0, w['start'] - s0), 'end': min(e0 - s0, w['end'] - s0)} for w in g]
        nat = (cuts[k][1] - cuts[k][0]) if k < len(cuts) else None
        sentences.append({'take': t['take'], 'k': k, 'label': lab, 'text': line, 'audio': clip, 'words': rw,
                          'dur': len(clip) / SR, 'natural_pause': nat})

# even out pace: sentences far faster than the rest are slowed a little with atempo (never below 0.88)
import re, tempfile
def _rate(s):
    syl = len(re.findall(r'[aeiouyåäö]+', s['text'].lower()))
    return syl / max(sum(w['end'] - w['start'] for w in s['words']), 0.1)
_r = np.array([_rate(s) for s in sentences])
_vo = np.array([s['take'] == 99 for s in sentences])
for s, r, v in zip(sentences, _r, _vo):
    _med, _sd = np.median(_r[_vo == v]), _r[_vo == v].std()
    if r > _med + 1.6 * _sd:
        f = max(0.88, (_med + 1.2 * _sd) / r)
        with tempfile.TemporaryDirectory() as td:
            wav = os.path.join(td, 'a.f32')
            s['audio'].astype(np.float32).tofile(wav)
            o = subprocess.run(['ffmpeg', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', wav,
                                '-af', f'atempo={f:.4f}', '-f', 'f32le', '-'], capture_output=True, check=True)
        s['audio'] = np.frombuffer(o.stdout, np.float32).copy()
        for w in s['words']: w['start'] /= f; w['end'] /= f
        s['dur'] = len(s['audio']) / SR
        print(f"  tempo {f:.3f} ({r:.2f} -> {r*f:.2f} stav/s): {s['text'][:60]}")

hooks = {'H1': 'H1', 'H2': 'H2', 'H3': 'H3'}
bykey = {(s['take'], s['k']): s for s in sentences}
if os.path.exists(f'{W}/seq.json'):
    seq = json.load(open(f'{W}/seq.json', encoding='utf-8'))
    order = [dict(bykey[(q['take'], q['k'])], label=q['label']) for q in seq if q['label'] in (H, 'body')]
else:
    order = [s for s in sentences if s['take'] == 1 and s['label'] == H] + [s for s in sentences if s['take'] > 1]
LONG_BEFORE = tuple(x for x in os.environ.get('LONG_BEFORE', 'Tabletten heter').split('|') if x)
out = []; gw = []; sinfo = []
tpos = 0.10
for i, s in enumerate(order):
    if i > 0:
        prev = order[i - 1]
        if s['text'].startswith(LONG_BEFORE): gap = 0.32
        elif (prev['take'] == 99) != (s['take'] == 99): gap = 0.30
        elif prev['take'] != s['take']: gap = 0.24
        else: gap = float(np.clip((prev['natural_pause'] or 0.2) - 0.09, 0.14, 0.28))
        tpos += gap
    sinfo.append({'i': i, 'take': s['take'], 'label': s['label'], 'text': s['text'], 'start': round(tpos, 3), 'end': round(tpos + s['dur'], 3)})
    for w in s['words']:
        gw.append({'text': w['text'], 'start': round(tpos + w['start'], 3), 'end': round(tpos + w['end'], 3), 'sent': i})
    out.append((tpos, s['audio']))
    tpos += s['dur']
total = tpos + 0.3
buf = np.zeros(int(total * SR) + 1, np.float32)
for t0, a in out:
    i0 = int(round(t0 * SR)); buf[i0:i0 + len(a)] += a
# short fades at each clip edge to avoid clicks
import wave
pcm = np.clip(buf, -1, 1)
os.makedirs(f"{W}/build", exist_ok=True)
with wave.open(f"{W}/build/vo_{H}.wav", 'wb') as wf:
    wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(SR); wf.writeframes((pcm * 32767).astype(np.int16).tobytes())
json.dump(gw, open(f"{W}/build/words_{H}.json", 'w'), ensure_ascii=False, indent=0)
json.dump(sinfo, open(f"{W}/build/sent_{H}.json", 'w'), ensure_ascii=False, indent=1)
print(H, 'meningar', len(order), 'längd', round(total, 2), 's')
nat = [s['natural_pause'] for s in sentences if s['natural_pause'] is not None]
print('naturliga pauser i tagningarna: min %.2f median %.2f max %.2f' % (min(nat), np.median(nat), max(nat)))
