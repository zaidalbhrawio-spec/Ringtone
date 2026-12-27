"""«مقابلة شغل»: who gets hired to call out the orders?"""
import os; os.environ['TL']='tlj'
from kit3 import *
WALL=(247,214,198); WD=(238,200,182)
def setup():
    im=Image.new('RGB',(W,H),WALL); g=ImageDraw.Draw(im)
    for x in range(0,W,120): g.rectangle((x,0,x+60,1440),fill=(249,220,205))
    g.rectangle((0,1440,W,H),fill=(168,112,92)); g.rectangle((0,1424,W,1448),fill=(255,244,232)); [g.line((0,y,W,y),fill=(154,100,82),width=4) for y in range(1530,H,84)]
    BG['r']=bgim(im)
    s=im.copy(); g=ImageDraw.Draw(s); g.rectangle((0,0,W,1440),fill=(190,228,240)); [g.ellipse((x,y,x+w_,y+w_*.42),fill=(232,246,250)) for x,y,w_ in ((80,620,300),(700,820,340),(300,1040,240))]; g.rectangle((0,1440,W,H),fill=(214,206,188)); BG['sky']=bgim(s)
    for n,h in (('opera',1080),('runner',1000),('fallen',800),('pigeon',980),('tablet4',900),('c1',820),('c2',820),('c3',820),('cross',1060)): sp(n,h)
    # tablet with our icon on the screen
    im=Image.open(I+'tablet4.png').convert('RGBA'); W0,H0=im.size; ic=Image.open('/mnt/project-files/brand/icon.png').convert('RGBA'); ic=ic.crop(ic.getbbox()); a=np.array(im).astype(int); m=(abs(a[...,0]-20)<30)&(abs(a[...,1]-85)<30)&(abs(a[...,2]-85)<35)&(a[...,3]>200); ys,xs=np.where(m); x0,x1,y0,y1=np.percentile(xs,2),np.percentile(xs,98),np.percentile(ys,2),np.percentile(ys,98); z=int((x1-x0)*.72); ic=ic.resize((z,z),Image.LANCZOS); im.alpha_composite(ic,(int((x0+x1)/2-z/2),int((y0+y1)/2-z/2-10))); tmp=f'{I}t4_{os.getpid()}.png'; im.save(tmp); os.replace(tmp,I+'tablet4i.png'); sp('tablet4i',900)
    SP['no']=stamp('مرفوض'); SP['yes']=stamp('مقبول',(60,130,20),140)
    im,g=canvas(560,640); g.rounded_rectangle(sc(0,0,559,639),26*S2,fill=(255,252,240)); g.rounded_rectangle(sc(0,0,559,170),26*S2,fill=RED); g.rectangle(sc(0,120,559,170),fill=RED)
    for s,y,z,col in (('مطلوب موظف',86,78,WHITE),('ينادي الطلبات',262,70,INK),('صوته عالي',372,50,(110,104,92)),('سريع بالركض',446,50,(110,104,92)),('ما بيتعب',520,50,(110,104,92))): g.text(sc(280,y),s,font=font('b',z*S2),fill=col,anchor='mm',direction='rtl')
    SP['ad']=sticker(fin(im),border=6)
    for i,(k,nm) in enumerate((('t1','مغنّي أوبرا'),('t2','عدّاء ماراثون'),('t3','حمام زاجل'),('t4','؟؟؟'))):
        im,g=canvas(680,150); g.rounded_rectangle(sc(0,0,679,149),34*S2,fill=TEAL); g.ellipse(sc(556,19,668,131),fill=LIME); g.text(sc(612,72),str(i+1),font=font('b',80*S2),fill=INK,anchor='mm'); g.text(sc(300,74),nm,font=font('b',72*S2),fill=WHITE,anchor='mm',direction='rtl'); SP[k]=sticker(fin(im),border=7)
    for i,s in enumerate(('بيصرّخ','بيتعب','بيطلب إجازة')): SP['x%d'%i]=tag(s,72,CORAL,padx=44,pady=20)
    st,g=canvas(90,90); g.polygon([sc(45+40*math.sin(k*math.pi/5)*(1 if k%2==0 else .42),46-40*math.cos(k*math.pi/5)*(1 if k%2==0 else .42)) for k in range(10)],fill=(255,206,60)); SP['star']=sticker(fin(st),border=5)
    nt,g=canvas(90,120); g.ellipse(sc(4,78,48,112),fill=INK); g.rectangle(sc(40,8,48,96),fill=INK); g.polygon([sc(40,8),sc(86,28),sc(86,52),sc(48,32)],fill=INK); SP['note']=sticker(fin(nt),border=5)
