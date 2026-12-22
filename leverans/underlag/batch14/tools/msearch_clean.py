#!/usr/bin/env python3
"""msearch.py queries.txt outdir [-k 12] -> runs many CLIP text queries against the b-roll library in one process."""
import json, os, sys, numpy as np
from PIL import Image, ImageDraw
HERE='/home/user/Admin/leverans/underlag/broll'
CLEAN=lambda s: s.startswith('textfri') or s in ('video7','video4','video1','video3','video10','video6','video15','video14','video13','video12','video8','video18','video17','video19','video9','maskinrent2','video64')
qfile, outdir = sys.argv[1], sys.argv[2]; K=int(sys.argv[3]) if len(sys.argv)>3 else 12
rows=[json.loads(l) for l in open(os.path.join(HERE,'index.jsonl'),encoding='utf-8')]
E=np.load(os.path.join(HERE,'emb.npy')).astype(np.float32)
import torch
from transformers import CLIPModel, CLIPProcessor
m=CLIPModel.from_pretrained('openai/clip-vit-base-patch32').eval(); p=CLIPProcessor.from_pretrained('openai/clip-vit-base-patch32')
TW,TH,COLS=144,256,16; sheets={}
def sheet(s):
    if s not in sheets: sheets[s]=Image.open(os.path.join(HERE,'sheets',s+'.jpg'))
    return sheets[s]
for n,line in enumerate(open(qfile,encoding='utf-8')):
    line=line.strip()
    if not line or line.startswith('#'): continue
    tag,q=line.split('|',1)
    with torch.no_grad():
        t=m.get_text_features(**p(text=[q],return_tensors='pt',padding=True))
        t=t if torch.is_tensor(t) else t.pooler_output
        v=torch.nn.functional.normalize(t,dim=-1).numpy()[0]
    s=E@v; order=np.argsort(-s); hits=[]; seen=set()
    for i in order:
        r=rows[i]; key=(r['source'],r['shot_t0'])
        if key in seen or not CLEAN(r['source']): continue
        seen.add(key); hits.append((float(s[i]),r))
        if len(hits)>=K: break
    out=Image.new('RGB',(K*TW,TH+30),'white'); d=ImageDraw.Draw(out)
    print(f"\n## {tag} | {q}")
    for j,(sc,r) in enumerate(hits):
        tile=sheet(r['source']); i=r['tile']
        out.paste(tile.crop(((i%COLS)*TW,(i//COLS)*TH,(i%COLS)*TW+TW,(i//COLS)*TH+TH)),(j*TW,0))
        d.text((j*TW+2,TH+2),f"{j+1}. {r['source'][:20]}",fill='black'); d.text((j*TW+2,TH+15),f"{r['shot_t0']}-{r['shot_t1']} {sc:.2f}",fill='black')
        print(f"{j+1:2d}. {sc:.3f} {r['source']:<28} {r['shot_t0']:>7.2f}-{r['shot_t1']:<7.2f} ({r['kind']} {r['ref']})")
    out.save(os.path.join(outdir,f"{tag}.jpg"),quality=80)
