"""«متحف سنة 2050»"""
import os; os.environ['TL']='tlm'
from kit3 import *
kit3b.HLH=1.5; Y2=458
NAVY=(24,34,52); GOLD=(236,196,110)
def spot(x,r=420,col=(120,128,140)):
    """dark museum hall with a light cone on (x,y)"""
    im=np.full((H,W,3),NAVY,'float32'); yy_,xx_=np.mgrid[0:H,0:W].astype('float32')
    for cx in x if isinstance(x,(list,tuple)) else [x]:
        cone=np.clip(1-np.abs(xx_-cx)/(60+yy_*.30*r/420),0,1)**.8*np.clip(1-yy_/2300,0,1); pool=np.exp(-(((xx_-cx)/(r*1.05))**2+((yy_-1610)/110)**2)*1.2); im+=(cone*.55+pool*.75)[...,None]*np.array(col)*.75
    im[1500:]*=np.linspace(.8,1.05,H-1500)[:,None,None]; g=Image.fromarray(np.clip(im,0,255).astype('uint8')); d=ImageDraw.Draw(g); d.line((0,1500,W,1500),fill=(70,82,104),width=4)
    return bgim(g)
def plinth(w,h,s1,s2=None):
    im,g=canvas(w,h); g.rectangle(sc(0,0,w,36),fill=(236,232,222)); g.rectangle(sc(24,36,w-24,h),fill=(214,208,196)); g.rounded_rectangle(sc(w/2-min(w*.42,250),70,w/2+min(w*.42,250),70+(130 if s2 else 90)),10*S2,fill=GOLD); g.text(sc(w/2,114),s1,font=font('b',46*S2),fill=INK,anchor='mm',direction='rtl')
    if s2: g.text(sc(w/2,166),s2,font=font('b',36*S2),fill=(90,70,30),anchor='mm',direction='rtl')
    return sticker(fin(im),border=0)
def setup():
    BG['h']=spot([540]); BG['l']=spot([330]); BG['w']=spot([200,540,880],300); BG['r']=spot([760])
    for n,h in (('guide',1060),('point',1300),('kids',760),('kidslol',760),('mic',560),('pager',230),('st_shout',760),('st_c1',800),('st_c2',800),('st_c3',800),('st_cross',1060),('cross',1060)): sp(n,h)
    im,g=canvas(620,430); g.rectangle(sc(0,0,620,44),fill=(188,190,192)); g.rectangle(sc(20,44,600,430),fill=(148,152,156)); [g.rectangle(sc(x,70,x+8,410),fill=(130,134,140)) for x in range(60,600,60)]; SP['counter']=sticker(fin(im),border=0)
    SP['p1']=plinth(700,240,'كاونتر كافيه','من سنة 2026'); SP['p2']=plinth(420,520,'مايك قديم','للنداء'); SP['p3']=plinth(420,520,'بيجر','ضايع دايمًا')
    rp,g=canvas(1080,330)
    for x in (110,540,970): g.rectangle(sc(x-9,20,x+9,310),fill=GOLD); g.ellipse(sc(x-22,0,x+22,44),fill=GOLD); g.ellipse(sc(x-50,296,x+50,326),fill=GOLD)
    for a,b in ((110,540),(540,970)): g.arc(sc(a,-90,b,150),20,160,fill=(170,40,44),width=22*S2)
    SP['rope']=sticker(fin(rp),border=0)
    SP['m!']=tag('يا محمد!',76,CORAL,tail='l'); SP['lost']=stamp('ضاع!',(230,80,70),130); SP['q?']=tag('؟',170,LIME,padx=46,pady=6,r=60); SP['w1']=tag('واقفين؟!',96,LIME,tail='r')
    # futuristic "2050" sign
    im=Image.new('RGBA',(900,360),(0,0,0,0)); g=ImageDraw.Draw(im); g.text((450,180),'2050',font=font('b',330),fill=LIME+(255,),anchor='mm'); gl=im.filter(ImageFilter.GaussianBlur(16)); gl.alpha_composite(im); SP['2050']=pm(gl)
    caf=Image.new('RGB',(W,H),(250,226,186)); g=ImageDraw.Draw(caf); [g.rectangle((x,0,x+54,1500),fill=(252,232,198)) for x in range(0,W,108)]; g.rectangle((0,1500,W,H),fill=(190,136,92))
    for x in (230,850): g.line((x,0,x,560),fill=INK,width=6); g.pieslice((x-90,520,x+90,700),180,360,fill=TEAL); g.ellipse((x-24,598,x+24,640),fill=(255,240,160))
    BG['cafe']=bgim(caf); BG['holo']=np.clip(BG['h'].astype('int16')+np.array((0,22,18)),0,255).astype('uint8')
