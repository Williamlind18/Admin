"""join_whisper.py: join short, fully whispered phrase takes into the opening whisper (takes/T01.wav) with natural gaps,
each phrase trimmed at -48 dB and levelled to the same active RMS. Writes takes/T01.wav and the T01 words."""
import json, subprocess, numpy as np, soundfile as sf, sys
S = '/tmp/claude-0/s/088234394265/scratchpad/v75/'
SR = 48000
PICK = sys.argv[1].split(',')            # e.g. P1a,P2a,P3c,P4c
GAPS = [float(g) for g in sys.argv[2].split(',')]   # pause after each phrase but the last
W = json.load(open(S + 'wh/phr_words.json'))
def load(p):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True)
    return np.frombuffer(r.stdout, np.float32).copy()
def arms(z):
    h = SR // 100; k = len(z) // h; e = np.sqrt((z[:k*h].reshape(k, h) ** 2).mean(1)); return np.sqrt((e[e > e.max() * 0.1] ** 2).mean())
parts, words, t = [], [], 0.0
ref = None
for i, k in enumerate(PICK):
    x = load(S + f'wh/{k}.mp3'); h = SR // 100; n = len(x) // h
    e = 20 * np.log10(np.sqrt((x[:n*h].reshape(n, h) ** 2).mean(1)) + 1e-12); v = np.where(e > -48)[0]
    a = max(0, v[0] / 100 - 0.04); b = min(len(x) / SR, (v[-1] + 1) / 100 + 0.08)
    y = x[int(a*SR):int(b*SR)]
    if ref is None: ref = arms(y)
    y = y * (ref / arms(y))
    f = int(0.01 * SR); y[:f] *= np.linspace(0, 1, f); y[-f:] *= np.linspace(1, 0, f)
    for w in W[k]:
        words.append({'text': w['text'].replace('…', ''), 'start': round(t + w['start'] - a, 3), 'end': round(t + w['end'] - a, 3)})
    parts.append(y); t += len(y) / SR
    if i < len(PICK) - 1:
        parts.append(np.zeros(int(GAPS[i] * SR), np.float32)); t += GAPS[i]
out = np.concatenate(parts)
sf.write(S + 'takes/T01.wav', out, SR)
# merge phrase words into the script's words for T01 (strip the joining ellipses)
words = [w for w in words if w['text']]
TW = json.load(open(S + 'takes/words.json'))
exp = ['Till', 'vänster', 'är', 'vattnet', 'en', 'vanlig', 'maskinrengöring', 'fick', 'ut.', 'Till', 'höger', 'är', 'det', 'Maskinrent', 'drog', 'ut', 'ur', 'samma', 'maskin.']
got = [w['text'] for w in words]
assert got == exp, got
TW['T01'] = words; json.dump(TW, open(S + 'takes/words.json', 'w'), ensure_ascii=False)
print('T01 whisper', round(len(out) / SR, 2), 's;', ' | '.join(f"{w['text']}@{w['start']:.2f}" for w in words))
