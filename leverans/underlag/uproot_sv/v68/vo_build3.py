"""vo_build3.py: each paragraph take placed WHOLE (no cuts inside), one atempo per take (1.00-1.08), start at its anchor
or 0.25 s after the previous take. Writes vo3.wav, words_global3.json, plan3.txt."""
import json, subprocess, numpy as np, soundfile as sf
S='/tmp/claude-0/s/088234394265/scratchpad/v68/'
SR=48000; GAP=0.25; END=86.6; TMAX=1.08
W=json.load(open(S+'takes3/words.json')); rows=[l.strip().split('|') for l in open(S+'script_v3.txt') if l.strip()]
anch=[float(a) for a,_ in rows]
# v3 timing: enzyme names on their footage, the offer on the offer boxes, 30 days on the guarantee shot
ANCH_OVR={2:29.10,4:59.10,5:72.60}; TFIX={5:1.04}
for i,v in ANCH_OVR.items(): anch[i]=v
def load(p):
    r=subprocess.run(['ffmpeg','-v','error','-i',p,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True)
    return np.frombuffer(r.stdout,np.float32).copy()
takes=[]
for i in range(len(rows)):
    k=f'T{i+1:02d}'; x=load(S+f'takes3/{k}.mp3'); h=int(SR*0.01); n=len(x)//h
    e=20*np.log10(np.sqrt((x[:n*h].reshape(n,h)**2).mean(1)+1e-12)); v=np.where(e>-48)[0]
    a=max(0,v[0]/100-0.06); b=min(len(x)/SR,(v[-1]+1)/100+0.12)
    takes.append({'k':k,'x':x[int(a*SR):int(b*SR)],'a':a,'dur':b-a})
t=0; plan=[]
for i,tk in enumerate(takes):
    st=0.0 if i==0 else max(anch[i],t+GAP)
    nxt=(anch[i+1] if i+1<len(anch) else END+GAP)
    tempo=TFIX.get(i, min(TMAX,max(1.0,tk['dur']/max(0.1,nxt-GAP-st))))
    t=st+tk['dur']/tempo; plan.append((st,t,tempo))
vo=np.zeros(int((t+1.0)*SR),np.float32); words=[]; sent=0
for tk,(st,en,tp) in zip(takes,plan):
    a=tk['x']
    if tp>1.0005:
        r=subprocess.run(['ffmpeg','-v','error','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-af',f'atempo={tp:.4f}','-f','f32le','-'],input=a.tobytes(),capture_output=True)
        a=np.frombuffer(r.stdout,np.float32)
    i0=int(st*SR); vo[i0:i0+len(a)]+=a[:len(vo)-i0]
    for w in W[tk['k']]:
        words.append({'w':w['text'],'sent':sent,'start':round(st+(w['start']-tk['a'])/tp,3),'end':round(st+(w['end']-tk['a'])/tp,3)})
        if w['text'][-1] in '.?!': sent+=1
sf.write(S+'vo3.wav',vo,SR); json.dump(words,open(S+'words_cap3.json','w'),ensure_ascii=False)
with open(S+'plan3.txt','w') as f:
    for tk,(st,en,tp),an in zip(takes,plan,anch):
        l=f"{tk['k']} anchor {an:6.2f} start {st:6.2f} end {en:6.2f} lag {st-an:+5.2f} tempo {tp:.3f} rå {tk['dur']:.2f}s"; print(l); f.write(l+'\n')
for w in words:
    if w['w'].lower().startswith(('amylas','proteas','lipas','toppmatare','frontmatare','köp','nej','trettio','garanti','klicka','mig')): print('  ',w['w'],w['start'])
print('voice ends',round(t,2))
