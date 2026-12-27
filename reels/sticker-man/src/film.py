import sys,math,os,numpy as np,cv2,subprocess
from PIL import Image,ImageDraw,ImageFont,ImageFilter
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from tl import *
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
_m={}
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
    sp,l,_=text(s,'r',size,ink); w=int(l+54); h=int(size*1.16); m=marker(w,h,col,len(s)); q=eo(pr(t,t0-.02,.28)); m=m.copy(); m[:,:int(m.shape[1]*(1-q))]=0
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
Y1,Y2=300,430   # caption line, key-word line
A=AT
CUT=dict(all=w('all',1.2)-.1,n200=A['200']-.05,his=A['his']-.08,zero=A['zero']-.03,watch=A['watch']-.25,eight=A['eight']-.12,qs=A['q1']-.1,left=A['left']-.08,call=A['call1']-.02,twelve=A['twelve']-.12,tr=A['try']-.12,press=A['press']-.1,notif=A['notif']-.06,no=A['noA']-.1,today=A['today']-.12,cta=A['cta1']-.2)
def frame(t):
    c=CUT
    if t<c['watch'] or c['eight']<=t<c['today']: C=BG['p'].copy()
    if t<c['all']:
        draw_y=FY+(1-eo(pr(t,-.12,.3)))*260; man(C,t,'stand',0.02,y=draw_y); popin(C,t,'owner',w('intro',.62),850,1010,rot=5)
        words(C,t,[('هاد',.02),('أبو كرم',w('intro',.42))],Y1+30,74)
    elif t<c['n200']:
        man(C,t,'tray',c['all']); words(C,t,[('بيعمل',c['all']),('قهوة',w('all',1.66))],Y1); hl(C,t,'لكل الناس',w('all',2.05),Y2)
        for i,(n,x,r) in enumerate((('hc',250,-12),('hl',850,10),('hc',800,8))): popin(C,t,n,w('all',2.1)+i*.13,x,[760,700,930][i],rot=r)
    elif t<c['his']:
        pos=[(150,700),(930,690),(130,900),(950,900),(165,1100),(925,1105),(140,1300),(945,1310),(270,560),(815,560)]
        for i,(x,y) in enumerate(pos): popin(C,t,'cups',c['n200']+.05+i*.1,x,y,rot=(i%3-1)*7)
        man(C,t,'tray',-1,s=1.0); n=int(200*eo(pr(t,c['n200'],.75))); k=text(str(n) if n<200 else '200','b',150,INK); m,_=pm(Image.fromarray(marker(360,150,LIME,5)))
        draw(C,(m,0),540,Y1+10,rot=-2.5,anchor='c'); draw(C,k[0],540,Y1-10,rot=-2.5,anchor='c'); words(C,t,[('كاسة',w('200',3.82)),('باليوم',w('200',4.16))],Y2+15)
    elif t<c['zero']:
        man(C,t,'sad',c['his'],x=540); words(C,t,[('وقهوته',c['his']+.05)],Y1); hl(C,t,'هو؟',w('his',5.64),Y2+5)
    elif t<c['watch']:
        z=1+.05*eo(pr(t,c['zero'],.3)); man(C,t,'sad',-1,y=FY-60,s=z,amp=5); shade(C,.62*eo(pr(t,c['zero'],.25))); draw(C,SP['card0'],540,1470+(1-back(pr(t,c['zero']-.02,.35),1.6))*600,rot=-2,anchor='c'); hl(C,t,'صفر',c['zero']+.05,Y1+30,size=180,col=CORAL)
        q=eio(pr(t,c['zero']+.38,.42))
        if q>0: cv2.ellipse(C,(364,1430),(120,88),-4,-80,-80+385*q,CORAL,9,cv2.LINE_AA)
    elif t<c['eight']:
        S=BG['p'].copy(); u=t-c['watch']; px=540+46*math.sin(u*1.5-.6); man(S,t,'stand',-1,y=1425,s=.51,amp=6)
        for i,(x,s,r) in enumerate(((150,.62,-14),(250,.46,8),(330,.34,-8),(960,.62,14),(860,.48,-6),(775,.34,9))): draw(S,SP['leaf'],x,1480,s=s,rot=r+3*math.sin(t*1.6+i))
        m=np.zeros((H,W),'uint8'); o=back(pr(t,c['watch'],.38),1.3); r=int(290*max(.02,o)); cy=int(1130+10*math.sin(u*2.3)); [cv2.circle(m,(int(px+d),cy),r,255,-1,cv2.LINE_AA) for d in (-190,190)]
        D=BG['d'].copy(); rim=cv2.dilate(m,np.ones((3,3),'uint8'),iterations=7); D[rim>0]=(12,30,30); M=cv2.merge([m]*3); C=cv2.add(cv2.multiply(S,M,scale=1/255),cv2.multiply(D,255-M,scale=1/255))
        words(C,t,[('خلّينا',c['watch']+.25),('نراقبه…',w('watch',7.9))],470,74,CREAM)
    elif t<c['qs']:
        man(C,t,'pour',c['eight'],x=640); p=back(pr(t,c['eight']+.05,.35)); clock(C,t,8,0,225,760,.92,-5+1.5*math.sin(t*2),max(.02,p)); words(C,t,[('صبّ',w('eight',9.8)),],Y1); hl(C,t,'قهوته',w('eight',10.08),Y2); 
        if t>w('eight',9.95): steam(C,t,690,930,.75)
    elif t<c['left']:
        sh=7*math.sin(t*46)*(.4+.6*pr(t,A['q2'],1.2)); man(C,t,'panic',c['qs'],x=540+sh,y=FY-120,s=.94,amp=4)
        for n,k,x,sd in (('c1','q1',185,-1),('c2','q2',895,1)):
            e=back(pr(t,A[k]-.06,.38),1.4)
            if t>A[k]-.06: ground(C,x,FY+66,300); draw(C,SP[n],x+sd*(1-e)*420,FY+70,s=.93,bend=8*math.sin(t*2.6+x))
        popin(C,t,'q1',A['q1'],270,690,rot=-5); popin(C,t,'q2',A['q2'],800,640,rot=5); popin(C,t,'q3',A['q3'],470,500,rot=-3,s=1.12)
        for i,(x,y,r,n) in enumerate(((215,480,-8,'q2'),(860,455,7,'q1'),(560,350,3,'q3'))): popin(C,t,n,A['q3']+.16+i*.09,x,y,s=.72,rot=r)
    elif t<c['call']:
        u=t-c['left']; x=720-1150*eio(pr(t,c['left']+.12,.95))**1.0; draw(C,SP['cup'],850,1470,anchor='c',rot=1.2*math.sin(t*8)); steam(C,t,835,1330,.8)
        for i in range(4): 
            y=900+i*150; L=230; x0=int(x+330+i*37%90); cv2.line(C,(x0,y),(x0+L,y),(120,160,110),7,cv2.LINE_AA)
        b=abs(math.sin(u*13)); ground(C,x,FY,330*(1-.25*b)); draw(C,SP['run'],x,FY-46*b,rot=-3+4*math.sin(u*13),anchor='foot'); words(C,t,[('ترك',c['left']+.05),('الكاسة',w('left',14.74))],Y1)
    elif t<c['twelve']:
        n=sum(t>=A[k]-.02 for k in ('call1','call2','call3')); st=A[f'call{n}']; q=eo(pr(t,st,.14))*(1-eio(pr(t,st+.4,.35))); man(C,t,'shout',c['call'],x=770,s=1+.07*q,rot=-3*q,amp=5)
        for k in range(3):
            r=(t*1.5+k/3)%1; cv2.ellipse(C,(585,905),(int(60+250*r),int(60+250*r)),180,-26,26,tuple(int(CREAM[j]+(CORAL[j]-CREAM[j])*(1-r)) for j in range(3)),9,cv2.LINE_AA)
        popin(C,t,'s1',A['call1']+.05,240,1130,rot=-6,t1=A['call2']); popin(C,t,'s2',A['call2']+.05,250,1090,rot=5,t1=A['call3']); popin(C,t,'s3',A['call3']+.05,300,1110,rot=-7)
        words(C,t,[('وراح ينادي',A['call1']),('وينادي',A['call2']),],Y1); hl(C,t,'وينادي!',A['call3']+.05,Y2,col=CORAL)
    elif t<c['tr']:
        q=eio(pr(t,c['twelve']+.05,.85)); m=int(480+240*q); clock(C,t,m//60,m%60 if q<1 else 0,540,600+60*eo(pr(t,A['ice']-.05,.3)),1.0 if t<A['ice'] else 1-.12*eo(pr(t,A['ice'],.3)),3*math.sin(t*9)*(1-q))
        fz=t>w('ice',20.74)-.1
        if fz:
            u=t-w('ice',20.74)+.1; draw(C,SP['ice'],540+5*math.sin(t*40)*max(0,1-u*1.6),1240,s=.68+.36*back(pr(t,w('ice',20.74)-.1,.35),2),anchor='c')
            for i in range(9): x=[110,240,900,985,330,800,95,965,700][i]; popin(C,t,'flake',w('ice',20.74)+i*.04,x,960+((i*173+t*70)%720),s=.6+.25*(i%3),rot=t*30+i*40)
        else: draw(C,SP['cup'],540,1270,s=1.45,anchor='c'); steam(C,t,520,1030,1.1*(1-.7*q),tuple(int(150+80*q-j*18*(1-q)) for j in range(3)))
        if t>=A['ice']-.05: words(C,t,[('القهوة',w('ice',19.76)),('صارت',w('ice',20.36))],Y1-20,)
        hl(C,t,'ثلج',w('ice',20.74),Y2-15,col=ICE)
    elif t<c['press']:
        man(C,t,'present',c['tr'],x=390); popin(C,t,'icon',w('try',1.95),850,960,rot=6)
        for i in range(8):
            a=i*math.pi/4+.2; p=pr(t,w('try',1.98),.35)
            if 0<p<1: cv2.line(C,(int(850+math.cos(a)*(210+50*p)),int(960+math.sin(a)*(210+50*p))),(int(850+math.cos(a)*(225+80*p)),int(960+math.sin(a)*(225+80*p))),(150,190,20),9,cv2.LINE_AA)
        words(C,t,[('فجرّب',c['tr']+.08)],Y1); hl(C,t,'رنّة',w('try',1.95),Y2,size=140)
    elif t<c['notif']:
        man(C,t,'tablet',c['press'],x=600); hit=w('press',22.95); d=1-.13*math.sin(math.pi*pr(t,hit-.07,.22)); popin(C,t,'ready',c['press']+.04,235,960,s=d,rot=-4,wob=.6)
        p=pr(t,hit,.5)
        if 0<p<1: cv2.ellipse(C,(235,960),(int(170+150*p),int(90+130*p)),-4,0,360,tuple(int(LIME[j]*(1-p)*.85+CREAM[j]*(p+.15*(1-p))) for j in range(3)),10,cv2.LINE_AA)
        words(C,t,[('كبسة',c['press']+.08),('وحدة',w('press',22.92))],Y1+40,74)
    elif t<c['no']:
        g=w('notif',24.52); sk=0 if t<g else 6*math.sin(t*50)*max(0,1-(t-g)*1.8); man(C,t,'c3big',c['notif'],x=540+sk,s=.84); 
        for k in range(2):
            p=pr(t,g+k*.18,.6)
            if 0<p<1: cv2.circle(C,(432,1150),int(60+190*p),tuple(int((150,190,20)[j]*(1-p)+CREAM[j]*p) for j in range(3)),8,cv2.LINE_AA)
        if t>g: draw(C,SP['notif'],540,592-(1-back(pr(t,g,.38),1.8))*160,s=.6+.4*eo(pr(t,g,.25)),a=eo(pr(t,g,.1)),rot=-2+1.2*math.sin(t*2),anchor='c')
        words(C,t,[('والزبون',c['notif']+.06),('بيوصله',w('notif',24.04))],Y1-20); hl(C,t,'إشعار على تليفونه',g,Y2-18,size=92)
    elif t<c['today']:
        man(C,t,'stand',c['no'],amp=12)
        for n,x,k,tt in (('n1',225,'noA',26.4),('n2',860,'noB',27.34)):
            t0=w(k,tt); popin(C,t,n,c['no']+.05,x,700 if n=='n1' else 760,rot=-5 if n=='n1' else 6); p=eo(pr(t,t0+.05,.2)); yb=700 if n=='n1' else 760
            if p>0:
                q=(int(x-150),int(yb-70)); cv2.line(C,q,(int(q[0]+300*p),int(q[1]+140*p)),(214,64,52),15,cv2.LINE_AA); p2=eo(pr(t,t0+.17,.2))
                if p2>0: cv2.line(C,(int(x+150),int(yb-70)),(int(x+150-300*p2),int(yb-70+140*p2)),(214,64,52),15,cv2.LINE_AA)
        words(C,t,[('ولا صريخ،',w('noA',26.2)),('ولا نداء',w('noB',27.15))],Y1+40,74)
    elif t<c['cta']:
        hot=w('hot',31.26); k=eo(pr(t,A['hot']-.1,.35)); C=rays(t,(226,246,140),(243,248,205)) if k>=1 else cv2.addWeighted(rays(t,(226,246,140),(243,248,205)),k,BG['p'],1-k,0)
        if t<A['hot']: man(C,t,'pour',c['today'],y=FY-40); steam(C,t,592,890,.75); words(C,t,[('واليوم،',c['today']+.08)],Y1); hl(C,t,'لأول مرة',w('today',28.86),Y2)
        else:
            man(C,t,'sip',A['hot']-.02,y=FY-40); draw(C,SP['card1' if t>hot+.05 else 'card0'],540,1500+(1-back(pr(t,A['hot']+.35,.35),1.5))*600,s=.92*(1+.07*math.sin(math.pi*pr(t,hot+.05,.3))),rot=-2,anchor='c')
            for i in range(6): popin(C,t,('hl','hc')[i%2],hot+i*.08,[190,900,130,950,240,850][i],[760,720,980,960,1180,1160][i]-60*pr(t,hot,1.4),rot=(i%3-1)*12)
            words(C,t,[('شرب',w('hot',30.44)),('قهوته',w('hot',30.74))],Y1); hl(C,t,'سخنة!',hot,Y2,size=130)
    else:
        C=BG['d'].copy(); u=t-c['cta']; draw(C,SP['logo'],540,440,s=.8+.2*back(pr(t,c['cta'],.4)),a=eo(pr(t,c['cta'],.2)),anchor='c')
        words(C,t,[('جرّب',A['cta1']),('رنّة',A['cta1']+.32)],735,72,CREAM); hl(C,t,'شهر ببلاش',w('cta1',3.5),860,size=112,ink=INK)
        man(C,t,'sip',c['cta']+.05,x=540,y=2140); popin(C,t,'cmt',A['cta2']+1.2,540,1600,rot=-2,wob=.8) 
        words(C,t,[('واشرب',w('cta2',4.8)),('قهوتك',w('cta2',5.15))],985,58,CREAM)
    # hard cuts get a tiny paper punch-in
    last=max([v for v in c.values() if v<=t] or [0]); z=1+.022*(1-eo(pr(t,last,.22)))
    if z>1.001: C=cv2.warpAffine(C,np.float32([[z,0,540*(1-z)],[0,z,960*(1-z)]]),(W,H),borderMode=cv2.BORDER_REPLICATE)
    return C
init(); BG['p']=paper(CREAM,(226,216,186)); BG['d']=paper(TEAL,(8,82,80),3)
if __name__=='__main__':
    m=sys.argv[1]
    if m=='s':
        ts=[float(x) for x in sys.argv[2:]]; o=Image.new('RGB',(6*300,((len(ts)+5)//6)*533))
        for i,t in enumerate(ts): f=Image.fromarray(frame(t)).resize((300,533),Image.LANCZOS); ImageDraw.Draw(f).text((4,4),f'{t:.2f}',fill=(255,0,0)); o.paste(f,(i%6*300,i//6*533))
        o.save('/tmp/w/img/sheet.jpg',quality=88)
    else:
        a,b,out=int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
        p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-c:v','libx264','-preset','medium','-crf','17','-threads','1','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vf','scale=out_color_matrix=bt709',out],stdin=subprocess.PIPE)
        for i in range(a,b): p.stdin.write(frame(i/30).tobytes())
        p.stdin.close(); sys.exit(p.wait())
