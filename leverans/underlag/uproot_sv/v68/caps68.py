"""caps68.py: 1-3 word captions (never more), no chunk ending on a small function word when avoidable; ASS in the
skill's style (Montserrat ExtraBold 61, y 867) + SRT per sentence."""
import json, re
from PIL import ImageFont
S='/tmp/claude-0/s/088234394265/scratchpad/v68/'
F=ImageFont.truetype('/tmp/claude-0/s/088234394265/scratchpad/fonts/Montserrat-ExtraBold.ttf',61)
FUNC=set('de det den och att i på för med en ett som är så till av om när vad har inte ju där dit du jag'.split())
import os
TAG=os.environ.get('CAPTAG','')
w=json.load(open(S+f'words_cap{TAG}.json'))
def clean(t): return re.sub(r'[.,;:!]+$','',t)
sents={}
for x in w: sents.setdefault(x['sent'],[]).append(x)
OVR={'Förstör Maskinrent ett enskilt avlopp?':[1,1,3],
 'Tabletterna skadar inte de goda bakterierna, och de sätter inte igen röret.':[1,2,2,1,3,3],
 'Men om enzymerna bryter ner djurhår och fett, vad gör de då i avloppet?':[2,1,2,3,3,3],
 'Svaret ligger i vad de bryter ner.':[2,3,2],
 'Bakom trumman finns ett slutet utrymme.':[2,2,2],
 'Där bildar tvätt- och sköljmedel en kladdig hinna, och i den fastnar djurhår och hudfett.':[2,3,3,3,1,3],
 'Sen flyttar bakterierna in.':[2,2],
 'Det är beläggningen som luktar, och det är den enzymerna bryter ner.':[2,1,2,3,2,2],
 'Här är det viktiga för avloppet: enzymer dödar ingenting.':[3,3,2,1],
 'Amylas bryter ner tvättmedelshinnan, proteas bryter ner hår och lipas bryter ner fett.':[1,2,1,1,3,2,3],
 'Det är allt de gör.':[2,3],
 'Och ja, vattnet hamnar i avloppet.':[2,2,2],
 'Där bryter bakterier ner avfallet.':[3,2],
 'Enzymerna skadar inte dem.':[1,3],
 'Tvärtom hjälper de till att bryta ner fett och protein.':[1,3,3,3],
 'Så avloppets goda bakterier klarar sig utmärkt.':[2,2,3],
 'Dessutom löses beläggningen upp och spolas ut, så inga hårtussar sätter igen röret.':[2,2,3,3,3],
 'En kund med eget avlopp hade aldrig vågat testa enzymer.':[2,3,2,3],
 'Så jag körde en tablett, och handdukarna luktade ingenting.':[3,2,2,2],
 'Avloppet har inte krånglat, och nu kör hon en i månaden.':[1,3,2,2,3],
 'Själv kör jag dem i varje maskin jag servar.':[3,1,3,2],
 'De är säkra för enskilt avlopp och funkar i toppmatare och frontmatare.':[3,3,3,1,2],
 'Just nu är det köp två, få två på köpet, och trettio dagars garanti.':[2,2,2,2,2,3,1],
 'Klicka på länken, så slipper du ringa mig.':[3,3,2]}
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
open(S+f'cap/captions68{TAG}.ass','w').write(ass+'\n'.join(lines)+'\n')
print(len(chunks),'chunks; max words',max(len(c) for c in chunks))
print(' | '.join(' '.join(clean(x['w']) for x in c) for c in chunks))
# srt per sentence
def st2(t): return f'{int(t//3600):02d}:{int(t%3600//60):02d}:{int(t%60):02d},{int(round((t%1)*1000)):03d}'.replace(',1000',',999')
out=[]
for n,k in enumerate(sorted(sents),1):
    ws=sents[k]; out.append(f"{n}\n{st2(ws[0]['start'])} --> {st2(ws[-1]['end'])}\n{' '.join(x['w'] for x in ws)}\n")
open(S+f'cap/subtitles68{TAG}.srt','w').write('\n'.join(out))
