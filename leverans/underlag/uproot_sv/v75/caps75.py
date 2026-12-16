"""caps74.py: 1-3 word caption chunks from words_cap.json (never across a sentence, break after , : ;, avoid ending on a
small function word, <= 18 characters) -> cap/chunks.ass (timings for pill_captions.py) + cap/subtitles.srt per sentence."""
import json, re, os
S = '/tmp/claude-0/s/088234394265/scratchpad/v75/'
os.makedirs(S + 'cap', exist_ok=True)
FUNC = set('de det den och att i på för med en ett som är så till av om när vad har inte ju där du jag hon man men från ur vid'.split())
w = json.load(open(S + 'words_cap.json'))
def clean(t): return re.sub(r'[.,;:!]+$', '', t)
sents = {}
for x in w: sents.setdefault(x['sent'], []).append(x)
chunks = []
def cost(c, last):
    t = ' '.join(clean(x['w']) for x in c); n = len(c)
    if n > 1 and len(t) > 19: return 1e9
    if any(x['w'][-1] in ',:;' for x in c[:-1]): return 1e9
    lw = [clean(x['w']).lower() for x in c]
    k = 0.0
    if n == 1: k += 0 if len(t) >= 11 else (6 if lw[0] in FUNC else 2.5)
    if n == 3: k += 0.4
    if lw[-1] in FUNC and not last: k += 4
    if n > 1 and lw[0] in FUNC and lw[1] in FUNC and n == 2: k += 1.5
    return k
OVR = {'Vi tog två likadana tvättmaskiner från samma hem med husdjur, båda med unken lukt.': [3,2,3,2,1,3],
 'I den ena la vi en vanlig maskinrengöring, i den andra Maskinrent, och körde samma varma program.': [3,2,2,1,3,1,2,3],
 'Men vattnet från Maskinrent kom ut nästan svart, fullt av djurhår, fett och slam som legat där i månader.': [2,2,2,2,3,3,3,2],
 'Två likadana maskiner, och bara en tablett fick ut problemet.': [3,2,2,3],
 'Vanlig maskinrengöring bygger på syreblekmedel, uppfunnet redan nittonhundrafyra.': [2,2,1,2,1],
 'Djurhår, mjäll och fetthinnan bakterierna lever på är de andra åttio, och syreblekmedel sköljer bara över dem.': [1,1,2,3,2,2,2,2,2],
 'Den använder enzymer: samma sorts enzymer som NASA tog fram för att bryta ner biologiskt avfall i slutna rymdsystem, där inget starkt fick användas.': [2,1,3,2,2,2,2,2,2,1,3,2],
 'Alfa-amylas löser upp hinnan som håller fast allt mot trumman.': [1,3,3,3],
 'Proteas bryter ner proteinet i djurhår, den största källan till den unkna lukten.': [1,2,3,3,2,2],
 'Och lipas tar bort fettet som luktbakterierna lever på.': [2,3,2,2],
 'Och trots att de är så starka mot beläggningen är de säkra för alla sorters tvättmaskiner.': [3,2,2,2,3,3,1],
 'Maskinen går till och med tystare och tömmer snabbare när beläggningen inte stryper den.': [2,3,1,3,2,3],
 'Maskinen med den vanliga tabletten luktade bättre i två dagar.': [2,3,2,3],
 'Just nu kör Norrtvätt köp två, få två på köpet med fri frakt, vilket blir runt tvåhundrafemtio kronor per kartong, för en tablett som faktiskt når de åttio procent som vanlig maskinrengöring lämnar kvar.': [2,2,2,2,2,3,3,1,3,3,3,3,2,1,2],
 'Du har sett vattnet och du har sett vetenskapen, så du vet redan vilken din maskin behöver.': [3,1,2,2,1,3,2,3],
 'Klicka nedan medan erbjudandet gäller.': [2,3]}
used = set()
for k in sorted(sents):
    ws = sents[k]; N = len(ws)
    txt = ' '.join(x['w'] for x in ws)
    if txt in OVR:
        i = 0
        for n in OVR[txt]: chunks.append(ws[i:i+n]); i += n
        assert i == N, txt
        used.add(txt); continue
    best = [0.0] + [1e18] * N; prev = [0] * (N + 1)
    for j in range(1, N + 1):
        for n in (1, 2, 3):
            i = j - n
            if i < 0: continue
            v = best[i] + cost(ws[i:j], j == N) + 1.0
            if v < best[j]: best[j], prev[j] = v, i
    cut = []; j = N
    while j > 0: cut.append((prev[j], j)); j = prev[j]
    for i, j in reversed(cut): chunks.append(ws[i:j])
print('overrides not used:', [t for t in OVR if t not in used])
def ts(t): return f'{int(t//3600)}:{int(t%3600//60):02d}:{t%60:05.2f}'
L = ['[Events]', 'Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text']
for j, c in enumerate(chunks):
    st = c[0]['start']; en = chunks[j+1][0]['start'] if j + 1 < len(chunks) else c[-1]['end'] + 0.35
    if j + 1 < len(chunks) and chunks[j+1][0]['sent'] != c[-1]['sent']: en = min(en, c[-1]['end'] + 0.35)
    L.append(f"Dialogue: 0,{ts(st)},{ts(en)},Cap,,0,0,0,,{' '.join(clean(x['w']) for x in c)}")
open(S + 'cap/chunks.ass', 'w').write('\n'.join(L) + '\n')
print(len(chunks), 'chunks; max words', max(len(c) for c in chunks))
print(' | '.join(' '.join(clean(x['w']) for x in c) for c in chunks))
def st2(t): return f'{int(t//3600):02d}:{int(t%3600//60):02d}:{int(t%60):02d},{min(999,int(round((t%1)*1000))):03d}'
out = []
for n, k in enumerate(sorted(sents), 1):
    ws = sents[k]; out.append(f"{n}\n{st2(ws[0]['start'])} --> {st2(ws[-1]['end'])}\n{' '.join(x['w'] for x in ws)}\n")
open(S + 'cap/subtitles.srt', 'w').write('\n'.join(out))
