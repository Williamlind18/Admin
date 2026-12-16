"""vo_build.py: sentence clips from the six takes (word timings), internal pauses >0.22 s cut to 0.16 s, placed at the
English sentence starts with atempo <= 1.08 where a sentence must catch up. Writes vo.wav, words_global.json, plan.txt."""
import json, subprocess, numpy as np, soundfile as sf, re, sys
S='/tmp/claude-0/s/088234394265/scratchpad/v68/'
import os
ITH=float(os.environ.get("ITH","0.22")); IKEEP=float(os.environ.get("IKEEP","0.08")); DROP=[int(x) for x in os.environ.get("DROP","").split(",") if x]
SR=48000; GAP=float(sys.argv[1]) if len(sys.argv)>1 else 0.16; TMAX=1.08; LEAD=float(sys.argv[2]) if len(sys.argv)>2 else 0.25
W=json.load(open(S+'takes2/words.json')); T=json.load(open(S+'takes.json'))
rows=[l.rstrip('\n').split('\t') for l in open(S+'script_v2.tsv')]
starts=[float(r[0]) for r in rows]
def load(p):
    r=subprocess.run(['ffmpeg','-v','error','-i',p,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True)
    return np.frombuffer(r.stdout,np.float32).copy()
def env(x):  # 10 ms rms in dB
    h=int(SR*0.01); n=len(x)//h; e=np.sqrt((x[:n*h].reshape(n,h)**2).mean(1)+1e-12); return 20*np.log10(e)
sents=[]
for ti,t in enumerate(T):
    k=f'T{ti+1:02d}'; x=load(S+f'takes2/{k}.mp3'); ws=W[k]; e=env(x)
    i=0
    for s in t['sentences']:
        n=len(s.split()); sw=ws[i:i+n]; i+=n
        a=sw[0]['start']; b=sw[-1]['end']
        # tighten edges to voiced audio (-42 dB) within the word span, keep 40 ms pad
        fa,fb=int(a*100),min(len(e)-1,int(b*100)+5)
        v=np.where(e[fa:fb]>-42)[0]
        if len(v): a=max(0,(fa+v[0])/100-0.04); b=min(len(x)/SR,(fa+v[-1])/100+0.06)
        clip=x[int(a*SR):int(b*SR)]
        wl=[{'text':w['text'],'start':max(0,w['start']-a),'end':max(0,min(b,w['end'])-a)} for w in sw]
        # compress internal silences > 0.22 s to 0.16 s
        ec=env(clip); sil=ec<-42; segs=[]; j=0
        while j<len(sil):
            if sil[j]:
                k2=j
                while k2<len(sil) and sil[k2]: k2+=1
                if (k2-j)/100>ITH and j>0 and k2<len(sil): segs.append((j/100,k2/100))
                j=k2
            else: j+=1
        out=[]; pos=0.0; removed=[]
        for s0,s1 in segs:
            keep_end=s0+IKEEP; resume=s1-IKEEP
            out.append(clip[int(pos*SR):int(keep_end*SR)]); removed.append((keep_end,resume-keep_end)); pos=resume
        out.append(clip[int(pos*SR):]); clip2=np.concatenate(out)
        def mapt(t):
            d=0
            for p,l in removed:
                if t>p+l: d+=l
                elif t>p: d+=t-p
            return t-d
        for w in wl: w['start']=mapt(w['start']); w['end']=mapt(w['end'])
        sents.append({'text':s,'audio':clip2,'dur':len(clip2)/SR,'words':wl,'cut':round(sum(l for _,l in removed),2)})
assert len(sents)==len(rows)-1,(len(sents),len(rows))
keep=[i for i in range(len(sents)) if i not in DROP]
sents=[sents[i] for i in keep]; starts=[starts[i] for i in keep]+[starts[-1]]
# plan
t=0.0; plan=[]; prev_end=-1
for i,s in enumerate(sents):
    st=max(starts[i]-LEAD, prev_end+GAP, 0.0)
    if i==0: st=0.0
    nxt=starts[i+1]
    avail=nxt-GAP-st
    tempo=min(TMAX,max(1.0,s['dur']/avail)) if avail>0 else TMAX
    end=st+s['dur']/tempo
    plan.append((st,end,tempo)); prev_end=end
total=prev_end
vo=np.zeros(int((total+1.0)*SR),np.float32); words=[]
for s,(st,en,tp) in zip(sents,plan):
    a=s['audio']
    if tp>1.0005:
        r=subprocess.run(['ffmpeg','-v','error','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-af',f'atempo={tp:.4f}','-f','f32le','-'],input=a.tobytes(),capture_output=True)
        a=np.frombuffer(r.stdout,np.float32)
    i0=int(st*SR); vo[i0:i0+len(a)]+=a[:len(vo)-i0]
    for w in s['words']: words.append({'text':w['text'],'start':round(st+w['start']/tp,3),'end':round(st+w['end']/tp,3)})
sf.write(S+'vo.wav',vo,SR)
json.dump(words,open(S+'words_global.json','w'),ensure_ascii=False)
with open(S+'plan.txt','w') as f:
    for i,(s,(st,en,tp)) in enumerate(zip(sents,plan)):
        line=f"{i:2d} en {starts[i]:6.2f} sv {st:6.2f}-{en:6.2f} lag {st-starts[i]:+5.2f} tempo {tp:.3f} cut {s['cut']:.2f}  {s['text'][:55]}"
        f.write(line+'\n'); print(line)
print('voice ends',round(total,2))
