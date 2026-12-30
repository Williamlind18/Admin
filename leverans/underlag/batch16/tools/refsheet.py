"""Kontrollark: en ruta för varje klipp som manusens nya rader pekar på (B = banken, S = ryggradsfilmen).
Använd: python3 refsheet.py ut.jpg. Skriver OBS när ett klipp är kortare än raden begär och TEXT när klippet har text i bilden."""
import json,re,glob,collections,sys,os
HERE=os.path.dirname(os.path.abspath(__file__)); U=os.path.abspath(os.path.join(HERE,'..','..'))
from PIL import Image,ImageDraw,ImageFont
BR=f'{U}/broll'
B=[json.loads(l) for l in open(f'{U}/contentbank/bank.jsonl')]
by=collections.defaultdict(list)
for b in B: by[b['src']].append(b)
refs=[]
for fn in sorted(glob.glob(f'{HERE}/../manus_src/c*.txt')):
    src=None; c=fn[-6:-4]
    for l in open(fn,encoding='utf-8'):
        if l.startswith('@src '): src=l.split()[1]
        if '|' not in l: continue
        for part in l.split('|',1)[1].split(' + '):
            p=part.strip().split(' ')
            if p[0]=='B': s,t=p[1].split('@'); refs.append((c,s,float(t),float(p[2])))
            elif p[0]=='S': refs.append((c,src,float(p[1]),float(p[2])))
seen=[];out=[]
for c,s,t,ln in refs:
    k=(s,round(t,1))
    if k in seen: continue
    seen.append(k)
    sh=[b for b in by[s] if b['t0']-0.06<=t<b['t1']]
    if not sh: print('SAKNAS i banken:',c,s,t); continue
    b=sh[0]
    if abs(b['t0']-t)>0.3 or b['len']+0.05<ln: print(f'OBS {c} {s}@{t}: klippet börjar {b["t0"]:.2f} och är {b["len"]:.2f} s (begärt {ln})')
    if not (b['ren'] or b['ren_kopia']): print(f'TEXT {c} {s}@{t} {b["motiv"]}')
    out.append((c,b,ln))
fp=glob.glob('/usr/share/fonts/**/*Bold*.ttf',recursive=True); F=ImageFont.truetype(fp[0],13)
cols=12; im=Image.new('RGB',(cols*144,((len(out)+cols-1)//cols)*276),(20,20,20)); d=ImageDraw.Draw(im); S={}
for n,(c,b,ln) in enumerate(out):
    if b['src'] not in S: S[b['src']]=Image.open(f"{BR}/sheets/{b['src']}.jpg")
    t=b['tile']; x,y=(n%cols)*144,(n//cols)*276
    im.paste(S[b['src']].crop(((t%16)*144,(t//16)*256,(t%16)*144+144,(t//16)*256+256)),(x,y))
    d.rectangle([x,y+256,x+143,y+275],fill=(0,0,0)); d.text((x+2,y+258),f"{n} {c} {b['src'].replace('textfri_','')[:9]}@{b['t0']:.0f}",fill=(255,255,0),font=F)
im.save(sys.argv[1] if len(sys.argv)>1 else 'refsheet.jpg',quality=82); print(len(out),im.size)
for n,(c,b,ln) in enumerate(out): print(n,c,b['src'],f"{b['t0']:.2f}",b['len'],b['motiv'])
