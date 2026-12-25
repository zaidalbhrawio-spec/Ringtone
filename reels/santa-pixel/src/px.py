import math,random,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageChops
W,H=270,480
TEAL=(0,70,70);LIME=(214,255,0);GREY=(42,107,107);LIGHT=(245,247,246);INK=(12,18,30)
RED=(222,52,56);RED2=(160,28,44);SKIN=(244,186,146);SKIN2=(214,146,110);WHITE=(250,250,246);SNOW2=(196,214,232)
GOLD=(250,196,70);GOLD2=(196,134,40);BR=(156,98,58);BR2=(108,64,42);BR3=(196,140,92)
F=lambda s,w='Bold':ImageFont.truetype(f'/tmp/f/Tajawal-{w}.ttf',s)
BAY=np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])/16
def grad(stops,w=W,h=H,n=9):
    "banded + ordered dither vertical gradient"
    y=np.linspace(0,1,h)[:,None]*n
    y=np.minimum(np.floor(y+np.tile(BAY,(h//4+1,w//4+1))[:h,:w]),n)/n
    ps=[s[0] for s in stops];out=np.zeros((h,w,3),np.uint8)
    for c in range(3): out[...,c]=np.interp(y,ps,[s[1][c] for s in stops])
    return Image.fromarray(out)
def spr(w,h): 
    im=Image.new('RGBA',(w,h),(0,0,0,0));d=ImageDraw.Draw(im);d.fontmode='1';return im,d
def outline(im,c=INK):
    a=im.getchannel('A').point(lambda v:255 if v else 0)
    big=Image.new('L',im.size,0)
    for dx,dy in((1,0),(-1,0),(0,1),(0,-1)): big=ImageChops.lighter(big,a.transform(a.size,Image.AFFINE,(1,0,-dx,0,1,-dy)))
    o=Image.new('RGBA',im.size,c+(0,));o.putalpha(big);o.alpha_composite(im);return o
def put(im,s,x,y): 
    im.paste(s,(int(round(x)),int(round(y))),s)
def text(d,xy,t,s,c,anchor='mm',o=None):
    f=F(s);x,y=xy
    if o:
        for dx in(-1,0,1):
            for dy in(-1,0,1): d.text((x+dx,y+dy),t,font=f,fill=o,anchor=anchor,direction='rtl',language='ar')
    d.text((x,y),t,font=f,fill=c,anchor=anchor,direction='rtl',language='ar')
_icon=Image.open('/mnt/project-files/brand/icon.png').convert('RGBA')
def icon(n):
    im=_icon.resize((n,n),Image.BOX);a=np.array(im);a[...,3]=np.where(a[...,3]>110,255,0);return Image.fromarray(a)
def E(d,cx,cy,rx,ry,c): d.ellipse((cx-rx,cy-ry,cx+rx,cy+ry),fill=c)

# ---------- reindeer / sleigh (side, facing right)
def deer(ph,red=False,stand=False):
    im,d=spr(56,52)
    sw=[(-6,5),(-2,8),(5,6),(2,2)][ph%4]
    if stand: sw=(0,0)
    def leg(x,off,c):
        kx=x+off//2;d.line((x,32,kx,39),fill=c,width=4);d.line((kx,39,x+off,46),fill=c,width=3);d.rectangle((x+off-1,46,x+off+2,48),fill=INK)
    leg(14,sw[1],BR2);leg(32,-sw[1]+(0 if stand else 4),BR2)
    E(d,23,27,14,8,BR);d.polygon([(30,24),(37,11),(43,14),(36,32)],fill=BR)
    d.ellipse((12,28,33,35),fill=BR3);d.rectangle((13,26,32,29),fill=BR)
    leg(17,sw[0],BR);leg(34,-sw[0],BR)
    E(d,42,13,6,5,BR);d.rounded_rectangle((44,12,51,18),2,fill=BR3)
    d.rectangle((50,11,53,14),fill=RED if red else INK)
    d.rectangle((43,11,44,13),fill=INK);d.point((44,11),fill=WHITE)
    d.polygon([(36,9),(33,5),(39,8)],fill=BR3)
    for a in((40,9,37,1),(38,4,34,1),(43,8,45,1),(44,4,48,2)): d.line(a,fill=(232,206,160),width=2)
    E(d,8,22,3,3,WHITE)
    d.line((31,20,38,26),fill=LIME,width=2);d.line((22,19,22,34),fill=RED,width=2);d.rectangle((35,24,37,26),fill=GOLD)
    return outline(im)
def sleigh(ph,santa=True,wave=False):
    im,d=spr(84,70)
    # sack + gifts
    E(d,17,30,13,15,(120,82,54));E(d,13,27,8,10,(146,104,70))
    d.rectangle((20,10,30,20),fill=LIME);d.rectangle((24,10,26,20),fill=TEAL);d.rectangle((8,9,17,18),fill=GREY);d.rectangle((12,9,13,18),fill=GOLD)
    if santa:
        E(d,42,38,12,13,RED);d.rectangle((31,40,54,43),fill=INK);d.rectangle((44,40,48,43),fill=GOLD)
        ay=20 if wave and ph%2 else 26
        E(d,44,20,8,8,SKIN)
        d.polygon([(36,14),(51,14),(47,5),(38,3),(30,8),(28,13),(33,11)],fill=RED);E(d,28,14,3,3,WHITE)
        d.rounded_rectangle((34,12,53,16),2,fill=WHITE)
        E(d,45,28,8,8,WHITE);E(d,40,25,5,6,WHITE);d.rectangle((48,19,49,21),fill=INK);d.rectangle((52,20,54,22),fill=(230,120,100))
        d.line((46,34,56,31 if not wave else ay),fill=RED,width=6);E(d,59,30 if not wave else ay-2,3,3,INK if not wave else WHITE)
    d.polygon([(2,24),(9,24),(14,38),(50,40),(58,32),(68,30),(66,46),(58,54),(14,54),(5,44)],fill=RED)
    d.polygon([(5,44),(14,54),(58,54),(66,46),(62,46),(56,49),(16,49),(8,42)],fill=RED2)
    d.line([(2,24),(9,24),(14,38),(50,40),(58,32),(68,30)],fill=GOLD,width=2)
    d.rectangle((24,43,34,47),fill=GOLD);d.rectangle((26,44,32,46),fill=RED)
    d.line((18,54,18,61),fill=GOLD2,width=2);d.line((52,54,52,61),fill=GOLD2,width=2)
    d.line([(4,62),(66,62),(74,58),(76,51),(72,48)],fill=GOLD,width=3)
    return outline(im)

# ---------- people
def santa_front(mouth=0,blink=False,arms='gift',look=0):
    im,d=spr(150,170);cx=75
    # body
    d.rounded_rectangle((28,88,122,170),26,fill=RED);d.rounded_rectangle((28,130,122,170),8,fill=RED2);d.rounded_rectangle((32,88,118,140),22,fill=RED)
    d.rectangle((70,95,80,170),fill=WHITE);d.rectangle((28,140,122,150),fill=INK);d.rectangle((66,137,84,153),fill=GOLD);d.rectangle((71,142,79,148),fill=INK)
    # head
    E(d,cx,58,27,26,SKIN);E(d,48,62,4,6,SKIN2);E(d,102,62,4,6,SKIN2)
    # beard
    for x,y,r in((52,72,12),(98,72,12),(58,88,15),(92,88,15),(75,97,17),(75,84,20)): E(d,x,y,r,r,WHITE)
    for x,y in((60,98),(75,106),(88,99)): d.arc((x-7,y-6,x+7,y+4),20,160,fill=SNOW2,width=2)
    if mouth: E(d,75,83,7,3+mouth,(120,30,40));d.rectangle((71,83+mouth,79,84+mouth),fill=(230,110,110))
    E(d,64,76,12,6,WHITE);E(d,86,76,12,6,WHITE);d.line((54,79,74,79),fill=SNOW2);d.line((76,79,96,79),fill=SNOW2)
    E(d,75,68,6,5,(236,120,100));d.rectangle((72,65,74,66),fill=(255,190,170))
    E(d,56,67,5,3,(250,150,130));E(d,94,67,5,3,(250,150,130))
    for x in(63,87):
        if blink: d.line((x-4,58,x+4,58),fill=INK,width=2)
        else: d.rectangle((x-3+look,53,x+2+look,61),fill=INK);d.rectangle((x-2+look,54,x-1+look,56),fill=WHITE)
        d.rounded_rectangle((x-7,46,x+7,49),1,fill=WHITE)
    # hat
    d.polygon([(46,40),(104,40),(98,18),(80,4),(58,6),(36,18),(24,36),(28,42),(44,30)],fill=RED);d.polygon([(98,18),(104,40),(92,40),(86,16)],fill=RED2)
    d.line((58,10,46,28),fill=RED2,width=2);E(d,24,42,8,8,WHITE);E(d,26,45,5,4,SNOW2);d.rounded_rectangle((42,35,108,48),6,fill=WHITE);d.line((50,46,100,46),fill=SNOW2)
    if arms=='gift':
        for s in(0,1):
            x=(30,120)[s];E(d,x,104,10,10,RED2);E(d,x+(-6,6)[s],136,9,9,RED);d.line((x,104,x+(-6,6)[s],134),fill=RED2,width=20);d.line((x+(-6,6)[s],134,(44,106)[s],150),fill=RED,width=18)
            E(d,(46,104)[s],150,9,8,WHITE);E(d,(52,98)[s],152,8,7,INK)
    if arms=='up':
        for s in(0,1):
            x=(32,118)[s];ex=(12,138)[s];d.line((x,108,ex,84),fill=RED,width=18);E(d,ex,78,9,5,WHITE);E(d,ex,69,8,8,INK)
    if arms=='rest':
        for x in(30,120): E(d,x,104,10,10,RED2)
        for x in(24,126): E(d,x,142,9,9,RED)
        d.line((30,104,24,140),fill=RED2,width=20);d.line((24,140,46,152),fill=RED,width=18);E(d,48,152,8,8,INK)
        d.line((120,104,126,140),fill=RED2,width=20);d.line((126,140,106,150),fill=RED,width=18);E(d,103,149,8,8,INK)
    return outline(im)
def person(shirt,hair,skin=SKIN,mouth=0,arms='down',beard=False,apron=False,brow=0,hijab=None,happy=False,blink=False,tired=False):
    im,d=spr(110,130);cx=55;dk=tuple(int(v*.72) for v in shirt)
    d.rounded_rectangle((24,72,86,130),14,fill=shirt)
    if apron: d.rectangle((36,84,74,130),fill=TEAL);d.line((38,72,38,86),fill=TEAL,width=4);d.line((72,72,72,86),fill=TEAL,width=4);put(im,icon(16),47,94)
    d.rectangle((47,60,63,76),fill=tuple(int(v*.85) for v in skin))
    if hijab: E(d,cx,44,25,27,hijab);d.rounded_rectangle((36,56,74,82),10,fill=hijab)
    E(d,cx,44,20,21,skin)
    if not hijab:
        E(d,34,46,3,5,skin);E(d,76,46,3,5,skin)
        d.pieslice((33,18,77,62),180,360,fill=hair);d.rectangle((33,38,37,44),fill=hair);d.rectangle((73,38,77,44),fill=hair)
        E(d,48,22,11,6,hair);E(d,62,21,12,6,hair)
    if beard: d.pieslice((35,30,75,68),10,170,fill=hair);d.rectangle((35,46,38,54),fill=hair);d.rectangle((72,46,75,54),fill=hair);d.rounded_rectangle((44,51,66,56),2,fill=hair)
    for x in(47,63):
        if blink or happy: d.arc((x-4,41,x+4,49),180,360,fill=INK,width=2)
        else: d.rectangle((x-2,41,x+2,47),fill=INK);d.rectangle((x-1,42,x,43),fill=WHITE)
        d.line((x-4,36-(brow if x<55 else -brow)*0,x+4,36),fill=hair if not hijab else BR2,width=2)
        if tired: d.line((x-3,50,x+3,50),fill=SKIN2)
    d.rectangle((54,48,57,51),fill=tuple(int(v*.85) for v in skin))
    if mouth: E(d,55,58,6,2+mouth,(110,24,36));d.rectangle((51,56-mouth+1,59,57-mouth+1),fill=WHITE)
    elif happy: d.chord((47,50,63,62),0,180,fill=(110,24,36));d.rectangle((50,56,60,57),fill=WHITE)
    else: d.line((50,57,60,57),fill=(110,50,40),width=2)
    if arms=='shout':
        d.line((28,82,20,100),fill=dk,width=12);d.line((20,100,34,74),fill=shirt,width=11);E(d,37,64,6,7,skin)
        d.line((82,82,90,100),fill=dk,width=12);d.line((90,100,76,74),fill=shirt,width=11);E(d,73,64,6,7,skin)
    elif arms=='up':
        d.line((28,84,12,62),fill=shirt,width=12);E(d,9,55,6,7,skin);d.line((82,84,98,62),fill=shirt,width=12);E(d,101,55,6,7,skin)
    elif arms=='table':
        d.line((28,84,22,112),fill=dk,width=12);d.line((22,112,40,122),fill=shirt,width=11);E(d,44,122,6,6,skin)
        d.line((82,84,88,112),fill=dk,width=12);d.line((88,112,72,120),fill=shirt,width=11);E(d,69,119,6,6,skin)
    else:
        d.line((28,84,22,124),fill=dk,width=12);d.line((82,84,88,124),fill=dk,width=12)
    return outline(im)
def back(shirt,hair,hijab=False):
    im,d=spr(80,130);dk=tuple(int(v*.75) for v in shirt)
    d.rounded_rectangle((6,58,74,130),18,fill=shirt);d.line((40,66,40,130),fill=dk);d.rectangle((6,90,10,130),fill=dk);d.rectangle((70,90,74,130),fill=dk)
    d.rectangle((31,46,49,62),fill=SKIN2);E(d,40,30,23,25,hair)
    if hijab: d.polygon([(18,36),(62,36),(70,72),(40,84),(10,72)],fill=hair)
    else: E(d,17,34,3,5,SKIN);E(d,63,34,3,5,SKIN);d.arc((24,10,50,36),190,270,fill=tuple(min(255,v+30) for v in hair),width=2)
    return outline(im)

# ---------- props
random.seed(4)
_q=[[random.random()<.5 for _ in range(17)] for _ in range(17)]
def qr(p=2):
    n=17;im,d=spr(n*p+4,n*p+4);d.rectangle((0,0,n*p+3,n*p+3),fill=WHITE)
    def m(x,y,c): d.rectangle((2+x*p,2+y*p,1+x*p+p,1+y*p+p),fill=c)
    for y in range(n):
        for x in range(n):
            if _q[y][x]: m(x,y,INK)
    for ox,oy in((0,0),(n-5,0),(0,n-5)):
        for y in range(-1,6):
            for x in range(-1,6):
                if 0<=ox+x<n and 0<=oy+y<n: m(ox+x,oy+y,INK if (0<=x<5 and 0<=y<5 and (x in(0,4) or y in(0,4) or (x==2 and y==2))) else WHITE)
    return im
def stand(p=2):
    q=qr(p);w=q.width+12;im,d=spr(w+8,q.height+38);d.rounded_rectangle((4,0,w+3,q.height+30),4,fill=TEAL);d.rectangle((6,2,7,q.height+27),fill=GREY)
    put(im,q,10,6);put(im,icon(16),4+w//2-8,q.height+10);d.rounded_rectangle((0,q.height+29,w+7,q.height+36),2,fill=GREY);return outline(im)
def cup(steam=0,lid=False):
    im,d=spr(30,44)
    for i in range(3):
        for y in range(12): d.point((9+i*5+round(math.sin((y+steam*2+i*3)/2.2)*1.5),2+y),fill=(230,236,240))
    d.rounded_rectangle((21,22,28,33),3,outline=WHITE,width=2);d.rounded_rectangle((3,17,23,40),4,fill=WHITE);d.rectangle((3,17,23,20),fill=(92,52,32));d.rectangle((3,27,23,33),fill=TEAL);d.rectangle((12,28,14,31),fill=LIME)
    return outline(im)
def takeaway():
    im,d=spr(22,32);d.polygon([(3,8),(18,8),(16,30),(5,30)],fill=WHITE);d.rectangle((2,4,19,8),fill=TEAL);d.polygon([(4,14),(17,14),(16,23),(5,23)],fill=TEAL);d.rectangle((10,17,11,20),fill=LIME);return outline(im)
def notif(w=150):
    im,d=spr(w,46);d.rounded_rectangle((1,1,w-2,43),7,fill=WHITE);put(im,icon(26),w-34,9)
    text(d,(w-40,14),'رنّة',12,GREY,'rm');text(d,(w-40,30),'طلبك جاهز!',17,INK,'rm');return outline(im)
def tablet(pressed,done):
    im,d=spr(170,190);d.rounded_rectangle((1,1,168,188),10,fill=INK);d.rounded_rectangle((3,3,166,186),9,outline=(60,76,92));d.rectangle((9,12,160,178),fill=(6,44,46))
    d.rectangle((9,12,160,36),fill=TEAL);put(im,icon(18),138,15);text(d,(132,25),'الطلبات',15,WHITE,'rm')
    for i,n in enumerate(('25','26','27')):
        y=42+i*45;d.rounded_rectangle((14,y,155,y+39),5,fill=(18,78,78));d.text((146,y+20),'#'+n,font=F(20),fill=WHITE,anchor='rm')
        on=i==0;px=2 if on and pressed else 0
        d.rounded_rectangle((20,y+7+3,84,y+32+1),5,fill=(120,150,0) if on or i else GREY)
        c=WHITE if on and pressed else LIME
        d.rounded_rectangle((20,y+6+px,84,y+30+px),5,fill=c);text(d,(52,y+19+px),'وصل!' if on and done else 'جاهز',17,TEAL)
    return outline(im)
def hand():
    im,d=spr(70,150);d.rounded_rectangle((22,2,36,60),7,fill=SKIN);d.rounded_rectangle((24,4,33,12),3,fill=(255,220,196));d.rounded_rectangle((16,46,62,100),14,fill=SKIN)
    for x in(37,48): d.rounded_rectangle((x,40,x+12,66),6,fill=SKIN);d.line((x,50,x,68),fill=SKIN2)
    d.rounded_rectangle((6,58,24,84),8,fill=SKIN);d.rectangle((22,94,58,150),fill=(236,238,234));d.rectangle((22,94,58,99),fill=SNOW2);return outline(im)
def gift(open_=0):
    im,d=spr(110,104);y0=44
    d.rectangle((14,y0,96,100),fill=TEAL);d.rectangle((80,y0,96,100),fill=(0,50,54));d.rectangle((48,y0,62,100),fill=LIME);d.rectangle((58,y0,62,100),fill=(160,196,0))
    return outline(im)
def lid():
    im,d=spr(110,50);d.rectangle((8,30,102,46),fill=GREY);d.rectangle((8,42,102,46),fill=TEAL);d.rectangle((48,30,62,46),fill=LIME)
    d.ellipse((24,8,54,30),fill=LIME);d.ellipse((56,8,86,30),fill=LIME);d.ellipse((33,14,47,25),fill=(150,184,0));d.ellipse((63,14,77,25),fill=(150,184,0));E(d,55,24,7,7,LIME);return outline(im)
