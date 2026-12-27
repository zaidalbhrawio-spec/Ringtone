"""«الفرق بين الزحمة والرحمة… نقطة»: kinetic type film, one lime dot carries the whole story.
python3 film.py out.mp4        full render (4 processes, 4 sub-frames per frame for motion blur)
python3 film.py --t 1.2,3.4    contact sheet of stills to /tmp/w/sheet.jpg"""
import json, math, subprocess, sys, numpy as np, skia, uharfbuzz as hb, qrcode, cv2
from multiprocessing import get_context
W,H,FPS,SUB=1080,1920,30,4
J=json.load(open('/tmp/w/words.json')); w=J['w']; END=w['END']
INK=(4,44,44); PAPER=(238,241,239); LIME=(214,255,0); ICE=(150,196,226); MUTE=(70,120,118)
CUT=[0,w['rahme']-.06,w['nuqta']-.08,w['zahme2']-.08,w['zboon']-.10,w['talab']-.06,w['mwazzaf']-.06,w['wnuqta']-.10,w['hay']-.06,w['zboonak']-.10,w['yoqod']-.06,w['jehez']-.10,w['byousalo']-.08,w['cafe']-.12,w['sheel']-.12,w['khalli']-.08,w['ranneh2']-.12,END]
DARK=[1,0,1,0,1,0,1,0,1,0,1,0,1,2,0,1,1]
CX,CY=540,800

# ---------- helpers
cl=lambda x,a=0.,b=1.: max(a,min(b,x))
pr=lambda t,a,d: cl((t-a)/d)
eo=lambda x: 1-(1-cl(x))**4
io=lambda x: (lambda y:y*y*y*(y*(6*y-15)+10))(cl(x))
lerp=lambda a,b,u: a+(b-a)*u
mix=lambda a,b,u: tuple(int(lerp(p,q,cl(u))) for p,q in zip(a,b))
def spring(x,f=2.6,d=6.): return 1-math.exp(-d*x)*math.cos(2*math.pi*f*x) if x>0 else 0.
def col(c,a=1.): return skia.Color(*c,int(255*cl(a)))
def paint(c,a=1.,blur=0,stroke=0):
    p=skia.Paint(AntiAlias=True,Color=col(c,a))
    if blur>.4: p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,blur))
    if stroke: p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(stroke); p.setStrokeCap(skia.Paint.kRound_Cap); p.setStrokeJoin(skia.Paint.kRound_Join)
    return p

FACE={}
def face(k):
    if k not in FACE:
        f=f'/tmp/w/f/Tajawal-{k}.ttf'; FACE[k]=(hb.Font(hb.Face(open(f,'rb').read())),skia.Font(skia.Typeface.MakeFromFile(f),1000))
    return FACE[k]
def contours(path):
    out=[]; cur=None
    for v,p in path:
        if v==skia.Path.kMove_Verb: cur=skia.Path(); out.append(cur); cur.moveTo(p[0])
        elif v==skia.Path.kLine_Verb: cur.lineTo(p[1])
        elif v==skia.Path.kQuad_Verb: cur.quadTo(p[1],p[2])
        elif v==skia.Path.kCubic_Verb: cur.cubicTo(p[1],p[2],p[3])
        elif v==skia.Path.kClose_Verb: cur.close()
    return out
