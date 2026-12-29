from kit3 import *
import kit3b
def wear(n,h,cx,gear,rot=0,drop=44,mir=False):
    """headgear glued to a pose; cx = head centre as a fraction of width, drop = px the gear sits over the hair"""
    im=Image.open(I+n+'.png').convert('RGBA'); im=im.crop(im.getbbox()); k=h/im.height; im=im.resize((round(im.width*k),h),Image.LANCZOS)
    c=gear.rotate(rot,Image.BICUBIC,expand=True); up=190; px=200; o=Image.new('RGBA',(im.width+2*px,h+up),(0,0,0,0)); o.alpha_composite(im,(px,up)); o.alpha_composite(c,(int(px+im.width*cx-c.width/2),max(0,up+drop-c.height)))
    b=o.getbbox(); m=min(b[0],o.width-b[2]); return sticker(o.crop((m,b[1],o.width-m,h+up)))
def fedora(w=400):
    im,g=canvas(440,230); D=(52,56,66); L=(74,80,92)
    g.polygon(sc(96,170,112,50,150,22,205,40,250,20,300,34,336,60,346,170),fill=D+(255,)); g.polygon(sc(120,60,150,30,205,50,205,80),fill=L+(255,))
    g.polygon(sc(98,128,343,128,346,172,95,172),fill=LIME+(255,)); g.ellipse(sc(4,138,436,222),fill=D+(255,)); g.pieslice(sc(4,130,436,214),0,180,fill=L+(255,)); g.polygon(sc(98,126,343,126,345,160,96,160),fill=LIME+(255,)); g.ellipse(sc(60,150,380,184),fill=D+(255,))
    im=fin(im); return im.resize((w,int(w*230/440)),Image.LANCZOS)
def head(n,h,cut,back_=None):
    """head only: top `cut` part of a pose"""
    im=Image.open(I+n+'.png').convert('RGBA'); im=im.crop(im.getbbox()); im=im.crop((0,0,im.width,int(im.height*cut))); im=im.crop(im.getbbox()); return sticker(im.resize((round(im.width*h/im.height),h),Image.LANCZOS),border=6)
def table(w=380,h=330,col=(170,116,74)):
    im,g=canvas(w,h); g.rounded_rectangle(sc(w/2-14,30,w/2+14,h-10),8*S2,fill=(70,60,56)); g.rounded_rectangle(sc(w/2-90,h-26,w/2+90,h-4),10*S2,fill=(70,60,56)); g.rounded_rectangle(sc(0,14,w-1,56),20*S2,fill=col); return sticker(fin(im),border=6)
def counter(w=820,h=430,label='الكاونتر'):
    im,g=canvas(w,h+190); y=190
    g.rounded_rectangle(sc(60,40,300,y+6),20*S2,fill=(196,200,202)); g.rounded_rectangle(sc(78,58,282,100),10*S2,fill=INK); g.rectangle(sc(120,100,150,130),fill=INK); g.rectangle(sc(210,100,240,130),fill=INK); g.ellipse(sc(92,66,116,90),fill=LIME)
    for i in range(3): g.polygon(sc(480+i*84,y,540+i*84,y,548+i*84,y-86,472+i*84,y-86),fill=(204,158,112)); g.rounded_rectangle(sc(466+i*84,y-104,554+i*84,y-84),6*S2,fill=INK)
    g.rounded_rectangle(sc(20,y+30,w-20,h+189),16*S2,fill=TEAL); g.rounded_rectangle(sc(0,y,w-1,y+44),16*S2,fill=(170,116,74))
    for x in range(60,w-60,60): g.line(sc(x,y+60,x,h+180),fill=(10,88,86),width=4*S2)
    f=font('b',64*S2); g.rounded_rectangle(sc(w/2-170,y+130,w/2+170,y+240),24*S2,fill=LIME); g.text(sc(w/2,y+186),label,font=f,fill=INK,anchor='mm',direction='rtl'); return sticker(fin(im),border=8)
def clouds(C,pts,col): [cv2.circle(C,(int(x),int(y)),int(r),col,-1,cv2.LINE_AA) for x,y,r in pts]
