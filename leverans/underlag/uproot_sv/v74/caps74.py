"""caps74.py: 1-3 word caption chunks from words_cap.json (never across a sentence, break after , : ;, avoid ending on a
small function word, <= 18 characters) -> cap/chunks.ass (timings for pill_captions.py) + cap/subtitles.srt per sentence."""
import json, re, os
S = '/tmp/claude-0/s/088234394265/scratchpad/v74/'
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
OVR = {'Då är det här boven inne i maskinen.': [2,3,3],
 'Nu visar jag var det gömmer sig, varför inget du testat har hjälpt, och tricket som spolar ut det på ett program.': [3,2,2,2,2,2,3,3,3],
 'Mellan innertrumman, där kläderna ligger, och yttertrumman som håller vattnet finns ett slutet utrymme.': [2,3,2,3,3,1],
 'Du kan inte se det eller nå det, men varje tvätt trycker in djurhår, mjäll och hudfett där.': [3,2,3,3,3,1,3],
 'Bakterier och mögel börjar äta av det, och när kolonin har fått fäste bygger den en sköld som gör den nästan omöjlig att döda: en biofilm.': [3,2,2,3,3,2,2,3,2,2,2],
 'Hon hade testat ättika, bikarbonat och alla rengöringskapslar i butiken, och körde maskinens rengöring två gånger i veckan.': [3,1,1,2,1,2,2,2,2,2],
 'Jag plockade isär maskinen och visade vad som levde bakom trumman.': [3,1,2,3,2],
 'Det gjordes för att bleka vitt och ta bort fläckar, inte för att bryta ner biofilm, och det kan inte lösa upp protein eller fett.': [2,3,1,3,1,3,3,3,3,3],
 'Utan enzymer måste biofilmen skrapas bort för hand: plocka isär maskinen och skrapa kolonin från trumhuset och slangarna.': [2,2,2,2,2,1,3,2,2],
 'Även då är den tillbaka på två veckor, för därinne är det perfekt för den: varmt, mörkt, blött och nytt foder vid varje tvätt.': [2,3,3,2,3,2,1,1,1,3,3],
 'Alfa-amylas löser upp hinnan som kolonin gömmer sig bakom.': [1,3,2,3],
 'Proteas bryter ner djurhåren och mjället den lever på.': [1,2,1,2,3],
 'Och lipas tar bort fettet som håller ihop alltihop.': [2,3,3,1],
 'Nu tar hon en tablett i månaden, och enzymerna gör resten.': [3,2,2,2,2],
 'När det här spreds på nätet hörde jag av mig till Norrtvätt, och nu får alla som använder länken köp två, få två på köpet.': [3,3,2,2,2,3,3,1,2,2,2]}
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