class Word:
    """Shaped Arabic text as glyph paths centred on x=0, baseline y=0. hero='ز' pulls that letter's dot out as the lime ball."""
    def __init__(s,txt,size,hero=None,font='Medium',strip=False):
        hf,sf=face(font); b=hb.Buffer(); b.add_str(txt); b.guess_segment_properties(); hb.shape(hf,b); k=size/1000; x=0; s.g=[]; s.hero=None
        for i,p in zip(b.glyph_infos,b.glyph_positions):
            pa=sf.getPath(i.codepoint) or skia.Path(); m=skia.Matrix(); m.setScale(k,k); m.postTranslate((x+p.x_offset)*k,-p.y_offset*k); pa.transform(m)
            cs=contours(pa) if hero and s.hero is None and txt[i.cluster]==hero else []
            if len(cs)>1:
                d=min(cs,key=lambda c:c.getBounds().width()*c.getBounds().height()); r=d.getBounds(); s.hero=[r.centerX(),r.centerY(),(r.width()+r.height())/4]
                pa=skia.Path(); pa.setFillType(skia.PathFillType.kWinding); [pa.addPath(c) for c in cs if c is not d]
            if not pa.isEmpty(): s.g.append(pa)
            x+=p.x_advance
        l=min(q.getBounds().left() for q in s.g); r=max(q.getBounds().right() for q in s.g); s.w=r-l; m=skia.Matrix(); m.setTranslate(-(l+r)/2,0); [q.transform(m) for q in s.g]
        if s.hero: s.hero[0]-=(l+r)/2
        s.g=s.g[::-1]; s.all=skia.Path(); [s.all.addPath(q) for q in s.g]      # g[0] = first letter read
    def at(s,x,y,k=1.): return (x+s.hero[0]*k,y+s.hero[1]*k,s.hero[2]*k)
    def draw(s,c,x,y,co,a=1.,k=1.,blur=0,per=None):
        if a<=.004: return
        c.save(); c.translate(x,y); c.scale(k,k)
        if per is None: c.drawPath(s.all,paint(co,a,blur))
        else:
            for i,q in enumerate(s.g):
                dx,dy,ro,al,bl=per(i,len(s.g))
                if al*a<=.004: continue
                b=q.getBounds(); c.save(); c.translate(b.centerX()+dx,b.centerY()+dy); c.rotate(ro); c.translate(-b.centerX(),-b.centerY()); c.drawPath(q,paint(co,a*al,bl)); c.restore()
        c.restore()
    def pop(s,c,x,y,co,t,t0,d=.24,k=1.):                                       # blur-in, the reference's signature entrance
        u=eo(pr(t,t0,d)); 
        if t>t0: s.draw(c,x,y,co,u,k*lerp(1.22,1,u),(1-u)*22)
_C={}
def T(txt,size,hero=None,font='Medium'):
    key=(txt,size,hero,font)
    if key not in _C: _C[key]=Word(*key)
    return _C[key]

def row(c,ws,y,t,gap=.30,d=.2):
    # words of one line, right to left, each popping in on its own beat: ws=[(text,size,colour,time)]
    W_=[T(a,b) for a,b,_,_ in ws]; g=gap*ws[0][1]; x=CX+(sum(q.w for q in W_)+g*(len(ws)-1))/2; out=[]
    for q,(_,_,co,t0) in zip(W_,ws): out.append(x-q.w/2); q.pop(c,x-q.w/2,y,co,t,t0-.05,d); x-=q.w+g
    return out
def ball(c,x,y,r,dark,co=LIME,sx=1.,sy=1.,ang=0.,a=1.,glow=1.):
    if a<=0 or r<=.3: return
    if dark and glow>0:
        R=r*3.4+26; c.drawCircle(x,y,R,skia.Paint(AntiAlias=True,Shader=skia.GradientShader.MakeRadial((x,y),R,[col(co,.38*glow*a),col(co,.10*glow*a),col(co,0)],[0,.45,1])))
    if not dark: c.drawOval(skia.Rect.MakeXYWH(x-r*sx,y-r*sy+r*.32,2*r*sx,2*r*sy),paint((60,80,20),.30*a,max(1.,r*.22)))
    c.save(); c.translate(x,y); c.rotate(ang); c.scale(sx,sy)
    hi=mix(co,(255,255,255),.35); lo=mix(co,(70,110,0) if co[2]<120 else (40,90,130),.16 if dark else .34)
    c.drawCircle(0,0,r,skia.Paint(AntiAlias=True,Shader=skia.GradientShader.MakeRadial((-r*.32,-r*.38),r*1.5,[col(hi,a),col(co if dark else mix(co,(120,170,0),.28),a),col(lo,a)],[0,.45,1]))); c.restore()
def arc(p,q,u,h): return lerp(p[0],q[0],u),lerp(p[1],q[1],u)-4*h*u*(1-u)
def ring(c,x,y,t,t0,co,R=150,sw=5,d=.55):
    u=pr(t,t0,d)
    if 0<u<1: c.drawCircle(x,y,20+R*eo(u),paint(co,(1-u)*.8,0,sw*(1-u*.6)))

