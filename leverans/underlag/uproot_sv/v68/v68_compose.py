"""v68_compose.py: Swedish graphics on the cleaned video68 picture + our closing card. usage: v68_compose.py OUT.mp4 [--frames a,b,...]"""
import sys, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
S='/tmp/claude-0/s/088234394265/scratchpad/'
V=S+'v68/'; FB=S+'fonts/Montserrat-Bold.ttf'; FX=S+'fonts/Montserrat-ExtraBold.ttf'
W,H=720,1280; FPS='2997/125'; NCLEAN=2028; NTOT=2092
CY=(17,221,250); CY2=(22,242,225)
def F(p,s): return ImageFont.truetype(p,s)
def canvas(): return Image.new('RGBA',(W,H),(0,0,0,0))
def stroke_lines(lines, font, cx, ytop, gap, fill, stroke, sw):
    im=canvas(); d=ImageDraw.Draw(im); y=ytop
    for t in lines:
        b=d.textbbox((0,0),t,font=font,stroke_width=sw); w=b[2]-b[0]
        d.text((cx-w/2-b[0], y-b[1]), t, font=font, fill=fill, stroke_width=sw, stroke_fill=stroke)
        y+= (font.getbbox('H')[3]-font.getbbox('H')[1]) + gap
    return im
# 1 NEJ badge (box x210-509, y552-727)
def nej():
    im=canvas(); d=ImageDraw.Draw(im)
    x0,y0,x1,y1=200,552,520,727
    d.rounded_rectangle((x0,y0,x1,y1),radius=26,fill=CY+(255,))
    f=F(FX,118); b=d.textbbox((0,0),'NEJ',font=f); 
    d.text(((x0+x1)/2-(b[2]-b[0])/2-b[0],(y0+y1)/2-(b[3]-b[1])/2-b[1]),'NEJ',font=f,fill='white')
    return im
# 2 speech bubble (x40-660, y105-290, tail to ~335)
def bubble():
    big=Image.new('RGBA',(W*2,H*2),(0,0,0,0)); d=ImageDraw.Draw(big); z=2
    d.rounded_rectangle((40*z,105*z,668*z,292*z),radius=58*z,fill=(255,255,255,255))
    d.polygon([(132*z,280*z),(196*z,280*z),(138*z,338*z)],fill=(255,255,255,255))
    cx,cy,r=122*z,198*z,46*z
    d.ellipse((cx-r,cy-r,cx+r,cy+r),fill=(150,150,150,255))
    d.ellipse((cx-15*z,cy-30*z,cx+15*z,cy),fill=(205,205,205,255))
    d.pieslice((cx-30*z,cy+4*z,cx+30*z,cy+62*z),180,360,fill=(205,205,205,255))
    f=F(FX,44*z)
    for i,t in enumerate(['”Sätter de igen','röret?”']):
        b=d.textbbox((0,0),t,font=f); x=(196 if i==0 else 236)*z; y=(150 if i==0 else 212)*z
        d.text((x-b[0],y-b[1]),t,font=f,fill=(17,17,17,255))
    return big.resize((W,H),Image.LANCZOS)
# 3 enzyme labels (white fill, cyan outline), centred x 358, block y 594-751
def enz(lines, size):
    f=F(FX,size); cap=f.getbbox('H')[3]-f.getbbox('H')[1]; gap=14
    hblk=cap*len(lines)+gap*(len(lines)-1); ytop=672-hblk/2
    return stroke_lines(lines,f,358,ytop,gap,(255,255,255,255),CY+(255,),7)
# 4 Toppmatare + Frontmatare (y557-739)
def topfront():
    f=F(FX,60); f2=F(FX,56)
    im=canvas(); d=ImageDraw.Draw(im)
    for t,y,ff in (('Toppmatare',566,f),('+',636,f2),('Frontmatare',684,f)):
        b=d.textbbox((0,0),t,font=ff,stroke_width=9); w=b[2]-b[0]
        d.text((357-w/2-b[0],y-b[1]),t,font=ff,fill='white',stroke_width=9,stroke_fill=CY2+(255,))
    return im
