import sys, subprocess, numpy as np
sys.path.insert(0,'/tmp/w/src')
from lib2 import *
from PIL import Image, ImageDraw, ImageFilter
import lib2
A='/tmp/an/'
# scene table: frame, vo, vo_start, scene_start, scene_end, fx
S=[('f1','l0',0.35,0.0,6.6,'push'),
   ('f2','l1',6.75,6.6,10.6,'shake'),
   ('f3','l2',10.75,10.6,14.0,'punch'),
   ('f4','l3',14.15,14.0,18.45,'rise'),
   ('f5','l4_0',18.6,18.45,22.75,'push'),
   ('f6','l5',22.9,22.75,27.1,'pull')]
END0,D=27.1,30.0
OWN,SAL='أبو سامي','البيّاع'
# subtitles: list of lines; each line list of (word, lime)
SUB=[(OWN,[[('يعني',0),('بدّك',0),('تقنعني',0),('إنّه',0),('زبوني',0)],[('بيعرف',0),('إنّه',0),('طلبه',0),('جاهز',1)],[('بدون',0),('ما',0),('أصرّخ؟',1)]]),
     (SAL,[[('إشعار',1),('على',0),('تليفونه',0)],[('وبدون',0),('تطبيق!',1)]]),
     (OWN,[[('بدون',0),('تطبيق؟!',1)]]),
     (SAL,[[('وكمان',0),('وهو',0),('مستني',0)],[('بيشوف',0),('منيو',1),('محلّك',0),('وعروضك!',1)]]),
     (OWN,[[('وأنا',0),('صرلي',0),('عشر',1),('سنين',1),('بصرّخ؟!',0)]]),
     (SAL,[[('جرّبها',0),('ببلاش',1)],[('اكتب',0),('رنّة',2),('بالكومنت!',0)]])]

