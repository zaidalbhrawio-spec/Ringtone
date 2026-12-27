import sys,math,subprocess,multiprocessing as mp,numpy as np,cv2,skia
from PIL import Image,ImageDraw,ImageFont
from tl import *
cv2.setNumThreads(1)
W,H,FPS=1080,1920,30
S='/tmp/w/line/spr/'; X='/tmp/w/line/tex/'; LIN=skia.SamplingOptions(skia.FilterMode.kLinear,skia.MipmapMode.kLinear)
INK=(22,18,16); CREAM=(240,235,222); RED=(190,48,30); TEAL=(6,92,90); LIME=(214,255,0)
clamp=lambda x,a=0.,b=1.: max(a,min(b,x))
prog=lambda t,a,b: clamp((t-a)/(b-a))
eo=lambda x: 1-(1-clamp(x))**3
eio=lambda x: clamp(x)**2*(3-2*clamp(x))
def back(x,s=1.9): x=clamp(x)-1; return x*x*((s+1)*x+s)+1
col=lambda c,a=1.: skia.Color(*[int(v) for v in c],int(255*clamp(a)))
def load(p):
    a=cv2.imread(p,-1); a=cv2.cvtColor(a,cv2.COLOR_BGR2RGBA if a.shape[2]==3 else cv2.COLOR_BGRA2RGBA); return skia.Image.fromarray(a,colorType=skia.kRGBA_8888_ColorType).withDefaultMipmaps()
I={n:load(S+n+'.png') for n in [f'stand{i}' for i in range(10)]+[f'sit{i}' for i in range(6)]+[f'walk{i}' for i in range(6)]+['barista0','barista1','hand_red','hand_teal','phone']}
TX={n:load(X+n+'.png') for n in ('red','teal','lime','cream','ground','sky','olive','night','glow','ink','teald','paper')}
WIPE=cv2.imread(X+'wipe.png',0); PMASK=cv2.imread(S+'phone_mask.png',0); INKBG=cv2.cvtColor(cv2.imread(X+'ink.png'),cv2.COLOR_BGR2RGB)
SH={n:TX[n].makeShader(*[skia.TileMode.kRepeat if n in('red','teal','lime','cream') else skia.TileMode.kMirror]*2,LIN) for n in TX}
_bk={}
class G: b=0; f=0                                             # b = boil step (hand-made flicker, 7.5 per second)
def img(c,n,x,y,h,rot=0,anchor=(.5,1.),flip=False,a=1.,sy=1.):       # anchor is the point of the sprite placed at x,y
    im=I[n]; k=h/im.height(); c.save(); c.translate(x,y); c.rotate(rot); c.scale(-k if flip else k,k*sy); c.drawImage(im,-im.width()*anchor[0],-im.height()*anchor[1],LIN,skia.Paint(Alphaf=a)); c.restore()
def halo(c,n,x,y,h,rot=0,anchor=(.5,1.),r=7,colr=CREAM):       # rough cream cut-out edge for dark scenes
    im=I[n]; k=h/im.height(); c.save(); c.translate(x,y); c.rotate(rot); c.scale(k,k)
    c.drawImage(im,-im.width()*anchor[0],-im.height()*anchor[1],LIN,skia.Paint(ImageFilter=skia.ImageFilters.Dilate(r/k,r/k),ColorFilter=skia.ColorFilters.Blend(col(colr),skia.BlendMode.kSrcIn))); c.restore(); img(c,n,x,y,h,rot,anchor)
def poly(p): return skia.Path.Polygon([skia.Point(float(a),float(b)) for a,b in p],False)
def wax(c,p,tex,w,seed=0,dev=2.4,a=1.,cap=skia.Paint.kRound_Cap):
    c.drawPath(p,skia.Paint(Shader=SH[tex],Style=skia.Paint.kStroke_Style,StrokeWidth=w,StrokeCap=cap,StrokeJoin=skia.Paint.kRound_Join,AntiAlias=True,Alphaf=a,PathEffect=skia.DiscretePathEffect.Make(9,dev,seed*7+G.b)))