# 5 KÖP 2 / FÅ 2 / PÅ KÖPET (y162-395) and FRI / FRAKT (y640-833)
def buy():
    f=F(FX,76); return stroke_lines(['KÖP 2','FÅ 2','PÅ KÖPET'],f,358,172,22,(255,255,255,255),CY+(255,),7)
def ship():
    f=F(FX,86); return stroke_lines(['FRI','FRAKT'],f,362,660,24,(255,255,255,255),CY+(255,),8)
# 6 30 DAGARS / PENGARNA / TILLBAKA over the inpainted guarantee shot (English was x112-615, y484-717)
def g30():
    sz=84
    while max(F(FX,sz).getbbox(t)[2] for t in ['30 DAGARS','PENGARNA','TILLBAKA'])>520: sz-=2
    f=F(FX,sz); cap=f.getbbox('H')[3]-f.getbbox('H')[1]; gap=20; hb=3*cap+2*gap
    return stroke_lines(['30 DAGARS','PENGARNA','TILLBAKA'],f,360,600-hb/2,gap,(255,255,255,255),CY+(255,),7)
G=[('nej',nej(),56,79,'pop'),('bub',bubble(),143,161,'pop2'),
   ('amy',enz(['ALFA-','AMYLAS'],80),800,841,'fade'),('pro',enz(['PROTEAS'],84),848,872,'fade'),('lip',enz(['LIPAS'],90),884,911,'fade'),
   ('tf',topfront(),1803,1852,'cut'),('buy',buy(),1856,1896,'pop'),('ship',ship(),1858,1896,'pop'),('g30',g30(),1935,1952,'pop')]
for n,im,*_ in G: im.save(V+f'gfx/{n}.png')
END=Image.open(V+'gfx/endcard.png').convert('RGB').resize((W,H),Image.LANCZOS)
def tf(im,scale,alpha):
    if scale!=1.0:
        a=np.asarray(im); ys,xs=np.where(a[:,:,3]>0); cx,cy=(xs.min()+xs.max())/2,(ys.min()+ys.max())/2
        w,h=int(W*scale),int(H*scale); s=im.resize((w,h),Image.LANCZOS)
        out=canvas(); out.paste(s,(int(cx-cx*scale),int(cy-cy*scale)),s); im=out
    if alpha<1.0:
        a=np.asarray(im).copy(); a[:,:,3]=(a[:,:,3]*alpha).astype(np.uint8); im=Image.fromarray(a)
    return im
def state(kind,f,a,b):
    k=f-a; r=b-f
    if kind=='pop': s=min(1.0,0.65+0.35*k/4) if k<4 else 1.0; al=min(1.0,0.35+0.65*k/3); return s,(al if r>=1 else 0.6)
    if kind=='pop2': s=min(1.0,0.9+0.05*k); al=min(1.0,0.5+0.25*k); return s,al
    if kind=='fade': al=min(1.0,(k+1)/5, (r+1)/3); return 1.0,al
    return 1.0,1.0
only=None
if '--frames' in sys.argv: only=set(int(x) for x in sys.argv[sys.argv.index('--frames')+1].split(','))
P30=subprocess.Popen(['ffmpeg','-v','error','-i',V+'patch30.mp4','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE); P30A,P30B=1930,1952
dec=subprocess.Popen(['ffmpeg','-v','error','-i',V+'clean_0_2027.mp4','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
out=sys.argv[1]
enc=None if only else subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',FPS,'-i','-','-c:v','libx264','-crf','14','-preset','medium','-pix_fmt','yuv420p',out],stdin=subprocess.PIPE)
for f in range(NTOT):
    if f<NCLEAN:
        b=dec.stdout.read(W*H*3)
        if P30A<=f<=P30B: b=P30.stdout.read(W*H*3)
        fr=Image.frombytes('RGB',(W,H),b)
    else: fr=END.copy()
    for n,im,a,bb,kind in G:
        if a<=f<=bb:
            s,al=state(kind,f,a,bb); o=tf(im,s,al); fr.paste(o,(0,0),o)
    if only is not None:
        if f in only: fr.save(V+f'fr/comp_{f}.png')
        if f>max(only): break
    else: enc.stdin.write(fr.tobytes())
if enc: enc.stdin.close(); enc.wait()
dec.terminate()
print('ok')
