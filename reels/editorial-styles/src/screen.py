# draws phone screen texture (notification) with PIL+raqm
from PIL import Image, ImageDraw, ImageFont
F='/tmp/w/fonts/'
W,H=600,1240
im=Image.new('RGB',(W,H),(0,70,70)); d=ImageDraw.Draw(im)
for y in range(H):
    c=int(70-30*y/H); d.line([(0,y),(W,y)],fill=(0,c,c))
f=lambda n,s: ImageFont.truetype(F+n,s)
d.text((W//2,150),'9:41',font=f('Tajawal-Light.ttf',110),fill=(245,247,246),anchor='mm')
d.rounded_rectangle((40,420,W-40,640),40,fill=(245,247,246))
d.rounded_rectangle((W-150,455,W-75,530),18,fill=(0,70,70))
d.text((W-112,492),'R',font=f('Oswald.ttf',50),fill=(214,255,0),anchor='mm')
d.text((W-180,470),'رنّة',font=f('Tajawal-Bold.ttf',40),fill=(26,26,26),anchor='ra',direction='rtl')
d.text((W-180,535),'طلبك جاهز ✓',font=f('Tajawal-Bold.ttf',52),fill=(0,70,70),anchor='ra',direction='rtl')
d.text((80,470),'الآن',font=f('Tajawal-Regular.ttf',30),fill=(120,120,120),anchor='la',direction='rtl')
d.text((W-75,600),'تفضّل استلمه من الكاونتر',font=f('Tajawal-Regular.ttf',32),fill=(90,90,90),anchor='rs',direction='rtl')
im.save('/tmp/w/obj/screen.png')
