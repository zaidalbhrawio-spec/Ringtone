import sys, json, math, random, subprocess, numpy as np
sys.path.insert(0,'/tmp/w/src')
from lib2 import *
TM=json.load(open('/tmp/w/vo/timing.json'))['D']
GAP=[0.35,0.4,0.35,0.4,0.4]
S=[0.3]
for i in range(5): S.append(S[-1]+TM[i]['dur']+GAP[i])
END=S[5]+TM[5]['dur']+1.6
WH=(245,245,240); GREY=(150,150,150); GOLDC=(212,170,90)
def wt(li,idx,n):
    ws=TM[li]['words']
    if len(ws)==n: return S[li]+ws[idx][1]
    return S[li]+TM[li]['dur']*idx/n*0.9
def on(li,f): return S[li]+TM[li]['dur']*f
def ornament(d,cx,y,col=GOLDC,w=170):
    d.line([(cx-w,y),(cx-18,y)],fill=col,width=2); d.line([(cx+18,y),(cx+w,y)],fill=col,width=2)
    d.polygon([(cx,y-10),(cx+10,y),(cx,y+10),(cx-10,y)],outline=col,fill=None,width=2)
    for s in (-1,1):
        d.arc((cx+s*w-12+(12 if s<0 else -12),y-12,cx+s*w+12+(12 if s<0 else -12),y+12),0,360,fill=col,width=2)
        d.ellipse((cx+s*60-3,y-3,cx+s*60+3,y+3),fill=col)
def make_dark():
    a=np.zeros((H,W,3),np.float32); yy,xx=np.mgrid[0:H,0:W]
    r=np.sqrt(((xx-540)/700)**2+((yy-1000)/900)**2); a[:]=np.array([10,10,12],np.float32)
    g=np.exp(-r**2*2.2)[...,None]*np.array([0,62,62],np.float32); a+=g
    a*= (1-0.5*np.clip(r-0.6,0,1))[...,None]
    return Image.fromarray(a.clip(0,255).astype(np.uint8)).convert('RGBA')
