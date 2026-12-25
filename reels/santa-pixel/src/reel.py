import sys,json,subprocess,wave
from px import *
FPS=24
VO=[('0_0_0', 4.16), ('1_2_0', 3.08), ('2_0_0', 2.29), ('3_0_1', 2.46), ('4_1_0', 3.56), ('5_0_0', 4.0), ('6_0_1', 5.97)]
LEAD=[.2,.15,.1,.25,.15,.15,.2];TAIL=[.15,.35,.6,.8,.5,.55,1.1]
T=[0];VS=[]
for (k,dur),a,b in zip(VO,LEAD,TAIL): VS.append(T[-1]+a);T.append(T[-1]+a+dur+b)
TOT=T[-1]
CAP=["بابا نويل وصل عمّان… ومعه *هديّة* وحدة بسّ!","صاحب الكافيه راح صوته… من كُتر ما بينادي أسامي","نِزِل هو والغزلان قدّام الباب","وفتحوا الهديّة… *رنّة!*","*كبسة وحدة* والإشعار بيوصل على تليفون الزبون","حتّى بابا نويل قَعَد يستنّى قهوته… وهو *مرتاح*",None]
ease=lambda t:1-(1-max(0,min(1,t)))**3
smooth=lambda t:(lambda x:x*x*(3-2*x))(max(0,min(1,t)))
def back_ease(t): t=max(0,min(1,t));c=1.9;return 1+(c+1)*(t-1)**3+c*(t-1)**2
R=random.Random(7)
FL=[(R.random()*W,R.random()*H,R.random()*14+16,R.random()*6,R.choice((1,1,1,2)))for _ in range(90)]
def snow(im,t,n=90,clip=None):
    d=ImageDraw.Draw(im)
    for x,y,v,p,s in FL[:n]:
        X=int(x+math.sin(t*1.2+p)*6)%W;Y=int(y+v*(1+s*.6)*t)%H
        if clip and not(clip[0]<=X<=clip[2]-s and clip[1]<=Y<=clip[3]-s): continue
        d.rectangle((X,Y,X+s-1,Y+s-1),fill=WHITE if s>1 else SNOW2)
# ---- night city
SKY=grad([(0,(5,14,38)),(.45,(10,44,74)),(.8,(20,92,98)),(1,(60,140,130))],n=11)
ST=[(R.randrange(W),R.randrange(300),R.random()*6)for _ in range(80)]
def stars(im,t):
    d=ImageDraw.Draw(im)
    for x,y,p in ST:
        b=math.sin(t*3+p)
        c=WHITE if b>.2 else (120,160,180)
        d.point((x,y),fill=c)
        if b>.93: d.line((x-1,y,x+1,y),fill=c);d.line((x,y-1,x,y+1),fill=c)
def moon():
    im,d=spr(150,150)
    E(d,75,75,60,60,(250,240,200))
    for x,y,r in((55,55,10),(92,48,6),(98,88,13),(60,98,7),(76,72,4)): E(d,x,y,r,int(r*.85),(230,214,168))
    return im