def make_bg(dark):
    yy,xx=np.mgrid[0:H//2,0:W//2].astype(np.float32); rng=np.random.default_rng(3)
    if dark==1:
        g=np.exp(-(((xx-430)/330)**2+((yy-120)/430)**2)); g2=np.exp(-(((xx-60)/380)**2+((yy-900)/360)**2))
        im=np.stack([1+12*g+3*g2,27+66*g+18*g2,29+62*g+19*g2],-1)
    else:
        v=np.clip(np.hypot((xx-270)/620,(yy-420)/900),0,1)**2; im=np.stack([240-12*v,243-10*v,241-11*v],-1)
    im=cv2.resize(im,(W,H),interpolation=cv2.INTER_LINEAR)+rng.uniform(-.9,.9,(H,W,1)); o=np.full((H,W,4),255,np.uint8); o[:,:,:3]=np.clip(im,0,255); return skia.Image.fromarray(o,colorType=skia.kRGBA_8888_ColorType)
BG={}
def bg(c,k):
    if k not in BG: BG[k]=make_bg(k)
    c.drawImage(BG[k],0,0)

# ---------- crowd, QR, logo
R0=np.random.default_rng(11)
CROWD=[]
while len(CROWD)<58:
    x,y,r=R0.uniform(70,1010),R0.uniform(330,1420),R0.uniform(11,30)
    if abs(x-CX)<430 and 520<y<935: continue
    if all(math.hypot(x-a,y-b)>r+q+12 for a,b,q in CROWD): CROWD.append((x,y,r))
q=qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_L,border=0); q.add_data('https://instagram.com/rannehjo'); q.make(); QM=[(i,j) for j,row in enumerate(q.modules) for i,v in enumerate(row) if v]; QN=len(q.modules)
QS=[(R0.uniform(0,6.28),R0.uniform(500,1100),R0.uniform(0,.16)) for _ in QM]
LG={}
def logo():
    if not LG:
        from PIL import Image
        a=np.array(Image.open('/mnt/project-files/brand/vertical_light.png').convert('RGBA')); wm=a.copy(); wm[:950]=0; wm[985:1078,655:745]=0
        ic=a.copy(); ic=ic[:893]; f=lambda z: skia.Image.fromarray(z.copy(),colorType=skia.kRGBA_8888_ColorType); LG.update(icon=f(ic),wm=f(wm))
    return LG
HQ=skia.SamplingOptions(skia.FilterMode.kLinear,skia.MipmapMode.kLinear)
def img(c,im,x,y,k,a=1.):
    im=im.withDefaultMipmaps(); c.save(); c.translate(x,y); c.scale(k,k); c.drawImage(im,0,0,HQ,skia.Paint(AntiAlias=True,Alphaf=cl(a))); c.restore()

# ---------- scenes: s(c, t absolute, e = time since the cut, d = scene length)
ZY=880
ZP=T('الزحمة',270,'ز').at(CX,ZY)
def s0(c,t,e,d):
    u=io(pr(t,.42,.34)); T('الفرق بين',150).draw(c,CX,lerp(850,650,u),PAPER,1,lerp(1,.60,u))
    T('الزحمة',270,'ز').pop(c,CX,ZY,PAPER,t,w['zahme']-.06)
    u=eo(pr(t,w['zahme']-.06,.24)); p=1+.22*max(0,math.sin((t-1.15)*17))*(t>1.15); ball(c,ZP[0],ZP[1]-(p-1)*40,ZP[2]*u*p,1)
def s1(c,t,e,d):
    # same letters, dot gone: the word lets its breath out
    b=14*math.exp(-6*e)*math.sin(e*22); T('الزحمة',270,'ز').draw(c,CX,ZY+b,INK)
    T('الفرق بين',150).draw(c,CX,650,INK,.45,.60)
    u=pr(e,0,d); x,y=arc(ZP,(985,1240),u,230); ball(c,x,y,lerp(ZP[2],30,u),0,sy=1+.25*abs(u-.35),sx=1-.12*abs(u-.35))
