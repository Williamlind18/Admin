"""caps68.py: 1-3 word captions (never more), no chunk ending on a small function word when avoidable; ASS in the
skill's style (Montserrat ExtraBold 61, y 867) + SRT per sentence."""
import json, re
from PIL import ImageFont
S='/tmp/claude-0/s/088234394265/scratchpad/v68/'
F=ImageFont.truetype('/tmp/claude-0/s/088234394265/scratchpad/fonts/Montserrat-ExtraBold.ttf',61)
FUNC=set('de det den och att i på för med en ett som är så till av om när vad har inte ju där dit du jag'.split())
w=json.load(open(S+'words_cap.json'))
def clean(t): return re.sub(r'[.,;:!]+$','',t)
sents={}
for x in w: sents.setdefault(x['sent'],[]).append(x)
OVR={'Förstör Maskinrent ett enskilt avlopp?':[1,1,3],
 'Nej, de skadar inte de goda bakterierna och sätter inte igen röret.':[1,3,3,2,3],
 'Enzymerna bryter ju ner djurhår och fett.':[2,2,3],
 'Men titta vad de bryter ner.':[3,3],
 'Bakom trumman finns ett slutet utrymme dit vattnet forsar.':[2,3,1,3],
 'Du kan inte se eller nå det.':[3,1,3],
 'Tvätt- och sköljmedel lämnar en kladdig hinna där.':[3,1,3,1],
 'Mjäll och hudfett lägger sig på.':[3,3],
 'För dem är det mat.':[2,3],
 'Det är lukten i tvätten, och det som spelar roll för avloppet.':[3,2,3,2,2],
 'Amylas bryter ner tvättmedelshinnan.':[3,1],
 'Proteas bryter ner hår.':[3,1],
 'Där bryter bakterierna ner avfallet.':[3,2],
 'Möter de samma fett och protein där, hjälper de bara bakterierna med deras jobb.':[2,2,2,1,3,1,3],
 'Därför skadar de inte avloppets goda bakterier.':[3,2,2],
 'En kund med eget avlopp hade aldrig vågat testa enzymer.':[2,3,2,3],
 'Så jag körde en tablett, och handdukarna luktade ingenting.':[3,2,2,2],
 'Avloppet mår bra, och nu kör hon en i månaden.':[3,2,2,3],
 'Jag kör dem överallt, även med eget avlopp.':[3,1,2,2],
 'Säkra för enskilda avlopp, och funkar i toppmatare och frontmatare.':[1,3,2,2,2],
 'Köp två, få två på köpet, runt tvåhundrafemtio kronor styck.':[2,2,2,2,2],
 'Och pengarna tillbaka i trettio dagar.':[3,3]}
chunks=[]
for k in sorted(sents):
    ws=sents[k]; txt=' '.join(x['w'] for x in ws)
    if txt in OVR:
        i=0
        for n in OVR[txt]: chunks.append(ws[i:i+n]); i+=n
        assert i==len(ws),txt
        continue
    i=0
    while i<len(ws):
        best=None
        for n in (3,2,1):
            c=ws[i:i+n]
            if len(c)<n: continue
            L=len(' '.join(clean(x['w']) for x in c))
            if L>16 and n>1: continue
            # hard break after comma inside
            if any(x['w'][-1] in ',' for x in c[:-1]): continue
            weak=clean(c[-1]['w']).lower() in FUNC and i+n<len(ws)
            if weak and n>1: 
                if best is None: best=n
                continue
            best=n; break
        if best is None: best=1
        chunks.append(ws[i:i+best]); i+=best
ass=open(S+'cap/captions.ass').read().split('[Events]')[0]+'[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n'
def ts(t): h=int(t//3600); m=int(t%3600//60); s=t%60; return f'{h}:{m:02d}:{s:05.2f}'
lines=[]
for j,c in enumerate(chunks):
    st=c[0]['start']; en=chunks[j+1][0]['start'] if j+1<len(chunks) else c[-1]['end']+0.35
    if j+1<len(chunks) and chunks[j+1][0]['sent']!=c[-1]['sent']: en=min(en,c[-1]['end']+0.35)
    t=' '.join(clean(x['w']) for x in c)
    b=F.getbbox(t); wpx=b[2]-b[0]; fs='' if wpx<=640 else f'{{\\fs{int(61*640/wpx)}}}'
    lines.append(f'Dialogue: 0,{ts(st)},{ts(en)},Cap,,0,0,0,,{{\\pos(360,867)\\fad(40,0)}}{fs}{t}')
open(S+'cap/captions68.ass','w').write(ass+'\n'.join(lines)+'\n')
print(len(chunks),'chunks; max words',max(len(c) for c in chunks))
print(' | '.join(' '.join(clean(x['w']) for x in c) for c in chunks))
# srt per sentence
def st2(t): return f'{int(t//3600):02d}:{int(t%3600//60):02d}:{int(t%60):02d},{int(round((t%1)*1000)):03d}'.replace(',1000',',999')
out=[]
for n,k in enumerate(sorted(sents),1):
    ws=sents[k]; out.append(f"{n}\n{st2(ws[0]['start'])} --> {st2(ws[-1]['end'])}\n{' '.join(x['w'] for x in ws)}\n")
open(S+'cap/subtitles68.srt','w').write('\n'.join(out))
