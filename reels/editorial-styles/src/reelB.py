import sys, json, math, random, subprocess, numpy as np
sys.path.insert(0,'/tmp/w/src')
from lib2 import *
TM=json.load(open('/tmp/w/vo/timing.json'))['B']
GAP=[0.35,0.4,0.3,0.3,0.45,0.35]
S=[0.35]
for i in range(6): S.append(S[-1]+TM[i]['dur']+GAP[i])
END=S[6]+TM[6]['dur']+1.6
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
def scene(t):
    i=max(0,sum(1 for s in S if t>=s)-1)
    if t<S[0]: i=0
    s0=S[i]; lt=t-s0
    if i==0:
        c=DARK.copy(); d=ImageDraw.Draw(c); n=7
        bp=back(prog(t,0,0.45)); fl=math.sin(t*1.6)*10
        hitk=prog(t,0.05,0.12)-prog(t,0.12,0.3)
        shadow(c,540,1330,520,60,0.5); put(c,sprite('bell',560,thr=200),540,1050+fl+8*hitk,lerp(0.5,1,bp),2*math.sin(t*30)*math.exp(-t*3))
        draw_words(c,[dict(t='ما',k='B',s=96,c=WH,on=wt(0,0,n)),dict(t='بدّك',k='B',s=96,c=WH,on=wt(0,1,n)),dict(t='تصرّخ!',k='X',s=108,c=LIME,on=wt(0,2,n),pop=0.3)],W/2,340,t)
        bp2=eo(prog(t,wt(0,3,n)-0.1,wt(0,3,n)+0.3))
        if bp2>0: d.rectangle((W/2+330-660*bp2,400,W/2+330,470),fill=TEAL)
        ws=[dict(t=w,k='R',s=42,c=WH,on=wt(0,3+j,n)) for j,w in enumerate(['عشان','زبونك','يسمع','اسمه'])]
        draw_words(c,ws,W/2,450,t,dy=10)
        if t>1.2:
            a=prog(t,1.2,1.6)
            for k,l in enumerate(['هدفك مش إنك تعلّي صوتك…','هدفك إنه يوصل للزبون الصح.']): d.text((900,1420+k*40),l,font=font('L',28),fill=(170,170,165,int(255*a)),anchor='ra',direction='rtl')
        ornament(d,540,1560); slashes(c,t,0.4,1)
        sc,bl=lerp(1.12,1,eo(prog(t,0,0.4))),0
        return zoom(c,sc*(1+0.02*t))
    if i==1:
        c=DARK.copy(); d=ImageDraw.Draw(c); n=7
        fl=math.sin(t*1.5)*8; shadow(c,540,1200,460,50,0.5); put(c,sprite('cup_gold',430,thr=200),540,1000+fl,lerp(0.7,1,back(prog(lt,0,0.4))),lerp(-6,0,eo(prog(lt,0,0.5))))
        for k,(x,y,tx) in enumerate(((300,830,'الدور؟'),(790,900,'خلص؟'),(320,1170,'وين طلبي؟'),(770,1240,'لإيمتى؟'))):
            a=eo(prog(lt,0.3+k*0.35,0.6+k*0.35)); pill(c,x+6*math.sin(t*1.3+k),y+6*math.cos(t*1.1+k)-20*(1-a),tx,a)
        draw_words(c,[dict(t='بدّك',k='X',s=100,c=WH,on=wt(1,0,n)),dict(t='تفهم',k='X',s=100,c=LIME,on=wt(1,1,n))],W/2,380,t)
        draw_words(c,[dict(t=w,k='L',s=58,c=WH if j<3 else GREY,on=wt(1,2+j,n)) for j,w in enumerate(['شو','بيدور','براسه','وهو','مستني'])],W/2,500,t)
        ornament(d,540,1560); slashes(c,t,s0+0.2,-1)
        sc,bl=entry(t,s0); return zoom(c,sc*(1+0.02*lt),blur=bl)
    if i==2:
        c=CREAMBG.copy(); n=len(TM[2]['words'])
        # gap with pager peeking
        g0,g1=450,630; op=eo(prog(lt,0.1,0.6))
        gl=int(540-90*op); gr=int(540+90*op)
        gap=Image.new('RGBA',(W,H),(0,0,0,0)); dg=ImageDraw.Draw(gap); dg.rectangle((gl,0,gr,H),fill=(14,14,16,255))
        c.alpha_composite(gap)
        pk=eo(prog(lt,0.5,1.2)); pg=sprite('pager',440).rotate(8,Image.BICUBIC,expand=True)
        put(c,pg,lerp(300,560,pk),1010,1)
        # panels on top (left panel covers pager partially)
        sh=Image.new('RGBA',(W,H),(0,0,0,0)); ImageDraw.Draw(sh).rectangle((gl-30,0,gl,H),fill=(0,0,0,70)); sh=sh.filter(ImageFilter.GaussianBlur(14)); 
        lp_=CREAMBG.crop((0,0,gl,H)); c.alpha_composite(sh); c.paste(lp_,(0,0)); c.paste(CREAMBG.crop((gr,0,W,H)),(gr,0))
        ImageDraw.Draw(c).line([(gl,0),(gl,H)],fill=(200,190,175),width=2)
        # right panel text
        d=ImageDraw.Draw(c)
        if lt>0.2: d.text((1000,700),'”',font=font('SB',150),fill=CH,anchor='rs')
        draw_words(c,[dict(t='هو',k='B',s=50,c=RED,on=wt(2,0,n)),dict(t='مش',k='B',s=50,c=RED,on=wt(2,1,n)),dict(t='زعلان',k='B',s=50,c=RED,on=wt(2,2,n))],1000,790,t,align='r')
        draw_words(c,[dict(t='من',k='B',s=50,c=CH,on=wt(2,3,n)),dict(t='الانتظار',k='B',s=50,c=CH,on=wt(2,4,n))],1000,860,t,align='r')
        draw_words(c,[dict(t='زعلان',k='S',s=54,c=CH,on=wt(2,5,n)),dict(t='إنه',k='S',s=54,c=CH,on=wt(2,6,n))],400,1180,t,align='r')
        draw_words(c,[dict(t='مش',k='SB',s=62,c=TEAL,on=wt(2,7,n)),dict(t='عارف',k='SB',s=62,c=TEAL,on=wt(2,8,n))],400,1260,t,align='r')
        draw_words(c,[dict(t='لإيمتى',k='SB',s=78,c=RED,on=wt(2,9,n),pop=0.3)],400,1360,t,align='r')
        c=zoom(c,1+0.02*lt); return flash(c,t,s0,0.3)
    if i==3:
        c=CREAMBG.copy(); d=ImageDraw.Draw(c,'RGBA'); n=len(TM[3]['words'])
        sw=eo(prog(lt,0,0.5)); 
        r=420*sw; d.ellipse((450-r,1080-r,450+r,1080+r),fill=LIME+(235,))
        fp=back(prog(lt,0.05,0.5)); fr=sprite('frame',760); ph=sprite('phone',560,thr=200)
        lay=Image.new('RGBA',(fr.width+40,fr.height+40),(0,0,0,0)); lay.alpha_composite(fr,(20,20)); lay.alpha_composite(ph,((lay.width-ph.width)//2,(lay.height-ph.height)//2))
        shadow(c,470,1450,560,60,0.22); put(c,lay,450,1060,lerp(0.7,1,fp),lerp(14,7,fp))
        draw_words(c,[dict(t='احكي',k='L',s=58,c=CH,on=wt(3,0,n)),dict(t='معه',k='L',s=58,c=CH,on=wt(3,1,n))],W/2,330,t)
        draw_words(c,[dict(t='باللي',k='SB',s=92,c=TEAL,on=wt(3,2,n)),dict(t='بدّه',k='SB',s=92,c=TEAL,on=wt(3,3,n)),dict(t='إياه',k='SB',s=92,c=RED,on=wt(3,4,n))],W/2,470,t)
        ta=prog(t,wt(3,5,n),wt(3,5,n)+0.3)
        if ta>0:
            d.text((985,930),'إشعار',font=font('B',40),fill=TEAL+(int(255*ta),),anchor='ra',direction='rtl')
            d.line([(985,950),(860,950)],fill=TEAL+(int(255*ta),),width=2)
            for k,l in enumerate(['على تليفونه،','بدون تطبيق،','أول ما يجهز طلبه.']): d.text((985,1000+k*36),l,font=font('L',26),fill=(70,70,70,int(255*prog(t,wt(3,5,n)+0.15*k,wt(3,5,n)+0.15*k+0.3))),anchor='ra',direction='rtl')
        sc,bl=entry(t,s0); return zoom(c,sc*(1+0.02*lt),blur=bl)
    if i==4:
        c=DARK.copy(); d=ImageDraw.Draw(c); n=len(TM[4]['words'])
        draw_words(c,[dict(t='وحوّل',k='X',s=92,c=WH,on=wt(4,0,n)),dict(t='هالدقايق',k='X',s=92,c=WH,on=wt(4,1,n))],W/2,400,t)
        tb=wt(4,2,n); p=eo(prog(t,tb,tb+0.35))
        if p>0:
            im,ox,oy,wd=word_img('لزبون راجع','SB',150,LIME); s=lerp(1.35,1,p)
            put(c,im,W/2,600,s,a=p,blur=12*(1-p))
        cp=eo5(prog(lt,0.15,0.6)); y=lerp(-200,1150,cp); put(c,sprite('coins',520,thr=200),540,y,1,0,blur=14*(1-cp)*(cp<1))
        ornament(d,540,1560); slashes(c,t,s0+0.3,1)
        sc,bl=entry(t,s0); c=zoom(c,sc*(1+0.02*lt),blur=bl); return c
    if i==5:
        c=CREAMBG.copy(); d=ImageDraw.Draw(c); n=len(TM[5]['words'])
        qa=prog(lt,0,0.3); d.text((960,650),'”',font=font('SB',190),fill=CH+(int(255*qa),),anchor='rs')
        d=ImageDraw.Draw(c,'RGBA')
        l1=[dict(t='لأنه',k='M',s=58,c=CH,on=on(5,0.0)),dict(t='الكافيه',k='M',s=58,c=CH,on=on(5,0.08)),dict(t='الشاطر',k='M',s=58,c=CH,on=on(5,0.18))]
        l2=[dict(t=w,k='M',s=58,c=LG,on=on(5,0.3+0.08*j),hl=dict(c=CH,d=-0.05)) for j,w in enumerate(['ما','بيصرّخ','على','زبونه…'])]
        l3=[dict(t='بيبعتله',k='M',s=58,c=CH,on=on(5,0.66)),dict(t='رنّة',k='Q',s=96,c=TEAL,on=on(5,0.8),pop=0.3)]
        draw_words(c,l1,960,760,t,align='r'); draw_words(c,l2,960,860,t,align='r'); draw_words(c,l3,960,980,t,align='r')
        ia=prog(lt,0.6,1.0)
        d.line([(120,1380),(960,1380)],fill=(120,110,95,int(200*ia)),width=1)
        for k,(a,b) in enumerate((('الخدمة','إشعار «طلبك جاهز» على تليفون الزبون'),('لمين','كافيهات، مطاعم، عيادات'),('التجربة','ببلاش'))):
            d.text((960,1420+k*44),a,font=font('B',24),fill=(90,80,70,int(255*ia)),anchor='ra',direction='rtl'); d.text((800,1420+k*44),b,font=font('L',24),fill=(90,80,70,int(255*ia)),anchor='ra',direction='rtl')
        c=zoom(c,1+0.015*lt); return flash(c,t,s0,0.3)
    c=DARK.copy(); d=ImageDraw.Draw(c,'RGBA'); n=len(TM[6]['words'])
    lg=Image.open('/mnt/project-files/brand/vertical_light.png').convert('RGBA'); lg=lg.resize((int(lg.width*360/lg.height),360),Image.LANCZOS)
    put(c,lg,540,760,lerp(0.6,1,back(prog(lt,0,0.5))),a=prog(lt,0,0.3))
    draw_words(c,[dict(t='اكتب',k='L',s=64,c=WH,on=wt(6,0,n)),dict(t='«رنّة»',k='X',s=84,c=TEAL,on=wt(6,1,n),hl=dict(c=LIME)),dict(t='بالكومنت',k='L',s=64,c=WH,on=wt(6,2,n))],W/2,1160,t)
    pa=back(prog(t,wt(6,4,n),wt(6,4,n)+0.35))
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
    b=beat(END,bpm=88,dark=True,amp=0.33); v=vo_track(TM,S,END); fx=abuf(END)
    addsig(fx,ding(0.4),0.05); addsig(fx,trans('soft_hit',0.16),wt(0,2,len(TM[0]['words'])))
    kinds={1:'air',2:'swell',3:'flick',4:'slide',5:'swell',6:'tape'}
    for k,kd in kinds.items(): addsig(fx,trans(kd,0.11),S[k]-(0.45 if kd=='swell' else 0.2))
    for k in range(4): addsig(fx,click(0.1),S[1]+0.3+k*0.35)
    addsig(fx,paper(0.22,0.5),S[2]+0.1); addsig(fx,trans('soft_hit',0.14),wt(2,9,len(TM[2]['words'])))
    addsig(fx,chime(0.25),S[3]+0.5)
    for k in range(5): addsig(fx,click(0.15),S[4]+0.6+k*0.05)
    addsig(fx,trans('soft_hit',0.18),wt(4,2,len(TM[4]['words'])))
    addsig(fx,chime(0.35),on(5,0.8)); addsig(fx,ding(0.28),END-1.4)
    m=ducked(b,v,0.55); return (m+v+fx*0.7)[:int(END*SR)]
if __name__=='__main__':
    out=sys.argv[1]; only=sys.argv[2:]
    if only:
        for tt in only: scene(float(tt)).convert('RGB').save(f'/tmp/w/stillB_{tt}.jpg',quality=85)
        print([round(s,2) for s in S],END); sys.exit()
    write_wav('/tmp/w/B.wav',audio())
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-i','/tmp/w/B.wav','-c:v','libx264','-preset','medium','-crf','20','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',out],stdin=subprocess.PIPE)
    for f in range(int(END*FPS)):
        p.stdin.write(grain(scene(f/FPS),f,0.4).tobytes())
    p.stdin.close(); p.wait(); print('END',END)