def s2(c,t,e,d):
    W_=T('نقطة',280,'ن'); W_.pop(c,CX,ZY,PAPER,t,CUT[2]-.02,.2); h=W_.at(CX,ZY); u=io(pr(e,0,.26)); x,y=arc((985,1240),h,u,120); sq=.35*math.exp(-9*max(0,e-.26))*math.cos(30*max(0,e-.26))*(u>=1)
    ring(c,h[0],h[1],e,.26,LIME,190); ball(c,x,y,lerp(30,h[2]*1.25,u),1,sx=1+sq,sy=1-sq)
def crowd(c,t,k,co,squeeze=0.,jig=1.):
    for i,(x,y,r) in enumerate(CROWD):
        a=math.atan2(y-CY,x-CX); D=700*(1-k(i)); 
        if k(i)>0: c.drawCircle(x+math.cos(a)*D-math.cos(a)*squeeze+jig*4*math.sin(t*11+i*2.1),y+math.sin(a)*D-math.sin(a)*squeeze+jig*4*math.cos(t*13+i),r,paint(co,.85))
def s3(c,t,e,d):
    crowd(c,t,lambda i:eo(pr(e,.004*i,.4)),INK,squeeze=26*pr(e,.2,.6)); W_=T('الزحمة',240,'ز'); k=1-.05*pr(e,.15,.6)
    W_.draw(c,CX,ZY-20,INK,k=k,per=lambda i,n:(3*math.sin(t*37+i*2),3*math.cos(t*43+i),1.2*math.sin(t*31+i),1,0)); h=W_.at(CX,ZY-20,k); ball(c,h[0]+3*math.sin(t*37),h[1],h[2]*1.1,0)
def s4(c,t,e,d):
    row(c,[('زبون',180,PAPER,w['zboon']),('واقف',180,PAPER,w['waqef'])],ZY-50,t)
    for i in range(7):
        u=eo(pr(e,.03*i,.28)); x=CX+(3-i)*122
        if i==5: hop=abs(math.sin(max(0,e-.3)*11)); ball(c,x,1090-34*hop*(e>.3),36*u,1,sy=1+.12*hop,sx=1-.1*hop)
        else: c.drawCircle(x+(1-u)*200,1090,36*u,paint(MUTE,u))
    c.drawLine(110,1136,970,1136,paint(MUTE,.6*eo(pr(e,0,.3)),0,3))
def s5(c,t,e,d):
    u=pr(t,w['byobrod'],.55); row(c,[('طلب',185,INK,w['talab']),('بيبرد',185,mix(INK,(60,120,165),u),w['byobrod'])],ZY-120,t)
    sh=6*u*math.sin(t*75); ball(c,CX+sh,1130,120*eo(pr(e,0,.25))*(1-.12*u),0,co=mix(LIME,ICE,u))
    for i in (-1,0,1):                                                          # steam dies out as the ball turns to ice
        p=skia.Path(); 
        for k in range(24): y=980-k*5.2; x=CX+i*52+13*math.sin(k*.36+t*7+i); p.lineTo(x,y) if k else p.moveTo(x,y)
        c.drawPath(p,paint(MUTE,.75*(1-u)*eo(pr(e,.1,.2)),0,7))
def s6(c,t,e,d):
    T('موظف',110).pop(c,CX,ZY-240,PAPER,t,w['mwazzaf']-.05,.2); SW,RW=T('صوته',190),T('راح',190); tot=SW.w+RW.w+56; SW.pop(c,CX+tot/2-SW.w/2,ZY-50,PAPER,t,w['soto']-.05,.2)
    g=pr(t,w['rah']+.22,.36); W_=RW
    if t>w['rah']-.05:
        u=eo(pr(t,w['rah']-.05,.2)); W_.draw(c,CX-tot/2+RW.w/2,ZY-50,PAPER,u,per=lambda i,n:(-70*io(g*1.4-.2*i),-30*io(g*1.4-.2*i),-14*io(g*1.4-.2*i),1-io(g*1.4-.2*i),(1-u)*20+16*io(g*1.4-.2*i)))
    A=1-io(pr(t,w['soto']+.1,.62)); p=skia.Path(); L=eo(pr(e,0,.35)); hx=970-860*L; y0=1080
    for k in range(200):
        x=970-860*L*k/199; v=(x-110)/860; y=y0+A*95*math.sin(v*62-t*26)*math.sin(v*math.pi)**1.2*(.55+.45*math.sin(v*17+t*9)); p.lineTo(x,y) if k else p.moveTo(x,y)
    c.drawPath(p,paint(MUTE,1,0,7)); f=max(0,t-(CUT[7]-.2)); ball(c,hx,y0+4200*f*f,30,1)
