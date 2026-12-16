"""drop_sent.py: remove whole sentences from paragraph takes, cutting in the middle of the pauses around them
(the pause left is half the one before + half the one after), 15 ms crossfade. Writes takes_ed/Txx.mp3-equivalent wavs
and takes_ed/words.json."""
import json, subprocess, numpy as np, soundfile as sf
S = '/tmp/claude-0/s/088234394265/scratchpad/v74/'
SR = 48000
DROP = {'T06': ['Så jag visade henne.'], 'T08': ['Så rengör man en tvättmaskin år tjugotjugosex.'],
        'T09': ['Lukten var borta, för källan var borta.']}
W = json.load(open(S + 'takes/words.json'))
def load(p):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True)
    return np.frombuffer(r.stdout, np.float32).copy()
out = {}
for k in sorted(W):
    x = load(S + f'takes/{k}.mp3'); ws = [dict(w) for w in W[k]]
    # sentences as word index ranges
    sents = []; s0 = 0
    for i, w in enumerate(ws):
        if w['text'][-1] in '.?!': sents.append((s0, i)); s0 = i + 1
    if s0 < len(ws): sents.append((s0, len(ws) - 1))
    for txt in DROP.get(k, []):
        idx = [j for j, (a, b) in enumerate(sents) if ' '.join(w['text'] for w in ws[a:b+1]) == txt]
        assert idx, (k, txt)
        a, b = sents[idx[0]]
        before = ws[a-1]['end'] if a > 0 else None
        after = ws[b+1]['start'] if b + 1 < len(ws) else None
        ca = (before + ws[a]['start']) / 2 if before is not None else 0.0
        cb = (ws[b]['end'] + after) / 2 if after is not None else len(x) / SR
        ia, ib = int(ca * SR), int(cb * SR); f = int(0.015 * SR)
        head, tail = x[:ia].copy(), x[ib:].copy()
        if len(head) > f and len(tail) > f:
            r = np.linspace(1, 0, f, dtype=np.float32)
            head[-f:] = head[-f:] * r + tail[:f] * (1 - r); tail = tail[f:]; shift = cb - ca + f / SR
        else:
            shift = cb - ca
        # keep a natural sentence pause (at least MINP) where the sentence was taken out
        MINP = 0.38
        left = (ws[b+1]['start'] - shift) - ws[a-1]['end'] if (a and b + 1 < len(ws)) else MINP
        pad = max(0.0, MINP - left)
        x = np.concatenate([head, np.zeros(int(pad * SR), np.float32), tail]); shift -= pad
        nw = ws[:a] + [dict(w, start=round(w['start'] - shift, 3), end=round(w['end'] - shift, 3)) for w in ws[b+1:]]
        print(k, 'dropped', repr(txt), f'{shift:.2f}s', 'pause left', round((ws[b+1]['start'] - shift) - (ws[a-1]['end'] if a else 0), 2) if a and b + 1 < len(ws) else '-')
        ws = nw
        sents = []; s0 = 0
        for i, w in enumerate(ws):
            if w['text'][-1] in '.?!': sents.append((s0, i)); s0 = i + 1
    sf.write(S + f'takes_ed/{k}.wav', x, SR); out[k] = ws
json.dump(out, open(S + 'takes_ed/words.json', 'w'), ensure_ascii=False)
