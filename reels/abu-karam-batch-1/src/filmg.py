"""«أبو كرم جاسوس»: noir episode."""
import os; os.environ['TL']='tlg'
from kit4 import *
import kit3b
from tlg import fr
DK=(30,34,42); MID=(58,64,76); WARM=(255,206,120)
def cafe_in(im,g,x0,y0,x1,y1):
    g.rectangle((x0,y0,x1,y1),fill=(250,214,150))
def setup():
    r=np.random.default_rng(5)
    # street at night
    y=np.linspace(0,1,H)[:,None,None]; a=np.array((20,24,32))*(1-y)+np.array((62,70,84))*y; im=Image.fromarray(np.broadcast_to(a,(H,W,3)).astype('uint8').copy()); g=ImageDraw.Draw(im)
    for i in range(9): x=i*130-30; h=int(r.uniform(300,700)); g.rectangle((x,1500-h,x+122,1500),fill=(36,41,52)); [g.rectangle((x+18+a_*36,1500-h+24+b_*70,x+36+a_*36,1500-h+54+b_*70),fill=(92,96,96)) for a_ in range(3) for b_ in range(h//72) if r.random()<.25]
    g.rectangle((0,1500,W,H),fill=(40,45,56)); g.rectangle((0,1494,W,1508),fill=(84,92,106)); [g.rounded_rectangle((x,1700,x+130,1716),6,fill=(120,126,136)) for x in range(-40,W,240)]; BG['st']=np.array(im)
    # neighbour café facade
    im2=im.copy(); g=ImageDraw.Draw(im2); g.rectangle((70,640,1010,1500),fill=(74,60,58)); g.rectangle((120,860,960,1420),fill=(255,214,140)); g.rounded_rectangle((110,670,970,810),20,fill=(26,28,34)); g.text((540,738),'كافيه الجيران',font=font('b',96),fill=LIME,anchor='mm',direction='rtl')
    for n,x,h in (('c1',230,430),('c2',420,440),('c3',610,430),('guide',800,440)):
        k=Image.open(I+n+'.png').convert('RGBA'); k=k.crop(k.getbbox()); k=k.resize((round(k.width*h/k.height),h),Image.LANCZOS); im2.paste((112,72,50),(x-k.width//2,985),k)
    g.rectangle((70,1420,1010,1500),fill=(74,60,58)); [g.rounded_rectangle((x-80,1300,x+80,1322),8,fill=(140,90,56)) for x in (230,420,610)]; [g.rectangle((x-7,1322,x+7,1420),fill=(90,60,44)) for x in (230,420,610)]; g.rectangle((534,860,546,1420),fill=(74,60,58)); BG['nb']=np.array(im2)
    # inside
    im=Image.new('RGB',(W,H),(246,214,160)); g=ImageDraw.Draw(im); [g.line((x,0,x,1380),fill=(238,202,146),width=4) for x in range(0,W,90)]; g.rectangle((0,1380,W,H),fill=(170,112,76)); 
    for x in (230,540,850): g.line((x,0,x,640),fill=INK,width=6); g.pieslice((x-80,600,x+80,760),180,360,fill=TEAL); g.ellipse((x-22,668,x+22,712),fill=(255,240,180))
    BG['in']=np.array(im)
    m=np.zeros((H,W),'uint8'); cv2.circle(m,(320,1080),390,255,-1,cv2.LINE_AA); cv2.circle(m,(760,1080),390,255,-1,cv2.LINE_AA); cv2.rectangle(m,(420,900),(660,1260),255,-1); BG['bin']=m; mm=cv2.dilate(m,np.ones((29,29),'uint8')); BG['bin2']=cv2.subtract(mm,m)
    F_=fedora(420)
    for n,h,cx,rot,d in (('cross',1040,.52,3,96),('search',1000,.60,-6,92),('panic',1040,.50,0,96),('present',1040,.36,8,96),('stand',1040,.45,3,96)): SP['f_'+n]=wear(n,h,cx,F_,rot,d+34)
    SP['tb']=table(); sp('guide',1000); sp('point',1000); sp('kidslol',640); SP['ctr']=counter(860,400)
    im,g=canvas(520,430); [g.ellipse(sc(x-r_,y-r_,x+r_,y+r_),fill=(24,70,60)) for x,y,r_ in ((90,250,90),(190,150,120),(320,140,130),(430,240,95),(260,280,170))]; g.rectangle(sc(20,290,500,430),fill=(24,70,60)); [g.ellipse(sc(x,y,x+26,y+16),fill=(60,130,90)) for x,y in ((90,210),(180,110),(300,80),(380,180),(240,220),(420,280),(130,320),(330,310))]; SP['bush']=sticker(fin(im),border=6)
    for i in (1,2,3): SP['n%d_'%i]=card([('ملاحظة %d'%i,250,62,72,INK,'mm')],500,124,fill=(255,240,150),r=18)
    im,g=canvas(700,520); g.polygon(sc(0,60,250,60,290,0,520,0,560,60,699,60,699,519,0,519),fill=(222,184,112)); g.rounded_rectangle(sc(0,90,699,519),20*S2,fill=(240,206,136)); SP['fold']=sticker(fin(im),border=8); SP['top']=stamp('سرّي للغاية',RED,84)
    SP['shh']=tag('0 نداء',84,LIME,padx=44)
    yy2=np.clip(1-np.abs(xx-540)/(120+yy*.26),0,1); SPOT=np.clip(yy2*1.8,0,1); el=np.clip(1.4-(((xx-540)/470)**2+((yy-1690)/130)**2),0,1); BG['spot']=np.maximum(SPOT*(yy<1690),el)
    im,g=canvas(420,420); [g.pieslice(sc(0,0,420,420),a,a+16,fill=(120,170,0)) for a in ()]
def spot(k=1.):
    L=BG['spot'][...,None]*k; return (np.array((22,25,32))*(1-L)+np.array((150,156,160))*L).astype('uint8')
def rainy(C,t):
    for i in range(46): x=(i*173.3+t*120)%(W+80)-40; y=(i*311+t*1500)%(H+100)-60; cv2.line(C,(int(x),int(y)),(int(x-9),int(y+46)),(112,122,138),2,cv2.LINE_AA)
def binoc(C):
    m=cv2.merge([BG['bin']]*3); C=cv2.multiply(C,m,scale=1/255); r=cv2.merge([BG['bin2']]*3); return cv2.add(cv2.add(C,cv2.multiply(np.full_like(C,(70,78,92)),r,scale=1/255)),cv2.multiply(np.full_like(C,(18,21,27)),255-cv2.max(m,r),scale=1/255))
def inside(t,pan=0,focus=None):
    C=BG['in'].copy()
    if pan==0:
        for n,x,q in ((('kidslol',640),310,.95),('c3',790,.92)): draw(C,SP[n],x,1500+5*math.sin(t*2+x),s=q,bend=5*math.sin(t*1.7+x)); draw(C,SP['tb'],x,1510,s=1.1); draw(C,SP['cups'],x+110,1190,s=.8)
    elif pan==1: draw(C,SP[('guide',1000)],560,1640,s=.92,bend=6*math.sin(t*2)); draw(C,SP['ctr'],540,1700,s=1.05)
    else:
        u=pan-2; k=6*math.sin(t*50) if u==0 else 0; draw(C,SP['c3big'],540+k,1600-(120*abs(math.sin((t-A['g5c'])*8)) if u else 0),s=.76,rot=0 if not u else 5*math.sin(t*8)); 
        if not u: waves(C,t,330,1000,180,(120,170,0),(246,214,160),mx=200); waves(C,t,330,1000,-60,(120,170,0),(246,214,160),mx=200)
        else: confetti(C,t,A['g5c'],540,1000,22)
    return C
c=dict(s=0,g2=A['g2']-.12,g2b=A['g2b']-.1,g3=A['g3']-.15,g4=A['g4']-.12,g5=A['g5']-.12,g5c=A['g5c']-.08,g6=A['g6']-.14,g7=A['g7']-.1,pr=A['press']-.1,nt=A['notif']-.06,g8=A['g8']-.14,cta=A['cta1']-.25)
def frame(t):
    if t<c['g2']:
        C=BG['nb'].copy(); rainy(C,t); z=1+.05*t; C=cv2.warpAffine(C,np.float32([[z,0,540*(1-z)],[0,z,1100*(1-z)]]),(W,H),borderMode=cv2.BORDER_REPLICATE)
        if t<A['g1b']-.08: words(C,t,[('كافيه',0),('الجيران',.4)],310,76,CREAM); hl(C,t,'مليان',w('g1',.95),445,size=134)
        else: words(C,t,[('وما',A['g1b']),('بيطلع',w('g1b',2.04)),('منه',w('g1b',2.52))],310,76,CREAM); hl(C,t,'صوت!',w('g1b',2.84),445,size=134)
    elif t<c['g2b']: C=spot(.6+.4*pr(t,c['g2'],.15)); person(C,t,'f_cross',c['g2'],540,1700,.98); words(C,t,[('أبو كرم',A['g2'])],310,76,CREAM); hl(C,t,'شكّ بالموضوع',w('g2',4.46),445,size=112)
    elif t<c['g3']:
        C=BG['st'].copy(); u=pr(t,c['g2b'],c['g3']-c['g2b']); rainy(C,t); b=abs(math.sin(t*7)); draw(C,SP['f_search'],900-420*eio(u),1690-20*b,s=.98,rot=2*math.sin(t*7)); draw(C,SP['bush'],230,2010,s=1.5); draw(C,SP['bush'],890,2040,s=1.4,flip=True); words(C,t,[('وراح',A['g2b'])],310,76,CREAM); kit3b.HLH=1.85; hl(C,t,'يتجسّس',w('g2b',6.02),455,size=128); kit3b.HLH=1.42
    elif t<c['g6']:
        n=1 if t<c['g4'] else 2 if t<c['g5'] else 3; pan=0 if n==1 else 1 if n==2 else (2 if t<c['g5c'] else 3); t0=(c['g3'],c['g4'],c['g5'])[n-1]; C=inside(t,pan); e=1-eo(pr(t,t0,.35)); dx=int(300*e+10*math.sin(t*1.6)); dy=int(8*math.sin(t*2.3)); C=binoc(cv2.warpAffine(C,np.float32([[1,0,dx],[0,1,dy]]),(W,H),borderMode=cv2.BORDER_REPLICATE)); popin(C,t,'n%d_'%n,(A['g3'],A['g4'],A['g5'])[n-1]-.05,540,330,rot=-2,wob=.8)
        if n==1: hl(C,t,'الزباين مرتاحين',A['g3b'],495,size=112)
        elif n==2: hl(C,t,'ولا حدا بينادي',A['g4b'],495,size=112)
        elif pan==2: hl(C,t,'تليفون بيرنّ',A['g5b'],495,size=116)
        else: hl(C,t,'وزبون بيقوم مبسوط',A['g5c'],495,size=100)
    elif t<c['g7']:
        C=spot(); g=A['g6b']; person(C,t,'f_present' if t>g else 'f_panic',max(c['g6'],g if t>g else 0),330,1700,.86); k=back(pr(t,c['g6'],.35),1.5); draw(C,SP['fold'],730,1230,s=.8*k,rot=5,anchor='c'); slam(C,t,'top',g+.05,730,1250,rot=-10,s=.9); words(C,t,[('وهون…',A['g6'])],310,76,CREAM); hl(C,t,'انكشف السرّ',g,445,size=120); C=shake(C,t,g+.05,12)
    elif t<c['pr']: C=spot(1.); draw(C,SP['icon'],540,960,s=1.6*back(pr(t,c['g7'],.3),1.8),rot=3*math.sin(t*2),anchor='c'); confetti(C,t,A['g7'],540,960); hl(C,t,'رنّة!',A['g7'],420,size=170)
    elif t<c['nt']: C=spot(1.); g=w('press',27.05); person(C,t,'tablet',c['pr'],540,1760,.8); draw(C,SP['ready'],540,690,s=1.35*(1-.13*math.sin(math.pi*pr(t,g,.25)))*back(pr(t,c['pr'],.3)),anchor='c'); words(C,t,[('كبسة',A['press']),('وحدة',w('press',27.0))],400,92,CREAM)
    elif t<c['g8']: C=spot(1.); notif(C,t,w('notif',27.97),c['nt'],[('ووصل',A['notif']),('إشعار',w('notif',27.97))],'على تليفون الزبون',w('notif',28.5),ink=CREAM)
    elif t<c['cta']:
        C=BG['st'].copy(); rainy(C,t); person(C,t,'f_panic',c['g8'],740,1700,.86); person(C,t,('point',1000),c['g8'],290,1700,.9); words(C,t,[('لا',A['g8']),('تتجسّس',w('g8',21.28))],310,76,CREAM); hl(C,t,'على حدا',w('g8',21.95),445,size=130)
    else: C=BG['d'].copy(); cta(C,t,c['cta'],'f_present',1880,s=.68)
    if t<c['cta']: kit3b.HLH=1.42
    return punch(C,t,c.values())
setup()
if __name__=='__main__': main(frame)