QY=ZY-40
def s7(c,t,e,d):
    W_=T('والنقطة؟',210,'؟'); W_.pop(c,CX,QY,INK,t,CUT[7]-.02,.2); h=W_.at(CX,QY); u=pr(e,.04,.3); fall=u*u; b=abs(math.sin(max(0,e-.34)*13))*math.exp(-7*max(0,e-.34))
    y=lerp(-60,h[1],fall)-90*b*(u>=1); ball(c,h[0],y,h[2]*1.35,0,sy=1+.3*(u<1),sx=1-.15*(u<1))
RY=ZY+10
def s8(c,t,e,d):
    k=w['ranneh']-.04; T('هاي',110).pop(c,CX,RY-345,PAPER,t,w['hay']-.05,.18)
    if t<k+.06:                                                                 # the dot runs inside a soft membrane and pushes it out
        a=-1.2+e*15; R=205*eo(pr(e,0,.2))*(1-io(pr(t,k-.06,.12))); hx,hy=CX+math.cos(a)*R*.84,RY-60+math.sin(a)*R*.84; p=skia.Path()
        for i in range(121):
            th=i/120*2*math.pi; dd=math.atan2(math.sin(th-a),math.cos(th-a)); r=R*(1+.20*math.exp(-(dd/.42)**2)); X,Y=CX+math.cos(th)*r,RY-60+math.sin(th)*r; p.lineTo(X,Y) if i else p.moveTo(X,Y)
        p.close(); c.drawPath(p,paint(LIME,.5,14,10)); c.drawPath(p,paint(LIME,.95,0,4)); ball(c,hx,hy,38,1)
    W_=T('رنّة',340,'ن'); W_.pop(c,CX,RY,PAPER,t,k,.22); h=W_.at(CX,RY); u=eo(pr(t,k,.2))
    if t>=k+.04: [ring(c,h[0],h[1],t,k+.1+.16*i,LIME,230) for i in range(3)]; ball(c,lerp(CX,h[0],u)+5*math.sin(t*80)*math.exp(-3*(t-k)),lerp(RY-60,h[1],u),lerp(38,h[2]*1.12,u),1)
def s9(c,t,e,d):
    T('زبونك',110).pop(c,CX,520,INK,t,w['zboonak']-.06,.2); T('بيمسح الكود',155).pop(c,CX,690,INK,t,w['yimsah']-.05,.2)
    S=430/QN; x0,y0=CX-215,840; sy=lerp(y0-20,y0+450,.5-.5*math.cos(math.pi*cl((e-.62)/.72)*1))
    for (i,j),(a,R,dl) in zip(QM,QS):
        u=io(pr(e,dl,.42)); 
        if u<=0: continue
        aa=a+(1-u)*2.4; tx,ty=x0+(i+.5)*S,y0+(j+.5)*S; x=tx+math.cos(aa)*R*(1-u); y=ty+math.sin(aa)*R*(1-u); hit=e>.62 and y<sy
        c.drawCircle(x,y,S*.47,paint((0,104,96) if hit else INK,1)) 
    if e>.55:
        a=eo(pr(e,.55,.12)); c.drawRect(skia.Rect.MakeLTRB(x0-40,sy-70,x0+470,sy),skia.Paint(Shader=skia.GradientShader.MakeLinear([(0,sy-70),(0,sy)],[col(LIME,0),col(LIME,.45*a)]))); c.drawLine(x0-40,sy,x0+470,sy,paint((150,200,0),a,0,7)); ball(c,x0+470,sy,24*a,0)