MOON=moon()
def houses(seed,wd,base,col,win,hmin,hmax,snowy=True,columns=False,stairs=None):
    r=random.Random(seed);im,d=spr(wd,200);x=-4
    rows=[]
    for row in range(3):
        x=-r.randrange(12)
        while x<wd:
            w=r.randrange(18,34);h=r.randrange(hmin,hmax)
            top=int(base+row*24-math.sin((x+w/2)/wd*math.pi*2.2+seed)*16-h)
            k=1-.12*(2-row);c=tuple(int(v*k) for v in col[r.randrange(len(col))])
            d.rectangle((x,top,x+w,200),fill=c);d.rectangle((x+w-4,top,x+w,200),fill=tuple(int(v*.8) for v in c))
            if snowy: d.rectangle((x-1,top-2,x+w+1,top),fill=WHITE);d.point((x+r.randrange(w),top+1),fill=WHITE)
            if r.random()<.35: d.rectangle((x+5,top-8,x+10,top-3),fill=(200,206,210));d.rectangle((x+5,top-9,x+10,top-8),fill=WHITE)
            for wy in range(top+6,top+h+10,10):
                for wx in range(x+4,x+w-7,8):
                    d.rectangle((wx,wy,wx+3,wy+4),fill=win if r.random()<.5 else tuple(int(v*.55) for v in c))
            x+=w+r.randrange(0,3)
    if columns:
        cx,cy=columns
        for i in (0,16): d.rectangle((cx+i,cy,cx+i+5,cy+42),fill=(226,206,164));d.rectangle((cx+i+4,cy,cx+i+5,cy+42),fill=(180,156,116));d.rectangle((cx+i-2,cy-3,cx+i+7,cy),fill=(226,206,164))
        d.rectangle((cx-4,cy-9,cx+25,cy-4),fill=(236,218,178));d.rectangle((cx-4,cy-11,cx+25,cy-9),fill=WHITE);d.rectangle((cx-6,cy+42,cx+28,cy+46),fill=(180,156,116))
    return im
