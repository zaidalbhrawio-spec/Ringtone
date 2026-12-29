"""End card for every «أبو كرم» episode: follow hook."""
import os; os.environ['TL']='tlf'
from kit4 import *
import kit3b
def setup():
    SP['fol']=tag('تابع رنّة',104,LIME,padx=70,pady=26,r=60); SP['q']=tag('؟',150,CORAL,padx=44,pady=4,r=56,tail='l')
    im,g=canvas(130,140); g.ellipse(sc(54,2,76,24),fill=LIME); g.pieslice(sc(20,14,110,170),180,360,fill=LIME); g.rounded_rectangle(sc(8,90,122,110),10*S2,fill=LIME); g.ellipse(sc(50,108,80,136),fill=LIME); SP['bell']=sticker(fin(im),border=0,shadow=False)
kit3b.HLH=1.42
def frame(t):
    C=BG['d'].copy(); draw(C,SP['bell'],540,290,s=1.05*back(pr(t,.02,.3)),rot=18*math.sin(t*22)*max(0,1-(t-.1)*.8),anchor='c')
    popin(C,t,'fol',.12,540,460,rot=-2,wob=.8); words(C,t,[('عشان',w('f',.84)),('تشوف',w('f',1.16)),('شو',w('f',1.46)),('بيعمل',w('f',1.56))],640,66,CREAM); hl(C,t,'أبو كرم بكرا',w('f',1.96),775,size=128)
    e=eo(pr(t,.15,.5)); draw(C,SP['present'],440,1960+700*(1-e),s=.92,bend=8*math.sin(t*2.2),sy=1+.007*math.sin(t*3.4)); popin(C,t,'q',w('f',2.44),840,1130,rot=8)
    return C
setup()
if __name__=='__main__': main(frame)
