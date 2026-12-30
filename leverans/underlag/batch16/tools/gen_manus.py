#!/usr/bin/python3
"""Bygger manusfilerna för batch 16 ur källfilerna i ../manus_src/ (en per koncept): python3 gen_manus.py ../manus_src/c*.txt
Varje replik har en bildhänvisning: P<n> = förälderns mening n (bilden som ligger där i den svenska filmen),
S t len text = klipp ur ryggradsfilmen på en viss tid, B källa@t len text = klipp ur contentbanken, OFFER = erbjudandebilden."""
import json,sys,re,os,collections
HERE=os.path.dirname(os.path.abspath(__file__)); U=os.path.abspath(os.path.join(HERE,'..','..'))   # leverans/underlag
sys.path.insert(0,f'{U}/contentbank/tools')
from taxonomy import TAX
NAME={t[1]:t[2] for t in TAX}
B=f'{U}/contentbank/bank.jsonl'
by=collections.defaultdict(list)
for l in open(B):
    r=json.loads(l); by[r['src']].append(r)
for k in by: by[k].sort(key=lambda r:r['t0'])
ST=json.load(open(f'{HERE}/../senttimes.json'))
OUT=os.path.abspath(f'{U}/../batch16')
MINLEN=1.5
def mmss(t): return f"{int(t//60)}:{t%60:04.1f}".replace('.',',')
def pref(meta,a,b):
    s=ST[meta['parentkey']]; t0=s[a-1][0]; t1=s[b-1][1]
    sh=[r for r in by[meta['src']] if r['t1']>t0+0.15 and r['t0']<t1-0.15]
    longs=[r for r in sh if r['len']>=MINLEN]
    shorts=[r for r in sh if r['len']<MINLEN]
    q=' '.join(s[a-1][2].split()[:6]).rstrip(',.:')
    names=[]
    for r in (longs or sh):
        n=NAME.get(r['motiv'],r['motiv']).split(':')[0].lower()
        if n not in names: names.append(n)
    d=f"{meta['srcname']} {mmss(t0)}–{mmss(t1)} (förälderns bild vid ”{q} …”): "+'; '.join(names[:3])
    if shorts and longs: d+=f" · {len(shorts)} klipp under 1,5 s här hoppas över"
    if not longs: d+=" · **bara korta klipp här: byts mot närmaste längre klipp i samma scen**"
    return d,(t0,t1)
def parse_ref(meta,ref):
    out=[]
    for part in [p.strip() for p in (ref[:-2] if ref.endswith(' !') else ref).split(' + ')]:
        if part=='OFFER': out.append('erbjudandebilden (en bild, ligger kvar medan rösten talar om erbjudandet)')
        elif part[0]=='P':
            m=re.match(r'P(\d+)(?:-(\d+))?$',part); a=int(m.group(1)); b=int(m.group(2) or a)
            out.append(pref(meta,a,b)[0])
        elif part[0] in 'SB':
            _,cid,ln,desc=part.split(' ',3)
            if part[0]=='S': out.append(f"{meta['srcname']} {mmss(float(cid))} ({ln.replace('.',',')} s): {desc}")
            else:
                src,t=cid.split('@'); out.append(f"banken `{src}` {mmss(float(t))} ({ln.replace('.',',')} s): {desc}")
        else: raise SystemExit('ref? '+part)
    return ' → '.join(out)
def load(fn):
    meta={'header':[]}; blocks=[]; cur=None
    for raw in open(fn,encoding='utf-8'):
        l=raw.rstrip('\n')
        if not l.strip(): continue
        if l.startswith('@'):
            k,v=l[1:].split(' ',1)
            if k=='h': meta['header'].append(v)
            else: meta[k]=v
        elif l.startswith('== '): cur={'title':l[3:],'hooks':[],'lines':[]}; blocks.append(cur)
        elif l.startswith('#H'): cur['hooks'].append({'label':l[1:],'lines':[]})
        else:
            t,ref=[x.strip() for x in l.split('|',1)]
            (cur['hooks'][-1]['lines'] if cur['hooks'] and cur['title'].startswith('HOOKS') else cur['lines']).append((t,ref))
    return meta,blocks
