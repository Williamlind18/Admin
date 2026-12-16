"""capseg.py SRC OUT.json Y0 Y1 -> caption chunks (start/end s, OCR text) from white text in a band."""
import sys, json, subprocess, numpy as np, cv2, tempfile, os
src,out,y0f,y1f=sys.argv[1],sys.argv[2],float(sys.argv[3]),float(sys.argv[4])
W,H=720,1280; Y0,Y1=int(y0f*H),int(y1f*H); fps=2997/125
pr=subprocess.Popen(['ffmpeg','-nostdin','-v','error','-i',src,'-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
prev=None; segs=[]; i=0; crops={}
while True:
    b=pr.stdout.read(W*H*3)
    if len(b)<W*H*3: break
    img=np.frombuffer(b,np.uint8).reshape(H,W,3)[Y0:Y1]
    hsv=cv2.cvtColor(img,cv2.COLOR_RGB2HSV)
    wm=((hsv[:,:,2]>225)&(hsv[:,:,1]<40))
    dk=cv2.dilate((hsv[:,:,2]<80).astype(np.uint8),np.ones((5,5),np.uint8)).astype(bool)
    m=wm&dk
    n=m.sum()
    if prev is None or n<80 or prev.sum()<80:
        new = (n>=80)!=(prev is not None and prev.sum()>=80) if prev is not None else True
    else:
        inter=(cv2.dilate(m.astype(np.uint8),np.ones((5,5)))>0)&prev
        iou=inter.sum()/max(1,prev.sum())
        new = iou<0.55
    if new:
        segs.append({'f0':i,'f1':i,'on':bool(n>=80)})
    else:
        segs[-1]['f1']=i
    if n>=80 and (segs[-1]['f1']-segs[-1]['f0'])==3: crops[len(segs)-1]=img.copy()
    prev=m; i+=1
res=[]
for k,s in enumerate(segs):
    if not s['on'] or k not in crops: continue
    g=cv2.cvtColor(crops[k],cv2.COLOR_RGB2GRAY); g=255-cv2.threshold(g,215,255,cv2.THRESH_BINARY)[1]
    g=cv2.resize(g,None,fx=2,fy=2)
    p=tempfile.mktemp(suffix='.png'); cv2.imwrite(p,g)
    t=subprocess.run(['tesseract',p,'-','--psm','7'],capture_output=True,text=True).stdout.strip(); os.remove(p)
    res.append({'start':round(s['f0']/fps,3),'end':round((s['f1']+1)/fps,3),'f0':s['f0'],'f1':s['f1'],'text':t})
json.dump(res,open(out,'w'),ensure_ascii=False,indent=0)
for r in res: print(f"{r['start']:7.2f}-{r['end']:6.2f}  {r['text']}")
