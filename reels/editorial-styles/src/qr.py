from PIL import Image, ImageDraw, ImageFont
import random; random.seed(5)
W,H=620,1020; im=Image.new('RGB',(W,H),(245,247,246)); d=ImageDraw.Draw(im)
F='/tmp/w/fonts/'
d.text((W//2,120),'رنّة',font=ImageFont.truetype(F+'Tajawal-Bold.ttf',110),fill=(0,70,70),anchor='mm',direction='rtl')
x0,y0,c=110,250,16; n=25
for i in range(n):
    for j in range(n):
        if random.random()<0.5: d.rectangle((x0+i*c,y0+j*c,x0+i*c+c-1,y0+j*c+c-1),fill=(26,26,26))
for (a,b) in ((0,0),(n-7,0),(0,n-7)):
    d.rectangle((x0+a*c,y0+b*c,x0+(a+7)*c-1,y0+(b+7)*c-1),fill=(26,26,26)); d.rectangle((x0+(a+1)*c,y0+(b+1)*c,x0+(a+6)*c-1,y0+(b+6)*c-1),fill=(245,247,246)); d.rectangle((x0+(a+2)*c,y0+(b+2)*c,x0+(a+5)*c-1,y0+(b+5)*c-1),fill=(26,26,26))
d.text((W//2,780),'امسح… وخلّيك مرتاح',font=ImageFont.truetype(F+'Tajawal-Regular.ttf',52),fill=(26,26,26),anchor='mm',direction='rtl')
d.rounded_rectangle((60,860,W-60,960),30,fill=(214,255,0))
d.text((W//2,910),'بنرنّلك لما يجهز طلبك',font=ImageFont.truetype(F+'Tajawal-Bold.ttf',44),fill=(0,70,70),anchor='mm',direction='rtl')
im.save('/tmp/w/obj/qr.png')
