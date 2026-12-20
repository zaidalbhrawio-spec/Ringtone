from PIL import Image, ImageDraw, ImageFont, ImageFilter
import qrcode, math, os
F='/home/user/Ringtone/reels-studio/fonts/Tajawal-%d.ttf'
def f(w,s): return ImageFont.truetype(F%w,s)
TEAL=(0,70,70); LIME=(214,255,0); TG=(42,107,107); LG=(245,247,246); CH=(26,26,26)
import sys
V=sys.argv[1] if len(sys.argv)>1 else 'cafe'
O='/tmp/lk/tex/' if V=='cafe' else f'/tmp/lk/{V}/tex/'
os.makedirs(O,exist_ok=True)
CFG={'cafe':dict(name='كافيه الحارة',num='27',lab='رقم طلبك',sub='بتوصلك رنّة لما يجهز',lt='المنيو',items=[('إسبريسو','1.50 JD',(120,70,40)),('لاتيه','2.75 JD',(200,160,110)),('كابتشينو','2.50 JD',(170,120,80)),('كيكة شوكولاتة','3.00 JD',(90,50,30))],
  lock='طلبك رقم 27 جاهز!',tt='الطلبات',rows=[('25','جاهز'),('26','قيد التحضير')],main=('27','لاتيه'),btn='جاهز',board=('المنيو',[('إسبريسو','1.50'),('لاتيه','2.75'),('كابتشينو','2.50'),('شاي بالنعنع','1.00'),('موكا','3.00'),('كيكة','3.00')])),
 'rest':dict(name='مطعم السفرة',num='45',lab='رقم طلبك',sub='بتوصلك رنّة لما يجهز',lt='المنيو',items=[('شاورما عربي','3.50 JD',(190,120,60)),('فلافل','1.00 JD',(120,140,60)),('مندي دجاج','5.00 JD',(220,170,80)),('حمص','1.50 JD',(230,210,160))],
  lock='طلبك رقم 45 جاهز!',tt='الطلبات',rows=[('43','جاهز'),('44','قيد التحضير')],main=('45','شاورما'),btn='جاهز',board=('المنيو',[('شاورما','3.50'),('فلافل','1.00'),('مندي','5.00'),('حمص','1.50'),('فتّة','2.50'),('عصير','1.25')])),
 'clinic':dict(name='عيادة الشفاء',num='14',lab='رقم دورك',sub='قبلك 3 مرضى',lt='تفاصيل الزيارة',items=[('الوقت المتوقع','25 دقيقة',(0,70,70)),('الطبيب','د. سامي',(42,107,107)),('الطابق','الثاني',(0,70,70)),('الموقع','الخريطة',(42,107,107))],
  lock='دورك قرّب! رقم 14',tt='المرضى',rows=[('12','دخل'),('13','عند الدكتور')],main=('14','أحمد'),btn='نادي',board=('ساعات الدوام',[('السبت','9 - 5'),('الأحد','9 - 5'),('الاثنين','9 - 5'),('الثلاثاء','9 - 5'),('الأربعاء','9 - 5'),('الخميس','9 - 2')]))}
G=CFG[V]
icon=Image.open('/home/user/Ringtone/reels-studio/brand/icon.png').convert('RGBA')
def T(d,xy,s,font,fill,anchor='mm'):
    d.text(xy,s,font=font,fill=fill,anchor=anchor,direction='rtl',language='ar')
def rr(d,box,r,fill,outline=None,w=0): d.rounded_rectangle(box,r,fill=fill,outline=outline,width=w)
def star(d,cx,cy,R,fill,outline=None,w=0):
    pts=[]
    for k in range(10):
        a=-math.pi/2+k*math.pi/5; rr_=R if k%2==0 else R*0.45
        pts.append((cx+rr_*math.cos(a),cy+rr_*math.sin(a)))
    d.polygon(pts,fill=fill,outline=outline,width=w)
W,H=540,1140
def header(im,d,title=None):
    title=title or G['name']
    d.rectangle((0,0,W,150),fill=TEAL)
    T(d,(W-40,95),title,f(800,40),LG,'rm')
    ic=icon.resize((70,70)); im.paste(ic,(36,58),ic)
