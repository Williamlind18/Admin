#!/usr/bin/env python3
"""Hand-picked caption chunks for some sentences: fix_caps.py H"""
import json, re, sys
import os; W = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); H = sys.argv[1]
G = json.load(open(f'{W}/build/words_global_{H}.json'))
sent = json.load(open(f'{W}/build/sent_{H}.json'))
FIX = {
 'Hon tvättade allt på trettio grader för att spara el.': 'Hon tvättade allt|på trettio grader|för att spara el',
 'Jag löste det på ett enda program, och hon tvättar fortfarande på trettio.': 'Jag löste det|på ett enda|program|och hon tvättar|fortfarande|på trettio',
 'Jag har lagat tvättmaskiner i nitton år och plockat isär över tusen.': 'Jag har lagat|tvättmaskiner|i nitton år|och plockat isär|över tusen',
 'Hon tvättade på trettio grader för att spara el och skona kläderna.': 'Hon tvättade|på trettio grader|för att spara el|och skona kläderna',
 'Den var bara två år gammal, men allt hon tvättade luktade surt.': 'Den var bara|två år gammal|men allt|hon tvättade|luktade surt',
 'Det där är två år av tvättar på trettio grader.': 'Det där är|två år av tvättar|på trettio grader',
 'Det enda hon har lagt till är en tablett och ett varmt program i månaden.': 'Det enda hon|har lagt till|är en tablett|och ett varmt|program i månaden',
 'Hon körde maskinrengörare från butiken, och ett varmt program med tom maskin.': 'Hon körde|maskinrengörare|från butiken|och ett|varmt program|med tom maskin',
 'Så i stället för att skicka tillbaka maskinen öppnade jag den.': 'Så i stället|för att skicka|tillbaka maskinen|öppnade jag den',
 'Den passar alla tvättmaskiner, och över femtontusen kunder har redan bytt.': 'Den passar alla|tvättmaskiner|och över|femtontusen kunder|har redan bytt',
 'Samma panel, samma yttertrumma.': 'Samma panel|samma yttertrumma',
 'Handdukarna luktade ingenting.': 'Handdukarna|luktade ingenting',
 'Hett vatten ensamt är som att skölja stekpannan utan diskmedel.': 'Hett vatten|ensamt är|som att skölja|stekpannan|utan diskmedel',
 'Tabletten heter Maskinrent och kommer från svenska Norrtvätt.': 'Tabletten heter|Maskinrent|och kommer från|svenska Norrtvätt',
}
FIX.update(json.load(open('/tmp/claude-0/s/088234394265/scratchpad/b11/capfix.json', encoding='utf-8')))
FIX.update(json.load(open(f'{W}/capfix.json', encoding='utf-8')) if os.path.exists(f'{W}/capfix.json') else {})
p = f'{W}/build/cap_{H}/captions.ass'
L = open(p, encoding='utf-8').read().split('\n')
def ts(t): return f"{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}"
def sec(s): h, m, x = s.split(':'); return int(h) * 3600 + int(m) * 60 + float(x)
clean = lambda w: re.sub(r'[.,;:]$', '', w)
_rx = int(next(l for l in L if l.startswith('PlayResX')).split(':')[1]); _ry = int(next(l for l in L if l.startswith('PlayResY')).split(':')[1])
size = round(92 * _rx / 1080 * (0.9 if _ry / _rx < 1.5 else 1.0)); y = round(0.75 * _ry); X = _rx // 2
drop = []; new = []
for s in sent:
    if s['text'] not in FIX: continue
    ws = [g for g in G if g['sent'] == s['i']]
    chunks = [c.split() for c in FIX[s['text']].split('|')]
    assert sum(len(c) for c in chunks) == len(ws), s['text']
    k = 0; ev = []
    for c in chunks:
        part = ws[k:k + len(c)]; assert [clean(w['w']) for w in part] == [clean(x) for x in c], (part, c); k += len(c)
        ev.append([part[0]['start'], part[-1]['end'] + 0.12, ' '.join(c)])
    for a, b in zip(ev, ev[1:]):
        a[1] = b[0] if b[0] - (a[1] - 0.12) < 0.35 else min(a[1], b[0])
    drop.append((ws[0]['start'] - 0.01, ws[-1]['end'] + 0.13))
    new += ev
out = []
for l in L:
    if l.startswith('Dialogue: 0,') and ',Cap,' in l:
        st = sec(l.split(',')[1])
        if any(a <= st <= b for a, b in drop): continue
    out.append(l)
for st, en, txt in new:
    fs = '' if len(txt) <= 15 else '{\\fs%d}' % max(round(size * 0.63), round(size * 15 / len(txt)))
    out.insert(len(out) - 1 if out[-1] == '' else len(out), f"Dialogue: 0,{ts(st)},{ts(en)},Cap,,0,0,0,,{{\\pos({X},{y})\\fad(40,0)}}{fs}{txt}")
open(p, 'w', encoding='utf-8').write('\n'.join(out))
print('fixed sentences', len(drop), 'events', len(new))
