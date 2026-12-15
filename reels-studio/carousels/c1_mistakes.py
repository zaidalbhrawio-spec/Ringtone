# Carousel 1: 5 mistakes that drive customers away at rush hour (owner-targeted)
import os
from PIL import Image, ImageDraw, ImageFont
HERE=os.path.dirname(os.path.abspath(__file__)); ST=os.path.dirname(HERE)
F=lambda w,s: ImageFont.truetype(f"{ST}/fonts/Tajawal-{w}.ttf", s, layout_engine=ImageFont.Layout.RAQM)
TEAL=(0,70,70); LIME=(214,255,0); TG=(42,107,107); LG=(245,247,246); CH=(26,26,26)
W,H=1080,1350
OUT=os.environ.get("OUT", f"{ST}/out/carousel1"); os.makedirs(OUT,exist_ok=True)
logo=Image.open(f"{ST}/brand/icon.png").convert("RGBA")

def ctext(d,y,txt,font,fill,lh=1.25,maxw=900):
    # wrap RTL text by words
    words=txt.split(); lines=[]; cur=""
    for w in words:
        t=(cur+" "+w).strip()
        if d.textlength(t,font=font,direction="rtl")<=maxw: cur=t
        else: lines.append(cur); cur=w
    if cur: lines.append(cur)
    for ln in lines:
        tw=d.textlength(ln,font=font,direction="rtl")
        d.text(((W-tw)/2,y),ln,font=font,fill=fill,direction="rtl")
        y+=int(font.size*lh)
    return y

def base(bg,page,total=7):
    im=Image.new("RGB",(W,H),bg); d=ImageDraw.Draw(im)
    lg=logo.resize((90,90)); im.paste(lg,(W-90-60,60),lg)
    pf=F(800,34); t=f"{page}/{total}"
    d.text((60,82),t,font=pf,fill=LIME if bg!=LG else TEAL)
    # progress dots
    for i in range(total):
        x=W/2-(total*28)/2+i*28; c=(LIME if i==page-1 else TG) if bg!=LG else (TEAL if i==page-1 else (190,200,198))
        d.ellipse((x,H-60,x+14,H-46),fill=c)
    return im,d

# cover
im,d=base(TEAL,1)
d.rounded_rectangle((140,330,940,400),radius=35,fill=LIME)
ctext(d,338,"لأصحاب الكافيهات والمطاعم",F(800,44),TEAL)
y=ctext(d,470,"5 أخطاء",F(900,150),LIME)
y=ctext(d,y+10,"بتطفّش زبونك وقت الزحمة",F(900,88),LG)
ctext(d,y+60,"الرابع بيصير بكل محل تقريباً",F(500,46),(200,220,215))
ctext(d,H-230,"احفظه وارجعله وقت الزحمة",F(800,44),LIME)
im.save(f"{OUT}/1.jpg",quality=92)

items=[
 ("1","بتصرّخ أسماء الطلبات","نص الزباين ما بيسمعوا، والباقي بيوقفوا جنب الكاونتر حتى ما يفوتهم طلبهم."),
 ("2","الكاونتر صار موقف انتظار","زحمة واقفين قدام الكاشير بتخوّف الزبون الجديد وبتخليه يكمّل طريقه."),
 ("3","ولا حدا عارف كم ضايل","«خلص طلبي؟» كل دقيقة. موظفك بيرد بدل ما يشتغل."),
 ("4","الطلب جاهز… وصاحبه برّا","القهوة بتبرد عالكاونتر، والزبون قاعد بالسيارة أو بالتلفون مش منتبه."),
 ("5","موظفك بيلف يدوّر عالزبون","بين الطاولات وبعز الضغط. دقايق ضايعة بكل طلب."),
]
for i,(n,t,s) in enumerate(items):
    im,d=base(LG,i+2)
    d.ellipse((W/2-130,300,W/2+130,560),fill=TEAL)
    nf=F(900,180); bb=d.textbbox((0,0),n,font=nf)
    d.text((W/2-(bb[0]+bb[2])/2, 430-(bb[1]+bb[3])/2),n,font=nf,fill=LIME)
    y=ctext(d,650,t,F(900,86),TEAL,maxw=900)
    d.rectangle((W/2-60,y+30,W/2+60,y+38),fill=LIME)
    ctext(d,y+80,s,F(500,58),CH,lh=1.45,maxw=860)
    im.save(f"{OUT}/{i+2}.jpg",quality=92)

im,d=base(TEAL,7)
y=ctext(d,230,"الحل بكبسة وحدة",F(800,56),(200,220,215))
y=ctext(d,y+70,"رنّة",F(900,190),LIME)
steps=["الزبون بيمسح QR عالكاونتر","بيقعد مرتاح وين ما بدّه","بيجيه إشعار «طلبك جاهز» على تلفونه"]
y+=10
for k,s in enumerate(steps):
    d.rounded_rectangle((120,y,960,y+110),radius=55,fill=TG)
    ctext(d,y+28,s,F(800,46),LG,maxw=800); y+=140
ctext(d,y+10,"بدون تطبيق • بدون صريخ • بدون زحمة",F(500,40),(200,220,215))
d.rounded_rectangle((170,H-240,910,H-130),radius=55,fill=LIME)
ctext(d,H-222,"جرّبها ببلاش لمحلك",F(900,58),TEAL)
im.save(f"{OUT}/7.jpg",quality=92)
print("ok",OUT)
