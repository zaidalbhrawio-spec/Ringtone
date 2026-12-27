import sys,math,os,numpy as np,cv2,subprocess
from PIL import Image,ImageDraw,ImageFont,ImageFilter
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import importlib; globals().update({k:v for k,v in vars(importlib.import_module(os.environ["TL"])).items() if k[0]!="_"})
cv2.setNumThreads(1)
W,H=1080,1920; I='/tmp/w/img/'; F='/tmp/w/fonts/'
INK=(38,46,42); CREAM=(248,242,223); TEAL=(0,70,70); LIME=(214,255,0); CORAL=(255,170,155); ICE=(176,220,245); WHITE=(255,255,255)
FT={'b':F+'BalooBhaijaan2wght600.ttf','r':F+'ArefRuqaawght700.ttf'}
_f={}
def font(k,s):
    if (k,s) not in _f: _f[(k,s)]=ImageFont.truetype(FT[k],s)
    return _f[(k,s)]
cl=lambda x,a=0.,b=1.:max(a,min(b,x))
pr=lambda t,a,d:cl((t-a)/d)
eo=lambda x:1-(1-cl(x))**3
eio=lambda x:cl(x)**2*(3-2*cl(x))
def back(x,s=2.0): x=cl(x)-1; return x*x*((s+1)*x+s)+1
isar=lambda s:any('\u0600'<=c<='\u06ff' for c in s)
# ---------- sprites: premultiplied float-free uint8 RGBA, white paper border + soft shadow
def sticker(im,h=None,border=9,shadow=True):
    if h: im=im.resize((round(im.width*h/im.height),h),Image.LANCZOS)
    p=border+26; c=Image.new('RGBA',(im.width+2*p,im.height+2*p),(0,0,0,0)); c.paste(im,(p,p))
    a=np.array(c.getchannel('A')); r=2*border+1
    o=cv2.dilate(a,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(r,r))) if border else a; o=cv2.GaussianBlur(o,(0,0),1.1)
    out=Image.new('RGBA',c.size,(0,0,0,0))
    if shadow:
        s=cv2.GaussianBlur(np.roll(o,(9,4),(0,1)),(0,0),7); sh=Image.new('RGBA',c.size,(60,48,30,0)); sh.putalpha(Image.fromarray((s*.33).astype('uint8'))); out.alpha_composite(sh)
    if border: wl=Image.new('RGBA',c.size,(255,255,255,0)); wl.putalpha(Image.fromarray(o)); out.alpha_composite(wl)
    out.alpha_composite(c); return pm(out,p)
