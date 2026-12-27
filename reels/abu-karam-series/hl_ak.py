"""Abu Karam highlight cover + 4 story cards, from existing art (no credits)."""
import os; os.environ.setdefault('TL','tlj')
from kit3b import *
import kit3b
kit3b.HLH=1.42
O='/mnt/project-files/reels/abu-karam-series/'
def bg(c): return np.full((H,W,3),c,'uint8')
def paper():
    C=bg(CREAM)
    for y in range(160,H,64): cv2.line(C,(0,y),(W,y),(226,226,214),2)
    return C
def save(C,n): Image.fromarray(C).save(O+n+'.jpg',quality=93)
T=99
# cover: face centred inside the circle Instagram crops
C=bg(TEAL); cv2.circle(C,(540,960),500,LIME,-1,cv2.LINE_AA)
s=Image.open(I+'stand.png').convert('RGBA'); s=s.crop(s.getbbox()); hd=s.crop((0,0,s.width,int(s.height*.52))); hd=hd.crop(hd.getbbox())
draw(C,sticker(hd,760,border=14),540,960,anchor='c'); save(C,'highlight_cover')
def story(n,ep,l1,key,l2,pose,x=540,h=1000,col=LIME):
    C=paper()
    if ep: draw(C,tag(ep,50,TEAL,WHITE),540,270,anchor='c')
    words(C,T,[(w,0) for w in l1.split()],400,68); hl(C,T,key,0,530,size=120,col=col); words(C,T,[(w,0) for w in l2.split()],665,56)
    draw(C,load(pose,h),x,1720); save(C,n)
story('story_0_intro',None,'تعرّفوا على','أبو كرم','صاحب كافيه، وكل أسبوع معه قصة','stand')
story('story_1_aqaba','الحلقة 1','مشي من عمّان','للعقبة','وما طلع من محلّه!','tired',col=CORAL)
story('story_2_interview','الحلقة 2','أبو كرم بدّه موظف','ينادي الطلبات','تقدّموا 4، ومين أخد الوظيفة؟','cross')
story('story_3_coffee','الحلقة 3','200 كاسة قهوة باليوم','وقهوته؟ صفر','شو اللي بيصير معه؟','sad',col=CORAL)