c=dict(i=0,a1=A['a1']-.12,r1=A['r1']-.1,a2=A['a2']-.12,r2=A['r2']-.1,a3=A['a3']-.12,r3=A['r3']-.08,r3b=A['r3b']-.25,a4=A['a4']-.12,press=A['press']-.1,notif=A['notif']-.06,no=A['n1']-.1,ok=A['ok']-.1,cta=A['cta1']-.22)
def title(C,t,k,t0,a,b,wa,wb):
    draw(C,SP[k],540,430,s=max(.02,back(pr(t,b-.05,.34),1.8)),rot=-1.5,anchor='c') if t>b-.05 else None; words(C,t,wa,Y1-30,62)
def frame(t):
    C=BG['r'].copy()
    if t<c['a1']:
        person(C,t,('cross',1060),0.,300,1620,.92); draw(C,SP['ad'],790,870+(1-eo(pr(t,-.1,.35)))*-300,rot=3+1.2*math.sin(t*2),anchor='c',s=.92)
        words(C,t,[('أبو كرم',0),('بدّه',w('i1',.52)),('موظف',w('i1',.92))],Y1-20,70); hl(C,t,'ينادي الطلبات',A['i2'],Y2-8,size=116)
    elif t<c['r1']:
        x=540-(1-back(pr(t,c['a1'],.5),1.3))*900; person(C,t,('opera',1080),0,x,1640,.95,pop=False); title(C,t,'t1',0,0,A['a1b'],[('المتقدّم',A['a1']),('الأول',w('a1',4.12))],0)
    elif t<c['a2']:
        b=A['r1b']; q=1+.035*abs(math.sin(t*9)); waves(C,t,560,790,-20,RED,WALL,4,620)
        for i in range(5): u=(t*.9+i/5)%1; draw(C,SP['note'],620+u*430,760-300*u+60*math.sin(u*7+i),s=.9,rot=20*math.sin(t*4+i),a=min(1,3*(1-u)),anchor='c')
        for i,(n,x0) in enumerate((('c1',830),('c2',610),('c3',960))):
            u=max(0,t-b+.05-i*.1); 
            if t<b: person(C,t,(n,820),c['r1']+i*.05,x0,1700+i*25,.62,pop=False)
            else: run(C,t,(n,820),x0+u*u*1500+u*300,1700+i*25,.62,15)
        person(C,t,('opera',1080),0,290,1640,.9*q,pop=False,amp=3); words(C,t,[('صوته',A['r1']),('وصل',w('r1',7.24)),('لآخر الشارع',w('r1',7.6))],Y1-20,66)
        hl(C,t,'والزباين هربوا',b,Y2,size=108,col=CORAL); slam(C,t,'no',b+.95,540,1130); C=shake(C,t,b+.95)
    elif t<c['r2']:
        u=t-c['a2']; x=1300-(1300-560)*eo(pr(t,c['a2'],.9)); run(C,t,('runner',1000),x,1640,.95,14); title(C,t,'t2',0,0,A['a2b'],[('الثاني',A['a2'])],0)
    elif t<c['a3']:
        f=A['r2c']
        if t<f-.08:
            for n,x,k in (('c2',900,'r2'),('c1',165,'r2b')): person(C,t,(n,820),A[k]-.1 if n=='c1' else 0,x,1700,.78,pop=(n=='c1')) if (n=='c2' or t>A['r2b']-.1) else None
            x=1300-(1300-700)*eo(pr(t,c['r2'],.7)) if t<A['r2b']-.05 else 700-110*eo(pr(t,A['r2b']-.05,.5)); run(C,t,('runner',1000),x-60,1640,.82,16+4*pr(t,A['r2b'],1)); words(C,t,[('لحق',A['r2']),('أول زبون',w('r2',.48)),('وثاني زبون…',A['r2b'])],Y1,66)
        else:
            p=eo(pr(t,f-.08,.2)); ground(C,540,1650,640); draw(C,SP[('fallen',800)],540,1660-260*(1-p),s=1.12,rot=10*(1-p),sy=1-.12*math.sin(math.pi*pr(t,f+.1,.25))+.01*math.sin(t*5)); hl(C,t,'ووقع!',f,Y1+60,size=150,col=CORAL)
            for i in range(4): a=t*4+i*1.57; draw(C,SP['star'],540+240*math.cos(a),850+50*math.sin(a),s=.6,anchor='c')
            slam(C,t,'no',f+.62,540,1450); C=shake(C,t,f+.62)
    elif t<c['r3']:
        p=eo(pr(t,c['a3'],.55)); person(C,t,('pigeon',980),0,540,1640-900*(1-p),1.,pop=False,rot=8*math.sin(t*3)*(1-p)); title(C,t,'t3',0,0,A['a3b'],[('الثالث',A['a3'])],0)
    elif t<c['r3b']:
        C=BG['sky'].copy(); u=pr(t,c['r3'],1.25); x=700-560*u; y=1350-560*u-120*math.sin(u*3); draw(C,SP[('pigeon',980)],x,y,s=.95-.72*u,rot=-14+9*math.sin(t*24),sy=1+.05*math.sin(t*24),anchor='c'); words(C,t,[('أخد',A['r3']),('الطلب',w('r3',21.1))],Y1,74)
    elif t<c['a4']:
        q=eio(pr(t,c['r3b'],1.2)); person(C,t,'sad',c['r3b'],400,1640,.98); m=int(480+660*q); clock(C,t,m//60,m%60,840,900,.95,3*math.sin(t*9)*(1-q)); hl(C,t,'وما رجع',A['r3b'],Y1+60,size=138,col=CORAL); slam(C,t,'no',A['r3b']+1.05,620,1250); C=shake(C,t,A['r3b']+1.05)
    elif t<c['press']:
        z=1+.12*eio(pr(t,A['q4'],1.6)); 
        if t<A['q4']-.1: words(C,t,[('والرابع؟',A['a4'])],Y1+40,92)
        else: words(C,t,[('ما حكى',A['q4']),('ولا كلمة',w('q4',25.32))],Y1+40,76)
        person(C,t,('tablet4',900),c['a4'],540,1600,1.05*z,amp=0)
        for i in range(3): draw(C,text('.','b',220,INK)[0],640-i*100,500,a=pr(t,A['a4']+.5+i*.22,.1)*(1-pr(t,A['press']-.3,.15)),anchor='c')
    elif t<c['notif']:
        person(C,t,('tablet4i',900),0,540,1620,1.17,pop=False,amp=0); h=w('press',27.05); words(C,t,[('كبسة',A['press']),('وحدة',w('press',27.0))],Y1+40,84)
        popin(C,t,'ready',c['press']+.05,850,1500,s=1-.13*math.sin(math.pi*pr(t,h-.07,.22)),rot=-5); p=pr(t,h,.45)
        if 0<p<1: cv2.ellipse(C,(850,1500),(int(170+150*p),int(90+130*p)),-4,0,360,(120,170,20),int(2+9*(1-p)),cv2.LINE_AA)
    elif t<c['no']: notif(C,t,w('notif',28.0),c['notif'],[('ووصل',A['notif']),('إشعار',w('notif',27.96))],'على تليفون الزبون',w('notif',28.44))
    elif t<c['ok']:
        person(C,t,('tablet4i',900),c['no'],540,1690,.98,amp=0)
        for i,k in enumerate(('n1','n2','n3')):
            y=330+i*165; x=540; popin(C,t,'x%d'%i,A[k]-.03,x,y,rot=(-2,2,-1)[i],wob=.6); strike(C,x,y,(330,310,500)[i],eo(pr(t,A[k]+.45,.22)))
    elif t<c['cta']:
        person(C,t,('tablet4i',900),0,540,1690,1.02,pop=False,amp=0); h=A['hire']; hl(C,t,'مبروك!',A['ok'],Y1+20,size=140); words(C,t,[('إنت',h),('معيّن',w('hire',35.4))],Y2+75,80); slam(C,t,'yes',h+.3,540,1440,rot=-7); confetti(C,t,h+.3,540,1000); C=shake(C,t,h+.3,12)
    else: C=BG['d'].copy(); cta(C,t,c['cta'],('tablet4i',900),1960)
    return punch(C,t,c.values())
setup()
if __name__=='__main__': main(frame)
