"""plan74.py: place whole paragraph takes (one atempo each, <= TMAX) against visual targets.
Each take: target start; the tempo of take i is what it needs to end GAP before take i+1's target, clamped to [1, TMAX].
Prints key-word times vs. the shot they belong to."""
import json, sys, subprocess, numpy as np
S = '/tmp/claude-0/s/088234394265/scratchpad/v74/'
SR = 48000; GAP = 0.25
W = json.load(open(S + 'takes_ed/words.json'))
TGT = [0.0, 20.75, 34.6, 60.3, 81.6, 106.3, 141.4, 157.8, 187.4, 208.2]
TFIX = {5: 1.08, 8: 1.07}   # ideal starts
TMAX = [1.08] * 9 + [1.08]
END = float(sys.argv[1]) if len(sys.argv) > 1 else 225.3
def load(p):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True)
    return np.frombuffer(r.stdout, np.float32).copy()
takes = []
for i in range(10):
    k = f'T{i+1:02d}'; x = load(S + f'takes_ed/{k}.wav'); h = int(SR * 0.01); n = len(x) // h
    e = 20 * np.log10(np.sqrt((x[:n*h].reshape(n, h) ** 2).mean(1) + 1e-12)); v = np.where(e > -48)[0]
    a = max(0, v[0] / 100 - 0.06); b = min(len(x) / SR, (v[-1] + 1) / 100 + 0.12)
    takes.append({'k': k, 'x': x[int(a*SR):int(b*SR)], 'a': a, 'dur': b - a})
t = 0; plan = []
for i, tk in enumerate(takes):
    st = 0.0 if i == 0 else max(TGT[i], t + GAP)
    nxt = TGT[i+1] if i + 1 < 10 else END
    tempo = TFIX.get(i, min(TMAX[i], max(1.0, tk['dur'] / max(0.1, nxt - GAP - st))))
    t = st + tk['dur'] / tempo; plan.append((st, t, tempo))
words = []; sent = 0
for i, (tk, (st, en, tp)) in enumerate(zip(takes, plan)):
    for w in W[tk['k']]:
        words.append({'w': w['text'], 'take': i, 'sent': sent, 'start': round(st + (w['start'] - tk['a']) / tp, 3), 'end': round(st + (w['end'] - tk['a']) / tp, 3)})
        if w['text'][-1] in '.?!': sent += 1
for tk, (st, en, tp), tg in zip(takes, plan, TGT):
    print(f"{tk['k']} target {tg:6.2f} start {st:6.2f} end {en:6.2f} lag {st-tg:+5.2f} tempo {tp:.3f} raw {tk['dur']:.2f}")
KEY = {'Daniel': 20.77, 'innertrumman,': 36.73, 'ättika.': 60.5, 'ringde': 81.9, 'diskbänken': 106.53, 'nittonhundrafyra,': 124.9,
       'skrapa': 147.4, 'Alfa-amylas': 162.23, 'Proteas': 165.5, 'lipas': 167.9, 'tjugotjugosex.': 176.0, 'NASA': 177.9, 'sjukhus': 180.9,
       'tablett,': 187.6, 'avloppet.': 189.53, 'fräscht.': 199.0, 'Norrtvätt,': 210.2, 'köp': 211.5, 'kräkas.': 100.4, 'Klicka': 220.4}
for w in words:
    if w['w'] in KEY: print(f"   {w['w']:20s} {w['start']:7.2f}  shot {KEY[w['w']]:7.2f}  diff {w['start']-KEY[w['w']]:+5.2f}")
print('voice ends', round(t, 2))
if '--write' in sys.argv:
    vo = np.zeros(int((t + 2.0) * SR), np.float32)
    for tk, (st, en, tp) in zip(takes, plan):
        a = tk['x']
        if tp > 1.0005:
            r = subprocess.run(['ffmpeg', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af', f'atempo={tp:.4f}', '-f', 'f32le', '-'], input=a.tobytes(), capture_output=True)
            a = np.frombuffer(r.stdout, np.float32)
        i0 = int(st * SR); vo[i0:i0+len(a)] += a[:len(vo)-i0]
    import soundfile as sf
    sf.write(S + 'vo.wav', vo, SR); json.dump(words, open(S + 'words_cap.json', 'w'), ensure_ascii=False)
    with open(S + 'plan.txt', 'w') as f:
        for tk, (st, en, tp), tg in zip(takes, plan, TGT):
            f.write(f"{tk['k']} target {tg:6.2f} start {st:6.2f} end {en:6.2f} lag {st-tg:+5.2f} tempo {tp:.3f} raw {tk['dur']:.2f}\n")
    print('written')