def s10(c,t,e,d):
    T('وبيقعد',110).pop(c,CX,ZY-300,PAPER,t,w['yoqod']-.05,.2); T('مرتاح',240).pop(c,CX,ZY-90,PAPER,t,w['mirtah']-.05,.22)
    y0=1060; hit=.30; u=pr(e,0,hit); sag=150*spring(e-hit,1.7,4.2); sw=16*math.sin((e-hit)*3.2)*pr(e,hit,.5); by=lerp(-80,y0-62,u*u) if u<1 else y0-62+sag; bx=CX+sw; p=skia.Path(); p.moveTo(-20,y0-20)
    if u<1: p.lineTo(W+20,y0-20)
    else: p.cubicTo(260,y0-20,bx-210,y0+sag,bx,y0+sag); p.cubicTo(bx+210,y0+sag,W-260,y0-20,W+20,y0-20)
    c.drawPath(p,paint(PAPER,.9,0,7)); ball(c,bx,by-4,60,1,sy=1+.2*(u<1),sx=1-.1*(u<1))
def s11(c,t,e,d):
    W_=T('جهز طلبه؟',190); n=len(W_.g); k=cl((e-.03)/.62)*n
    W_.draw(c,CX,ZY-20,INK,per=lambda i,m:(0,26*(1-eo(k-i)),0,1. if k>i else 0,0))
    i=min(n-1,int(k)); x=CX+(W_.g[i].getBounds().left() if k>0 else W_.w/2)-22; on=1 if k<n else (math.sin((e)*18)>-.2)
    if on: c.drawRoundRect(skia.Rect.MakeXYWH(x-7,ZY-190,14,215),7,7,paint((150,200,0)))
def s12(c,t,e,d):
    T('بيوصله إشعار',135).pop(c,CX,545,PAPER,t,w['byousalo']-.05,.2); T('على تليفونه',105).pop(c,CX,690,PAPER,t,w['ala']-.05,.2)
    k=w['ishaar']+.02; buz=9*math.sin(t*95)*sum(math.exp(-7*(t-k-o))*(t>k+o) for o in (0,.45)); x0,y0,PW,PH=CX-190,800,380,640; u=io(pr(e,.02,.42))
    c.save(); c.translate(buz,0); r=skia.Path(); r.addRoundRect(skia.Rect.MakeXYWH(x0,y0,PW,PH),58,58); L=2*(PW+PH)-8*58+2*math.pi*58; p=paint(PAPER,.95,0,7); p.setPathEffect(skia.DashPathEffect.Make([L*u+.1,L*2],0))
    if u>0: c.drawPath(r,p)
    c.drawRoundRect(skia.Rect.MakeXYWH(CX-46,y0+24,92,20),10,10,paint(PAPER,.5*u)); a=.35*pr(e,.3,.3); [c.drawRoundRect(skia.Rect.MakeXYWH(x0+44,y0+300+i*74,(292,230,262,180)[i],24),12,12,paint(MUTE,a)) for i in range(4)]
    f=pr(e,.05,k-CUT[12]-.05)
    if t<k: ball(c,CX,lerp(-60,y0+150,f*f),34,1,sy=1.2,sx=.9)
    else:
        v=spring(t-k,1.8,9); ww=lerp(68,470,v); hh=lerp(68,128,v); rc=skia.Rect.MakeXYWH(CX-ww/2,y0+150-hh/2,ww,hh)
        [ring(c,CX,y0+150,t,k+.45*i,LIME,430,6,.8) for i in range(2)]; c.drawRoundRect(rc,hh/2,hh/2,paint(LIME,.35,30)); c.drawRoundRect(rc,hh/2,hh/2,paint(LIME)); q=eo(pr(t,k+.12,.2)); T('طلبك جاهز',66,None,'Bold').draw(c,CX,y0+172,INK,q,1,(1-q)*8)
    c.restore()
