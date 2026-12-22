import json,sys,numpy as np
BR='/home/user/Admin/leverans/underlag/broll'
R=[json.loads(l) for l in open(f'{BR}/index.jsonl')]; E=np.load(f'{BR}/emb.npy').astype(np.float32); E/=np.linalg.norm(E,axis=1,keepdims=True)
SJ=json.load(open('sources.json'))
def row(k,t):
    n=SJ[k]['cuts']; c=[i for i,r in enumerate(R) if r['source']==n and r['shot_t0']-0.05<=t<=r['shot_t1']+0.05]
    return min(c,key=lambda i:abs(R[i]['t']-t))
for a in sys.argv[1:]:
    x,y=a.split('/'); k1,t1=x.split(':'); k2,t2=y.split(':')
    print(a, round(float(E[row(k1,float(t1))]@E[row(k2,float(t2))]),3))
