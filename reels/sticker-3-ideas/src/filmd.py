"""«محلّك عند الدكتورة»"""
import os; os.environ['TL']='tld'
from kit3 import *
MINT=(206,236,224)
def setup():
    im=Image.new('RGB',(W,H),MINT); g=ImageDraw.Draw(im)
    for x in range(0,W,108): g.line((x,900,x,1480),fill=(186,222,208),width=4)
    for y in range(900,1480,96): g.line((0,y,W,y),fill=(186,222,208),width=4)
    g.rectangle((0,880,W,900),fill=(120,190,170)); g.rectangle((0,1480,W,H),fill=(168,206,196)); g.rectangle((0,1466,W,1486),fill=WHITE); BG['c']=bgim(im)
    for n,h in (('bsick',900),('bshout',900),('bhappy',900),('docear',1040),('docpaper',1080),('c1',820),('c2',820),('c3',820)): sp(n,h)
    im,g=canvas(190,190); g.rounded_rectangle(sc(0,0,189,189),44*S2,fill=WHITE); g.rounded_rectangle(sc(76,34,114,156),8*S2,fill=RED); g.rounded_rectangle(sc(34,76,156,114),8*S2,fill=RED); SP['plus']=sticker(fin(im),border=5)
    SP['doc?']=tag('افتح ثمّك… وقول آه',60,WHITE,tail='r'); SP['moh']=tag('يا محمااااد!',118,CORAL,padx=46,pady=22,tail='l'); SP['aa']=tag('آآآه',76,WHITE,tail='r')
    # pressure gauge face
    im,g=canvas(700,440); g.pieslice(sc(20,20,680,680),180,360,fill=WHITE)
    for a,b,col in ((180,235,(150,200,60)),(235,290,(250,206,90)),(290,360,RED)): g.arc(sc(56,56,644,644),a,b,fill=col,width=64*S2)
    g.text(sc(350,396),'ضغط الكاونتر',font=font('b',52*S2),fill=INK,anchor='mm',direction='rtl'); SP['gauge']=sticker(fin(im),border=8)
    SP['diag']=stamp('نداء مزمن',RED,150)
    im,g=canvas(820,900); g.rounded_rectangle(sc(0,0,819,899),30*S2,fill=(255,254,248)); g.rectangle(sc(0,150,819,156),fill=(120,190,170)); g.text(sc(410,80),'وصفة طبية',font=font('b',72*S2),fill=TEAL,anchor='mm',direction='rtl')
    SP['rx']=sticker(fin(im),border=8)
    im,g=canvas(560,190); g.rounded_rectangle(sc(0,0,559,189),95*S2,fill=TEAL); m,gg=canvas(560,190); gg.rounded_rectangle(sc(0,0,559,189),95*S2,fill=LIME); m=np.array(m); m[:,:280*S2]=0; im.alpha_composite(Image.fromarray(m)); g=ImageDraw.Draw(im); g.rounded_rectangle(sc(70,28,490,50),11*S2,fill=(255,255,255,120)); im=fin(im); ic=Image.open('/mnt/project-files/brand/icon.png').convert('RGBA'); ic=ic.crop(ic.getbbox()).resize((130,130),Image.LANCZOS); im.alpha_composite(ic,(90,32)); ImageDraw.Draw(im).text((405,96),'جاهز',font=font('b',84),fill=INK,anchor='mm',direction='rtl'); SP['pill']=sticker(im,border=9)
