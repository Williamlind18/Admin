import json, subprocess, sys
from io import BytesIO
from PIL import Image, ImageDraw, ImageFont
W='/tmp/claude-0/s/088234394265/scratchpad/c1'; H=sys.argv[1]; vid=sys.argv[2] if len(sys.argv)>2 else f'{W}/build/pic_{H}.mp4'
segs=json.load(open(f'{W}/build/segments_{H}.json'))
f=ImageFont.truetype('/tmp/claude-0/s/088234394265/scratchpad/fonts/Montserrat-Bold.ttf',12)
tiles=[]
for i,g in enumerate(segs):
    for frac in (0.08,0.92):
        t=g['t0']+g['frames']/30*frac
        r=subprocess.run(['ffmpeg','-v','error','-ss',f'{t:.3f}','-i',vid,'-frames:v','1','-vf','scale=90:-2','-f','image2pipe','-vcodec','png','-'],capture_output=True)
        im=Image.open(BytesIO(r.stdout)).convert('RGB')
        c=Image.new('RGB',(90,160+14),'white'); c.paste(im,(0,0)); ImageDraw.Draw(c).text((2,161),f"{i}{'a' if frac<0.5 else 'b'} {g['src']}{g['in']:.0f}",font=f,fill='black')
        tiles.append(c)
cols=20; rows=(len(tiles)+cols-1)//cols
s=Image.new('RGB',(cols*92,rows*176),'grey')
for k,t in enumerate(tiles): s.paste(t,((k%cols)*92,(k//cols)*176))
s.save(f'{W}/qa/segs_{H}.jpg',quality=80); print(s.size)