# 1 order screen
def order():
    im=Image.new('RGB',(W,H),LG); d=ImageDraw.Draw(im); header(im,d)
    rr(d,(30,180,W-30,450),36,TEAL)
    T(d,(W//2,235),G['lab'],f(800,38),LG)
    d.text((W//2,330),G['num'],font=f(900,150),fill=LIME,anchor='mm')
    T(d,(W//2,415),G['sub'],f(500,30),LG)
    T(d,(W-40,510),G['lt'],f(900,40),CH,'rm')
    items=G['items']
    y=560
    for n,p,c in items:
        rr(d,(30,y,W-30,y+105),24,(255,255,255))
        d.ellipse((W-125,y+15,W-50,y+90),fill=c)
        T(d,(W-150,y+52),n,f(800,34),CH,'rm')
        (T(d,(60,y+52),p,f(800,30),TG,'lm') if any('\u0600'<=ch<='\u06ff' for ch in p) else d.text((60,y+52),p,font=f(800,30),fill=TG,anchor='lm'))
        y+=120
    rr(d,(30,y+10,W//2-10,y+80),35,TEAL); d.text((W//4+10,y+45),'Instagram',font=f(800,28),fill=LG,anchor='mm')
    rr(d,(W//2+10,y+10,W-30,y+80),35,TEAL); d.text((3*W//4-10,y+45),'Google',font=f(800,28),fill=LG,anchor='mm')
    return im
order().save(O+'order.png')
# 2 review sequence (60 frames)
os.makedirs(O+'rev',exist_ok=True)
for fr in range(1,61):
    im=Image.new('RGB',(W,H),LG); d=ImageDraw.Draw(im); header(im,d)
    T(d,(W//2,300),'شو رأيك بزيارتك؟',f(900,44),CH)
    T(d,(W//2,360),'قيّمنا على Google',f(500,34),TG)
    for k in range(5):
        cx=W//2+(2-k)*92; cy=520  # rtl order: first star at right
        t=fr-12-k*6
        star(d,cx,cy,40,(225,228,226))
        if t>0:
            s=min(1.0,t/4)*1.0+ (0.25*math.sin(min(t,6)/6*math.pi) if t<6 else 0)
            star(d,cx,cy,40*s,(255,196,0))
    if fr>46:
        T(d,(W//2,640),'شكراً إلك!',f(900,44),TEAL)
    rr(d,(60,880,W-60,975),48,TEAL); d.text((W//2,928),'Google',font=f(900,40),fill=LIME,anchor='mm')
    im.save(O+'rev/%04d.png'%fr)
# 3 tablet sequence (40 frames) 800x560
os.makedirs(O+'tab',exist_ok=True)
for fr in range(1,49):
    TW,TH=800,560
    im=Image.new('RGB',(TW,TH),(18,30,30)); d=ImageDraw.Draw(im)
    T(d,(TW-40,50),G['tt'],f(900,42),LG,'rm')
    rows=[(G['rows'][0][0],G['rows'][0][1],TG),(G['rows'][1][0],G['rows'][1][1],(60,70,70))]
    y=100
    for n,s,c in rows:
        rr(d,(30,y,TW-30,y+90),20,c); d.text((70,y+45),'#'+n,font=f(900,44),fill=LG,anchor='lm'); T(d,(TW-60,y+45),s,f(800,34),LG,'rm'); y+=105
    pressed=fr>=20
    rr(d,(30,y,TW-30,y+220),30,TEAL)
    d.text((80,y+60),'#'+G['main'][0],font=f(900,64),fill=LIME,anchor='lm'); T(d,(TW-60,y+60),G['main'][1],f(800,40),LG,'rm')
    bc= (255,255,255) if (20<=fr<=23) else LIME
    rr(d,(60,y+110,TW-60,y+200),45,bc)
    T(d,(TW//2,y+155),'تم إرسال الرنّة' if pressed else G['btn'],f(900,46),TEAL)
    im.save(O+'tab/%04d.png'%fr)
# 4 phone lock screen w/ notification (48 frames)
os.makedirs(O+'lock',exist_ok=True)
for fr in range(1,49):
    im=Image.new('RGB',(W,H),(20,40,45)); d=ImageDraw.Draw(im)
    for yy in range(H):
        c=int(20+30*yy/H); d.line((0,yy,W,yy),fill=(c//2,c+10,c+15))
    d.text((W//2,230),'4:27',font=f(800,130),fill=LG,anchor='mm')
    t=fr-8
    if t>0:
        e=min(1,t/6); e=1-(1-e)**3
        y0=-170+e*(330+170)
        rr(d,(24,y0,W-24,y0+160),34,(250,250,250))
        ic=icon.resize((70,70)); im.paste(ic,(W-24-90,int(y0)+45),ic)
        T(d,(W-130,y0+55),'رنّة',f(900,36),CH,'rm')
        T(d,(W-130,y0+108),G['lock'],f(800,32),TEAL,'rm')
    im.save(O+'lock/%04d.png'%fr)
# 5 menu board 1200x600
im=Image.new('RGB',(1200,600),(28,34,34)); d=ImageDraw.Draw(im)
T(d,(600,80),G['board'][0],f(900,80),LIME)
its=G['board'][1]
for i,(n,p) in enumerate(its):
    x=1150 if i<3 else 560; y=200+(i%3)*120
    T(d,(x,y),n,f(800,52),LG,'rm'); d.text((x-430,y),p,font=f(800,48),fill=LIME,anchor='lm')
im.save(O+'menu.png')
# 6 QR stand face 600x800
im=Image.new('RGB',(600,800),TEAL); d=ImageDraw.Draw(im)
T(d,(300,80),'امسح الكود',f(900,62),LIME)
q=qrcode.QRCode(border=1,box_size=12); q.add_data('RANNEH-CAFE-ALHARA-TABLE-4'); q.make()
qi=q.make_image(fill_color=(10,30,30),back_color='white').convert('RGB').resize((420,420),Image.NEAREST)
rr(d,(80,145,520,585),24,(255,255,255)); im.paste(qi,(90,155))
ic=icon.resize((90,90)); im.paste(ic,(420,640),ic)
T(d,(395,690),'رنّة',f(900,64),LG,'rm')
T(d,(300,760),'طلبك بناديلك',f(500,32),LG)
im.save(O+'qr.png')
# 7 cafe sign 1200x300
im=Image.new('RGB',(1200,300),TEAL); d=ImageDraw.Draw(im)
T(d,(600,160),G['name'],f(900,130),LIME); im.save(O+'sign.png')
# 8 cup sleeve
im=Image.new('RGB',(600,300),TEAL); ic=icon.resize((200,200)); im.paste(ic,(200,50),ic); im.save(O+'cup.png')
# 9 dark phone screen
Image.new('RGB',(W,H),(15,22,24)).save(O+'dark.png')
im=Image.open('/tmp/lk/tex/scan.png'); im.save(O+'scan.png')
print('ok')