def s13(c,t,e,d):
    # a hill lifted by the ball, three kinds of venue pass over it
    ts=[w['cafe'],w['matam'],w['iyada']]; b=sum(math.exp(-6*(t-q))*math.sin((t-q)*20)*(t>q) for q in ts); up=eo(pr(e,0,.3))*(1+.10*b); y0=1010; bh=230*up; p=skia.Path(); p.moveTo(0,H); p.lineTo(0,y0)
    for i in range(61): x=W*i/60; p.lineTo(x,y0-bh*math.exp(-((x-CX)/165)**2))
    p.lineTo(W,H); p.close(); c.drawRect(skia.Rect.MakeWH(W,H),skia.Paint(Shader=skia.GradientShader.MakeLinear([(0,0),(0,y0)],[col((1,24,26)),col((0,104,98))])))
    c.drawPath(p,skia.Paint(AntiAlias=True,Shader=skia.GradientShader.MakeLinear([(0,y0-240),(0,y0+420)],[col((196,226,214)),col(PAPER)]))); ball(c,CX,y0-bh+128,100*eo(pr(e,0,.2)),0)
    for i,tx in enumerate(('للكافيه','للمطعم','للعيادة')):
        a=io(pr(t,ts[i]-.16,.24)); z=io(pr(t,ts[i+1]-.16,.24)) if i<2 else 0
        if a<=0 or z>=1: continue
        x=CX+(a-1)*900+z*900; W_=T(tx,100); ww=W_.w+120; rc=skia.Rect.MakeXYWH(x-ww/2,560,ww,150); c.drawRoundRect(rc,75,75,paint(LIME,.22,26)); c.drawRoundRect(rc,75,75,paint((8,128,118))); c.drawRoundRect(rc,75,75,paint((120,214,196),.7,0,3)); W_.draw(c,x,668,PAPER)
def s14(c,t,e,d):
    s=w['zahme3']+.46; u=pr(t,s,CUT[15]-s-.05); g=eo(pr(t,s-.05,.22))
    for i,(x,y,r) in enumerate(CROWD):                                          # everybody gets pulled into one point
        k=eo(pr(e,.003*i,.3)); a=math.atan2(y-CY,x-CX); R=math.hypot(x-CX,y-CY); z=io(pr(u,.004*i,.72)); R=R*(1-z)+260*(1-k); a+=2.6*z*z+.02*math.sin(t*9+i)
        c.drawCircle(CX+math.cos(a)*R,CY+math.sin(a)*R,r*k*(1-.6*z),paint(mix(INK,(120,175,0),z*1.4),.9))
    T('شيل',110).draw(c,CX,ZY-260,INK,eo(pr(e,.05,.2))*(1-g),1,g*24); W_=T('الزحمة',240,'ز'); k=eo(pr(t,w['zahme3']-.05,.2)); W_.draw(c,CX,ZY-20,INK,k*(1-g),lerp(1.2,1,k)*(1-.3*g),(1-k)*22+g*24); h=W_.at(CX,ZY-20)
    v=io(pr(t,s,.2)); ball(c,lerp(h[0],CX,v),lerp(h[1],CY,v),lerp(h[2]*k,20,v)+105*io(pr(u,.35,.6)),0)
def s15(c,t,e,d):
    T('وخلّي',110).pop(c,CX,ZY-270,PAPER,t,w['khalli']-.05,.2); W_=T('الرحمة',235); W_.pop(c,CX+30,ZY,PAPER,t,w['rahme3']-.07,.22); u=io(pr(e,.0,.5)); hx=CX+30-W_.w/2-44
    x,y=arc((CX,CY),(hx,ZY-22),u,60); br=1+.07*math.sin((e-.5)*5)*(u>=1); L=eo(pr(t,w['rahme3']+.05,.45)); c.drawLine(CX+30+W_.w/2,ZY+130,CX+30+W_.w/2-(W_.w+100)*L,ZY+130,paint(LIME,.55*(L>0),0,4)); ball(c,x,y,lerp(125,24,u)*br,1)