def pm(im,pad=0):
    a=np.array(im.convert('RGBA')); a[...,:3]=(a[...,:3].astype('uint16')*a[...,3:]//255).astype('uint8'); return a,pad
def draw(C,sp,cx,cy,s=1.,rot=0.,sx=1.,sy=1.,a=1.,anchor='foot',bend=0.,flip=False):
    im,pad=sp
    if a<=.01 or s<=.02: return
    if flip: im=im[:,::-1]
    h,w=im.shape[:2]
    if abs(bend)>.05:   # organic sway: the higher, the more it leans
        yy=np.arange(h,dtype='float32'); off=bend*np.clip((h-pad-yy)/(h-2*pad),0,1)**2
        mx,my=np.meshgrid(np.arange(w,dtype='float32'),yy); im=cv2.remap(im,mx-off[:,None].astype('float32'),my,cv2.INTER_LINEAR)
    ax,ay=w/2,(h-pad if anchor=='foot' else h/2)
    r=math.radians(rot); c_,s_=math.cos(r),math.sin(r); A=np.array([[c_*s*sx,-s_*s*sy],[s_*s*sx,c_*s*sy]])
    cor=np.array([[0,0],[w,0],[0,h],[w,h]])-[ax,ay]; q=cor@A.T+[cx,cy]
    x0,y0=np.floor(q.min(0)).astype(int); x1,y1=np.ceil(q.max(0)).astype(int)
    x0,y0,x1,y1=max(0,x0),max(0,y0),min(W,x1),min(H,y1)
    if x1<=x0 or y1<=y0: return
    M=np.c_[A,np.array([cx,cy])-A@[ax,ay]-[x0,y0]]
    o=cv2.warpAffine(im,M,(int(x1-x0),int(y1-y0)),flags=cv2.INTER_AREA if s<.6 else cv2.INTER_LINEAR)
    if a<1: o=(o*a).astype('uint8')
    R=C[y0:y1,x0:x1]; ia=cv2.merge([255-o[...,3]]*3); R[:]=cv2.add(cv2.multiply(R,ia,scale=1/255),o[...,:3])
_t={}
def text(s,k,size,col):
    key=(s,k,size,col)
    if key not in _t:
        f=font(k,size); d='rtl' if isar(s) else 'ltr'; bb=f.getbbox(s,direction=d,anchor='ls'); p=14
        im=Image.new('RGBA',(bb[2]-bb[0]+2*p,int(size*1.9)),(0,0,0,0)); ImageDraw.Draw(im).text((p-bb[0],int(size*1.2)),s,font=f,fill=col,anchor='ls',direction=d)
        _t[key]=(pm(im),f.getlength(s,direction=d),size)
    return _t[key]
def words(C,t,ws,y,size=62,col=INK,out=None):
    """ws: [(word, time)] right-to-left, each fades/rises in on its word"""
    it=[(text(w_,'b',size,col),t0) for w_,t0 in ws]; sp=size*.27; tot=sum(i[0][1] for i in it)+sp*(len(it)-1); x=W/2+tot/2
    for (sprite,l,_),t0 in it:
        p=eo(pr(t,t0-.05,.2)); draw(C,sprite,x-l/2,y+14*(1-p),a=p,anchor='c'); x-=l+sp
_m={}; HLH=1.16  # marker height; taller on dark backgrounds so no dot falls outside it
def marker(w,h,col,seed=0):
    key=(w,h,col,seed)
    if key not in _m:
        r=np.random.default_rng(seed); im=Image.new('RGBA',(w+20,h+20),(0,0,0,0)); n=9
        top=[(10+w*i/n,10+r.uniform(0,7)-4*i/n) for i in range(n+1)]; bot=[(10+w*i/n+r.uniform(-3,3),10+h-r.uniform(0,7)) for i in range(n,-1,-1)]
        ImageDraw.Draw(im).polygon(top+bot,fill=col+(255,)); _m[key]=np.array(im)
    return _m[key]
def hl(C,t,s,t0,y,size=118,col=LIME,ink=INK,rot=-2.5,cx=W/2):
    """big calligraphic key word with marker sweeping in from the right"""
    if t<t0-.06: return
    sp,l,_=text(s,'r',size,ink); w=int(l+54); h=int(size*HLH); m=marker(w,h,col,len(s)); q=eo(pr(t,t0-.02,.28)); m=m.copy(); m[:,:int(m.shape[1]*(1-q))]=0
    a,_=pm(Image.fromarray(m)); k=.9+.1*back(pr(t,t0-.06,.3)); draw(C,(a,0),cx,y,s=k,rot=rot,anchor='c'); draw(C,sp,cx,y+size*(-.03),s=k,rot=rot,a=eo(pr(t,t0-.06,.14)),anchor='c')
def tag(s,size=54,fill=LIME,ink=INK,padx=34,pady=16,r=22,tail=None,k='b'):
    f=font(k,size); d='rtl' if isar(s) else 'ltr'; l=int(f.getlength(s,direction=d)); w,h=l+2*padx,int(size*1.15)+2*pady; S=2
    im=Image.new('RGBA',(w*S,(h+36)*S),(0,0,0,0)); g=ImageDraw.Draw(im); g.rounded_rectangle((0,0,w*S-1,h*S),r*S,fill=fill)
    if tail: tx=w*(.24 if tail=='l' else .76); d_=-26 if tail=='l' else 26; g.polygon([((tx-18)*S,(h-4)*S),((tx+18)*S,(h-4)*S),((tx+d_)*S,(h+32)*S)],fill=fill)
    im=im.resize((w,h+36),Image.LANCZOS); im=im.crop(im.getbbox()); ImageDraw.Draw(im).text((w/2,h/2),s,font=f,fill=ink,anchor='mm',direction=d); return sticker(im,border=8)
def load(n,h): return sticker(Image.open(I+n+'.png'),h)
SP={}
def init():
    for n in ('stand','tray','sad','panic','shout','pour','tablet','sip','present'): SP[n]=load(n,1060)
    SP['run']=load('run',1040)
    for n in ('c1','c2','c3'): SP[n]=load(n,800)
    SP['c3big']=load('c3',1060)
    SP['cup']=load('cup',330); SP['cups']=load('cup',150); SP['ice']=load('ice',640)
    ic=Image.open('/mnt/project-files/brand/icon.png').convert('RGBA'); ic=ic.crop(ic.getbbox()); SP['icon']=sticker(ic,330); SP['iconS']=sticker(ic,92,border=0,shadow=False)
    SP['owner']=tag('صاحب كافيه',52,LIME); SP['q1']=tag('طلبي جاهز؟',58,CORAL,tail='r'); SP['q2']=tag('وين طلبي؟',58,LIME,tail='l'); SP['q3']=tag('خلص؟',74,CORAL,tail='l')
    SP['s1']=tag('يا محمد!',62,CORAL,tail='r'); SP['s2']=tag('طلب 47!',74,LIME,tail='r'); SP['s3']=tag('يا محمااااد!',88,CORAL,tail='r')
    SP['n1']=tag('يا محمد!',70,CORAL,tail='l'); SP['n2']=tag('طلب 47!',70,CORAL,tail='r')
    SP['cmt']=tag('اكتب رنّة بالتعليقات',60,LIME,padx=44,pady=20,r=34)
    SP['ready']=tag('جاهز',92,LIME,padx=70,pady=26,r=44)
    # notification card
    im=Image.new('RGBA',(700,176),(0,0,0,0)); g=ImageDraw.Draw(im); g.rounded_rectangle((0,0,699,175),38,fill=(255,255,255)); ic2=ic.resize((116,116),Image.LANCZOS); im.alpha_composite(ic2,(554,30))
    g.text((528,30),'رنّة',font=font('b',38),fill=(90,110,105),anchor='ra',direction='rtl'); g.text((528,80),'طلبك جاهز، تفضّل استلمه',font=font('b',46),fill=INK,anchor='ra',direction='rtl'); SP['notif']=sticker(im,border=5)
    # counter card
    def card(v):
        c=Image.new('RGBA',(720,300),(0,0,0,0)); g=ImageDraw.Draw(c); g.rounded_rectangle((0,0,719,299),40,fill=TEAL)
        for x,n,l,cc in ((540,'200','قهوة الزباين',WHITE),(180,str(v),'قهوة أبو كرم',LIME if v else CORAL)):
            g.text((x,118),n,font=font('b',118),fill=cc,anchor='mm'); g.text((x,226),l,font=font('b',46),fill=(220,232,226),anchor='mm',direction='rtl')
        g.line((360,60,360,240),fill=(60,120,118),width=3); return sticker(c,border=10)
    SP['card0']=card(0); SP['card1']=card(1)
    for k,col in (('hl',LIME),('hc',CORAL)):
        s=Image.new('RGBA',(120,110),(0,0,0,0)); g=ImageDraw.Draw(s); g.ellipse((6,4,62,60),fill=col); g.ellipse((58,4,114,60),fill=col); g.polygon([(9,44),(111,44),(60,106)],fill=col); SP[k]=sticker(s.resize((64,58),Image.LANCZOS),border=5)
    fl=Image.new('RGBA',(120,120),(0,0,0,0)); g=ImageDraw.Draw(fl)
    for i in range(3):
        a=math.pi*i/3; x,y=math.cos(a)*50,math.sin(a)*50; g.line((60-x,60-y,60+x,60+y),fill=(95,165,215),width=8)
        for q in (-1,1):
            for z in (-.5,.5): g.line((60+q*x*.62,60+q*y*.62,60+q*x*.62+math.cos(a+z+(math.pi if q<0 else 0))*22,60+q*y*.62+math.sin(a+z+(math.pi if q<0 else 0))*22),fill=(95,165,215),width=6)
    SP['flake']=sticker(fl,border=4)
    lf=Image.new('RGBA',(160,620),(0,0,0,0)); g=ImageDraw.Draw(lf); pts=[(80+74*math.sin(math.pi*u)**.8*sd,10+600*u) for sd,us in ((1,np.linspace(0,1,40)),(-1,np.linspace(1,0,40))) for u in us]; g.polygon(pts,fill=(128,176,60)); g.line(pts+pts[:1],fill=(24,70,50),width=7); g.line((80,20,80,610),fill=(24,70,50),width=5); SP['leaf']=sticker(lf,border=0,shadow=False)
    # logo
    lo=Image.open('/mnt/project-files/brand/vertical_light.png').convert('RGBA'); lo=lo.crop(lo.getbbox()); SP['logo']=pm(lo.resize((round(lo.width*430/lo.height),430),Image.LANCZOS))
# ---------- backgrounds
def paper(col,line,seed=1):
    r=np.random.default_rng(seed); b=np.full((H,W,3),col,'float32'); b+=cv2.resize(r.normal(0,1,(H//2,W//2)).astype('float32'),(W,H))[...,None]*2.2
    im=Image.fromarray(b.clip(0,255).astype('uint8')); g=ImageDraw.Draw(im)
    for x in range(20,W,54):
        y=0
        while y<H: l=int(r.uniform(60,260)); g.line((x,y,x+r.uniform(-1,1),y+l),fill=line,width=2); y+=l+int(r.uniform(14,80))
    for _ in range(120): x,y=r.uniform(0,W),r.uniform(0,H); g.ellipse((x,y,x+3,y+3),fill=line)
    return np.array(im)
yy,xx=np.mgrid[0:H,0:W].astype('float32')
VIG=np.clip(((xx-540)/760)**2+((yy-900)/1180)**2-.25,0,1)
def shade(C,k,col=(96,82,60)):
    m=cv2.merge([np.uint8(VIG*255*k)]*3); C[:]=cv2.add(cv2.multiply(C,255-m,scale=1/255),cv2.multiply(np.full_like(C,col),m,scale=1/255))
def ground(C,x,y,w=330,a=.16):
    if y+44>H: return
    ov=C[int(y)-40:int(y)+44]; m=np.zeros(ov.shape[:2],'uint8'); cv2.ellipse(m,(int(x),40),(int(w/2*1.15),20),0,0,360,int(255*a),-1,cv2.LINE_AA); m=cv2.merge([m]*3); ov[:]=cv2.add(cv2.multiply(ov,255-m,scale=1/255),cv2.multiply(np.full_like(ov,(90,72,44)),m,scale=1/255))
FY=1590
def man(C,t,pose,t0,x=540,y=FY,s=1.,pop=True,amp=9,sp=2.1,**k):
    """paper-puppet: squash & stretch on every pose change, then a gentle sway + breathing"""
    p=pr(t,t0,.42); q=back(p,2.6) if pop else 1; sy=(.80+.20*q)*(1+.007*math.sin(t*3.4)); sx=(1.13-.13*q)
    ground(C,x,y-4,360*s); draw(C,SP[pose],x,y,s=s,sx=sx,sy=sy,bend=amp*math.sin(t*sp),**k)
def popin(C,t,n,t0,x,y,s=1.,rot=0,t1=99,wob=1.6,**k):
    if t<t0: return
    o=1-eo(pr(t,t1,.16)); draw(C,SP[n],x,y+4*math.sin(t*2.3+x),s=s*max(.02,back(pr(t,t0,.34),2.4))*o,rot=rot+wob*math.sin(t*2+x*.01),anchor='c',**k)
def steam(C,t,x,y,s=1.,col=(150,132,104),a=1.):
    for i in range(3):
        pts=[]; ph=t*2.2+i*1.7
        for j in range(22): u=j/21; pts.append((x+(i-1)*34*s+math.sin(u*5+ph)*13*s,y-u*125*s-(t*30%14)))
        L=np.zeros((H,W),'uint8') if False else None
        P=np.int32(np.array(pts)*8); cv2.polylines(C,[P],False,col,int(7*s),cv2.LINE_AA,3)
def clock(C,t,hh,mm,x,y,s=1.,rot=0,ap=1.):
    key=('ck',hh,mm)
    if key not in SP:
        im=Image.new('RGBA',(360,290),(0,0,0,0)); g=ImageDraw.Draw(im); g.rounded_rectangle((0,24,359,289),38,fill=WHITE); g.rounded_rectangle((0,24,359,110),38,fill=TEAL); g.rectangle((0,72,359,110),fill=TEAL)
        for q in (90,270): g.rounded_rectangle((q-9,0,q+9,56),9,fill=INK)
        g.text((180,72),'الساعة',font=font('b',44),fill=WHITE,anchor='mm',direction='rtl'); g.text((180,206),f'{hh}:{mm:02d}',font=font('b',106),fill=INK,anchor='mm'); SP[key]=sticker(im,border=6)
    draw(C,SP[key],x,y,s=s*ap,rot=rot,anchor='c')
BG={}
def rays(t,c1,c2):
    a=np.arctan2(yy[::2,::2]-1050,xx[::2,::2]-540)+t*.12; m=(np.sin(a*9)>0).astype('uint8')*255; m=cv2.GaussianBlur(cv2.resize(m,(W,H),interpolation=cv2.INTER_LINEAR),(3,3),0); m=cv2.merge([m]*3)
    return cv2.add(cv2.multiply(np.full((H,W,3),c1,'uint8'),m,scale=1/255),cv2.multiply(np.full((H,W,3),c2,'uint8'),255-m,scale=1/255))
