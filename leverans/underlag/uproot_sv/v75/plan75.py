"""plan74.py: place whole paragraph takes (one atempo each, <= TMAX) against visual targets.
Each take: target start; the tempo of take i is what it needs to end GAP before take i+1's target, clamped to [1, TMAX].
Prints key-word times vs. the shot they belong to."""
import json, sys, subprocess, numpy as np
S = '/tmp/claude-0/s/088234394265/scratchpad/v75/'
SR = 48000; GAP = 0.25
W = json.load(open(S + 'takes_ed/words.json'))
TGT = [0.0, 8.42, 33.4, 56.3, 84.2, 106.9]
TFIX = {0: 1.08, 1: 1.08, 2: 1.08, 3: 1.08, 4: 1.07, 5: 1.06}
TMAX = [1.08] * 6
END = float(sys.argv[1]) if len(sys.argv) > 1 else 225.3
def load(p):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True)
    return np.frombuffer(r.stdout, np.float32).copy()
takes = []
for i in range(6):
    k = f'T{i+1:02d}'; x = load(S + f'takes_ed/{k}.wav'); h = int(SR * 0.01); n = len(x) // h
    e = 20 * np.log10(np.sqrt((x[:n*h].reshape(n, h) ** 2).mean(1) + 1e-12)); v = np.where(e > -48)[0]
    a = max(0, v[0] / 100 - 0.06); b = min(len(x) / SR, (v[-1] + 1) / 100 + 0.12)
    takes.append({'k': k, 'x': x[int(a*SR):int(b*SR)], 'a': a, 'dur': b - a})
t = 0; plan = []
for i, tk in enumerate(takes):
    st = 0.0 if i == 0 else max(TGT[i], t + GAP)
    nxt = TGT[i+1] if i + 1 < 6 else END
    tempo = TFIX.get(i, min(TMAX[i], max(1.0, tk['dur'] / max(0.1, nxt - GAP - st))))
    t = st + tk['dur'] / tempo; plan.append((st, t, tempo))
words = []; sent = 0
for i, (tk, (st, en, tp)) in enumerate(zip(takes, plan)):
    for w in W[tk['k']]:
        words.append({'w': w['text'], 'take': i, 'sent': sent, 'start': round(st + (w['start'] - tk['a']) / tp, 3), 'end': round(st + (w['end'] - tk['a']) / tp, 3)})
        if w['text'][-1] in '.?!': sent += 1
for tk, (st, en, tp), tg in zip(takes, plan, TGT):
    print(f"{tk['k']} target {tg:6.2f} start {st:6.2f} end {en:6.2f} lag {st-tg:+5.2f} tempo {tp:.3f} raw {tk['dur']:.2f}")
KEY = {'Maskinrent': 4.6, 'Vi': 6.57, 'vanlig': 12.1, 'Vattnet': 17.07, 'Men': 22.27, 'Två': 28.7, 'Här': 33.8, 'uppfunnet': 37.17,
       'tjugo': 46.53, 'åttio,': 48.93, 'NASA': 61.4, 'Alfa-amylas': 67.8, 'Proteas': 71.17, 'lipas': 75.07, 'säkra': 84.5,
       'Redan': 89.97, 'folk': 93.87, 'tystare': 96.37, 'dagar.': 102.27, 'Maskinrent-maskinen': 104.7, 'köp': 108.13,
       'tvåhundrafemtio': 110.0, 'trettio': 118.7, 'Klicka': 126.6}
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
