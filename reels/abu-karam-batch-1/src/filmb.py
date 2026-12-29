"""«أبو كرم بالبيت»: home episode, evening then night."""
import os; os.environ['TL']='tlb'
from kit4 import *
import kit3b
from tlb import fr
WALL=(196,98,78); NIGHT=(26,30,62)
def room(night=False):
    im=Image.new('RGB',(W,H),WALL if not night else (44,44,88)); g=ImageDraw.Draw(im); st=(186,88,70) if not night else (40,40,82)
    for x in range(0,W,72): g.rectangle((x,0,x+30,1430),fill=st)
    g.rectangle((0,1430,W,H),fill=(140,84,60) if not night else (32,30,62)); g.rectangle((0,1412,W,1436),fill=(250,232,206) if not night else (72,70,120))
    g.rounded_rectangle((90,620,400,1010),18,fill=(250,232,206) if not night else (90,88,140)); g.rectangle((112,642,378,988),fill=NIGHT); g.ellipse((270,680,340,750),fill=(255,240,190)); [g.ellipse((x,y,x+5,y+5),fill=WHITE) for x,y in ((140,700),(200,760),(170,860),(330,840),(250,930))]; g.rectangle((240,642,250,988),fill=(250,232,206) if not night else (90,88,140))
    if not night:
        g.rounded_rectangle((760,640,980,860),12,fill=(236,190,90)); g.rectangle((780,660,960,840),fill=(250,240,220))
        k=Image.open(I+'kidslol.png').convert('RGBA'); k.thumbnail((170,170)); im.paste(k,(785,672),k); g.ellipse((130,1560,950,1800),fill=(226,150,96)); g.ellipse((180,1580,900,1780),fill=(240,190,130))
    return bgim(im)
def setup():
    BG['r']=room(); BG['nt']=room(True); SP['ctr']=counter(860,400); sp('kids',640); sp('kidslol',640)
    im,g=canvas(900,470); g.ellipse(sc(250,30,650,150),fill=(250,250,244)); g.ellipse(sc(290,40,610,130),fill=(236,176,70)); [g.ellipse(sc(330+i*44,48+(i%2)*18,372+i*44,86+(i%2)*18),fill=((176,84,50),(206,120,60))[i%2]) for i in range(6)]
    for x in (120,760): g.ellipse(sc(x-80,70,x+80,140),fill=(250,250,244)); g.ellipse(sc(x-50,80,x+50,126),fill=(120,170,80))
    g.rounded_rectangle(sc(0,118,899,180),24*S2,fill=(170,116,74)); g.rounded_rectangle(sc(30,170,870,250),10*S2,fill=(250,240,226)); [g.polygon(sc(30+i*60,250,90+i*60,250,60+i*60,282),fill=(250,240,226)) for i in range(14)]
    for x in (80,790): g.rectangle(sc(x,250,x+34,469),fill=(140,92,58))
    SP['tbl']=sticker(fin(im),border=8)
    SP['t47']=tag('طلب 47، جاهز!',100,LIME,padx=44,pady=20,tail='l'); SP['salt']=tag('الملح؟',88,CORAL,padx=44,tail='l'); SP['moh']=tag('يا محمااااد!',104,CORAL,padx=42,pady=20,tail='r')
    im,g=canvas(420,520); g.polygon(sc(0,0,420,0,420,500,385,470,350,500,315,470,280,500,245,470,210,500,175,470,140,500,105,470,70,500,35,470,0,500),fill=(255,254,246)); g.text(sc(210,64),'طلب 48',font=font('b',72*S2),fill=INK,anchor='mm',direction='rtl'); g.line(sc(30,120,390,120),fill=(170,170,160),width=6); g.text(sc(385,190),'1 × ملح',font=font('b',64*S2),fill=INK,anchor='rm',direction='rtl'); g.text(sc(385,290),'للست أم كرم',font=font('b',50*S2),fill=(110,110,104),anchor='rm',direction='rtl'); g.text(sc(210,395),'5 دقايق',font=font('b',76*S2),fill=RED,anchor='mm',direction='rtl'); SP['tick']=sticker(fin(im),border=5)
    # bed
    im,g=canvas(1000,760); g.rounded_rectangle(sc(20,0,980,420),60*S2,fill=(150,96,66)); g.rounded_rectangle(sc(50,30,950,400),44*S2,fill=(176,116,80)); g.rounded_rectangle(sc(240,150,760,400),80*S2,fill=(250,250,255)); SP['bedb']=sticker(fin(im),border=6)
    im,g=canvas(1000,520); g.rounded_rectangle(sc(0,30,999,519),70*S2,fill=(0,92,92)); g.rounded_rectangle(sc(0,30,999,150),56*S2,fill=(236,240,232))
    for i in range(6):
        for j in range(2): g.ellipse(sc(90+i*156,220+j*140,130+i*156,260+j*140),fill=LIME)
    SP['blk']=sticker(fin(im),border=6)
    SP['cross']=load('cross',1060); SP['hs']=head('pour',500,.385); SP['hy']=head('shout',500,.40)
    im,g=canvas(300,300); g.text(sc(150,150),'z',font=font('b',230*S2),fill=WHITE,anchor='mm'); SP['z']=sticker(fin(im),border=0,shadow=False)