def rope(c,pts,tex,w,edge=CREAM,n=70,seed=0):                  # a line that passes over itself, strand over strand
    m=max(1,len(pts)//n)
    for i in range(0,len(pts)-1,m):
        q=pts[i:i+m+2]
        if edge: c.drawPath(poly(pts[max(0,i):i+m+1]),skia.Paint(Color=col(edge),Style=skia.Paint.kStroke_Style,StrokeWidth=w+9,AntiAlias=True,StrokeJoin=skia.Paint.kRound_Join))
        wax(c,poly(pts[max(0,i-3):i+m+2]),tex,w,seed,dev=1.6)
def cutlen(pts,s):                                            # first part of a polyline, s in 0..1 of its length
    d=np.r_[0,np.cumsum(np.hypot(*np.diff(pts,axis=0).T))]; L=d[-1]*clamp(s); i=int(np.searchsorted(d,L)); 
    if i<=0: return pts[:1]
    i=min(i,len(pts)-1); u=(L-d[i-1])/max(1e-6,d[i]-d[i-1]); return np.vstack([pts[:i],pts[i-1]+(pts[i]-pts[i-1])*u])
def fillpoly(c,p,tex,dev=2.,a=1.): 
    q=skia.Path.Polygon([skia.Point(float(x),float(y)) for x,y in p],True); c.drawPath(q,skia.Paint(Shader=SH[tex],AntiAlias=True,Alphaf=a,PathEffect=skia.DiscretePathEffect.Make(14,dev,G.b)))
def inkline(c,p,w,colr=INK): c.drawPath(poly(p),skia.Paint(Color=col(colr),Style=skia.Paint.kStroke_Style,StrokeWidth=w,StrokeCap=skia.Paint.kRound_Cap,AntiAlias=True,PathEffect=skia.DiscretePathEffect.Make(12,2.2,G.b+3)))
def bg(c,n='paper'): c.drawImage(TX[n],0,0)
def ground(c,y,x=-60): 
    c.save(); p=skia.Path(); p.moveTo(-10,H+10); p.lineTo(-10,y); [p.lineTo(i*60,y+10*math.sin(i*.8)+6*math.sin(i*2.1+1)) for i in range(20)]; p.lineTo(W+10,H+10); p.close(); c.clipPath(p,True); c.drawImage(TX['ground'],x,y-30); c.restore()
def sky(c,x,y,k=1.,a=1.): c.save(); c.translate(x,y); c.scale(k,k); c.drawImage(TX['sky'],0,0,LIN,skia.Paint(Alphaf=a)); c.restore()
# ---------- text
F={False:'/tmp/w/f/Tajawal-Medium.ttf',True:'/tmp/w/f/NotoNaskhArabic%5Bwght%5D.ttf'}; AK=1.2; _w={}
def word(s,acc,size,c):
    k=(s,acc,size,c)
    if k not in _w:
        f=ImageFont.truetype(F[acc],size,layout_engine=ImageFont.Layout.RAQM); acc and f.set_variation_by_axes([700]); x0,y0,x1,y1=f.getbbox(s,direction='rtl',anchor='ls'); im=Image.new('RGBA',(x1-x0+24,int(size*2.4)),(*c,0)); ImageDraw.Draw(im).text((12-x0,int(size*1.5)),s,font=f,fill=(*c,255),direction='rtl',anchor='ls'); _w[k]=(skia.Image.fromarray(np.array(im),colorType=skia.kRGBA_8888_ColorType),f.getlength(s,direction='rtl'))
    return _w[k]
def rowtext(c,row,cx,y,t,size,fg,ac,gap=.27):
    it=[(word(s,a,int(size*(AK if a else 1)),ac if a else fg),t0,a) for s,t0,a in row]; tot=sum(w for (_,w),_,_ in it)+gap*size*(len(it)-1); x=cx+tot/2
    for (im,w),t0,a in it:
        u=prog(t,t0,t0+.16)
        if u>0: c.drawImage(im,x-w-12,y-int(size*(AK if a else 1))*1.5//1+14*(1-eo(u)),skia.SamplingOptions(),skia.Paint(Alphaf=eo(u)))
        x-=w+gap*size
def caption(c,t):
    for rows,a,b in CAPS:
        if a-.02<=t<b:
            n=next(i for i in range(len(CUT)) if i==len(CUT)-1 or t<CUT[i+1]); dk=n in (7,8) or (n==4 and t>=CUT[4]+.42); fg=CREAM if dk else INK; ac=LIME if dk else (RED if t<CUT[4]+.42 else TEAL)
            y=330 if len(rows)>1 else 385
            for i,r in enumerate(rows): rowtext(c,r,540,y+i*116,t,74,fg,ac)
# ---------- the line
def P_draw():
    s=np.linspace(0,1,900); x=1200-1010*s; y=1330+16*np.sin(s*19); e=np.clip((s-.36)/.5,0,1); w=np.sin(np.pi*e)**2; th=e*2*np.pi*3
    return np.c_[x+w*(230*np.sin(th))*1.0,y+w*(-165*(1-np.cos(th))*(.75+.25*np.sin(th*.37+1))+60*np.sin(th*1.7))]
def knot(cx,cy,R,n=1500,turns=11,seed=2.):                     # tangled ball
    s=np.linspace(0,1,n); a=s*2*np.pi*turns; r=R*(.55+.42*np.sin(a*.731+seed)+.1*np.sin(a*2.3)); return np.c_[cx+r*np.cos(a+.9*np.sin(a*.37)),cy+r*np.sin(a*1.09+.6*np.sin(a*.53+1))*.94]
def join(*p): return np.vstack(p)
def smooth(p,k=31): q=np.pad(p,((k//2,k//2),(0,0)),'edge'); f=np.hanning(k+2)[1:-1]; f/=f.sum(); return np.c_[np.convolve(q[:,0],f,'valid'),np.convolve(q[:,1],f,'valid')]
seg=lambda a,b,n: np.linspace(a,b,n)
def bez(p0,p1,p2,p3,n=40): t=np.linspace(0,1,n)[:,None]; return (1-t)**3*np.array(p0)+3*(1-t)**2*t*np.array(p1)+3*(1-t)*t*t*np.array(p2)+t**3*np.array(p3)
PD=smooth(P_draw(),71)
LOGO=np.vstack([seg((313,1200),(314,330),60).astype(float),bez((314,330),(314,215),(440,150),(531,236))[1:],seg((531,236),(797,502),30)[1:],bez((797,502),(885,592),(835,718),(712,722))[1:],bez((712,722),(612,727),(578,792),(579,862))[1:],bez((579,862),(582,928),(630,994),(706,997))[1:],seg((706,997),(1200,998),30)[1:]])
# ---------- scenes
def hand(c,n,x,y,k=1.9,rot=0): im=I[n]; h=im.height()*k/2; img(c,n,x,y,h,rot,(196/1280,590/720))
def s_draw(c,t):
    bg(c); u=.2+.8*eio(prog(t,-.35,2.7))**.9; p=cutlen(PD,u); rope(c,p,'red',30,n=60); x,y=p[-1]; w=1 if u<.999 else 0; lift=eo(prog(t,2.72,3.1)); hand(c,'hand_red',x+lift*90,y-lift*40+3*math.sin(t*31)*w,1.06,1.6*math.sin(t*9)*w)
QX=[250,336,420,502,584,668,752,834,912]; QN=[0,1,4,3,5,6,2,8,9]
def s_queue(c,t):
    bg(c); z=1+.75*(1-eio(prog(t,P2+.35,P2+1.45)))
    if t>P10+.2: z=1
    c.save(); c.translate(120,1240); c.scale(z,z); c.translate(-120,-1240); sky(c,-120,560,.95,.9*prog(t,CUT[1],CUT[1]+.5))
    c.drawRect(skia.Rect.MakeLTRB(-900,1240,2200,2600),skia.Paint(Shader=SH['paper'])) if 0 else None
    n=sum(t>q for q in Q); sag=3.2*n; e=prog(t,P10+.55,P10+1.0)
    s=np.linspace(-.05,1,240); end=1010; x=s*end; y=1240+sag*np.sin(np.clip(s,0,1)*np.pi)+5*np.sin(s*23); k=np.clip((x-920)/90,0,1); y=y+70*k*k*(.5+.9*e); lp=cutlen(np.c_[x,y],eo(prog(t,CUT[1]-.1,CUT[1]+.6)))
    f=lambda X:float(np.interp(X,x,y))
    img(c,'barista1',84,1180,300,0,(.5,.9)); fillpoly(c,[(-60,1128),(164,1128),(164,1234),(-60,1234)],'olive',1.5); inkline(c,[(-60,1126),(178,1126)],14); inkline(c,[(164,1130),(164,1232)],9); [inkline(c,[(20+i*48,1142),(18+i*48,1226)],4) for i in range(3)]
    for i,(q,X0,nm) in enumerate(zip(Q,QX,QN)):
        if t>q-.08: u=prog(t,q-.08,q+.22); sw=math.sin(t*2.1+i*1.7)*.8; img(c,f'stand{nm}',X0,f(X0)-8-60*(1-eo(u)),372*(.96+.04*back(u)),sw,a=clamp(u*3),sy=.8+.2*back(u))
    wax(c,poly(lp),'red',26,1)
    if t>P10-.05:                                            # number 10 has nowhere to stand
        a=prog(t,P10-.05,P10+.25); g=max(0,t-(FALL)); w=eio(prog(t,FALL-.95,FALL)); X0=992-4*w; img(c,'stand7' if 0 else 'stand4',X0+g*130,f(992)-6-50*(1-eo(a))+1500*g*g,372,(5*math.sin(t*16)*w*(g==0)+16*w)+150*g,(.5,1.),True,a=clamp(a*3))
    c.restore()
M=(560,905)                                                  # mouth
def P_shout():
    a=np.vstack([seg(M,(640,880),10),bez((640,880),(760,820),(900,960),(860,1060),60)]); k=knot(770,1010,330,1500,13,.6); g=np.linspace(0,1,len(k))[:,None]; c0=np.array([770,1010]); k=c0+(k-c0)*(.45+1.5*g**1.4); return smooth(np.vstack([a,k]),41)
PS=P_shout()
def s_shout(c,t):
    bg(c); sky(c,-100,560,1.,.8); T0=CUT[2]; u=prog(t,T0,T0+2.6); sh=math.sin(t*38)*3*(t<T0+1.6); rope(c,cutlen(PS,.03+.97*u**1.15),'red',27,n=110,seed=2)
    img(c,'barista0',330+sh,1560,1000*(1+.02*math.sin(t*19)*(t<T0+1.6)),-1+1.2*math.sin(t*12)*(t<T0+1.6)); fillpoly(c,[(-20,1535),(1100,1535),(1100,1960),(-20,1960)],'ink',2); inkline(c,[(-20,1532),(1100,1532)],20); [inkline(c,[(-10+i*62,1575+9*(i%3)),(-26+i*62,1930)],2.4,(96,86,72)) for i in range(19)]
KN=smooth(np.vstack([seg((-60,1500),(150,1330),50),bez((150,1330),(260,1240),(300,1180),(330,1100),40),knot(540,880,330,1500,12,2.)]),35)
def s_knot(c,t):
    bg(c); T0=CUT[3]; z=1+.05*prog(t,T0,CUT[4]); c.save(); c.translate(540,1000); c.scale(z,z); c.translate(-540,-1000); sky(c,-110,520,1.,1); u=t-T0; rot=2.2*math.sin(u*1.3)
    c.save(); c.translate(540,880); c.rotate(rot); c.translate(-540,-880); m=len(KN); rope(c,KN[:int(m*.55)],'red',27,n=50,seed=3)
    ts=ST[3]+W_[3][4]
    for i,(nm,x,y,r) in enumerate(((0,390,900,-10),(5,690,870,9),(3,545,790,4),(8,470,1050,7),(1,620,1040,-6),(4,320,1040,-14),(9,770,1030,12))):
        q=prog(t,ts-.25+i*.08,ts+.02+i*.08)
        if q>0: img(c,f'stand{nm}',x,y,300*back(q),r+4*math.sin(t*5+i),(.5,.6))
    rope(c,KN[int(m*.55)-4:],'red',27,n=45,seed=4); c.restore()
    ground(c,1590); c.restore(); img(c,'walk5',540,1700,520*(1+.02*u))
def s_pull(c,t):
    c.drawImage(TX['ink'],0,0); T0=CUT[4]; u=eio(prog(t,ST[4]+W_[4][2]-.1,CUT[5]+.05)); hx,hy=505-40*u,1206; k=knot(640,820,270,1300,9,1.1); tail=np.vstack([seg((hx-34,hy),(hx+30,hy-6),20),seg((hx+34,hy-10),(560,1010),50)]); p=smooth(np.vstack([tail,k,seg(k[-1],(1200,560),80)]),35)
    s=np.linspace(0,1,len(p)); line=np.c_[hx+s*(1220-hx),hy-(s*(hy-1130))+7*np.sin(s*30)]; q=np.clip(u*2.2-s*1.2,0,1)[:,None]; q=q*q*(3-2*q); p=p*(1-q)+line*q; tx='red' if u<.62 else 'lime'
    ap=eo(prog(t,T0+.25,T0+.6)); c.save(); c.translate(0,-30*(1-ap)); rope(c,p,tx,25,(20,17,15) if 0 else (232,214,160),n=90,seed=5); c.restore()
    st=G.b%2 if .02<u<.98 else 0; n='walk4' if (u>.35 and st) or u>.7 else 'walk3'; h=640; a=(.86,.255) if n=="walk3" else (.48,.25); ap and halo(c,n,hx+14,hy+4,h,-2*u+(1.2*math.sin(t*20) if 0<u<1 else 0),a)
def screen(kind,t):                                          # phone screen art 480x980, returned as rgb
    a=np.zeros((980,484,4),np.uint8); s=skia.Surface(a); c=s.getCanvas()
    if kind=='qr':
        c.clear(col(CREAM)); r=np.random.default_rng(5); n=17; k=21; x0,y0=(484-n*k)/2,270; ink=skia.Paint(Color=col(INK),AntiAlias=True,PathEffect=skia.DiscretePathEffect.Make(6,1.2,G.b))
        g=r.random((n,n))<.5
        for a_,b_ in ((0,0),(n-5,0),(0,n-5)): g[max(0,b_-1):b_+6,max(0,a_-1):a_+6]=0; g[b_:b_+5,a_:a_+5]=1; g[b_+1:b_+4,a_+1:a_+4]=0; g[b_+2,a_+2]=1
        [c.drawRect(skia.Rect.MakeXYWH(x0+i*k,y0+j*k,k-.5,k-.5),ink) for j in range(n) for i in range(n) if g[j,i]]
        u=prog(t,SCAN-.35,SCAN+.55); y=230+440*(.5-.5*math.cos(u*math.pi*2)); f=prog(t,SCAN+.5,SCAN+.62)
        for (x,yy,dx,dy) in ((28,225,1,1),(456,225,-1,1),(28,675,1,-1),(456,675,-1,-1)): wax(c,poly([(x+dx*60,yy),(x,yy),(x,yy+dy*60)]),'teal',11,1,1)
        if 0<u<1: wax(c,poly([(30,y),(454,y)]),'teal',13,2,1.5)
        if f>0: cc=skia.Path(); cc.addCircle(242,450,150*back(f)); c.drawPath(cc,skia.Paint(Shader=SH['teal'],PathEffect=skia.DiscretePathEffect.Make(12,3,G.b))); wax(c,poly(cutlen(np.array([(170.,455),(225,510),(322,395)]),prog(t,SCAN+.56,SCAN+.75))),'lime',30,3)
    else:
        on=prog(t,DING-.05,DING+.12); c.clear(col(INK if on==0 else LIME)); on or c.drawPaint(skia.Paint(Shader=SH['ink'])); on and c.drawPaint(skia.Paint(Shader=SH['lime'])); on or rowtext(c,[('بنجهز',0,False),('طلبك',0,False)],242,480,t,60,CREAM,LIME); on or [c.drawCircle(242+(j-1)*44,560,9,skia.Paint(Color=col(CREAM,.35+.65*(int(t*4)%3==j)),AntiAlias=True)) for j in range(3)]
        if on>0:
            c.save(); c.translate(242,455); v=back(on); c.scale(v,v); c.rotate(9*math.sin((t-DING)*30)*math.exp(-(t-DING)*1.6)); b=skia.Path(); b.moveTo(-105,60); b.cubicTo(-70,20,-80,-20,-72,-60); b.cubicTo(-62,-125,62,-125,72,-60); b.cubicTo(80,-20,70,20,105,60); b.close(); c.drawPath(b,skia.Paint(Shader=SH['teal'],AntiAlias=True,PathEffect=skia.DiscretePathEffect.Make(10,2,G.b))); wax(c,poly([(-112,62),(112,62)]),'teal',20,4); b2=skia.Path(); b2.addCircle(0,98,20); c.drawPath(b2,skia.Paint(Shader=SH['teal'])); c.restore()
            rowtext(c,[('طلبك',DING+.1,True),('جاهز',DING+.2,True)],242,700,t,72,TEAL,TEAL)
    s.flushAndSubmit(); return a[...,:3] if skia.kN32_ColorType==skia.kRGBA_8888_ColorType else a[...,[2,1,0]]
SRC=np.float32([[0,0],[484,0],[484,980],[0,980]]); DST=np.float32([[950,62],[1434,99],[1358,1081],[874,1044]])
def phone(c,t,kind,x,y,k,rot,hl=None):
    pr=screen(kind,t); w=cv2.warpPerspective(pr,cv2.getPerspectiveTransform(SRC,DST),(2560,1440)); im=skia.Image.fromarray(np.dstack([w,cv2.resize(PMASK,(2560,1440))]),colorType=skia.kRGBA_8888_ColorType)
    if hl: halo(c,'phone',x,y,1440*k,rot,(1154/2560,572/1440),6,hl)
    c.save(); c.translate(x,y); c.rotate(rot); c.scale(k,k); c.drawImage(im,-1154,-572,skia.SamplingOptions(skia.FilterMode.kLinear)); c.restore(); img(c,'phone',x,y,1440*k,rot,(1154/2560,572/1440))
def s_scan(c,t):
    bg(c); T0=CUT[5]; e=back(prog(t,T0-.05,T0+.4),1.2); phone(c,t,'qr',500,1110+700*(1-e),1.03,1.5*math.sin(t*2.3))
def snake():
    y=[985,1335,1685]; return np.vstack([seg((1200,y[0]),(150,y[0]),90),bez((150,y[0]),(-20,y[0]),(-20,y[1]),(150,y[1]),40),seg((150,y[1]),(930,y[1]),90),bez((930,y[1]),(1100,y[1]),(1100,y[2]),(930,y[2]),40),seg((930,y[2]),(-120,y[2]),90)])
SN=snake(); SN[:,1]+=4*np.sin(SN[:,0]*.03)
def s_sit(c,t):
    bg(c); sky(c,-110,560,1.,.55); T0=CUT[6]; u=eio(prog(t,T0-.25,T0+.75)); wax(c,poly(cutlen(SN,u)),'teal',24,6)
    for i,(n,x,y) in enumerate(((1,770,985),(0,330,985),(3,330,1335),(4,765,1335),(5,760,1685),(2,320,1685))):
        q=prog(t,T0+.1+i*.13,T0+.42+i*.13)
        if q>0: img(c,f'sit{n}',x,y-6,285*(.9+.1*back(q)),.5*math.sin(t*2+i),a=clamp(q*3),sy=.75+.25*back(q))
def s_ding(c,t):
    c.drawImage(TX['teald'],0,0); T0=CUT[7]; d=t-DING; sh=math.sin(d*60)*math.exp(-d*2.2)*5 if d>0 else 0
    c.save(); c.clipRect(skia.Rect.MakeLTRB(-50,520,1130,2000),True)              # keep the rings off the caption
    for j in range(5):
        r=(d*330-j*150)
        if d>0 and 0<r: a=clamp(1.3-r/900); p=skia.Path(); p.addCircle(520,1110,300+r); a>0 and wax(c,p,'lime',15*a+3,j+8,5,a)
    c.restore()
    e=eo(prog(t,T0-.05,T0+.35)); phone(c,t,'bell',500+sh*2,1130+80*(1-e),.98,-3+sh,CREAM)
def s_walk(c,t):
    T0=CUT[8]; u=eio(prog(t,T0-.1,CUT[9]-.1)); z=1+.10*u; c.save(); c.translate(540,900); c.scale(z,z); c.translate(-540,-900); a,b,y0,y1=330,750,640,1180
    fillpoly(c,[(-80,-60),(1160,-60),(b,y0),(a,y0)],'night'); fillpoly(c,[(-80,-60),(a,y0),(a,y1),(-80,2000)],'olive'); c.save(); c.scale(-1,1); fillpoly(c,[(-1160,-60),(-b,y0),(-b,y1),(-1160,2000)],'olive'); c.restore(); fillpoly(c,[(a,y0),(b,y0),(b,y1),(a,y1)],'glow')
    fillpoly(c,[(a,y1),(b,y1),(1160,2000),(-80,2000)],'ink'); L=lambda v:(a+150+(-80+190-a-150)*v,y1+(2000-y1)*v); R=lambda v:(b-150+(1160-190-b+150)*v,y1+(2000-y1)*v)
    fillpoly(c,[L(0),R(0),R(1),L(1)],'teal'); v=0; i=0                                    # straight path to the counter
    while i<9: v0=(i/9)**1.8; v1=((i+.42)/9)**1.8; fillpoly(c,[L(v0),R(v0),R(v1),L(v1)],'cream',2.5); i+=1
    for p in ([(a,y0),(b,y0),(b,y1),(a,y1),(a,y0)],[(-80,-60),(a,y0)],[(1160,-60),(b,y0)],[(-80,2000),(a,y1)],[(1160,2000),(b,y1)]): inkline(c,p,13)
    img(c,'barista1',540,1075,370,0,(.5,.9)); fillpoly(c,[(a+24,1040),(b-24,1040),(b-24,y1),(a+24,y1)],'ink',1.5); inkline(c,[(a+10,1038),(b-10,1038)],14); [inkline(c,[(a+50+j*36,1062),(a+48+j*36,1160)],2,(140,128,104)) for j in range(10)]
    h=860-430*u; y=1930-560*u; k=(0,1,2,1)[int(t*7.5)%4]; bob=5*abs(math.sin(t*7.5*math.pi/2)); halo(c,f'walk{k}',540+8*math.sin(t*5.9),y-bob,h,0,(.5,1.),5); c.restore()
LS,LX,LY=.54,216,760
def logo_pts(): return LOGO*LS+np.array([LX,LY])
def s_logo(c,t):
    bg(c); T0=CUT[9]; u=eio(prog(t,T0-.15,T0+2.35)); p=cutlen(logo_pts(),u); wax(c,poly(p),'teal',72,9,3,cap=skia.Paint.kButt_Cap); x,y=p[-1]; l=eo(prog(t,T0+2.45,CUT[10])); hand(c,'hand_teal',x+l*900,y+l*260+3*math.sin(t*31)*(u<1),1.06,1.5*math.sin(t*9)*(u<1))
WM=cv2.cvtColor(cv2.imread('/home/user/Ringtone/reels-studio/brand/vertical_teal.png',-1),cv2.COLOR_BGRA2RGBA); WM=WM[int(WM.shape[0]*.70):]; WMI=skia.Image.fromarray(np.ascontiguousarray(WM),colorType=skia.kRGBA_8888_ColorType).withDefaultMipmaps()
def s_card(c,t):
    bg(c); T0=CUT[10]; q=eio(prog(t,T0,T0+.4)); z=1-.26*q; c.save(); c.translate(540,LY+324); c.translate(0,-340*q); c.scale(z,z); c.translate(-540,-(LY+324))
    b=skia.Path(); b.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(LX,LY,648,648),118,118)); u=prog(t,T0+.05,T0+.6)     # scribble the square in, the line turns lime
    c.save(); c.clipPath(b,True); g=np.vstack([[(LX-60+(i//2+i%2)*62-(0 if i%2 else 0)+(330 if i%2==0 else -330),LY-20 if i%2==0 else LY+668)] for i in range(-12,34)]).astype(float); u>0 and wax(c,poly(cutlen(g,u)),'teal',92,3,4); wax(c,poly(logo_pts()),'lime' if u>.35 else 'teal',73,9,2.,cap=skia.Paint.kButt_Cap); c.restore(); c.restore()
    v=eo(prog(t,T0+.45,T0+.7)); k=300/WMI.width(); c.save(); c.translate(540-150,1020+16*(1-v)); c.scale(k,k); c.drawImage(WMI,0,0,LIN,skia.Paint(Alphaf=v)); c.restore()
def card_text(c,t):                                          # drawn after the rough print pass so the Arabic stays clean
    s=ST[9]+np.array(W_[9]); rowtext(c,[("جرّبها",s[0],False),("بمحلك",s[1],False)],540,1275,t,74,INK,TEAL); rowtext(c,[("شهر",s[2],False),("كامل",s[3],False),("ببلاش",s[4],True)],540,1378,t,74,INK,TEAL)
    rowtext(c,[("وبدون",s[4]+.45,False),("أي",s[4]+.5,False),("التزام",s[4]+.55,False)],540,1452,t,46,INK,TEAL); e=back(prog(t,PILL,PILL+.3))
    if e>0: c.save(); c.translate(540,1540); c.scale(e,e); rowtext(c,[("اكتب",0,False),("رنّة",0,True),("بالتعليقات",0,False)],0,17,t,50,CREAM,LIME); c.restore()
PILL=ST[9]+W_[9][4]+.85
def pill(c,t):
    e=back(prog(t,PILL,PILL+.3))
    if e>0: c.save(); c.translate(540,1540); c.scale(e,e); r=skia.Path(); r.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-310,-52,620,104),48,48)); c.drawPath(r,skia.Paint(Color=col(INK),AntiAlias=True,PathEffect=skia.DiscretePathEffect.Make(10,2.4,G.b))); c.restore()
SC=[s_draw,s_queue,s_shout,s_knot,s_pull,s_scan,s_sit,s_ding,s_walk,s_logo,s_card]
_m={}
def warp(b):                                                  # shared rough print edge, re-drawn every boil step
    if b not in _m:
        r=np.random.default_rng(b+50); n=lambda s,a: cv2.resize(r.normal(0,a,(H//s+2,W//s+2)).astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC); y,x=np.mgrid[0:H,0:W].astype(np.float32); _m[b]=cv2.convertMaps(x+n(5,.95)+n(40,1.1),y+n(5,.95)+n(40,1.1),cv2.CV_16SC2)
    return _m[b]
def frame(f):
    t=f/FPS; G.f=f; G.b=(f//4)%4; n=max(i for i in range(len(SC)) if t>=CUT[i]-1e-6); a=np.zeros((H,W,4),np.uint8); s=skia.Surface(a); c=s.getCanvas()
    w=prog(t,CUT[4],CUT[4]+.42) if n==4 else 1
    z=1+.05*prog(t,CUT[n],CUT[n+1]) if n in (2,5,6,7) else 1; c.save(); c.translate(540,1050); c.scale(z,z); c.translate(-540,-1050)      # slow push in
    SC[3 if w<1 else n](c,t); c.restore(); n==10 and pill(c,t); s.flushAndSubmit(); o=a[...,:3] if skia.kN32_ColorType==skia.kRGBA_8888_ColorType else a[...,[2,1,0]]; o=np.ascontiguousarray(o)
    m=warp(G.b); o=cv2.cvtColor(cv2.remap(o,m[0],m[1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE),cv2.COLOR_RGB2RGBA)
    s=skia.Surface(o,colorType=skia.kRGBA_8888_ColorType); c=s.getCanvas(); card_text(c,t) if n==10 else caption(c,t); s.flushAndSubmit(); o=np.ascontiguousarray(o[...,:3])
    if w<1: cv2.copyTo(INKBG,(WIPE<w*255).astype(np.uint8)*255,o)            # the brush also covers the old caption
    return o.tobytes()
def init(): pass
if __name__=='__main__':
    if sys.argv[1]=='still':
        ts=[float(x) for x in sys.argv[3:]]; w=360
        with mp.get_context('spawn').Pool(4,init) as p: ims=[Image.frombytes('RGB',(W,H),b).resize((w,w*16//9),Image.LANCZOS) for b in p.map(frame,[round(t*FPS) for t in ts])]
        k=6; o=Image.new('RGB',(w*min(k,len(ims)),w*16//9*((len(ims)+k-1)//k))); [o.paste(i,(w*(j%k),w*16//9*(j//k))) for j,i in enumerate(ims)]; o.save(sys.argv[2],quality=90)
    else:
        p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i','/tmp/w/line/mix.wav','-c:v','libx264','-preset','medium','-crf','19','-maxrate','9M','-bufsize','18M','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','192k','-ar','44100','-ac','2','-t',str(END),'-movflags','+faststart',sys.argv[2]],stdin=subprocess.PIPE)
        with mp.get_context('spawn').Pool(4,init) as pool:
            for b in pool.imap(frame,range(int(END*FPS)+1),4): p.stdin.write(b)
        p.stdin.close(); sys.exit(p.wait())