c=dict(s=0,doc=A['doc']-.1,op=A['said']-.1,moh=A['he']-.1,ex=A['exam']-.12,pr=A['press_']-.12,lv=A['leave']-.1,di=A['diag']-.12,cu=A['cure']-.12,nt=A['notif']-.06,rs=A['rest']-.1,cta=A['cta1']-.22)
def frame(t):
    C=BG['c'].copy()
    if t<c['doc']: person(C,t,('bsick',900),0,540+4*math.sin(t*38),1640,1.18,amp=4,pop=False); words(C,t,[('محلّك',0)],Y1+10,80); hl(C,t,'تعبان',.42,Y2+30,size=150,col=CORAL)
    elif t<c['op']:
        q=eo(pr(t,c['doc'],.5)); draw(C,SP['plus'],540,620,s=back(pr(t,c['doc'],.35)),anchor='c'); person(C,t,('bsick',900),0,540-250*q+3*math.sin(t*38),1640,1.18-.32*q,amp=4,pop=False); person(C,t,('docear',1040),0,1400-600*q,1650,.98,pop=False); words(C,t,[('أخدناه',A['doc'])],Y1,72); hl(C,t,'عالدكتورة',w('doc',1.63),Y2,size=124)
    elif t<c['moh']:
        person(C,t,('bsick' if t<w('open',4.8) else 'bshout',900),w('open',4.8) if t>=w('open',4.8) else 0,290,1640,.86,amp=4,pop=t>=w('open',4.8)); person(C,t,('docear',1040),0,800,1650,.98,pop=False); popin(C,t,'doc?',A['open']-.05,560,480,rot=-2); popin(C,t,'aa',w('open',4.8),260,790,rot=-6,s=.9); words(C,t,[('قالتله:',A['said'])],Y1-10,66)
    elif t<c['ex']:
        m=A['moh']; q=eo(pr(t,m,.25)); on=t>=m-.05; person(C,t,('bshout',900),0,330,1660,.95+.25*q,pop=False,amp=3)
        if on: waves(C,t,420,1180,-20,RED,MINT,4,700)
        draw(C,SP[('docear',1040)],800+260*q*(1-.3*pr(t,m+1,.4)),1650-70*math.sin(math.pi*pr(t,m,.5)),s=.92,rot=24*q); 
        if not on: words(C,t,[('قال:',A['he'])],Y1+20,84)
        else: draw(C,SP['moh'],540+7*math.sin(t*60),440+5*math.cos(t*53),s=.5+.6*back(pr(t,m-.05,.35),2)+.08*pr(t,m,1.3),rot=-5,anchor='c'); C=shake(C,t,m,22,1.2)
    elif t<c['pr']: person(C,t,('bsick',900),0,330,1640,.92,amp=4,pop=False); person(C,t,('docear',1040),c['ex'],800,1650,.98); words(C,t,[('فحصته…',A['exam'])],Y1,72); hl(C,t,'الصوت مبحوح',A['voice'],Y2,size=120,col=CORAL)
    elif t<c['lv']:
        person(C,t,('bsick',900),0,540+5*math.sin(t*44),1760,.78,amp=4,pop=False); q=eo(pr(t,A['press_'],1.1)); gs=back(pr(t,c['pr'],.35),1.4); draw(C,SP['gauge'],540,840,s=gs,anchor='c'); a=math.radians(180+168*q+3*math.sin(t*50)*q); gy=int(840+115*gs)
        if gs>.05: cv2.line(C,(540,gy),(int(540+240*gs*math.cos(a)),int(gy+240*gs*math.sin(a))),INK,max(1,int(16*gs)),cv2.LINE_AA); cv2.circle(C,(540,gy),max(1,int(26*gs)),INK,-1,cv2.LINE_AA)
        words(C,t,[('الضغط',A['press_']),('عالي',w('press_',11.66))],Y1,72); hl(C,t,'على الكاونتر',w('press_',12.04),Y2,size=116,col=CORAL)
    elif t<c['di']:
        person(C,t,('bsick',900),0,300,1640,.98,amp=4,pop=False); tl_=c['lv']
        for i,n in enumerate(('c2','c1')):
            u=t-tl_-i*.5
            if u>0: run(C,t,(n,820),430+u*560,1730+i*30,.66*min(1,.5+u*1.4),11,flip=(n=='c2'))
        words(C,t,[('والزباين بتطلع',A['leave'])],Y1,70); hl(C,t,'وما بترجع',A['back'],Y2,size=128,col=CORAL)
    elif t<c['cu']:
        person(C,t,('docpaper',1080),c['di'],540,1690,1.); words(C,t,[('التشخيص',A['diag'])],Y1,80); slam(C,t,'diag',A['chr']+.06,540,1330,rot=-8); C=shake(C,t,A['chr']+.06,18)
    elif t<c['nt']:
        p=back(pr(t,c['cu'],.4),1.3); draw(C,SP['rx'],540,1020+(1-p)*900,rot=-2+.5*math.sin(t*1.7),anchor='c'); r=A['rn']; popin(C,t,'pill',r-.03,540,960,s=1.1*(1-.1*math.sin(math.pi*pr(t,w('btn',19.8),.25))),rot=-5); words(C,t,[('والعلاج؟',A['cure'])],Y1,76); hl(C,t,'رنّة',r,Y2-10,size=130)
        words(C,t,[('كبسة',A['btn']),('وحدة',w('btn',19.76))],1150,72); words(C,t,[('مع كل طلب',w('btn',20.28))],1250,72)
    elif t<c['rs']: notif(C,t,w('notif',22.36),c['nt'],[('الزبون',A['notif']),('بيوصله',w('notif',21.88)),('إشعار',w('notif',22.36))],'على تليفونه',w('notif',22.76))
    elif t<c['cta']:
        k=eo(pr(t,c['rs'],.3)); C=cv2.addWeighted(rays(t,(226,246,140),(243,248,205)),k,C,1-k,0); person(C,t,('bhappy',900),c['rs'],540,1640-26*abs(math.sin(t*6)),1.22); words(C,t,[('ومحلّك',A['rest'])],Y1,76); hl(C,t,'بيرتاح!',w('rest',24.22),Y2+5,size=140)
        for i in range(6): popin(C,t,('hl','hc')[i%2],w('rest',24.22)+i*.08,[150,930,110,970,230,860][i],[720,700,980,960,560,540][i]-50*pr(t,A['rest'],1.5),rot=(i%3-1)*12)
    else: C=BG['d'].copy(); cta(C,t,c['cta'],('bhappy',900),1850,[('وسلامة',A['cta2']),('محلّك!',w('cta2',27.56))],.8)
    return punch(C,t,c.values())
setup()
if __name__=='__main__': main(frame)