LK=400/890; LX,LY=CX-200,360
def s16(c,t,e,d):
    L=logo(); u=eo(pr(e,.0,.28)); img(c,L['wm'],LX,LY,LK,u); q=spring(e-.16,1.6,7) if e>.16 else 0
    if q>0: c.save(); c.translate(CX,LY+200); c.scale(q,q); c.translate(-CX,-LY-200); img(c,L['icon'],LX,LY,LK,pr(e,.16,.1)); c.restore()
    hx,hy,hr=LX+699*LK,LY+1030*LK,35*LK; v=io(pr(e,0,.3)); x,y=arc((CX-330,ZY-22),(hx,hy),v,380); ring(c,hx,hy,e,.3,LIME,240); ring(c,hx,hy,e,.46,LIME,240); f=io(pr(e,1.6,.6))
    ball(c,x,y,lerp(24,hr*1.5,v)*lerp(1,1/1.5,io(pr(e,.5,.4))),1,co=mix(LIME,(245,247,246),f),glow=1-f) if f<1 else c.drawCircle(hx,hy,hr,paint((244,246,245)))
    T('جرّبها بمحلّك',96).pop(c,CX,1140,PAPER,t,w['jarrib']-.05,.24); k=w['shahr']-.05
    if t>k:
        W_=T('شهر كامل ببلاش',92,None,'Bold'); v=spring(t-k,1.5,8); ww=lerp(120,W_.w+110,v); rc=skia.Rect.MakeXYWH(CX-ww/2,1195,ww,142); c.drawRoundRect(rc,71,71,paint(LIME,.28,28)); c.drawRoundRect(rc,71,71,paint(LIME)); a=eo(pr(t,k+.1,.2)); W_.draw(c,CX,1297,INK,a,1,(1-a)*10)
    T('اكتب «رنّة» بالتعليقات',58,None,'Regular').pop(c,CX,1425,PAPER,t,J['ends'][-1]+.02,.3)
SC=[s0,s1,s2,s3,s4,s5,s6,s7,s8,s9,s10,s11,s12,s13,s14,s15,s16]

def render(S,c,t,i):
    if DARK[i]<2: bg(c,DARK[i])
    e=t-CUT[i]; d=CUT[i+1]-CUT[i]; z=1+.035*cl(e/d) if i!=13 else 1; c.save(); c.translate(CX,CY); c.scale(z,z); c.translate(-CX,-CY)
    if DARK[i]==2: c.scale(1,1)
    SC[i](c,t,e,d); c.restore()
_S=None
def frame(n,sub=SUB):
    global _S
    if _S is None: a=np.zeros((H,W,4),np.uint8); _S=(a,skia.Surface.MakeRasterDirect(skia.ImageInfo.Make(W,H,skia.kRGBA_8888_ColorType,skia.kPremul_AlphaType),a))
    a,S=_S; t0=n/FPS; i=max(k for k in range(len(SC)) if CUT[k]<=t0+1e-6); acc=None
    for s in range(sub):
        t=min(t0+s/sub*.55/FPS,CUT[i+1]-1e-4); render(S,S.getCanvas(),t,i); S.flushAndSubmit()
        if sub==1: return a[:,:,:3].copy()
        acc=a[:,:,:3].astype(np.uint16) if acc is None else cv2.add(acc,a[:,:,:3].astype(np.uint16))
    return ((acc+sub//2)//sub).astype(np.uint8)
def job(n): return frame(n).tobytes()
if __name__=='__main__':
    if sys.argv[1]=='--t':
        ts=[float(x) for x in sys.argv[2].split(',')]; ims=[cv2.resize(frame(int(round(t*FPS))),(270,480),interpolation=cv2.INTER_AREA) for t in ts]
        for m,t in zip(ims,ts): cv2.putText(m,f'{t:.2f}',(4,14),0,.45,(255,60,60),1)
        k=8; ims+=[np.zeros_like(ims[0])]*(-len(ims)%k); cv2.imwrite('/tmp/w/sheet.jpg',np.vstack([np.hstack(ims[i:i+k]) for i in range(0,len(ims),k)])[:,:,::-1]); sys.exit()
    N=int(END*FPS); p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i','/tmp/w/mix.wav','-c:v','libx264','-preset','medium','-crf','15','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vf','scale=out_color_matrix=bt709:out_range=tv','-c:a','aac','-b:a','192k','-movflags','+faststart','-shortest',sys.argv[1]],stdin=subprocess.PIPE)
    with get_context('spawn').Pool(4) as P:
        for b in P.imap(job,range(N),chunksize=6): p.stdin.write(b)
    p.stdin.close(); p.wait(); print('done',N)