FARC=[(54,84,110),(62,92,116),(48,78,104)];NEARC=[(196,172,136),(180,156,124),(210,188,152),(168,146,120)]
FAR=houses(3,340,70,FARC,(236,190,96),22,44,columns=(150,8))
NEAR=houses(9,400,80,NEARC,(255,214,110),30,58)
def team(im,x,y,ph,slope=0,n=3,stand=False,wave=False,bob=0):
    d=ImageDraw.Draw(im)
    pos=[]
    for i in range(n):
        dx=78+i*40;pos.append((x+dx,y+4-dx*slope+(0 if stand else math.sin(bob*5+i*1.3)*3)))
    p0=(x+60,y+31)
    for (a,b) in pos[::-1]:
        d.line((p0[0],p0[1],int(a+30),int(b+24)),fill=GOLD2,width=1)
    for i,(a,b) in enumerate(pos): put(im,deer(ph+i*2,red=i==n-1,stand=stand),a,b)
    put(im,sleigh(ph//2,wave=wave),x,y)
class Sp:  # sparkles
    def __init__(s): s.r=random.Random(2)
def sparkle(d,x,y,k,c):
    if k==0: d.point((x,y),fill=c)
    elif k==1: d.line((x-1,y,x+1,y),fill=c);d.line((x,y-1,x,y+1),fill=c)
    else: d.line((x-3,y,x+3,y),fill=c);d.line((x,y-3,x,y+3),fill=c);d.rectangle((x-1,y-1,x+1,y+1),fill=WHITE)
def pathA(t): # t 0..1 sleigh position
    return -120+t*330, 285-math.sin(t*math.pi*.62)*105
def sA(t,D):
    im=SKY.copy();stars(im,t);put(im,MOON,98-t*3,112+t*2)
    put(im,FAR,-20-t*5,318);
    u=t/D*.64+.36
    d=ImageDraw.Draw(im);r=random.Random(5)
    for k in range(46):
        uu=u-k*.011-r.random()*.006
        px_,py=pathA(uu);age=k/46
        x=int(px_+r.random()*30);y=int(py+48+r.random()*14+age*26)
        if r.random()>age*.8: sparkle(d,x,y,2 if (k+int(t*8))%9==0 else (1 if (k+int(t*8))%3==0 else 0),LIME if k%2 else GOLD)
    x,y=pathA(u);x2,y2=pathA(u+.05);sl=max(-.3,min(.3,-(y2-y)/(x2-x)))
    team(im,x,y,int(t*10),sl,3,wave=1.2<t<3.4,bob=t)
    put(im,NEAR,-20-t*14,372)
    snow(im,t);return im
# ---- cafe interior
def interior(cozy=False):
    im=grad([(0,(4,58,60)),(1,(16,92,88))],n=5);d=ImageDraw.Draw(im);d.fontmode='1'
    for y in range(0,300,12):
        for x in range(-12+(y//12%2)*12,W,24): d.rectangle((x,y,x+23,y+11),outline=(8,66,66))
    # board
    d.rectangle((14,150,104,222),fill=BR2);d.rectangle((17,153,101,219),fill=(16,30,34));text(d,(59,164),'المنيو',15,LIME)
    for i,(n,p) in enumerate((('قهوة','1.50'),('لاتيه','2.75'),('شاي','1.00'))):
        text(d,(97,181+i*13),n,12,WHITE,'rm');d.text((21,181+i*13),p,font=F(12),fill=GOLD,anchor='lm')
    # shelves
    for y in(172,206):
        d.rectangle((170,y,258,y+4),fill=BR);d.rectangle((170,y+4,258,y+5),fill=BR2)
        for i,x in enumerate(range(175,254,13)):
            c=(WHITE,LIME,RED,GOLD,(120,170,190))[(i+y)%5]
            d.rectangle((x,y-10+(i%2)*3,x+8,y-1),fill=c);d.rectangle((x+6,y-10+(i%2)*3,x+8,y-1),fill=tuple(int(v*.75) for v in c))
    # garland
    for x in range(W):
        y=128+int(9*abs(math.sin(x/W*math.pi*3)));d.rectangle((x,y,x,y+3),fill=(30,120,70))
    # lamps
    for x in(60,135,210): d.line((x,0,x,100),fill=INK);d.polygon([(x-12,112),(x+12,112),(x+5,100),(x-5,100)],fill=INK);d.rectangle((x-7,112,x+7,114),fill=(255,236,150))
    return im
INT=interior()
def garland_lights(im,t):
    d=ImageDraw.Draw(im)
    for i,x in enumerate(range(6,W,14)):
        y=133+int(9*abs(math.sin(x/W*math.pi*3)));c=(RED,LIME,GOLD,(110,190,255))[i%4]
        if (i+int(t*3))%3==0: c=tuple(int(v*.45) for v in c)
        d.rectangle((x,y,x+3,y+4),fill=c)
def counter(im,y=330):
    d=ImageDraw.Draw(im);d.rectangle((0,y,W,y+8),fill=(238,220,186));d.rectangle((0,y+8,W,y+11),fill=(180,150,110));d.rectangle((0,y+11,W,H),fill=BR)
    for x in range(0,W,15): d.line((x,y+12,x,H),fill=BR2)
OWN=dict(shirt=(96,140,180),hair=(50,34,30),beard=True,apron=True)
OW=[person(mouth=m,arms='shout',**OWN) for m in(1,3,6)];OWt=person(tired=True,arms='down',**OWN);OWh=[person(happy=True,arms='up',**OWN),person(happy=True,**OWN)]
BK=[back((200,90,60),(40,30,30)),back((60,90,140),(190,140,150),True),back((120,90,150),(70,44,30)),back((226,178,70),INK)]
NM=[('أحمد!',.35,60,250),('سارة!',1.0,214,236),('أبو محمد!',1.65,66,226),('أحمد؟!',2.1,210,262),('مين طلب لاتيه؟',2.55,135,212)]
def bubble(im,cx,cy,s,sz,k):
    f=F(sz);w=int(f.getlength(s,direction='rtl'))+14;h=sz+8
    b,d=spr(w+2,h+8);d.rounded_rectangle((1,1,w,h),6,fill=WHITE);d.polygon([(w//2-4,h),(w//2+4,h),(w//2,h+5)],fill=WHITE)
    text(d,(w//2+1,h//2+2),s,sz,RED2);b=outline(b)
    if k<1: b=b.resize((max(1,int(b.width*k)),max(1,int(b.height*k))),0)
    put(im,b,max(3,min(W-3-b.width,cx-b.width//2)),cy-b.height//2)
def sB(t,D):
    im=INT.copy();garland_lights(im,t)
    sh=0
    act=[n for n in NM if n[1]<=t<n[1]+.45]
    spr_=OW[2 if int(t*8)%2 else 1] if act else (OWt if t>3.1 else OW[0])
    if act: sh=(-1,1)[int(t*12)%2]
    put(im,spr_,80+sh,214);counter(im)
    for i,x in enumerate((24,58,96,205,232)): put(im,takeaway() if i%2 else cup(int(t*6)),x,300 if i%2 else 291)
    for i,x in enumerate((-14,58,130,200)): put(im,BK[i],x+(2 if i%2 else -2)*(int(t*3+i)%2),350+(int(t*4+i*1.7)%2)*2)
    for s,a,x,y in NM:
        if a<=t<a+1.15: bubble(im,x,y-int((t-a)*10),s,17,back_ease((t-a)/.18) if t-a<.18 else 1)
    return im
# ---- exterior
def exterior():
    im=SKY.copy();put(im,FAR,-30,150);d=ImageDraw.Draw(im);d.fontmode='1'
    x0,x1,y0,y1=22,248,190,410
    d.rectangle((x0,y0,x1,y1),fill=TEAL)
    for y in range(y0,y1,9):
        for x in range(x0-(y//9%2)*9,x1,18): d.rectangle((max(x0,x),y,min(x1,x+17),y+8),outline=(4,58,60))
    d.rectangle((x0-5,y0-8,x1+5,y0),fill=GREY)
    for x in range(x0-7,x1+8): 
        h=5+int(2*math.sin(x/9)+2*math.sin(x/4.3));d.line((x,y0-8-h,x,y0-6+max(0,int(3*math.sin(x/5)))),fill=WHITE)
    d.rounded_rectangle((70,200,200,236),4,fill=INK);d.rounded_rectangle((73,203,197,233),3,outline=LIME)
    text(d,(135,219),'كافيه',26,LIME)
    # window, door
    d.rectangle((36,270,166,366),fill=BR2);d.rectangle((40,274,162,362),fill=(255,206,110));d.rectangle((40,330,162,362),fill=(240,170,80))
    d.rectangle((182,268,236,410),fill=BR2);d.rectangle((186,272,232,410),fill=BR);d.rectangle((191,278,227,350),fill=(255,214,130));d.rectangle((190,376,193,384),fill=GOLD)
    E(d,209,304,13,13,(40,130,70));E(d,209,304,6,6,(255,214,130));d.rectangle((206,314,212,320),fill=RED)
    # awning
    for i,x in enumerate(range(30,242,14)):
        c=TEAL if i%2 else WHITE;c=(0,96,92) if i%2 else WHITE
        d.polygon([(x+3,246),(x+15,246),(x+14,268),(x,268)],fill=c);d.pieslice((x,260,x+13,274),0,180,fill=c)
    d.rectangle((32,243,244,246),fill=WHITE)
    # ground
    for x in range(W):
        h=int(4*math.sin(x/21)+2*math.sin(x/8));d.line((x,408+h,x,H),fill=WHITE);d.point((x,414+h),fill=SNOW2)
    for i in range(60): d.line((R.randrange(W),R.randrange(424,H),)*2,fill=SNOW2);x,y=R.randrange(W),R.randrange(424,H);d.line((x,y,x+R.randrange(3,9),y),fill=SNOW2)
    return im
EXT=exterior()
SIL=[back((170,104,50),(150,88,44)),back((186,116,56),(160,96,48))]
def winpeople(im,t,happy=False):
    r=Image.new('RGBA',(122,88),(0,0,0,0))
    for i,(x,s) in enumerate(((-6,0),(30,1),(66,0))):
        q=SIL[s].resize((52,84),0);r.alpha_composite(q,(max(0,x),14+(int(t*4+i)%2)*2))
    put(im,r,40,274);d=ImageDraw.Draw(im);d.line((101,274,101,362),fill=BR2,width=3);d.line((40,304,162,304),fill=BR2,width=2)
def lamps(im,t):
    d=ImageDraw.Draw(im)
    for i,x in enumerate(range(24,248,10)):
        c=(RED,LIME,GOLD,(110,190,255))[i%4]
        if (i+int(t*3))%3==0: c=tuple(int(v*.5) for v in c)
        d.rectangle((x,241+(i%2),x+2,244+(i%2)),fill=c)
def sC(t,D):
    im=EXT.copy();winpeople(im,t);lamps(im,t)
    L=1.55
    if t<L: u=t/L;e=1-(1-u)**2;x=-230+e*250;y=150+ (u**1.6)*212;ph=int(t*10);st=False;sl=-.25*(1-u)
    else:
        k=t-L;x=20+3*ease(k*2);y=362-abs(math.sin(min(k,.36)/.18*math.pi/1))*5*(k<.36);ph=0;st=True;sl=0
    team(im,x,y,ph,sl,3,stand=st,wave=t>L+.3,bob=t)
    d=ImageDraw.Draw(im)
    if L<=t<L+.6:
        k=(t-L)/.6
        for i in range(26):
            a=i/26*math.pi;rr=k*(60+20*(i%3));X=int(120+math.cos(a)*rr*1.8);Y=int(424-math.sin(a)*rr*.5);s=int(5*(1-k))+1
            d.rectangle((X,Y,X+s,Y+s),fill=WHITE)
    snow(im,t+4);return im
# ---- gift
SM={k:santa_front(**k2) for k,k2 in {'g':dict(),'gb':dict(blink=True),'u':dict(mouth=4,arms='up'),'u2':dict(mouth=2,arms='up'),'r':dict(arms='rest'),'rb':dict(arms='rest',blink=True),'rl':dict(arms='rest',look=2),'rs':dict(arms='rest',mouth=3)}.items()}
STB=stand(3);LID=lid();GIFT=gift()
def rays(im,cx,cy,t,rad,col=(214,255,0)):
    ov=Image.new('L',(W,H),0);d=ImageDraw.Draw(ov)
    for i in range(12):
        a=i/12*2*math.pi+t*.5
        d.polygon([(cx,cy),(cx+math.cos(a-.12)*rad,cy+math.sin(a-.12)*rad),(cx+math.cos(a+.12)*rad,cy+math.sin(a+.12)*rad)],fill=1)
    a=np.array(ov);yy,xx=np.mgrid[:H,:W];m=(a>0)&(np.tile(BAY,(H//4+1,W//4+1))[:H,:W]>.62)
    ar=np.array(im);ar[m]=col;return Image.fromarray(ar)
def sD(t,D):
    op=1.35  # lid pops
    im=INT.copy();garland_lights(im,t)
    if t>op: im=rays(im,135,300,t,int(ease((t-op)/.5)*300))
    big=t>op
    s=SM[('u' if int(t*6)%2 else 'u2') if big else ('gb' if .7<t<.8 else 'g')];put(im,s,-8,186+(int(t*6)%2 if big else 0)*2)
    put(im,(OWh[0] if big else OWt),158,222-(int(t*6)%2)*3*big);counter(im,350)
    sq=0
    if t<op and t>.7: sq=(-2,2)[int(t*14)%2]
    if big:
        k=back_ease((t-op)/.45);y=int(330-k*76);put(im,STB,135-STB.width//2,y)
    put(im,GIFT,80+sq,318)
    if not big: put(im,LID,80+sq,316-(0 if t<.7 else int(abs(math.sin(t*20))*3)))
    else:
        k=t-op;yl=316-190*k+230*k*k;put(im,LID.rotate(-k*140,0,expand=True),80+k*150,yl)
        d=ImageDraw.Draw(im);r=random.Random(3)
        for i in range(60):
            a=r.random()*2*math.pi;v=60+r.random()*150;X=int(135+math.cos(a)*v*min(k,1.2));Y=int(320+math.sin(a)*v*k-70*k+130*k*k)
            c=(LIME,WHITE,GOLD,RED)[i%4]
            if i%3: d.rectangle((X,Y,X+2,Y+1+(int(t*10)+i)%2),fill=c)
            else: sparkle(d,X,Y,1+(int(t*8)+i)%2,c)
    return im
# ---- press / notify
HAND=hand();TB=[tablet(0,0),tablet(1,0),tablet(0,1)];NT=notif(140)
CU=[person((222,120,64),(40,28,26),arms='table'),person((222,120,64),(40,28,26),arms='table',happy=True)]
def table(im,y=352):
    d=ImageDraw.Draw(im);d.rounded_rectangle((18,y,252,y+14),5,fill=BR3);d.rectangle((18,y+10,252,y+15),fill=BR);d.rectangle((125,y+15,145,H),fill=BR2)
def floor(im,y=390):
    d=ImageDraw.Draw(im);d.rectangle((0,y,W,H),fill=(120,76,50))
    for i,yy in enumerate(range(y,H,12)):
        d.line((0,yy,W,yy),fill=(98,60,42))
        for x in range(-20+(i%2)*24,W,48): d.line((x,yy,x,yy+12),fill=(98,60,42))
PRESS=.75
def phone(on):
    im,d=spr(34,22);d.polygon([(6,1),(31,1),(27,20),(1,20)],fill=INK);d.polygon([(8,3),(28,3),(25,17),(5,17)],fill=LIME if on else (30,70,76));return outline(im,(230,240,240) if on else INK)
PH=[phone(0),phone(1)]
def sE(t,D):
    cut=1.75
    if t<cut:
        im=INT.copy().point(lambda v:int(v*.55));d=ImageDraw.Draw(im);d.rectangle((0,400,W,H),fill=(238,220,186));d.rectangle((0,400,W,404),fill=WHITE)
        pr=PRESS<=t<PRESS+.16
        if t>PRESS+.12: im=rays(im,104,254,t,int(ease((t-PRESS)/.5)*330))
        put(im,TB[1 if pr else (2 if t>=PRESS else 0)],50,190)
        hx,hy=(104,252) if pr else (108,252+int((1-ease(t/PRESS))*170)+10) if t<PRESS else (112,262+int((t-PRESS)*150))
        put(im,HAND,hx-28,hy-4)
        if PRESS<=t<PRESS+.5:
            d=ImageDraw.Draw(im);r=int((t-PRESS)*170)
            for k in(0,8): d.ellipse((102-r-k,253-(r+k),102+r+k,253+r+k),outline=LIME)
        return im
    t-=cut;im=INT.copy();garland_lights(im,t);floor(im);on=t>.35
    put(im,CU[1 if t>.6 else 0],80,234);table(im)
    put(im,stand(2),34,352-stand(2).height+6)
    sh=(-2,2)[int(t*16)%2] if on and t<1.3 else 0
    put(im,PH[on],150+sh,336)
    if on:
        d=ImageDraw.Draw(im)
        if t<1.6:
            k=int(t*10)%3
            for j in range(k+1): r=16+j*7;d.arc((167-r,346-r,167+r,346+r),200,340,fill=LIME,width=2)
        k=back_ease((t-.4)/.3)
        if t>.4: put(im,NT,65,int(196+(1-k)*60))
    return im
# ---- santa relaxing
def deerhead():
    s=deer(0,True,True).crop((30,0,56,30));return s.resize((52,60),0)
DH=deerhead()
def sF(t,D):
    im=INT.copy();d=ImageDraw.Draw(im)
    # window replaces menu board area, deer looking in
    d.rectangle((6,146,112,236),fill=BR2);d.rectangle((10,150,108,232),fill=(14,54,84))
    sub=im.crop((10,150,109,233));q=Image.new('RGB',sub.size,(14,54,84));snow(q,t+2,60)
    put(q,DH,14+int(4*math.sin(t*2)),22+(int(t*3)%2)*2);qd=ImageDraw.Draw(q);qd.rectangle((0,76,99,83),fill=WHITE);im.paste(q,(10,150));d.line((59,150,59,232),fill=BR2,width=3)
    garland_lights(im,t);floor(im)
    on=t>2.1
    s=SM['rs' if on and t>2.4 else ('rb' if 1.0<t<1.7 or 0.2<t<.3 else ('rl' if on else 'r'))]
    put(im,s,62,206+(1 if int(t*2)%2 else 0));table(im,362)
    put(im,stand(2),22,362-stand(2).height+6)
    sh=(-2,2)[int(t*16)%2] if on and t<3 else 0
    put(im,PH[on],196+sh,346)
    d=ImageDraw.Draw(im)
    if not on:
        r=int(t*2.2)%3+1
    if on:
        if t<3.3:
            for j in range(int(t*10)%3+1): r=16+j*7;d.arc((213-r,356-r,213+r,356+r),200,340,fill=LIME,width=2)
        put(im,NT,114,int(150+(1-back_ease((t-2.15)/.3))*40))
    return im
# ---- end card
LOGO=Image.open('/mnt/project-files/brand/vertical_light.png').convert('RGBA')
def sG(t,D):
    im=SKY.copy();stars(im,t);put(im,FAR,-30,330);put(im,NEAR,-60,378)
    d=ImageDraw.Draw(im);d.fontmode='1'
    u=t/D;x=-240+u*560;y=88-math.sin(u*3)*14;
    team(im,x,y,int(t*10),.02,3,wave=True,bob=t);r=random.Random(8)
    for k in range(30): 
        X=int(x-6-k*4+r.random()*6);Y=int(y+50+r.random()*12+k*.5);sparkle(d,X,Y,(k+int(t*8))%3 if k%3==0 else 0,LIME if k%2 else GOLD)
    snow(im,t);return im
SC=[sA,sB,sC,sD,sE,sF,sG]
# ---- hi-res captions
def cap_layer(txt):
    f=ImageFont.truetype('/tmp/f/Tajawal-Medium.ttf',58);fb=ImageFont.truetype('/tmp/f/Tajawal-Bold.ttf',62)
    words=[];key=False
    for w in txt.split():
        k=key or w.startswith('*')
        if w.startswith('*'): key=True
        if w.endswith('*'): key=False
        words.append((w.replace('*',''),k))
    kw=dict(direction='rtl',language='ar');sp=16;lines=[[]];wd=0
    ms=[(w,k,(fb if k else f).getlength(w,**kw)) for w,k in words];tot=sum(m[2]+sp for m in ms)
    lim=760 if tot<=760 else max(560,tot/2+70)
    for m in ms:
        if wd+m[2]>lim: lines.append([]);wd=0
        lines[-1].append(m);wd+=m[2]+sp
    im=Image.new('RGBA',(1080,1920),(0,0,0,0));sh=Image.new('L',im.size,0);d=ImageDraw.Draw(im);ds=ImageDraw.Draw(sh)
    for i,l in enumerate(lines):
        w=sum(m[2]+sp for m in l)-sp;x=540+w/2;y=300+i*78
        for s,k,mw in l:
            ff=fb if k else f
            ds.text((x,y),s,font=ff,fill=255,anchor='rs',stroke_width=5,**kw);d.text((x,y),s,font=ff,fill=(LIME if k else WHITE)+(255,),anchor='rs',**kw);x-=mw+sp
    b=sh.crop((0,180,1080,520)).filter(ImageFilter.GaussianBlur(7)).point(lambda v:min(230,int(v*1.25)))
    bg=Image.new('RGBA',im.size,(4,14,26,0));a=Image.new('L',im.size,0);a.paste(b,(0,180));bg.putalpha(a);bg.alpha_composite(im);return bg.crop((0,180,1080,520))
CL=[cap_layer(c) if c else None for c in CAP]
def endlayers():
    kw=dict(direction='rtl',language='ar',anchor='mm');out=[]
    l=LOGO.resize((330,int(330*LOGO.height/LOGO.width)),Image.LANCZOS);a=Image.new('RGBA',(1080,l.height+40),(0,0,0,0));a.alpha_composite(l,(375,20));out.append((a,.15,960-l.height,l.height))
    def tx(s,f,sz,c,pill=None):
        im=Image.new('RGBA',(1080,170),(0,0,0,0));d=ImageDraw.Draw(im);ff=ImageFont.truetype(f'/tmp/f/Tajawal-{f}.ttf',sz);w=ff.getlength(s,direction='rtl')
        if pill: d.rounded_rectangle((540-w/2-50,25,540+w/2+50,140),57,fill=pill)
        else: d.text((540,88),s,font=ff,fill=(4,14,26,170),stroke_width=7,stroke_fill=(4,14,26,110),**kw)
        d.text((540,88),s,font=ff,fill=c,**kw);return im
    return out,[(tx('هديّة السنة لمحلّك','Medium',62,WHITE),.3,1010),(tx('شهر كامل ببلاش','Bold',88,LIME),1.4,1110),(tx('اكتب «رنّة» بالكومنت','Bold',54,TEAL,LIME),3.3,1260)]
EL=endlayers()
def frame(n):
    tt=n/FPS;i=max(k for k in range(7) if T[k]<=tt);t=tt-T[i];D=T[i+1]-T[i]
    ta=int(t*12+1e-6)/12  # animate on twos
    lo=SC[i](ta,D)
    # pixel wipe between scenes
    rem=D-t
    if (i<6 and rem<.17) or (i>0 and t<.17):
        k=(1-rem/.17) if (i<6 and rem<.17) else 1-t/.17
        m=np.tile(BAY,(H//16+2,W//16+2)).repeat(8,0).repeat(8,1)[:H,:W]<k;ar=np.array(lo);ar[m]=(0,40,44);lo=Image.fromarray(ar)
    im=lo.resize((1080,1920),0)
    c=CL[i]
    if c:
        k=ease((t-.05)/.25) if tt>.1 or i else 1
        if i==0: k=1
        if rem<.17: k=max(0,rem/.17)
        cc=c if k>=1 else Image.merge('RGBA',c.split()[:3]+(c.getchannel('A').point(lambda v:int(v*k)),))
        im.paste(cc,(0,180+int((1-k)*14)),cc)
    else:
        for a,s,y,h in EL[0]:
            k=back_ease((t-s)/.4)
            if t>s: im.paste(a,(0,y+int((1-k)*60)-20),a)
        for a,s,y in EL[1]:
            if t>s: k=back_ease((t-s)/.35);im.paste(a,(0,y+int((1-k)*40)),a)
    return im
if __name__=='__main__':
    N=int(TOT*FPS)
    if sys.argv[1]=='still':
        ts=[float(x) for x in sys.argv[2:]];sh=Image.new('RGB',(360*min(6,len(ts)),640*((len(ts)+5)//6)))
        for j,x in enumerate(ts): sh.paste(frame(int(x*FPS)).resize((360,640),Image.LANCZOS),(j%6*360,j//6*640))
        sh.save('still.png')
    elif sys.argv[1]=='info': print(T,VS,TOT)
    else:
        w,k=int(sys.argv[2]),int(sys.argv[3]);a,b=N*w//k,N*(w+1)//k
        p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r',str(FPS),'-i','-','-c:v','libx264','-threads','1','-crf','16','-preset','medium','-pix_fmt','yuv420p',f'seg{w}.mp4'],stdin=subprocess.PIPE)
        for n in range(a,b): p.stdin.write(frame(n).tobytes())
        p.stdin.close();p.wait()