def wc(lines): return sum(len(t.split()) for t,_ in lines)
def build(fn):
    meta,blocks=load(fn); n=meta['num']; slug=meta['slug']
    body=[b for b in blocks if not b['title'].startswith('HOOKS')]; hk=blocks[0]
    bw=sum(wc(b['lines']) for b in body); hw=[wc(h['lines']) for h in hk['hooks']]
    wpm=float(meta['wpm']); mn=(bw+min(hw))/wpm; mx=(bw+max(hw))/wpm
    f=lambda m: f"{int(m)}:{int(round((m%1)*60)):02d}"
    sl=[len(t.split()) for b in body for t,_ in b['lines']]
    langd=(f"Längd: kroppen {bw} ord, med hook {bw+min(hw)}–{bw+max(hw)} ord. Ungefär {f(mn) if f(mn)==f(mx) else f(mn)+'–'+f(mx)} i {wpm:.0f} ord per minut. "
           + f"Snitt {sum(sl)/len(sl):.1f} ord per mening.".replace('.',',',1))
    # --- txt (inläsning)
    T=[]; T.append(f"Norrtvätt Maskinrent – ny batch 16, C{n} \"{meta['title']}\" ({meta['iter']}), svenskt manus, VERSION 1 (utkast för godkännande, 2026-12-30)")
    T+=meta['header']; T.append(langd)
    T.append(f"Bild per rad: bildmanus_b16_c{n}_{slug}.md (samma repliker, med klippet som ligger under varje rad).")
    T.append(''); T.append(f"TAGNING 1 – tre hooks (alla leder in i \"{hk['title'][6:]}\")"); T.append('')
    for h in hk['hooks']:
        T.append(h['label']+':'); T+=[t for t,_ in h['lines']]; T.append('')
    for i,b in enumerate(body,2):
        T.append(f"TAGNING {i} – {b['title']}"); T+=[t for t,_ in b['lines']]; T.append('')
    open(f"{OUT}/manus_b16_c{n}_{slug}.txt",'w',encoding='utf-8').write('\n'.join(T).rstrip()+'\n')
    # --- md (bild per rad)
    M=[f"# Ny batch 16, C{n} ”{meta['title']}”: bild per rad",'',
       f"{meta['iter']}. Ryggrad: `{meta['src']}` ({meta['srcname']}), den textfria versionen av förälderns film, med samma tider som den svenska annonsen.",'',
       "Så läser du tabellen: till vänster repliken, till höger klippet som ligger i bild medan den sägs. "
       "”Förälderns bild vid …” betyder att repliken ligger på samma klipp som den meningen har i vinnaren. "
       "”Banken” är ett klipp ur contentbanken (`leverans/underlag/contentbank/`), med källa, starttid och längd. "
       "Inget klipp visas kortare än 1,5 s och inget klipp visas två gånger i samma annons.",'',langd,'']
    M+=['## Tagning 1: hooks','',f"Alla tre leder in i: ”{hk['title'][6:]}” Ingen textskylt över bilden; hooken finns i rösten och undertexten.",'']
    for h in hk['hooks']:
        M+=[f"### {h['label']}",'','| Replik | Bild |','|---|---|']
        M+=[f"| {t} | {parse_ref(meta,r)} |" for t,r in h['lines']]; M.append('')
    for i,b in enumerate(body,2):
        M+=[f"## Tagning {i}: {b['title']}",'','| Replik | Bild |','|---|---|']
        M+=[f"| {t} | {parse_ref(meta,r)} |" for t,r in b['lines']]; M.append('')
    open(f"{OUT}/bildmanus_b16_c{n}_{slug}.md",'w',encoding='utf-8').write('\n'.join(M).rstrip()+'\n')
    # --- kontroll: förälderns meningar som används/utelämnas, dubbletter
    used=collections.Counter()
    for b in body:
        for _,r in b['lines']:
            for m in re.finditer(r'P(\d+)(?:-(\d+))?',r):
                for k in range(int(m.group(1)),int(m.group(2) or m.group(1))+1): used[k]+=1
    # klipp som flera rader pekar på (intilliggande rader får dela ett långt klipp)
    idx=0; seen=collections.defaultdict(list)
    def shots_of(r):
        out=[]
        for part in [x.strip() for x in (r[:-2] if r.endswith(' !') else r).split(' + ')]:
            if part[0]=='P':
                m=re.match(r'P(\d+)(?:-(\d+))?$',part); a=int(m.group(1)); b2=int(m.group(2) or a)
                s=ST[meta['parentkey']]; t0=s[a-1][0]; t1=s[b2-1][1]
                sh=[x for x in by[meta['src']] if min(x['t1'],t1)-max(x['t0'],t0)>=0.8]
                out+=[(meta['src'],x['t0']) for x in sh if x['len']>=MINLEN]
            elif part[0]=='S':
                t=float(part.split(' ')[1]); sh=[x for x in by[meta['src']] if x['t0']-0.05<=t<x['t1']]
                out+=[(meta['src'],sh[0]['t0'])] if sh else [(meta['src'],t)]
            elif part[0]=='B':
                src,t=part.split(' ')[1].split('@'); out.append((src,float(t)))
        return out
    for b in body:
        for t,r in b['lines']:
            idx+=1
            for k in shots_of(r): seen[k].append(idx)
    for h in hk['hooks']:
        hs=set(k for t,r in h['lines'] for k in shots_of(r))
        clash=[k for k in hs if k in seen]
        if clash: print('   HOOK',h['label'][:2],'delar klipp med kroppen:',clash)
    for k,v in seen.items():
        if max(v)-min(v)>2: print('   KLIPP PÅ FLERA STÄLLEN:',k,'rader',v)
    N=len(ST[meta['parentkey']])
    print(f"C{n} {slug}: kropp {bw} ord, hooks {hw}, {f(mn)}–{f(mx)}, snitt {sum(sl)/len(sl):.1f} ord/mening, max {max(sl)}")
    print('   oanvända föräldermeningar:',[k for k in range(1,N+1) if k not in used])
    print('   på flera rader:',{k:v for k,v in used.items() if v>1})
for fn in sorted(sys.argv[1:]): build(fn)