c=dict(y=0,here=A['here']-.12,old=A['old']-.05,q=A['q']-.08,yes=A['yes']-.12,mic=A['mic']-.12,five=A['five']-.08,pg=A['pg']-.12,how=A['how']-.1,press=A['press']-.1,notif=A['notif']-.06,ask=A['ask']-.12,cafe=A['cafe']-.12,mus=A['mus']-.1,cta=A['cta1']-.22)
def frame(t):
    if t<c['here']:
        C=BG['h'].copy(); fl=1 if t>.45 or int(t*22)%3 else .45; draw(C,SP['2050'],540,560,s=.9+.1*eo(pr(t,0,.5)),a=fl,anchor='c'); words(C,t,[('سنة',0)],Y1,84,CREAM)
        if t>A['trip']-.1: x=(1-eo(pr(t,A['trip']-.1,.5))); person(C,t,('guide',1060),0,265-600*x,1660,.82,pop=False); person(C,t,('kids',760),0,745+700*x,1680,.98,pop=False)
        words(C,t,[('رحلة مدرسة',A['trip']),('عالمتحف',w('trip',2.37))],748,60,CREAM)
    elif t<c['old']:
        C=BG['h'].copy(); person(C,t,('st_shout',760),0,560,1400,.98,pop=False,amp=0,shadow=False); draw(C,SP['counter'],540,1480,s=1.12); draw(C,SP['p1'],540,1715); words(C,t,[('وهون يا ولاد…',A['here'])],Y1,64,CREAM); hl(C,t,'كاونتر كافيه',A['cnt'],Y2+5,size=118)
    elif t<c['q']:
        C=BG['w'].copy(); tt=w('old',6.47); words(C,t,[('من زمان',A['old']),] if t<tt else [('كانوا الناس',tt),('يوقفوا هون',w('old',6.92))],Y1,66,CREAM)
        for i,(n,x) in enumerate((('st_c2',220),('st_c1',540),('st_c3',860))): person(C,t,(n,800),c['old'],x,1610,.98,amp=0)
        draw(C,SP['rope'],540,1800); hl(C,t,'ويستنّوا طلبهم',w('old',7.65),Y2,size=108)
    elif t<c['yes']: C=BG['h'].copy(); z=1+.1*eo(pr(t,c['q'],.3)); person(C,t,('kids',760),c['q'],540,1800,1.45*z,amp=5); popin(C,t,'w1',A['q'],540,440,s=1.1,rot=-4)
    elif t<c['mic']: C=BG['h'].copy(); person(C,t,('guide',1060),c['yes'],420,1640,1.); words(C,t,[('آه والله',A['yes'])],Y1,72,CREAM); hl(C,t,'واقفين!',A['yes2'],Y2+10,size=140)
    elif t<c['five']:
        C=BG['l'].copy(); draw(C,SP['p2'],330,1700); draw(C,SP[('mic',560)],330,1200,s=1.,rot=1.5*math.sin(t*30)*pr(t,A['moh'],.1)*(1-pr(t,A['moh']+.8,.2))); person(C,t,('kids',760),c['mic'],770,1700,.86)
        words(C,t,[('وهاد اسمه',A['mic']),('مايك',w('mic',12.62))],Y1,70,CREAM) if t<A['call']-.05 else words(C,t,[('ينادوا فيه…',A['call'])],Y1,70,CREAM)
        if t>A['moh']: waves(C,t,400,860,-25,CORAL,NAVY,3,420)
        popin(C,t,'m!',A['moh'],630,600,s=1.2,rot=-5)
    elif t<c['pg']:
        C=BG['h'].copy()
        for i in range(5): person(C,t,('st_c2',800),A['five']+i*.09,[150,350,730,930,540][i],[1530,1590,1590,1530,1660][i],.86,amp=0) if t>A['five']+i*.09 else None
        words(C,t,[('وييجوا',A['five'])],Y1,72,CREAM); hl(C,t,'خمسة!',w('five',15.88),Y2+10,size=150)
        if t>A['five']+.95: person(C,t,('kidslol',760),A['five']+.95,540,1880,.95,amp=8)
    elif t<c['how']:
        C=BG['r'].copy(); draw(C,SP['p3'],760,1700); g=w('lost',17.96); person(C,t,('guide',1060),c['pg'],290,1670,.88)
        if t<g+.35: draw(C,SP[('pager',230)],760,1200,s=1-.98*eio(pr(t,g+.1,.25)),rot=2*math.sin(t*40)*(t>A['pg']+.3))
        slam(C,t,'lost',g+.42,760,1090,rot=-10); words(C,t,[('وهاد',A['pg']),('البيجر',w('pg',17.09))],Y1,70,CREAM); hl(C,t,'كان يضيع كل أسبوع',A['lost'],Y2,size=92,col=CORAL)
    elif t<c['press']: C=BG['h'].copy(); person(C,t,('kids',760),c['how'],540,1720,1.12); popin(C,t,'q?',c['how']+.05,540,760,rot=8,s=1.1); words(C,t,[('وكيف',A['how']),('انحلّت؟',w('how',19.95))],Y1+30,84,CREAM)
    elif t<c['notif']:
        C=BG['holo'].copy(); h=w('press',21.4); p=pr(t,h,.5)
        for k in range(3): q=(p-k*.18); cv2.ellipse(C,(540,980),(int(330+330*q),int(180+290*q)),0,0,360,tuple(int(LIME[j]*(1-q)+NAVY[j]*q) for j in range(3)),8,cv2.LINE_AA) if 0<q<1 else None
        popin(C,t,'ready',c['press']+.02,540,980,s=1.9*(1-.12*math.sin(math.pi*pr(t,h-.07,.22))),rot=0,wob=.5); words(C,t,[('كبسة',A['press']),('وحدة',w('press',21.35))],Y1+30,88,CREAM)
    elif t<c['ask']: C=BG['holo'].copy(); notif(C,t,w('notif',22.52),c['notif'],[('وبيوصل',A['notif']),('إشعار',w('notif',22.52))],'على تليفون الزبون',w('notif',22.92),CREAM)
    elif t<c['cafe']:
        C=BG['h'].copy(); z=1+.10*eo(pr(t,A['ask'],1.8)); person(C,t,('point',1300),c['ask'],540,1860,1.02*z,amp=4)
        if t<A['you']-.1: words(C,t,[('والسؤال',A['ask']),('إلك إنت',w('ask',24.76))],Y1,76,CREAM)
        else: hl(C,t,'محلّك اليوم…',A['you'],Y1+20,size=126)
    elif t<c['mus']: C=BG['cafe'].copy(); person(C,t,('cross',1060),c['cafe'],540,1690); hl(C,t,'كافيه؟',A['cafe'],Y1+60,size=170)
    elif t<c['cta']:
        C=BG['h'].copy(); person(C,t,('st_cross',1060),0,540,1690,1.,pop=False,amp=0); draw(C,SP['rope'],540,1880); hl(C,t,'ولّا متحف؟',A['mus'],Y1+60,size=160,col=GOLD)
        p=pr(t,c['mus'],.18); C=cv2.addWeighted(C,p,np.full_like(C,245),1-p,0) if p<1 else C
    else: C=BG['d'].copy(); cta(C,t,c['cta'],('guide',1060),2110)
    return punch(C,t,c.values())
setup()
if __name__=='__main__': main(frame)