def make_cream():
    rng=np.random.default_rng(9); n=(rng.normal(0,1,(H//4,W//4))*5).astype(np.int16)
    a=np.full((H,W,3),(243,236,222),np.int16)+np.kron(n,np.ones((4,4),np.int16))[:H,:W,None]
    bg=Image.fromarray(a.clip(0,255).astype(np.uint8)).convert('RGBA'); d=ImageDraw.Draw(bg)
    for i,l in enumerate(['الطلب','الانتظار','الرنّة','الرجعة']): d.text((880-i*230,110),l,font=font('L',22),fill=(150,140,125),anchor='mm',direction='rtl')
    v=Image.new('RGBA',(600,50),(0,0,0,0)); ImageDraw.Draw(v).text((0,0),'2026 . 12 . 21  —  عمّان',font=font('S',30),fill=(160,150,135),direction='rtl'); bg.alpha_composite(v.rotate(-90,expand=True),(1010,220))
    v=Image.new('RGBA',(500,50),(0,0,0,0)); ImageDraw.Draw(v).text((0,0),'The Ranneh Note',font=font('P',30),fill=(160,150,135)); bg.alpha_composite(v.rotate(90,expand=True),(30,200))
    return bg
DARK=make_dark(); CREAMBG=make_cream()
def slashes(c,t,t0,side=1,col=LIME):
    p=eo(prog(t,t0,t0+0.4)); d=ImageDraw.Draw(c,'RGBA')
    for k,(y,h,w) in enumerate(((820,300,70),(1150,160,40))):
        xe=W if side>0 else 0; x=xe-side*w*p
        d.polygon([(x,y+50),(xe+side*40,y),(xe+side*40,y+h),(x,y+h+50)],fill=col+(int(235*p),))
def pill(c,x,y,txt,a,sz=34):
    if a<=0: return
    f=font('R',sz); tw=f.getlength(txt,direction='rtl'); d=ImageDraw.Draw(c,'RGBA')
    d.rounded_rectangle((x-tw/2-26,y-30,x+tw/2+26,y+30),12,fill=(20,20,22,int(200*a)),outline=(120,120,120,int(220*a)),width=2)
    d.text((x,y+2),txt,font=f,fill=WH+(int(255*a),),anchor='mm',direction='rtl')
def flash(c,t,t0,d=0.35):
    p=prog(t,t0-d,t0+d)
    if 0<p<1:
        a=math.sin(p*math.pi); wl=Image.new('RGBA',(W,H),(255,255,250,int(255*a))); c=c.copy(); c.alpha_composite(wl)
    return c
def entry(t,s0,amt=1.18):
    p=prog(t,s0,s0+0.3); return lerp(amt,1.0,eo(p)),10*(1-eo(p))
_pc={}
def polaroid(obj,label,dark_img=False):
    if (obj,label) in _pc: return _pc[(obj,label)]
    im=Image.new('RGBA',(330,400),(0,0,0,0)); d=ImageDraw.Draw(im)
    d.rectangle((0,0,329,399),fill=(246,242,232)); d.rectangle((18,18,311,311),fill=(28,30,32))
    sp=sprite(obj,250,thr=200); im.alpha_composite(sp,(165-sp.width//2,165-sp.height//2+10))
    d.text((165,355),label,font=font('S',34),fill=(40,40,40),anchor='mm',direction='rtl')
    _pc[(obj,label)]=im; return im
def scene(t):
    i=max(0,sum(1 for s in S if t>=s)-1); s0=S[i]; lt=t-s0
    if i==0:
        c=DARK.copy(); d=ImageDraw.Draw(c); n=len(TM[0]['words'])
        cards=[('cup_white','القهوة',-14,330,1060),('qrstand','الجلسة',4,560,1000),('bell','الكاونتر',13,780,1080)]
        for k,(o,l,r,x,y) in enumerate(cards):
            p=back(prog(t,0.05+k*0.12,0.45+k*0.12)); fade=prog(t,S[0]+TM[0]['dur']*0.75,S[0]+TM[0]['dur']+0.2)
            put(c,polaroid(o,l),x,y+lerp(300,0,eo(p))+6*math.sin(t*1.5+k),lerp(0.6,0.95,clamp(p)),r,a=clamp(p)*(1-0.7*fade),blur=8*fade)
        draw_words(c,[dict(t='زبونك',k='B',s=96,c=WH,on=S[0]+TM[0]['words'][0][1]),dict(t='ما',k='B',s=96,c=WH,on=S[0]+TM[0]['words'][1][1]),dict(t='بيتذكّر',k='X',s=104,c=LIME,on=S[0]+TM[0]['words'][2][1])],W/2,360,t)
        draw_words(c,[dict(t='كل',k='L',s=60,c=GREY,on=S[0]+TM[0]['words'][3][1]),dict(t='زيارته…',k='L',s=60,c=GREY,on=S[0]+TM[0]['words'][4][1])],W/2,480,t)
        ornament(d,540,1560); slashes(c,t,0.3,1)
        return zoom(c,lerp(1.12,1,eo(prog(t,0,0.4)))*(1+0.02*t))
    if i==1:
        c=DARK.copy(); d=ImageDraw.Draw(c); n=len(TM[1]['words'])
        w=TM[1]['words']; t1=S[1]+(w[1][1] if len(w)>=5 else 0.5); t2=S[1]+(w[3][1] if len(w)>=5 else 1.6)
        p1=back(prog(t,t1-0.1,t1+0.3)); p2=back(prog(t,t2-0.1,t2+0.3))
        put(c,polaroid('cup_gold','أحلى لحظة'),330,1050+5*math.sin(t*1.4),lerp(0.6,1,clamp(p1)),-8,a=clamp(p1))
        put(c,polaroid('stopwatch','آخر لحظة'),750,1080+5*math.sin(t*1.2+1),lerp(0.6,1,clamp(p2)),7,a=clamp(p2))
        if p1>0: pill(c,330,820,'أحلى لحظة',clamp(p1))
        if p2>0:
            f=font('B',36); tw=f.getlength('آخر لحظة',direction='rtl'); a=clamp(p2)
            d.rounded_rectangle((750-tw/2-26,820-32,750+tw/2+26,820+32),12,fill=LIME); d.text((750,822),'آخر لحظة',font=f,fill=TEAL,anchor='mm',direction='rtl')
        draw_words(c,[dict(t='بيتذكّر',k='L',s=64,c=WH,on=S[1])],W/2,340,t)
        draw_words(c,[dict(t='أحلى',k='B',s=90,c=WH,on=t1),dict(t='لحظة…',k='B',s=90,c=WH,on=t1+0.2)],W/2,470,t)
        draw_words(c,[dict(t='وآخر',k='X',s=100,c=LIME,on=t2),dict(t='لحظة',k='X',s=100,c=LIME,on=t2+0.2)],W/2,600,t)
        ornament(d,540,1560); slashes(c,t,s0+0.2,-1)
        sc,bl=entry(t,s0); return zoom(c,sc*(1+0.02*lt),blur=bl)
    if i==2:
        c=CREAMBG.copy(); d=ImageDraw.Draw(c,'RGBA'); n=len(TM[2]['words'])
        sp=back(prog(lt,0.05,0.5)); shadow(c,540,1500,520,60,0.25)
        put(c,sprite('stopwatch',700,thr=200),540,1100+8*math.sin(t*2),lerp(0.7,1,sp),2*math.sin(t*9)*math.exp(-lt*2))
        secs=int(lt*60)%60; mins=7+int(lt*60)//60
        d.text((540,1570),f'00:{mins:02d}:{secs:02d}',font=font('MONO',40),fill=(90,80,70),anchor='mm')
        d.text((540,1620),'وقت انتظار الزبون عالكاونتر',font=font('L',26),fill=(120,110,95),anchor='mm',direction='rtl')
        draw_words(c,[dict(t='وآخر',k='S',s=64,c=CH,on=S[2]),dict(t='لحظة',k='S',s=64,c=CH,on=S[2]+0.3),dict(t='بمحلّك…',k='S',s=64,c=CH,on=S[2]+0.6)],W/2,350,t)
        hl=dict(c=CH)
        draw_words(c,[dict(t='هي',k='B',s=70,c=CH,on=S[2]+TM[2]['dur']*0.5),dict(t='الانتظار',k='X',s=80,c=LG,on=S[2]+TM[2]['dur']*0.6,hl=dict(c=CH,d=-0.05)),dict(t='عالكاونتر',k='X',s=80,c=LG,on=S[2]+TM[2]['dur']*0.78,hl=dict(c=CH,d=-0.05))],W/2,490,t)
        c=zoom(c,1+0.02*lt); return flash(c,t,s0,0.3)
    if i==3:
        c=CREAMBG.copy(); d=ImageDraw.Draw(c,'RGBA'); D_=TM[3]['dur']
        qa=prog(lt,0,0.3); d.text((960,650),'”',font=font('SB',190),fill=CH+(int(255*qa),),anchor='rs')
        l1=[dict(t='إذا',k='M',s=60,c=CH,on=S[3]),dict(t='كانت',k='M',s=60,c=CH,on=S[3]+0.2)]
        l2=[dict(t=w,k='M',s=60,c=LG,on=S[3]+D_*(0.15+0.12*j),hl=dict(c=CH,d=-0.05)) for j,w in enumerate(['صريخ','وزحمة…'])]
        l3=[dict(t=w,k='M',s=60,c=CH,on=S[3]+D_*(0.5+0.1*j)) for j,w in enumerate(['هاد','اللي','رح','يحكيه'])]
        l4=[dict(t='لصحابه',k='Q',s=100,c=RED,on=S[3]+D_*0.88,pop=0.3)]
        draw_words(c,l1,960,760,t,align='r'); draw_words(c,l2,960,860,t,align='r'); draw_words(c,l3,960,960,t,align='r'); draw_words(c,l4,960,1100,t,align='r')
        ia=prog(lt,0.8,1.2); d.line([(120,1380),(960,1380)],fill=(120,110,95,int(200*ia)),width=1)
        d.text((960,1420),'الزبون بيحكي عن تجربته السيئة أكثر من الحلوة.',font=font('L',26),fill=(90,80,70,int(255*ia)),anchor='ra',direction='rtl')
        sc,bl=entry(t,s0); return zoom(c,sc*(1+0.015*lt),blur=bl)
    if i==4:
        c=DARK.copy(); d=ImageDraw.Draw(c,'RGBA'); D_=TM[4]['dur']
        fp=back(prog(lt,0.05,0.5)); fr=sprite('frame',720,thr=200); ph=sprite('phone',530,thr=200)
        lay=Image.new('RGBA',(fr.width+40,fr.height+40),(0,0,0,0)); lay.alpha_composite(fr,(20,20)); lay.alpha_composite(ph,((lay.width-ph.width)//2,(lay.height-ph.height)//2))
        shadow(c,540,1460,520,60,0.5); put(c,lay,540,1090+6*math.sin(t*1.4),lerp(0.7,1,clamp(fp)),lerp(10,-4,clamp(fp)))
        draw_words(c,[dict(t='خلّي',k='L',s=64,c=WH,on=S[4]),dict(t='آخر',k='L',s=64,c=WH,on=S[4]+0.25),dict(t='لحظة…',k='L',s=64,c=WH,on=S[4]+0.5)],W/2,330,t)
        draw_words(c,[dict(t='رنّة',k='X',s=96,c=LIME,on=S[4]+D_*0.35),dict(t='على',k='B',s=70,c=WH,on=S[4]+D_*0.45),dict(t='تليفونه',k='B',s=70,c=WH,on=S[4]+D_*0.55)],W/2,460,t)
        draw_words(c,[dict(t='وابتسامة',k='SB',s=86,c=GOLDC,on=S[4]+D_*0.78,pop=0.25)],W/2,590,t)
        ornament(d,540,1580); slashes(c,t,s0+0.3,1)
        p=prog(t,s0-0.3,s0+0.3); c=zoom(c,lerp(1.15,1,eo(prog(lt,0,0.35)))*(1+0.02*lt))
        if 0<p<1: c.alpha_composite(Image.new('RGBA',(W,H),(255,255,250,int(255*math.sin(p*math.pi)))))
        return c
    c=DARK.copy(); d=ImageDraw.Draw(c,'RGBA'); n=len(TM[5]['words'])
    lg=Image.open('/mnt/project-files/brand/vertical_light.png').convert('RGBA'); lg=lg.resize((int(lg.width*360/lg.height),360),Image.LANCZOS)
    put(c,lg,540,760,lerp(0.6,1,back(prog(lt,0,0.5))),a=prog(lt,0,0.3))
    w=TM[5]['words']; g=lambda j,dflt: S[5]+(w[j][1] if len(w)>j else dflt)
    draw_words(c,[dict(t='اكتب',k='L',s=64,c=WH,on=g(0,0)),dict(t='«رنّة»',k='X',s=84,c=TEAL,on=g(1,0.4),hl=dict(c=LIME)),dict(t='بالكومنت',k='L',s=64,c=WH,on=g(2,0.8))],W/2,1160,t)
    pa=back(prog(t,g(4,1.5),g(4,1.5)+0.35))
    if pa>0:
        f=font('B',54); tw=f.getlength('وجرّبها ببلاش',direction='rtl'); s=lerp(0.6,1,pa)
        lay=Image.new('RGBA',(int(tw+120),110),(0,0,0,0)); dl=ImageDraw.Draw(lay); dl.rounded_rectangle((0,0,lay.width-1,109),55,fill=LIME); dl.text((lay.width/2,58),'وجرّبها ببلاش',font=f,fill=TEAL,anchor='mm',direction='rtl')
        put(c,lay,540,1300,s,a=clamp(pa))
    ornament(ImageDraw.Draw(c),540,1560)
    c=zoom(c,lerp(1.1,1,eo(prog(lt,0,0.5))))
    p=prog(t,s0-0.3,s0+0.25)
    if 0<p<1: c.alpha_composite(Image.new('RGBA',(W,H),(0,0,0,int(255*math.sin(p*math.pi)))))
    return c
def audio():
    b=beat(END,bpm=84,dark=True,amp=0.33); v=vo_track(TM,S,END); fx=abuf(END)
    for k in range(3): addsig(fx,trans('flick',0.1),0.05+k*0.12)
    kinds={1:'air',2:'swell',3:'flick',4:'swell',5:'tape'}
    for k,kd in kinds.items(): addsig(fx,trans(kd,0.11),S[k]-(0.45 if kd=='swell' else 0.2))
    addsig(fx,trans('soft_hit',0.14),S[1]+0.4); addsig(fx,chime(0.22),S[1]+1.6)
    for k in range(int(TM[2]['dur']*2)+2): addsig(fx,click(0.08),S[2]+0.3+k*0.5)
    addsig(fx,trans('soft_hit',0.14),S[3]+TM[3]['dur']*0.88)
    addsig(fx,chime(0.38),S[4]+TM[4]['dur']*0.35); addsig(fx,ding(0.28),END-1.4)
    m=ducked(b,v,0.55); return (m+v+fx*0.7)[:int(END*SR)]
if __name__=='__main__':
    out=sys.argv[1]; only=sys.argv[2:]
    if only:
        for tt in only: scene(float(tt)).convert('RGB').save(f'/tmp/w/stillD_{tt}.jpg',quality=85)
        print([round(s,2) for s in S],END); sys.exit()
    write_wav('/tmp/w/D.wav',audio())
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-i','/tmp/w/D.wav','-c:v','libx264','-preset','medium','-crf','20','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',out],stdin=subprocess.PIPE)
    for f in range(int(END*FPS)):
        p.stdin.write(grain(scene(f/FPS),f,0.4).tobytes())
    p.stdin.close(); p.wait(); print('END',END)
