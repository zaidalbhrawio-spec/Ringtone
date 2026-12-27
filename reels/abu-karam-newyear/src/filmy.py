"""«قرارات أبو كرم لـ2027»: New Year sticker reel from existing art only."""
import os; os.environ['TL']='tly'
from kit3 import *
import kit3b
from tly import fr
NIGHT=(24,30,66); GOLD=(250,206,90); COLS=(LIME,CORAL,GOLD,ICE)
def hat(n,h,cx,rot):
    """party hat glued to a pose; cx = head top as a fraction of the width"""
    im=Image.open(I+n+'.png').convert('RGBA'); im=im.crop(im.getbbox()); k=h/im.height; im=im.resize((round(im.width*k),h),Image.LANCZOS); S=4; w_,h_=230,250
    m=Image.new('L',(w_*S,h_*S),0); ImageDraw.Draw(m).polygon([(w_*S//2,34*S),(18*S,236*S),(w_*S-18*S,236*S)],fill=255); ImageDraw.Draw(m).ellipse((18*S,220*S,(w_-18)*S,249*S),fill=255)
    st=Image.new('RGBA',m.size,LIME+(255,)); g=ImageDraw.Draw(st)
    for i in range(-2,6): y=i*62*S; g.polygon([(0,y+60*S),(w_*S,y),(w_*S,y+28*S),(0,y+88*S)],fill=(255,120,110,255) if i%2 else TEAL+(255,))
    c=Image.new('RGBA',m.size,(0,0,0,0)); c.paste(st,(0,0),m); g=ImageDraw.Draw(c); r=32*S; g.ellipse((w_*S//2-r,4*S,w_*S//2+r,4*S+2*r),fill=GOLD)
    c=c.resize((w_,h_),Image.LANCZOS).rotate(rot,Image.BICUBIC,expand=True); up=190; px=170; o=Image.new('RGBA',(im.width+2*px,h+up),(0,0,0,0)); o.alpha_composite(im,(px,up)); o.alpha_composite(c,(int(px+im.width*cx-c.width/2),up+44-c.height+10))
    b=o.getbbox(); return sticker(o.crop((min(b[0],o.width-b[2]),b[1],o.width-min(b[0],o.width-b[2]),h+up)))
def balloon(s,col):
    im=Image.new('RGBA',(480,640),(0,0,0,0)); g=ImageDraw.Draw(im); f=font('b',500); d=tuple(int(v*.72) for v in col)
    g.text((246,328),s,font=f,fill=d,anchor='mm',stroke_width=34,stroke_fill=d); g.text((236,314),s,font=f,fill=col,anchor='mm',stroke_width=30,stroke_fill=col); g.text((224,300),s,font=f,fill=tuple(int(v+(255-v)*.45) for v in col),anchor='mm',stroke_width=4)
    return sticker(im.resize((240,320),Image.LANCZOS),border=7)
def setup():
    y=np.linspace(0,1,H)[:,None,None]; a=np.array(NIGHT)*(1-y)+np.array((58,44,96))*y; im=Image.fromarray(np.broadcast_to(a,(H,W,3)).astype('uint8').copy()); g=ImageDraw.Draw(im); r=np.random.default_rng(4)
    for _ in range(90): x,yy_=r.uniform(0,W),r.uniform(0,1250); q=r.uniform(1.5,4); g.ellipse((x-q,yy_-q,x+q,yy_+q),fill=(150,156,200))
    for i in range(14):   # skyline
        x=i*84-20; h=int(r.uniform(150,380)); g.rectangle((x,1500-h,x+78,1500),fill=(34,34,74))
        for a_ in range(2):
            for b_ in range(h//54):
                if r.random()<.45: g.rectangle((x+14+a_*30,1500-h+18+b_*54,x+28+a_*30,1500-h+40+b_*54),fill=(214,180,96))
    g.rectangle((0,1500,W,H),fill=(44,32,70)); g.rectangle((0,1494,W,1506),fill=(120,98,160)); BG['n']=np.array(im)
    im=Image.new('RGB',(W,H),(250,226,196)); g=ImageDraw.Draw(im); g.rectangle((0,1500,W,H),fill=(168,112,92)); g.rectangle((0,1488,W,1506),fill=WHITE); BG['m']=bgim(im)
    for n,cx,rot in (('stand',.45,6),('sip',.46,5),('cross',.52,3),('present',.33,14),('shout',.47,8),('run',.3,8)): SP['h_'+n]=hat(n,1040,cx,rot)
    sp('c3',820)
    for i,s in enumerate('2027'): SP['b%d'%i]=balloon(s,(GOLD,CORAL,ICE,LIME)[i])
    for i,col in enumerate(COLS): p=Image.new('RGBA',(34,18),col+(255,)); SP['p%d'%i]=pm(p)
    im,g=canvas(640,760); g.rounded_rectangle(sc(0,0,639,759),30*S2,fill=(255,254,248)); g.rounded_rectangle(sc(0,0,639,150),30*S2,fill=TEAL); g.rectangle(sc(0,110,639,150),fill=TEAL); g.text(sc(320,76),'قرارات 2027',font=font('b',70*S2),fill=LIME,anchor='mm',direction='rtl')
    for y in (330,510,690): g.line(sc(40,y,600,y),fill=(222,226,214),width=5)
    SP['list']=sticker(fin(im),border=8)
    im,g=canvas(420,430); g.rounded_rectangle(sc(0,0,419,429),36*S2,fill=WHITE); g.rounded_rectangle(sc(0,0,419,130),36*S2,fill=RED); g.rectangle(sc(0,90,419,130),fill=RED); g.text(sc(210,64),'كانون الثاني',font=font('b',56*S2),fill=WHITE,anchor='mm',direction='rtl'); g.text(sc(210,280),'2',font=font('b',230*S2),fill=INK,anchor='mm'); SP['cal']=sticker(fin(im),border=8)
    SP['moh']=tag('يا محمااااد!',104,CORAL,padx=42,pady=20,tail='r'); SP['fail']=stamp('طاروا القرارات',RED,96)
LX=690; LY=1010; ROWS=(('أشرب قهوتي سخنة','r1'),('أبطّل أركض','r2'),('ما أصرّخ ولا اسم','r3'))
def bulbs(C,t):
    for row,(y0,sag) in enumerate(((60,70),(150,90))):
        P=[(x,int(y0+sag*math.sin(math.pi*((x%540)/540)))) for x in range(0,W+1,18)]; cv2.polylines(C,[np.int32(P)],False,(92,88,130),4,cv2.LINE_AA)
        for i,(x,y) in enumerate(P[2::5]):
            col=COLS[(i+row)%4]; on=.55+.45*math.sin(t*4+i*1.9+row); cv2.circle(C,(x,y+18),24,tuple(int(NIGHT[j]+(col[j]-NIGHT[j])*.3*on) for j in range(3)),-1,cv2.LINE_AA); cv2.circle(C,(x,y+18),13,tuple(int(v*(.55+.45*on)) for v in col),-1,cv2.LINE_AA)
def firework(C,t,t0,x,y,col,R=210):
    u=(t-t0)/1.1
    if 0<u<1:
        r=R*eo(u); k=1-u
        for i in range(16):
            a=i*math.pi/8; c2=tuple(int(NIGHT[j]+(col[j]-NIGHT[j])*k) for j in range(3)); cv2.line(C,(int(x+math.cos(a)*r*.6),int(y+math.sin(a)*r*.6+40*u*u)),(int(x+math.cos(a)*r),int(y+math.sin(a)*r+60*u*u)),c2,7,cv2.LINE_AA)
def rain(C,t,n=34):
    for i in range(n): y=(i*211+t*(170+i*37%150))%2050-60; draw(C,SP['p%d'%(i%4)],(i*137.5)%W+26*math.sin(t*1.7+i),y,rot=t*(90+i*13%120)+i*50,sy=.3+.7*abs(math.sin(t*3+i)),anchor='c')
def night(t,fw=True):
    C=BG['n'].copy()
    if fw:
        k=int(t/.7)
        for q in (k-1,k): firework(C,t,q*.7,[180,860,520,930,120][q%5],[620,560,700,840,900][q%5],COLS[q%4])
    bulbs(C,t); return C
def digits(C,t,t0,y,s=1.):
    for i in range(4): popin(C,t,'b%d'%i,t0+i*.09,540+(i-1.5)*215*s,y+(18 if i%2 else -10)+10*math.sin(t*2+i),s=s,rot=(-6,4,-3,7)[i])
def lst(C,t,t0,cross=None,dx=0):
    p=back(pr(t,t0,.4),1.3); draw(C,SP['list'],LX+dx,LY+(1-p)*900,rot=1.5,anchor='c')
    if p<.9: return
    for i,(s,k) in enumerate(ROWS):
        y=LY-380+(255,435,615)[i]
        if t>AT[k]:
            tx,l,_=text(s,'b',58,INK); a=eo(pr(t,AT[k],.25)); draw(C,tx,LX+dx+250-l/2-62,y+6*(1-a),a=a,rot=1.5,anchor='c'); cv2.rectangle(C,(LX+dx+222,y-24),(LX+dx+270,y+24),TEAL,6,cv2.LINE_AA)
        if cross: strike(C,LX+dx-20,y-4,470,eo(pr(t,cross+i*.14,.16)))
c=dict(s=0,l=A['r1']-.42,d2=A['day2']-.15,m=A['moh']-.1,one=A['one']-.12,rn=A['rn']-.08,nt=A['notif']-.06,hot=A['hot']-.1,wi=A['wish']-.12,cta=A['cta1']-.22)
def frame(t):
    if t<c['l']:
        C=night(t); digits(C,t,0,665,.92); person(C,t,'h_stand',0,540,1790,.8,pop=False); rain(C,t); words(C,t,[('كل',0),('راس',.35),('سنة…',.58)] if t<A['i2']-.05 else [('أبو كرم',A['i2']),('بيكتب',w('i2',1.74))],330,74,CREAM); hl(C,t,'نفس القرارات',w('i2',2.22),462,size=104)
    elif t<c['d2']:
        C=night(t); r=max([k for k in ('r1','r2','r3') if t>=AT[k]-.08] or ['r0']); pose={'r0':'h_cross','r1':'h_sip','r2':'run','r3':'h_present'}[r]; t0=c['l'] if r=='r0' else AT[r]-.08
        if pose=='run': run(C,t,'h_run',235,1690,.62)
        else: person(C,t,pose,t0,225,1690,.62)
        lst(C,t,c['l']); rain(C,t,20); words(C,t,[('كتب',c['l']),('أبو كرم',c['l']+.2)],330,70,CREAM); hl(C,t,'3 قرارات',c['l']+.45,462,size=112)
    elif t<c['m']:
        C=BG['m'].copy(); popin(C,t,'cal',c['d2'],540,880,s=1.35,rot=-4); words(C,t,[('وبثاني يوم',AT['day2'])],330,74); hl(C,t,'بالسنة…',fr('day2',.55),462,size=118,col=CORAL)
    elif t<c['one']:
        C=BG['m'].copy(); m=A['moh']; person(C,t,'h_shout',c['m'],250,1720,.8,amp=3); lst(C,t,0,m+.55,8); popin(C,t,'moh',m,590,470,rot=-4,s=1.02); waves(C,t,140,1000,180,(230,110,90),(250,226,196),mx=240); slam(C,t,'fail',m+1.12,690,1180,rot=-9); C=shake(C,t,m,18,.9); C=shake(C,t,m+1.12,16)
    elif t<c['rn']:
        C=night(t,False); person(C,t,'h_cross',c['one'],540,1770,.9); words(C,t,[('السنة',AT['one'])],330,76,CREAM); hl(C,t,'قرار واحد بس',fr('one',.35),470,size=124)
    elif t<A['press']-.1:
        C=night(t); draw(C,SP['icon'],540,900,s=1.5*back(pr(t,A['rn']-.03,.35),1.8),rot=3*math.sin(t*2),anchor='c'); confetti(C,t,A['rn'],540,900); hl(C,t,'رنّة',A['rn'],400,size=170)
    elif t<c['nt']:
        C=night(t,False); g=w('press',27.05); draw(C,SP['ready'],540,960,s=1.35*(1-.13*math.sin(math.pi*pr(t,g,.25)))*back(pr(t,A['press']-.1,.3)),anchor='c'); words(C,t,[('كبسة',A['press']),('وحدة',w('press',27.0))],400,92,CREAM)
    elif t<c['hot']:
        C=night(t); notif(C,t,w('notif',27.97),c['nt'],[('ووصل',A['notif']),('إشعار',w('notif',27.97))],'على تليفون الزبون',w('notif',28.5),ink=CREAM)
    elif t<c['wi']:
        C=night(t); person(C,t,'h_sip',c['hot'],540,1770,.9); words(C,t,[('وقهوتك',AT['hot'])],330,76,CREAM); hl(C,t,'بتضلّ سخنة',fr('hot',.45),470,size=124)
    elif t<c['cta']:
        C=night(t); digits(C,t,c['wi'],700,.92); confetti(C,t,AT['wish']+.3,540,900); person(C,t,'h_present',c['wi'],540,1800-20*abs(math.sin(t*5)),.82); rain(C,t,46); words(C,t,[('كل سنة',AT['wish'])],330,76,CREAM); hl(C,t,'وصوتك بخير!',fr('wish',.4),465,size=122)
    else: C=BG['d'].copy(); rain(C,t,22); cta(C,t,c['cta'],'h_present',1850,s=.68)
    if t<c['cta']: kit3b.HLH=1.42
    return punch(C,t,c.values())
setup()
if __name__=='__main__': main(frame)