def bed(C,t,hd='hs',jolt=0):
    draw(C,SP['bedb'],540,1330+jolt,anchor='c'); b=math.sin(t*2.2); draw(C,SP[hd],540+(12 if hd=='hy' else 0),1245-(4*b if hd=='hs' else 0)+jolt*1.6,s=.92,rot=(3*b*.4 if hd=='hs' else 5*math.sin(t*30)),anchor='c'); draw(C,SP['blk'],540,1650-6*b+jolt,s=1.03,sy=1+.012*b,anchor='c')
def zz(C,t,t0):
    for i in range(3):
        u=((t-t0)*.45+i/3)%1; draw(C,SP['z'],760+130*u+20*math.sin(t*2+i),1040-380*u,s=.28+.4*u,a=min(1,3*(1-u),8*u),rot=12*math.sin(t+i),anchor='c')
c=dict(s=0,b2=A['b2']-.1,b3=A['b3']-.12,b4=A['b4']-.08,b5=A['b5']-.12,b5b=A['b5b']-.1,b6=A['b6']-.15,m=A['moh']-.08,b7=A['b7']-.14,b8=A['b8']-.12,b9=A['b9']-.12,cta=A['cta1']-.25)
def frame(t):
    if t<c['b3']:
        C=BG['r'].copy(); u=eo(pr(t,0,.9)); g=w('b2',2.72)
        if t<c['b2']: person(C,t,'stand',0,540+500*(1-u),1700,.95,pop=False); words(C,t,[('أبو كرم',0),('روّح',.8)],320,76,CREAM); hl(C,t,'عالبيت',w('b1',1.),455,size=132)
        else:
            person(C,t,'stand' if t<g else 'panic',-1 if t<g else g,540,1640,.95); y=1800-1900*(1-pr(t,g-.4,.4)**2); draw(C,SP['ctr'],540,y,s=1.05,sy=1-.08*math.sin(math.pi*pr(t,g,.25)))
            words(C,t,[('بس',A['b2']),('الكاونتر',w('b2',2.06))],310,76,CREAM); hl(C,t,'روّح معه!',w('b2',2.76),445,size=122,col=CORAL); C=shake(C,t,g,18)
    elif t<c['b5']:
        C=BG['r'].copy(); four=t>=c['b4']; person(C,t,'shout' if four else 'tray',c['b4'] if four else c['b3'],760,1640,.95); draw(C,SP[('kids',640)],300,1560+8*math.sin(t*3),s=1.0,sy=1+.02*math.sin(t*6)); draw(C,SP['tbl'],540,1840,s=1.12)
        if not four: words(C,t,[('العشا',A['b3']),('جهز،',w('b3',4.75))],320,76,CREAM); hl(C,t,'فنادى ولاده',w('b3',5.36),455,size=116)
        else: waves(C,t,560,960,180,(255,226,160),WALL,mx=240); popin(C,t,'t47',A['b4'],540,430,rot=-3,s=1.05); C=shake(C,t,A['b4'],10,.5)
    elif t<c['b6']:
        C=BG['r'].copy(); g=c['b5b']; person(C,t,'c1',c['b5'],300 if t<g else 235,1660,1.12)
        if t<g: draw(C,SP['tbl'],540,1840,s=1.12); popin(C,t,'salt',w('b5',10.12),660,720,rot=5,s=1.15); words(C,t,[('مرته',A['b5'])],320,76,CREAM); hl(C,t,'طلبت الملح',w('b5',9.95),455,size=120)
        else:
            person(C,t,'tablet',g,840,1660,.92); draw(C,SP['tbl'],540,1840,s=1.12); words(C,t,[('خمس',w('b5b',11.4)),('دقايق',w('b5b',11.72))],320,76,CREAM); kit3b.HLH=1.7; hl(C,t,'وبيجهز!',w('b5b',12.2),460,size=122); kit3b.HLH=1.42
            k=eo(pr(t,w('b5b',11.6),.5)); 
            if k>0: draw(C,SP['tick'],530,1300-90*k,s=.66*k,rot=-7+2*math.sin(t*2),anchor='c')
    elif t<c['b7']:
        C=BG['nt'].copy(); m=A['moh']; y=t>=c['m']
        if y: person(C,t,('kids',640),c['m']+.25,300,1330,.82,shadow=False)
        bed(C,t,'hy' if y else 'hs',-26*abs(math.sin((t-m)*18))*(1-pr(t,m,1.2)) if y else 0)
        if not y: zz(C,t,c['b6']); words(C,t,[('وحتى',A['b6']),('وهو',w('b6',14.05))],320,76,CREAM); hl(C,t,'نايم…',w('b6',14.28),455,size=140)
        else: waves(C,t,330,1215,180,(255,170,150),(150,96,66),mx=190); popin(C,t,'moh',m,560,430,rot=-4,s=1.04); C=shake(C,t,m,18,1.)
    elif t<c['b8']:
        C=BG['r'].copy(); g=w('b7',16.0); u=pr(t,g,.7); person(C,t,'present',c['b7'],330,1700,.95); draw(C,SP['ctr'],700+1100*u*u,1830-240*math.sin(math.pi*u)*(u>0),s=.8,rot=16*u); words(C,t,[('الشغل',A['b7']),('لازم',w('b7',15.84)),('يضلّ',w('b7',16.24))],320,76,CREAM); hl(C,t,'بالشغل',w('b7',16.54),455,size=132)
    elif t<c['b9']:
        C=BG['r'].copy(); g=A['b8b']-.05
        if t<g: draw(C,SP['icon'],540,960,s=1.5*back(pr(t,c['b8'],.35),1.8),rot=3*math.sin(t*2),anchor='c'); confetti(C,t,A['b8'],540,960,20); words(C,t,[('رنّة',A['b8']),('بتنادي',w('b8',17.95))],320,76,CREAM); hl(C,t,'عنّك',w('b8',18.45),455,size=140)
        else:
            q=w('b8b',19.5); person(C,t,'c3big',g,540,1800,.8); draw(C,SP['ready'],540,620,s=1.1*(1-.14*math.sin(math.pi*pr(t,q,.22)))*back(pr(t,g,.28)),a=1-pr(t,q+.28,.12),anchor='c')
            if t>q+.3: draw(C,SP['notif'],540,620,s=.6+.4*back(pr(t,q+.3,.3),2),rot=-2+1.2*math.sin(t*2),anchor='c')
            hl(C,t,'بكبسة وحدة',A['b8b'],400,size=124)
    elif t<c['cta']:
        C=BG['nt'].copy(); bed(C,t); zz(C,t,c['b9']-2); words(C,t,[('وأبو كرم؟',A['b9'])],320,80,CREAM); hl(C,t,'نايم',A['b9b'],455,size=150)
    else: C=BG['d'].copy(); cta(C,t,c['cta'],'cross',1880,s=.68)
    if t<c['cta']: kit3b.HLH=1.42
    return punch(C,t,c.values())
setup()
if __name__=='__main__': main(frame)
