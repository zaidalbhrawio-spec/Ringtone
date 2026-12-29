"""«أبو كرم بإجازة»: beach episode, existing art + code-drawn props."""
import os; os.environ['TL']='tlh'
from kit4 import *
import kit3b
from tlh import fr
SEA=(58,186,196); SEA2=(30,146,166); SKY=(176,230,240); SAND=(250,228,180); ORG=(255,150,96)
def wave_strip(base,col,am):
    a=np.zeros((H,W+240,4),'uint8'); x=np.arange(W+240); y=base+am*np.sin(x/105.)+am*.4*np.sin(x/41.+1); m=(np.arange(H)[:,None]>y); a[m]=col+(255,); return a
def setup():
    for n,sk1,sk2,sun,s1,s2 in (('day',SKY,(222,244,240),(255,226,120),SEA,SEA2),('set',(255,170,120),(255,222,160),(255,244,200),(226,130,120),(150,90,120))):
        y=np.linspace(0,1,H)[:,None,None]; g0=np.array(sk1)*(1-cl(1))+0; g0=np.array(sk1)*(1-np.clip(y*1.9,0,1))+np.array(sk2)*np.clip(y*1.9,0,1)
        im=Image.fromarray(np.broadcast_to(g0,(H,W,3)).astype('uint8').copy()); g=ImageDraw.Draw(im); sx,sy=(880,690) if n=='day' else (540,880); g.ellipse((sx-105,sy-105,sx+105,sy+105),fill=sun)
        g.rectangle((0,1010,W,H),fill=s1); g.rectangle((0,1010,W,1090),fill=s2)
        if n=='day':
            for x,yy_,q in ((180,620,1.),(560,560,.7)): [g.ellipse((x+dx*q-r*q,yy_-r*q,x+dx*q+r*q,yy_+r*q),fill=WHITE) for dx,r in ((-70,38),(-20,58),(40,48),(85,30))]
        BG[n]=np.array(im)
    BG['foam']=wave_strip(1330,(255,255,255),14); BG['shore']=wave_strip(1356,SAND,14); BG['shore2']=wave_strip(1356,(236,190,150),14)
    im,g=canvas(560,900); g.rectangle(sc(272,120,288,900),fill=(150,104,66)); g.pieslice(sc(0,0,560,430),180,360,fill=ORG); [g.pieslice(sc(0,0,560,430),a,a+22,fill=WHITE) for a in (180,224,268,312)]; SP['umb']=sticker(fin(im),border=6)
    SP['beach']=load('beach',900); SP['kidsB']=load('kidslol',560); SP['kidsU']=load('kids',560)
    # ice-cream cart with a bell
    im,g=canvas(620,900); g.rectangle(sc(300,120,316,520),fill=(150,104,66)); g.pieslice(sc(30,10,590,330),180,360,fill=(255,120,140)); [g.pieslice(sc(30,10,590,330),a,a+22,fill=WHITE) for a in (180,224,268,312)]
    g.rounded_rectangle(sc(50,500,570,800),30*S2,fill=(255,250,236)); g.rounded_rectangle(sc(50,500,570,560),24*S2,fill=(255,120,140)); g.text(sc(310,682),'بوظة',font=font('b',120*S2),fill=(255,120,140),anchor='mm',direction='rtl')
    for x in (160,460): g.ellipse(sc(x-72,740,x+72,884),fill=INK); g.ellipse(sc(x-34,778,x+34,846),fill=(206,208,206))
    for i,col in enumerate(((255,196,210),(250,232,170),(150,210,170))): g.polygon(sc(392+i*62,440,436+i*62,440,414+i*62,506),fill=(214,160,96)); g.ellipse(sc(384+i*62,386,444+i*62,446),fill=col)
    SP['cart']=sticker(fin(im),border=8)
    im,g=canvas(150,160); g.ellipse(sc(58,2,92,36),fill=(214,160,40)); g.pieslice(sc(15,20,135,190),180,360,fill=(250,196,60)); g.rounded_rectangle(sc(4,100,146,124),10*S2,fill=(226,166,40)); g.ellipse(sc(58,118,92,150),fill=(150,104,40)); SP['bell']=sticker(fin(im),border=6)
    SP['moh']=tag('يا محمااااد!',100,CORAL,padx=40,pady=20,tail='l'); SP['had']=tag('حاضر!',100,LIME,padx=44,tail='r'); SP['rd']=tag('طلبك جاهز!',84,LIME,padx=40,tail='r'); SP['ding']=tag('ترن ترن!',64,(255,240,170),tail='r')
    for n,s,c_ in (('t1','شمس',(255,226,120)),('t2','بحر',(150,226,232)),('t3','0 طلبات',LIME)): SP[n]=tag(s,92,c_,padx=48,pady=20,r=40)
    # thought bubble: the counter
    im,g=canvas(860,640); 
    for x,y,r in ((160,330,150),(300,190,170),(520,180,180),(690,320,150),(560,460,150),(330,460,160)): g.ellipse(sc(x-r,y-r,x+r,y+r),fill=WHITE)
    g.ellipse(sc(240,560,310,630),fill=WHITE); im=fin(im); SP['cloud']=sticker(im,border=0); SP['ctr']=counter(560,240); 
    # postcard of the café
    im,g=canvas(700,640,(255,255,255,255)); g.rectangle(sc(30,30,670,520),fill=(238,222,190)); g.rectangle(sc(30,420,670,520),fill=(196,150,104)); g.text(sc(350,580),'محلّك هلأ',font=font('b',70*S2),fill=INK,anchor='mm',direction='rtl'); im=fin(im)
    for n,x in (('kidslol',170),('c3',380),('guide',555)):
        k=Image.open(I+n+'.png').convert('RGBA'); k=k.crop(k.getbbox()); hh=430 if n!='kidslol' else 330; k=k.resize((round(k.width*hh/k.height),hh),Image.LANCZOS); k=k.crop((0,0,k.width,340 if hh==430 else 290)); im.alpha_composite(k,(x-k.width//2,150 if n!='kidslol' else 200))
    g=ImageDraw.Draw(im)
    for x in (170,380,555): g.rounded_rectangle((x-90,440,x+90,464),10,fill=(150,100,60)); g.rectangle((x-8,464,x+8,519),fill=(90,66,50)); g.polygon([(x+30,440),(x+64,440),(x+58,398),(x+36,398)],fill=(120,80,50))
    SP['card_']=sticker(im,border=6); SP['zero']=tag('0 صريخ',80,LIME,padx=44)
def beach(t,n='day'):
    C=BG[n].copy(); r=np.random.default_rng(2)
    for i in range(16): x,y=r.uniform(0,W),r.uniform(1030,1300); d=22*math.sin(t*2+i); cv2.line(C,(int(x+d),int(y)),(int(x+d+70),int(y)),(170,232,236) if n=='day' else (255,206,170),5,cv2.LINE_AA)
    f=int(24*math.sin(t*1.5)); g=int(9*math.sin(t*1.5))
    for k,u in (('foam',g),('shore' if n=='day' else 'shore2',int(g*.5))):
        a=BG[k][:,120+f:120+f+W]; a=np.roll(a,u,0); m=a[...,3]>0; C[m]=a[m][:,:3]
    return C
def lounge(C,t,t0,x=470,y=1740,s=1.,jolt=0):
    draw(C,SP['umb'],x+330,1690,s=1.05,rot=8+math.sin(t*1.5)); ground(C,x,y-20,660*s); q=back(pr(t,t0,.4),2) if t0>0 else 1; draw(C,SP['beach'],x,y-jolt,s=s,sy=.85+.15*q+.006*math.sin(t*3),rot=jolt*.12)
def pit(C,t,key,x,y,s,t0): person(C,t,key,t0,x,y,s)
c=dict(s=0,h2=A['h2']-.12,h3=A['h3']-.12,h4=A['h4']-.08,h5=A['h5']-.12,h5b=A['h5b']-.1,h6=A['h6']-.14,h7=A['h7']-.14,h8=A['h8']-.12,h9=A['h9']-.12,cta=A['cta1']-.25)
def frame(t):
    if t<c['h2']: C=beach(t); lounge(C,t,0); words(C,t,[('أبو كرم',0),('أخيراً',w('h1',.6))],320,74); hl(C,t,'أخد إجازة',w('h1',1.08),455,size=126)
    elif t<c['h3']:
        C=beach(t); lounge(C,t,0,y=1790); popin(C,t,'t1',A['h2']-.05,800,420,rot=5); popin(C,t,'t2',w('h2',2.68),300,540,rot=-5); popin(C,t,'t3',w('h2',3.2),600,700,s=1.25,rot=-2)
    elif t<c['h4']:
        C=beach(t); m=A['moh']; x=-200+440*eo(pr(t,c['h3'],.5)); j=40*abs(math.sin((t-m)*16))*(1-pr(t,m+.1,.8)) if t>m else 0
        lounge(C,t,0,x=760,y=1790,s=.82,jolt=j); person(C,t,'c2',c['h3'],x,1700,1.0)
        if t<m-.05: words(C,t,[('بس واحد',A['h3']),('عالشطّ',w('h3',4.92))],320,74); hl(C,t,'نادى صاحبه',w('h3',5.4),455,size=116,col=CORAL)
        else: waves(C,t,330,1010,0,(255,130,110),SKY,mx=300); popin(C,t,'moh',m,540,420,rot=-4,s=1.02); C=shake(C,t,m,16,.8)
    elif t<c['h5']:
        C=beach(t); g=A['h4b']-.05
        draw(C,SP['umb'],860,1690,s=1.,rot=8+math.sin(t*1.5))
        if t<g:
            u=pr(t,c['h4'],g-c['h4']); y=1740-230*math.sin(math.pi*min(1,u*1.05)); ground(C,480,1716,420*(1-.5*math.sin(math.pi*u))); draw(C,SP['panic'],480,y,s=.86,rot=-14*math.sin(u*7)); words(C,t,[('أبو كرم',A['h4'])],320,74); hl(C,t,'نطّ!',w('h4',6.86),455,size=140)
        else: person(C,t,'tray',g,480,1740,.98); popin(C,t,'had',A['h4b'],310,330,rot=-5); popin(C,t,'rd',w('h4b',8.46),660,520,rot=4)
    elif t<c['h6']:
        C=beach(t); draw(C,SP['cart'],780,1700,s=.92,rot=.6*math.sin(t*3),sy=1); g=A['h5']; k=22*math.sin(t*34)*(1-pr(t,g+.2,.9)) if t>g else 0; popin(C,t,'bell',c['h5'],560,1130,s=1.25,rot=k)
        if t<c['h5b']: waves(C,t,560,1130,-90,(255,170,60),SKY,mx=170); popin(C,t,'ding',g+.05,430,900,rot=-5); words(C,t,[('رنّ',A['h5']),('جرس',w('h5',10.52))],320,74); hl(C,t,'البوظة',w('h5',10.88),455,size=130)
        else:
            u=pr(t,c['h5b'],c['h6']-c['h5b']); run(C,t,'run',1180-760*eo(u),1770,.86); person(C,t,'kidsU',c['h5b'],150,1800,.8); words(C,t,[('ركض',A['h5b']),('يسلّم',w('h5b',12.06))],320,74); hl(C,t,'الطلب!',w('h5b',12.47),455,size=130)
    elif t<c['h7']:
        C=beach(t); g=w('h6',14.36)-.1; lounge(C,t,0,x=430,y=1800,s=.95); words(C,t,[('جسمه',A['h6']),('بإجازة',w('h6',13.5))],300,74)
        if t>g: k=back(pr(t,g,.4),1.6); [draw(C,SP['hl'],0,0,a=0)]; [cv2.circle(C,(int(x),int(y)),int(r*k),WHITE,-1,cv2.LINE_AA) for x,y,r in ((735,1040,13),(745,992,22))]; draw(C,SP['cloud'],600,740,s=.74*k,anchor='c',rot=math.sin(t*1.6)); draw(C,SP['ctr'],600,752,s=.78*k,anchor='c',rot=math.sin(t*1.6)); hl(C,t,'وعقله عالكاونتر',g+.1,425,size=104)
    elif t<c['h8']:
        C=beach(t,'set'); g=w('h7',17.5); lounge(C,t,0,x=430,y=1830,s=.78); words(C,t,[('الإجازة',A['h7']),('الحقيقية',w('h7',16.6))],290,74)
        if t>g: hl(C,t,'محلّك يمشي بلا صريخ',g,415,size=88); k=back(pr(t,g,.4),1.4); draw(C,SP['card_'],560,810+(1-k)*500,s=.92,rot=-4+math.sin(t*1.5),anchor='c'); popin(C,t,'zero',w('h7',18.52),800,560,s=.95,rot=8)
    elif t<c['h9']: C=beach(t); notif(C,t,w('h8',20.05),c['h8'],[('رنّة',A['h8']),('بتخبّر',w('h8',20.05))],'الزبون',w('h8',20.58))
    elif t<c['cta']: C=beach(t,'set'); lounge(C,t,0,x=470,y=1760); words(C,t,[('وإنت',A['h9'])],320,76); hl(C,t,'ارتاح',w('h9',21.65),455,size=140)
    else: C=BG['d'].copy(); cta(C,t,c['cta'],'beach',1990,s=.95)
    if t<c['cta']: kit3b.HLH=1.42
    return punch(C,t,c.values())
setup()
if __name__=='__main__': main(frame)