def sub_img(name,lines):
    sz=58; lh=84
    imgs=[]
    for ln in lines:
        ws=[{'t':w,'k':'M' if l else 'R','s':sz,'c':(CH if l==2 else (LIME if l==1 else LG))} for w,l in ln]
        pos,tot=layout(ws,0,0,'c',0.36,True); imgs.append((ws,pos,tot))
    wmax=max(t for _,_,t in imgs); bw=int(wmax+90); bh=int(len(lines)*lh+70)
    im=Image.new('RGBA',(W,bh+60),(0,0,0,0)); d=ImageDraw.Draw(im)
    x0=(W-bw)//2
    d.rounded_rectangle((x0,50,x0+bw,50+bh),28,fill=(10,18,18,175))
    # speaker tag
    tag,ox,oy,tw=word_img(name,'M',34,CH)
    tx=W//2-tw/2-22; d.rounded_rectangle((tx,26,tx+tw+44,26+52),26,fill=LIME)
    im.alpha_composite(tag,(int(W//2-tw/2-ox),int(26+38-oy)))
    for i,(ws,pos,tot) in enumerate(imgs):
        by=50+48+lh*i+sz*0.62
        for w,(x,_,wd) in zip(ws,pos):
            if w['c']==CH:  # boxed word
                d.rounded_rectangle((W/2+x-12,by-sz*0.92,W/2+x+wd+12,by+sz*0.32),12,fill=LIME)
            g,gx,gy,_=word_img(w['t'],w['k'],w['s'],w['c'])
            im.alpha_composite(g,(int(W/2+x-gx),int(by-gy)))
    return im
SUBI=[sub_img(n,l) for n,l in SUB]
SUBY=250

base=[]
for f,*_ in S:
    im=Image.open(A+f+'.png').convert('RGB').resize((1296,2304),Image.LANCZOS)  # 1.2x cover
    base.append(im)
logo=Image.open('/mnt/project-files/brand/vertical_light.png'); logo=logo.resize((420,int(420*logo.height/logo.width)),Image.LANCZOS)
endbg=Image.open(A+'f6.png').convert('RGB').resize((W,H)).filter(ImageFilter.GaussianBlur(18))
endbg=Image.blend(endbg,Image.new('RGB',(W,H),TEAL),0.78).convert('RGBA')
def endtxt():
    im=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(im)
    l1=[{'t':'جرّبها','k':'R','s':66,'c':LG},{'t':'ببلاش','k':'M','s':66,'c':LIME},{'t':'لمحلّك','k':'R','s':66,'c':LG}]
    pos,_=layout(l1,W/2,0)
    for w,(x,_,wd) in zip(l1,pos):
        g,gx,gy,_=word_img(w['t'],w['k'],w['s'],w['c']); im.alpha_composite(g,(int(x-gx),int(1180-gy)))
    l2=[{'t':'اكتب','k':'R','s':60,'c':LG},{'t':'رنّة','k':'M','s':60,'c':CH},{'t':'بالكومنت','k':'R','s':60,'c':LG}]
    pos,_=layout(l2,W/2,0,gap=0.4)
    for w,(x,_,wd) in zip(l2,pos):
        if w['c']==CH: d.rounded_rectangle((x-16,1300-58,x+wd+16,1300+22),14,fill=LIME)
        g,gx,gy,_=word_img(w['t'],w['k'],w['s'],w['c']); im.alpha_composite(g,(int(x-gx),int(1300-gy)))
    return im
ENDT=endtxt()
rng2=np.random.default_rng(7)

def scene_frame(i,t):
    f,vo,vs,s0,s1,fx=S[i]; u=(t-s0)/(s1-s0); im=base[i]
    sc=1.0; ox=oy=0.0
    if fx=='push': sc=lerp(1.0,1.12,eio(u))
    elif fx=='pull': sc=lerp(1.07,1.0,eo(u)); oy=-185
    elif fx=='punch': sc=lerp(1.0,1.16,eo5(prog(t,s0,s0+0.35)))*lerp(1,1.04,u)
    elif fx=='rise': sc=1.06; oy=lerp(-170,170,eio(u))
    elif fx=='shake': sc=lerp(1.04,1.12,u)
    if fx in('shake','punch'):
        a=max(0,1-(t-s0)/1.2)*22+4*(fx=='shake')
        ox+=rng2.normal()*a; oy+=rng2.normal()*a
    if i==2 and t>11.9 and t<12.4: ox+=rng2.normal()*18; oy+=rng2.normal()*18  # «بدون تطبيق؟!» jolt
    cw,ch=W/sc*1296/W/1.2,H/sc*2304/H/1.2
    cw,ch=1080/sc,1920/sc
    cx=648+ox; cy=1152+oy
    box=(cx-cw/2,cy-ch/2,cx+cw/2,cy+ch/2)
    return im.transform((W,H),Image.EXTENT,box,Image.BILINEAR)

def frame(n):
    t=n/FPS
    if t>=END0:
        u=prog(t,END0,END0+0.5)
        c=endbg.copy()
        if u<1: c=Image.blend(scene_frame(5,END0-0.01).convert('RGBA'),c,eo(u))
        lp_=prog(t,END0+0.2,END0+0.8);
        if lp_>0:
            lg=logo; s=lerp(0.85,1,back(lp_)); lg=lg.resize((int(lg.width*s),int(lg.height*s)))
            paste(c,lg,W/2-lg.width/2,560-lg.height/2,eo(lp_))
        tp=prog(t,END0+0.7,END0+1.2)
        if tp>0: paste(c,ENDT,0,lerp(30,0,eo(tp)),eo(tp))
        return c.convert('RGB')
    i=max(k for k in range(6) if S[k][3]<=t)
    c=scene_frame(i,t)
    s0=S[i][3]
    # cut fx
    if i in (1,2,5) and t-s0<0.15:  # impact white flash
        a=1-(t-s0)/0.15; c=Image.blend(c,Image.new('RGB',(W,H),(255,250,230)),0.85*a)
    elif i in (3,4) and t-s0<0.25:   # soft crossfade from previous
        prev=scene_frame(i-1,s0-0.001); c=Image.blend(prev,c,eio((t-s0)/0.25))
    c=c.convert('RGBA')
    # subtitle
    vs=S[i][2]; d=ffdur[i]
    a=prog(t,vs-0.08,vs+0.12)*(1-prog(t,vs+d+0.15,vs+d+0.3)) if i<5 else prog(t,vs-0.08,vs+0.12)
    if a>0: paste(c,SUBI[i],0,SUBY+lerp(16,0,eo(prog(t,vs-0.08,vs+0.2))),a)
    if n==0: pass
    return c.convert('RGB')

import wave
ffdur=[len(wav_read(A+'vo/'+s[1]+'.wav'))/SR for s in S]

if __name__=='__main__':
    if len(sys.argv)>1 and sys.argv[1]=='stills':
        for t in [float(x) for x in sys.argv[2:]]:
            frame(int(t*FPS)).save(f'/tmp/an/st_{t:.1f}.jpg',quality=85)
        sys.exit()
    # audio
    b=abuf(D)
    for s,d in zip(S,ffdur): addsig(b,wav_read(A+'vo/'+s[1]+'.wav'),s[2],1.0)
    vo=b.copy()
    mus=beat(D,bpm=104,amp=0.5)
    t=np.arange(len(mus))/SR; mus*=np.clip((D-0.3-t)/1.5,0,1)
    mus=ducked(mus,vo,0.6)*0.22
    sfx=abuf(D)
    addsig(sfx,trans('air',0.10),0.0)
    addsig(sfx,trans('soft_hit',0.16),6.6); addsig(sfx,trans('swell',0.10),6.15)
    addsig(sfx,trans('flick',0.12),10.6); addsig(sfx,trans('soft_hit',0.10),10.6)
    addsig(sfx,trans('slide',0.09),13.85); addsig(sfx,chime(0.06),14.2)
    addsig(sfx,trans('tape',0.12),18.3)
    addsig(sfx,trans('flick',0.10),22.75); addsig(sfx,trans('soft_hit',0.10),22.75)
    addsig(sfx,trans('air',0.09),END0); addsig(sfx,chime(0.16),END0+0.3)
    write_wav(A+'mix.wav',(vo+mus+sfx)[:int(D*SR)])
    p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i',A+'mix.wav',
        '-c:v','libx264','-crf','20','-preset','medium','-pix_fmt','yuv420p','-af','loudnorm=I=-14:TP=-1.5','-c:a','aac','-b:a','160k','-shortest',A+'anime_test.mp4'],stdin=subprocess.PIPE)
    for n in range(int(D*FPS)):
        p.stdin.write(frame(n).tobytes())
    p.stdin.close(); p.wait()
