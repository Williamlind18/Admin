"""thumbs.py -> broll_thumbs.npy: an 18x32 grayscale, mean-removed, unit-norm thumbnail of every library row (from the sheet tiles)."""
import json, numpy as np
from PIL import Image
BR='/home/user/Admin/leverans/underlag/broll'
R=[json.loads(l) for l in open(f'{BR}/index.jsonl')]
TW,TH,C=144,256,16; out=np.zeros((len(R),18*32),np.float32); sheets={}
for i,r in enumerate(R):
    s=r['source']
    if s not in sheets: sheets[s]=Image.open(f'{BR}/sheets/{s}.jpg').convert('L')
    k=r['tile']; t=sheets[s].crop(((k%C)*TW,(k//C)*TH,(k%C)*TW+TW,(k//C)*TH+TH)).crop((14,26,130,230)).resize((18,32))
    a=np.asarray(t,np.float32).ravel(); a-=a.mean(); a/=np.linalg.norm(a)+1e-6; out[i]=a
np.save('/tmp/claude-0/s/088234394265/scratchpad/b12/broll_thumbs.npy',out); print(out.shape)
