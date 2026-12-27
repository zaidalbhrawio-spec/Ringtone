"""«أبو كرم مشي من عمّان للعقبة»: second sticker-character reel"""
import sys; from kit import *
from kit import _f
Y1,Y2=300,430; A=AT
SKY=(253,232,196); SAND=(238,205,150); SAND2=(222,180,120); HILL=(232,176,128); ROAD=(92,88,86); SEA=(70,178,190); SEA2=(38,140,160); RED=(214,64,52)
S2=2
def canvas(w,h,fill=(0,0,0,0)): im=Image.new('RGBA',(w*S2,h*S2),fill); return im,ImageDraw.Draw(im)
def fin(im): return im.resize((im.width//S2,im.height//S2),Image.LANCZOS)
sc=lambda *p:tuple(v*S2 for v in p)
def layer(h,base,col,waves,seed=0):
    """seamless 2160-px strip"""
    im,g=canvas(2160,h); pts=[]
    for x in range(0,2161,8): pts.append(sc(x,base+sum(a*math.sin(2*math.pi*k*x/2160+p) for a,k,p in waves)))
    g.polygon([(0,h*S2)]+pts+[(2160*S2,h*S2)],fill=col); return im,g
def strip(C,arr,y,off):
    o=int(off)%2160; r=np.concatenate([arr[:, -o:],arr[:,:W-o]],1)[:, :W] if o and o<W else (arr[:,2160-o:2160-o+W] if o else arr[:,:W])
    h=min(r.shape[0],H-y); r=r[:h]; R=C[y:y+h]; ia=cv2.merge([255-r[...,3]]*3); R[:]=cv2.add(cv2.multiply(R,ia,scale=1/255),r[...,:3])
def sign(lines,wd=430,h=250,col=(24,110,84)):
    im,g=canvas(wd,h+330); g.rectangle(sc(wd/2-13,h-10,wd/2+13,h+330),fill=(130,134,132)); g.rounded_rectangle(sc(0,0,wd-1,h),24*S2,fill=WHITE); g.rounded_rectangle(sc(9,9,wd-10,h-9),17*S2,fill=col)
    for s,y,z in lines: g.text(sc(wd/2,y),s,font=font('b',z*S2),fill=WHITE,anchor='mm',direction='rtl' if isar(s) else 'ltr')
    return sticker(fin(im),border=5)
def panel(kind):
    w_,h_=930,386; im,g=canvas(w_,h_,(SKY if kind!='up' else (246,226,204))+(255,))
    if kind=='out':
        g.ellipse(sc(760,30,850,120),fill=(255,206,92)); g.rectangle(sc(0,300,w_,h_),fill=(214,206,188)); g.rectangle(sc(120,120,132,h_),fill=(120,84,56)); g.pieslice(sc(-60,30,312,250),180,360,fill=(0,96,92))
        for a in (212,252,292,332): g.pieslice(sc(-60,30,312,250),a,a+18,fill=LIME)
        g.rounded_rectangle(sc(50,268,205,286),8*S2,fill=(150,104,66))
    if kind=='up':
        for y in range(0,h_,54): g.line(sc(0,y,w_,y),fill=(236,212,186),width=3*S2)
        for i in range(8): g.rectangle(sc(900-i*62,h_-20-i*34,w_,h_-i*34+60),fill=(176-i*4,124-i*3,82))
        g.rectangle(sc(0,h_-60,420,h_),fill=(152,104,68))
    if kind=='car': g.rectangle(sc(0,270,w_,h_),fill=ROAD); [g.rectangle(sc(x,336,x+80,346),fill=(240,236,220)) for x in range(20,w_,150)]; g.rectangle(sc(0,252,w_,272),fill=(200,194,180))
    im=fin(im); n={'out':'c1','up':'c3','car':'c2'}[kind]; c=Image.open(I+n+'.png'); c=c.crop(c.getbbox())
    if kind=='car':
        b,q=canvas(620,330); q.pieslice(sc(110,0,520,330),180,360,fill=(196,60,50)); q.polygon([sc(170,40),sc(300,14),sc(300,150),sc(140,150)],fill=(206,232,236)); q.polygon([sc(322,14),sc(420,34),sc(480,150),sc(322,150)],fill=(206,232,236)); b=fin(b)
        k=c.resize((int(c.width*430/c.height),430),Image.LANCZOS); hd=Image.new('RGBA',b.size,(0,0,0,0)); hd.paste(k,(215-k.width//2,10),k)
        m,q=canvas(620,330); q.polygon([sc(170,40),sc(300,14),sc(300,150),sc(140,150)],fill=(0,0,0,255)); hd.putalpha(Image.fromarray(np.minimum(np.array(hd.getchannel('A')),np.array(fin(m).getchannel('A'))))); b.alpha_composite(hd)
        o,q=canvas(620,330); q.rounded_rectangle(sc(10,148,610,268),44*S2,fill=(196,60,50)); q.rounded_rectangle(sc(10,206,610,222),6*S2,fill=(166,44,38)); q.ellipse(sc(20,160,62,196),fill=(255,232,150)); q.rectangle(sc(330,172,376,182),fill=(120,30,28))
        for x in (140,480): q.ellipse(sc(x-56,212,x+56,324),fill=(40,42,44)); q.ellipse(sc(x-26,242,x+26,294),fill=(206,208,206))
        b.alpha_composite(fin(o)); im.alpha_composite(b,(20,34))
    else:
        k=c.resize((int(c.width*(600 if kind=='out' else 340)/c.height),600 if kind=='out' else 340),Image.LANCZOS); im.paste(k,(230 if kind=='out' else 640,34 if kind=='out' else -6),k) if kind=='out' else im.alpha_composite(k,(660,0))
        if kind=='up': 
            g=ImageDraw.Draw(im); [g.rectangle((x,210,x+8,h_-60),fill=(110,74,48)) for x in range(20,420,48)]; g.rounded_rectangle((0,200,424,218),8,fill=(110,74,48))
    lab={'out':'برّا','up':'فوق','car':'بالسيارة'}[kind]; f=font('b',84 if kind!='car' else 70); g=ImageDraw.Draw(im); lx={'out':690,'up':210,'car':775}[kind]; ly={'out':210,'up':110,'car':140}[kind]
    l=f.getlength(lab,direction='rtl'); g.rounded_rectangle((lx-l/2-30,ly-58,lx+l/2+30,ly+58),26,fill=LIME); g.text((lx,ly),lab,font=f,fill=INK,anchor='mm',direction='rtl')
    m=Image.new('L',(w_*2,h_*2),0); ImageDraw.Draw(m).rounded_rectangle((0,0,w_*2-1,h_*2-1),68,fill=255); im.putalpha(m.resize((w_,h_),Image.LANCZOS)); return sticker(im,border=10)
JO=[(35.55,32.39),(35.72,32.71),(36.83,32.31),(38.79,33.38),(39.2,32.16),(39.0,32.01),(37.0,31.51),(38.0,30.51),(37.67,30.34),(37.5,30.0),(36.74,29.87),(36.5,29.51),(36.07,29.2),(34.96,29.36),(34.92,29.5),(35.42,31.1),(35.4,31.49),(35.55,31.78)]
RT=[(35.93,31.95),(35.97,31.6),(36.05,31.24),(35.95,30.8),(35.78,30.4),(35.68,30.12),(35.45,29.95),(35.3,29.7),(35.02,29.55)]
K=246; pj=lambda lo,la:(110+(lo-34.9)*K*.857,560+(33.4-la)*K)
def curve(P,n=200):
    P=np.array(P,float); d=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))]; s=np.linspace(0,d[-1],n); return np.c_[np.interp(s,d,P[:,0]),np.interp(s,d,P[:,1])]
RTP=curve([pj(*p) for p in RT])
for _ in range(3): RTP[1:-1]=cv2.blur(RTP.astype('float32'),(1,15))[1:-1]
# floor-plan loop: counter -> tables -> door -> car -> back
FP=curve([(770,860),(560,860),(560,1040),(300,1040),(300,1230),(520,1230),(520,1470),(800,1470),(800,1400),(640,1400),(640,1150),(770,1150),(770,900)],260)
for _ in range(3): FP[1:-1]=cv2.blur(FP.astype('float32'),(1,9))[1:-1]
def init2():
    for n in ('hike','search','tired','cross'): SP[n]=load(n,1080 if n!='tired' else 990)
    SP['beach']=load('beach',900); SP['mini']=load('hike',300); SP['walk']=load('search',250)
    im,g=layer(420,190,HILL+(255,),[(70,2,.4),(40,5,1.3),(16,11,2)]); BG['h1']=pm(fin(im))[0]
    im,g=layer(420,110,SAND+(255,),[(34,3,1.9),(18,7,.3)]); BG['h2']=pm(fin(im))[0]
    im,g=canvas(2160,470,SAND2+(255,)); g.rectangle(sc(0,60,2160,330),fill=ROAD); g.rectangle(sc(0,60,2160,68),fill=(240,236,220)); g.rectangle(sc(0,322,2160,330),fill=(240,236,220)); [g.rounded_rectangle(sc(x,186,x+110,200),6*S2,fill=(250,214,70)) for x in range(20,2160,216)]
    r=np.random.default_rng(3); [g.ellipse(sc(x,y,x+9,y+6),fill=(190,148,92)) for x,y in zip(r.uniform(0,2150,70),r.uniform(345,460,70))]; BG['road']=pm(fin(im))[0]
    s=Image.new('RGB',(W,H),SKY); ImageDraw.Draw(s).ellipse((700,560,950,810),fill=(255,206,92)); BG['sky']=np.clip(cv2.GaussianBlur(np.array(s),(0,0),1.2).astype('int16')+(BG['p'].astype('int16')-np.array(CREAM))//2,0,255).astype('uint8')
    SP['aq']=sign([('العقبة',88,100),('330 كم',184,72)])
    # cafe interior
    im=Image.new('RGB',(W,H),(236,226,204)); g=ImageDraw.Draw(im)
    for x in range(0,W,108): g.line((x,0,x,1430),fill=(226,214,190),width=3)
    for y in (760,1010):
        g.rounded_rectangle((60,y,1020,y+22),8,fill=(150,104,66))
        for i,x in enumerate(range(90,990,74)):
            if 330<x<760: continue
            hh=[70,96,58,84][i%4]; g.rounded_rectangle((x,y-hh,x+50,y),10,fill=[TEAL,(198,120,86),(232,196,120),(120,150,110)][i%4])
    for x in (230,850): g.line((x,0,x,520),fill=INK,width=6); g.pieslice((x-90,480,x+90,660),180,360,fill=TEAL); g.ellipse((x-24,558,x+24,600),fill=(255,232,150))
    g.rectangle((0,1430,W,H),fill=(196,150,104)); [g.line((0,y,W,y),fill=(180,134,90),width=4) for y in range(1500,H,70)]; BG['cafe']=np.array(im)
    # floor plan
    im,g=canvas(W,H); g.rounded_rectangle(sc(110,640,970,1320),30*S2,fill=(255,252,240),outline=INK+(255,),width=12*S2); g.rectangle(sc(570,1306,720,1332),fill=(214,206,188)); g.rounded_rectangle(sc(830,720,920,1090),16*S2,fill=TEAL)
    for x,y in ((250,800),(420,930),(230,1140),(420,1190)):
        g.ellipse(sc(x-52,y-52,x+52,y+52),fill=(206,160,112)); [g.ellipse(sc(x+dx-20,y+dy-20,x+dx+20,y+dy+20),fill=(120,150,140)) for dx,dy in ((-74,0),(74,0))]
    g.rounded_rectangle(sc(760,1500,990,1610),36*S2,fill=(196,60,50)); g.rounded_rectangle(sc(820,1512,930,1598),20*S2,fill=(206,232,236)); im=fin(im)
    lab=Image.new('RGBA',(300,70),(0,0,0,0)); ImageDraw.Draw(lab).text((150,35),'الكاونتر',font=font('b',46),fill=WHITE,anchor='mm',direction='rtl'); im.alpha_composite(lab.rotate(90,expand=True),(840,755)); BG['plan']=BG['p'].copy(); a,_=pm(im); draw(BG['plan'],(a,0),W/2,H/2,anchor='c')
    # map
    im,g=canvas(W,H); P=[sc(*pj(*p)) for p in JO]; g.polygon([(x+10,y+16) for x,y in P],fill=(0,40,40,150)); g.polygon(P,fill=(244,226,184,255)); g.line(P+P[:2],fill=WHITE,width=10*S2,joint='curve'); BG['map']=BG['d'].copy(); a,_=pm(fin(im)); draw(BG['map'],(a,0),W/2,H/2,anchor='c')
    # beach
    im=Image.new('RGB',(W,H),(196,236,240)); g=ImageDraw.Draw(im); g.ellipse((90,520,330,760),fill=(255,214,96))
    pts=[(x,1000-60*math.sin(x/170+.6)-26*math.sin(x/61)) for x in range(0,W+1,10)]; g.polygon([(0,1120)]+pts+[(W,1120)],fill=(222,170,140)); g.rectangle((0,1090,W,1440),fill=SEA); g.rectangle((0,1090,W,1180),fill=SEA2); BG['beach']=np.array(im)
    im,g=layer(560,30,(248,226,178,255),[(16,2,0),(6,5,1)]); BG['shore']=pm(fin(im))[0]; im,g=layer(560,16,(255,255,255,255),[(16,2,.12),(7,5,1.2)]); BG['foam']=pm(fin(im))[0]
    im,g=canvas(560,900); g.rectangle(sc(272,120,288,900),fill=(150,104,66)); g.pieslice(sc(0,0,560,430),180,360,fill=TEAL); [g.pieslice(sc(0,0,560,430),a,a+22,fill=LIME) for a in (180,224,268,312)]; SP['umb']=sticker(fin(im),border=6)
    for k in ('out','up','car'): SP['pn'+k]=panel(k)
    SP['amm']=tag('عمّان',54,WHITE); SP['aqb']=tag('العقبة',54,LIME); SP['q?']=tag('؟',170,LIME,padx=46,pady=6,r=60)
    pin,g=canvas(110,150); g.polygon([sc(12,68),sc(98,68),sc(55,148)],fill=RED); g.ellipse(sc(5,4,105,104),fill=RED); g.ellipse(sc(35,34,75,74),fill=WHITE); SP['pin']=sticker(fin(pin),border=5)
    im,g=canvas(120,64); g.ellipse(sc(4,12,72,52),fill=(150,104,66)); g.ellipse(sc(74,16,116,50),fill=(150,104,66)); SP['step']=pm(fin(im))
def desert(t,v=300,off=0):
    C=BG['sky'].copy(); d=off+t*v; strip(C,BG['h1'],1050,d*.18); strip(C,BG['h2'],1200,d*.45); strip(C,BG['road'],1450,d); return C
def walk(C,t,n,x,y,s=1.,f=9.,flip=False):
    b=abs(math.sin(t*f)); ground(C,x,y-2,440*s*(1-.2*b)); draw(C,SP[n],x,y-26*s*b,s=s,rot=2.6*math.sin(t*f),anchor='foot',flip=flip)
_od={}
def odo(C,s,unit,x,y,k=1.,rot=-2):
    key=(s,unit)
    if key not in _od:
        im=Image.new('RGBA',(620,210),(0,0,0,0)); g=ImageDraw.Draw(im); g.rounded_rectangle((0,0,619,209),44,fill=TEAL); g.rounded_rectangle((210,26,592,184),26,fill=INK); g.text((401,108),s,font=font('b',124),fill=LIME,anchor='mm'); g.text((108,106),unit,font=font('b',70),fill=WHITE,anchor='mm',direction='rtl'); _od[key]=sticker(im,border=9)
    draw(C,_od[key],x,y,s=k,rot=rot,anchor='c')
c=CUT=dict(shop=A['shop']-.05,how=A['how']-.06,each=A['each']-.1,pan=A['p1']-.1,m55=A['m55']-.12,d200=A['d200']-.1,km=A['km11']-.1,month=A['month']-.1,arr=A['arr']-.06,tr=A['try']-.12,press=A['press']-.1,notif=A['notif']-.06,come=A['come']-.06,abu=A['abu']-.1,real=A['real']-.1,cta=A['cta1']-.2)
def frame(t):
    if t<c['how']:
        if t<c['shop']+.6:
            u=min(t,c['shop']); D=desert(u); draw(D,SP['aq'],-520+u*300,1500,s=.88,rot=-1.5); walk(D,u,'hike',600,1660,.98)
            words(D,t,[('أبو كرم',.02),('مشي',.62)],Y1-10,70); 
            if t>1.0: words(D,t,[('من عمّان',1.0-.02)],Y1+85,70)
            hl(D,t,'للعقبة',w('intro',1.58),Y2+85,size=126)
        if t<c['shop']: C=D
        else:   # the desert was only a paper backdrop: it drops, the cafe is behind it
            C=BG['cafe'].copy(); man(C,t,'cross',c['shop']+.12,y=1640,s=1.0); shade(C,.2)
            words(C,t,[('وما طلع',w('shop',2.5)),('من',w('shop',3.1))],Y1,70); hl(C,t,'محلّه!',w('shop',3.24),Y2,size=130)
            p=pr(t,c['shop'],.5)
            if p<1: a=np.dstack([D,np.full((H,W),255,'uint8')]); draw(C,(a,0),W/2,H/2+2300*p*p,rot=-14*p,anchor='c')
    elif t<c['each']:
        C=BG['cafe'].copy(); z=1+.1*eo(pr(t,c['how'],.3)); man(C,t,'cross',-1,y=1640+60*(z-1)*10,s=z); shade(C,.45); popin(C,t,'q?',c['how']+.03,850,700,rot=10); hl(C,t,'كيف؟',c['how']+.05,Y1+50,size=150)
    elif t<c['pan']:
        u=t-c['each']; C=BG['cafe'].copy(); tt=w('each',6.36)
        if t<tt: man(C,t,'pour',c['each'],y=1660); popin(C,t,'ready',w('each',5.86),800,640,s=.8,rot=6); words(C,t,[('كل ما',A['each']),('يجهز',w('each',5.46)),('طلب',w('each',5.88))],Y1+40,74)
        else:
            x=860-420*(t-tt)/(c['pan']-tt); walk(C,t,'search',x,1660,1.0,11)
            for i in range(6):
                sx=x+300+i*105
                if sx<W+60: draw(C,SP['step'],sx,1690+(i%2)*46,a=.75-.1*i,anchor='c')
            words(C,t,[('بيلفّ',tt),('يدوّر',w('each',6.74))],Y1,74); hl(C,t,'على صاحبه',w('each',7.2),Y2,size=112)
    elif t<c['m55']:
        C=BG['p'].copy(); words(C,t,[('وين',-1),('صاحب',-1),('الطلب؟',-1)],Y1-20,64)
        for i,(n,k) in enumerate((('out','p1'),('up','p2'),('car','p3'))):
            t0=A[k]-.07
            if t>t0: e=back(pr(t,t0,.36),1.3); sd=1 if i%2 else -1; draw(C,SP['pn'+n],540+sd*(1-e)*900,600+i*420,rot=(-1.2,1.,-.8)[i]+.5*math.sin(t*2+i),anchor='c')
    elif t<c['d200']:
        C=BG['plan'].copy(); q=eio(pr(t,c['m55']+.12,1.75)); n=max(2,int(q*len(FP)))
        for i in range(0,n-1,9):
            a=FP[i]; b=FP[min(i+5,n-1)]; cv2.line(C,tuple(int(v*8) for v in a),tuple(int(v*8) for v in b),(120,170,0),13,cv2.LINE_AA,3)
        x,y=FP[n-1]; draw(C,SP['walk'],x,y+30-10*abs(math.sin(t*14)),rot=4*math.sin(t*14),flip=(n>3 and FP[n-1][0]>FP[max(0,n-6)][0]))
        odo(C,str(int(round(55*q))),'متر',540,Y1+10,.92*(1+.05*math.sin(math.pi*pr(t,c['m55']+1.85,.25)))); words(C,t,[('لكل',w('m55',12.7)),('طلب',w('m55',13.08))],Y1+165,68)
    elif t<c['km']:
        C=BG['cafe'].copy(); u=t-c['d200']; x=1230-880*u; 
        for i in range(12): popin(C,t,'cups',c['d200']+.04+i*.06,[130,950,300,800,120,960,280,820,140,940,540,540][i],[700,690,820,830,960,950,1090,1080,1230,1210,720,880][i],rot=(i%3-1)*8,s=.95)
        b=abs(math.sin(u*14)); draw(C,SP['run'],x,1670-44*b,s=.8,rot=4*math.sin(u*14)); words(C,t,[('طلب',w('d200',14.48)),('باليوم',w('d200',14.76))],Y2+15,68); hl(C,t,'200',c['d200']+.1,Y1,size=150)
    elif t<c['month']:
        C=BG['cafe'].copy(); man(C,t,'tired',c['km'],y=1660,amp=5); g=pr(t,w('km11',15.86)-.1,.6); odo(C,f'{11*eo(g):.0f}','كيلو',540,Y1+30,back(pr(t,c['km'],.34))); hl(C,t,'كل يوم!',w('km11',17.02),Y1+262,size=112,col=CORAL)
        for i in range(4):
            r=(t*1.3+i/4)%1; x=[270,800,320,760][i]; cv2.ellipse(C,(int(x+(-1 if x<540 else 1)*70*r),int(800+170*r*r)),(9,14),0,0,360,(120,190,226),-1,cv2.LINE_AA)
    elif t<c['tr']:
        C=BG['map'].copy(); q=eio(pr(t,A['month']+.15,A['arr']-.1-A['month']-.15)); n=max(2,int(q*len(RTP))); P=(RTP*8).astype(int)
        cv2.polylines(C,[P.astype(np.int32)],False,(206,184,136),12,cv2.LINE_AA,3); cv2.polylines(C,[P[:n].astype(np.int32)],False,(120,170,0),17,cv2.LINE_AA,3)
        draw(C,SP['amm'],RTP[0][0]+190,RTP[0][1]-25,anchor='c'); ar=t>=c['arr']; draw(C,SP['aqb'],RTP[-1][0]+(270),RTP[-1][1]+40,s=1+.16*math.sin(math.pi*pr(t,c['arr'],.3)),anchor='c')
        x,y=RTP[n-1]
        if ar:
            for i in range(26):
                a=i*2.4; v=300+(i*83%260); u=t-c['arr']; px=x+120+math.cos(a)*v*u*1.3; py=y-120+math.sin(a)*v*u*1.3+420*u*u
                if u<1.6: draw(C,SP[('hl','hc')[i%2]],px,py,s=.5,rot=i*40+t*120,a=1-pr(u,1.,.5),anchor='c')
            pb=pr(t,c['arr'],.3); draw(C,SP['pin'],x,y-300*(1-eo(pb)),s=1.25)
            draw(C,SP['mini'],x+300,y-40-30*abs(math.sin(t*9)),rot=4*math.sin(t*9),s=1.1)
        else: draw(C,SP['mini'],x,y+6-14*abs(math.sin(t*12)),rot=4*math.sin(t*12))
        odo(C,str(int(round(330*q))),'كيلو',540,Y1+(0 if not ar else -10),.95)
        if not ar: words(C,t,[('بالشهر',A['month'])],Y1+160,70,CREAM)
        else: hl(C,t,'وصل العقبة!',c['arr']+.05,Y1+185,size=112)
    elif t<c['press']:
        C=BG['p'].copy(); man(C,t,'present',c['tr'],x=390); popin(C,t,'icon',w('try',1.95),850,960,rot=6); words(C,t,[('فجرّب',c['tr']+.08)],Y1); hl(C,t,'رنّة',w('try',1.95),Y2,size=140)
    elif t<c['notif']:
        C=BG['cafe'].copy(); man(C,t,'tablet',c['press'],x=600,y=1640); hit=w('press',24.5); popin(C,t,'ready',c['press']+.04,235,900,s=1-.13*math.sin(math.pi*pr(t,hit-.07,.22)),rot=-4,wob=.6); p=pr(t,hit,.45)
        if 0<p<1: cv2.ellipse(C,(235,900),(int(170+150*p),int(90+130*p)),-4,0,360,(150,190,20),int(2+9*(1-p)),cv2.LINE_AA)
        words(C,t,[('كبسة',c['press']+.08),('وحدة',w('press',24.42))],Y1+40,74)
    elif t<c['come']:
        C=BG['p'].copy(); g=w('notif',25.5); sk=0 if t<g else 6*math.sin(t*50)*max(0,1-(t-g)*1.8); man(C,t,'c3big',c['notif'],x=540+sk,s=.84)
        if t>g: draw(C,SP['notif'],540,592-(1-back(pr(t,g,.38),1.8))*160,s=.6+.4*eo(pr(t,g,.25)),a=eo(pr(t,g,.1)),rot=-2+1.2*math.sin(t*2),anchor='c')
        words(C,t,[('بيوصل',c['notif']+.06),('إشعار',g)],Y1-20); hl(C,t,'للزبون',w('notif',25.86),Y2-18,size=104)
    elif t<c['abu']:
        C=BG['cafe'].copy(); man(C,t,'cross',c['come'],x=300,y=1650,s=.92); e=eo(pr(t,c['come']+.1,.75)); walk(C,t if e<1 else 0,'c3',1300-500*e,1680,1.08,12)
        words(C,t,[('وهو',A['come']),('اللي',w('come',26.88))],Y1); hl(C,t,'بيجي!',w('come',27.04),Y2+42,size=124)
    elif t<c['real']:
        C=BG['cafe'].copy(); man(C,t,'cross',-1,y=1650); shade(C,.5); hl(C,t,'وأبو كرم؟',A['abu'],Y1+60,size=140)
    elif t<c['cta']:
        C=BG['beach'].copy(); r=np.random.default_rng(2)
        for i in range(16): x,y=r.uniform(0,W),r.uniform(1115,1400); d=20*math.sin(t*2+i); cv2.line(C,(int(x+d),int(y)),(int(x+d+70),int(y)),(150,220,226),5,cv2.LINE_AA)
        f=14*math.sin(t*1.8); strip(C,BG['foam'],int(1400+f),700); strip(C,BG['shore'],int(1420+f*.6),700); k=back(pr(t,c['real'],.45),1.5)
        draw(C,SP['umb'],800,1690,s=1.05*max(.05,k),rot=8+math.sin(t*1.5)); ground(C,500,1700,700); draw(C,SP['beach'],480,1720,s=1.12,sy=.85+.15*k+.006*math.sin(t*3))
        words(C,t,[('راح',A['real']),('عالعقبة',w('real',29.62))],Y1); hl(C,t,'عن جد!',w('real',30.08),Y2,size=132)
    else:
        C=BG['d'].copy(); draw(C,SP['logo'],540,440,s=.8+.2*back(pr(t,c['cta'],.4)),a=eo(pr(t,c['cta'],.2)),anchor='c')
        words(C,t,[('جرّب',A['cta1']),('رنّة',A['cta1']+.32)],735,72,CREAM); hl(C,t,'شهر ببلاش',w('cta1',3.5),860,size=112); words(C,t,[('وريّح',A['cta2']),('إجريك',w('cta2',33.3))],985,58,CREAM)
        man(C,t,'beach',c['cta']+.05,x=520,y=1980,amp=0); popin(C,t,'cmt',A['cta2']+1.0,540,1610,rot=-2,wob=.8)
    last=max([v for v in c.values() if v<=t] or [0]); z=1+.022*(1-eo(pr(t,last,.22)))
    if z>1.001 and not c['shop']<=t<c['how']: C=cv2.warpAffine(C,np.float32([[z,0,540*(1-z)],[0,z,960*(1-z)]]),(W,H),borderMode=cv2.BORDER_REPLICATE)
    return C
init(); BG['p']=paper(CREAM,(226,216,186)); BG['d']=paper(TEAL,(8,82,80),3); init2()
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
