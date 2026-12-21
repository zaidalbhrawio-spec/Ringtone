import sys, json, math, random, subprocess, numpy as np
sys.path.insert(0,'/tmp/w/src')
from lib2 import *
TM=json.load(open('/tmp/w/vo/timing.json'))['C']
GAP=[0.35,0.3,0.3,0.35,0.35,0.4]
S=[0.15]
for i in range(6): S.append(S[-1]+TM[i]['dur']+GAP[i])
END=S[6]+TM[6]['dur']+1.6
def TB5():
    ws=TM[5]['words']; return S[5]+(ws[-1][1] if ws else 0.72)
def on(li,frac): return S[li]+TM[li]['dur']*frac
def wt(li,idx,n):  # onset of word idx of n using STT if counts match
    ws=TM[li]['words']
    if len(ws)==n: return S[li]+ws[idx][1]
    return S[li]+TM[li]['dur']*idx/n*0.9
def W_(t,k,s,c,li,idx,n,**kw): d=dict(t=t,k=k,s=s,c=c,on=wt(li,idx,n)); d.update(kw); return d
# ---------- static background ----------
def make_bg():
    bg=Image.new('RGBA',(W,H),CREAM+(255,)); d=ImageDraw.Draw(bg)
    n=(np.random.default_rng(3).normal(0,1,(H//4,W//4))*6).astype(np.int16)
    a=np.array(bg).astype(np.int16); a[...,:3]+=np.kron(n,np.ones((4,4),np.int16))[:H,:W,None]; bg=Image.fromarray(a.clip(0,255).astype(np.uint8)); d=ImageDraw.Draw(bg)
    for x in range(0,W,90): d.line([(x,0),(x,H)],fill=(226,221,210),width=1)
    for y in range(0,H,90): d.line([(0,y),(W,y)],fill=(226,221,210),width=1)
    m=(70,150,W-70,H-170); L=36
    for (x,y,sx,sy) in ((m[0],m[1],1,1),(m[2],m[1],-1,1),(m[0],m[3],1,-1),(m[2],m[3],-1,-1)):
        d.line([(x,y),(x+sx*L,y)],fill=CH,width=2); d.line([(x,y),(x,y+sy*L)],fill=CH,width=2)
    for i,lab in enumerate(['X1','X2','X3','X4']): d.text((200+i*230,118),lab,font=font('MONO',20),fill=(120,115,105),anchor='mm')
    for (x,y) in ((150,250),(930,250),(150,1680),(930,1680)):
        d.line([(x-12,y),(x+12,y)],fill=(130,125,115),width=1); d.line([(x,y-12),(x,y+12)],fill=(130,125,115),width=1)
    v=Image.new('RGBA',(700,40),(0,0,0,0)); ImageDraw.Draw(v).text((0,0),'RANNEH / ORDER-READY SYSTEM / AMMAN 2026',font=font('MONO',20),fill=(140,135,125)); bg.alpha_composite(v.rotate(90,expand=True),(30,600))
    d.text((W-110,1700),'رنّة (اسم): إشعار بيوصل تليفون الزبون أول ما يجهز طلبه.',font=font('L',22),fill=(110,105,95),anchor='ra',direction='rtl')
    d.text((110,1700),'FIG. 0%d',font=font('MONO',20),fill=(110,105,95),anchor='la')
    return bg
BG=make_bg()
random.seed(4)
SH=[(random.uniform(-1,1),random.uniform(-0.3,0.9),random.uniform(18,60),random.uniform(0,6.28),random.uniform(-4,4)) for _ in range(18)]
def shards(c,t,cx,cy,t0,slow=1.0):
    if t<t0: return
    dt=(t-t0); d=ImageDraw.Draw(c,'RGBA')
    for (vx,vy,sz,ang,spin) in SH:
        k=900*(1-math.exp(-dt*3))*slow+40*dt
        x=cx+vx*k; y=cy+vy*k+120*dt*dt; a=ang+spin*dt
        pts=[(x+sz*math.cos(a+o),y+sz*0.7*math.sin(a+o)) for o in (0,2.3,4.1)]
        d.polygon(pts,fill=(255,255,255,90),outline=(120,130,130,160)); d.line([pts[0],pts[1]],fill=(255,255,255,230),width=2)
def marker_line(c,x0,x1,y,p,col=TEAL,w=10):
    if p<=0: return
    d=ImageDraw.Draw(c); xe=x0+(x1-x0)*p; pts=[(x0+(xe-x0)*i/20,y+3*math.sin(i*1.3)) for i in range(21)]
    d.line(pts,fill=col,width=w,joint='curve')
def marker_ellipse(c,box,p,col=TEAL,w=7):
    if p<=0: return
    d=ImageDraw.Draw(c); cx,cy=(box[0]+box[2])/2,(box[1]+box[3])/2; rx,ry=(box[2]-box[0])/2,(box[3]-box[1])/2
    n=int(60*p)+2; pts=[(cx+rx*(1+0.04*math.sin(i*0.4))*math.cos(-1.2+i/60*2*math.pi*1.08),cy+ry*math.sin(-1.2+i/60*2*math.pi*1.08)) for i in range(n)]
    d.line(pts,fill=col,width=w,joint='curve')
def entry(t,s0):  # whip-in scale/blur
    p=prog(t,s0,s0+0.28); return lerp(1.22,1.0,eo(p)), 10*(1-eo(p))
def ticket(num='47',stain=0.0,fold=0.0,w=360,h=560):
    im=Image.new('RGBA',(w,h+30),(0,0,0,0)); d=ImageDraw.Draw(im)
    pts=[(0,0),(w,0)]+[(w-k*(w/12),h+(14 if k%2 else 0)) for k in range(13)]
    d.polygon(pts,fill=(252,251,246))
    d.text((w/2,60),'رقم طلبك',font=font('R',36),fill=(90,90,90),anchor='mm',direction='rtl')
    d.text((w/2,230),num,font=font('O',190),fill=CH,anchor='mm')
    for k in range(5): d.line([(40,360+k*32),(w-40-((k*53)%90),360+k*32)],fill=(185,185,180),width=6)
    d.text((w/2,h-40),'ORDER #'+num+'  ·  12:47',font=font('MONO',22),fill=(120,120,115),anchor='mm')
    if stain>0:
        st=Image.new('RGBA',im.size,(0,0,0,0)); ds=ImageDraw.Draw(st); rr=random.Random(5)
        for k in range(14):
            x=w*0.6+rr.uniform(-90,90); y=h*0.45+rr.uniform(-120,120); r=rr.uniform(12,70)*stain
            ds.ellipse((x-r,y-r,x+r,y+r),fill=(110,60,25,150))
        ds.ellipse((w*0.6-120*stain,h*0.45-120*stain,w*0.6+120*stain,h*0.45+120*stain),outline=(90,45,15,170),width=8)
        st=st.filter(ImageFilter.GaussianBlur(3)); im.alpha_composite(st)
        im.putalpha(ImageChops.multiply(im.getchannel('A'),Image.new('RGBA',im.size,(0,0,0,0)).getchannel('A').point(lambda v:255)))
    if fold>0:
        top=im.crop((0,0,w,h//2)); bot=im.crop((0,h//2,w,h+30))
        sh=int((h//2)*(1-fold)); 
        top2=top.resize((w,max(1,sh)),Image.BILINEAR); dk=Image.new('RGBA',top2.size,(0,0,0,int(90*fold))); top2=Image.alpha_composite(top2,Image.composite(dk,Image.new('RGBA',top2.size,(0,0,0,0)),top2.getchannel('A')))
        out=Image.new('RGBA',im.size,(0,0,0,0)); out.alpha_composite(bot,(0,h//2)); out.alpha_composite(top2,(0,h//2-sh)); im=out
    return im
def pocket(c,cx,cy,a):
    if a<=0: return
    d=ImageDraw.Draw(c,'RGBA'); col=TEAL+(int(255*a),)
    pts=[(cx-260,cy-200),(cx+260,cy-200),(cx+230,cy+170),(cx,cy+250),(cx-230,cy+170)]
    d.polygon(pts,fill=(232,228,218,int(255*a)),outline=col,width=5)
    for k in range(len(pts)):
        x0,y0=pts[k]; x1,y1=pts[(k+1)%len(pts)]
        for j in range(0,20,2):
            u0,u1=j/20,(j+1)/20; d.line([(x0+(x1-x0)*u0,y0+(y1-y0)*u0+0),(x0+(x1-x0)*u1,y0+(y1-y0)*u1)],fill=(0,70,70,int(160*a)),width=2) if k==0 else None
    d.line([(cx-260,cy-165),(cx+260,cy-165)],fill=(0,70,70,int(120*a)),width=2)
def frame(t):
    c=BG.copy(); i=max(0,sum(1 for s in S if t>=s)-1); s0=S[i]; lt=t-s0; d=ImageDraw.Draw(c,'RGBA')
    if i==0:
        n=len(TM[0]['words'])
        p=eo5(prog(t,0,0.4)); tk=ticket(); shadow(c,540,1440,330,50,0.22*p)
        put(c,tk,540,lerp(-400,1130,p),1,lerp(-25,-4,p))
        draw_words(c,[dict(t='رقم',k='L',s=80,c=CH,on=0.0),dict(t='47',k='X',s=120,c=TEAL,on=S[0]+0.25,pop=0.3)],W/2,470,t)
        draw_words(c,[dict(t='وينه؟',k='B',s=96,c=CH,on=S[0]+TM[0]['words'][-1][1] if TM[0]['words'] else 1.2)],W/2,640,t)
        marker_ellipse(c,(380,920,700,1110),eo(prog(t,0.9,1.4)),col=RED,w=8)
        sc2,bl=entry(t,0); return zoom(c,sc2*(1+0.03*lt),blur=bl)
    if i==1:
        n=len(TM[1]['words']); put(c,ticket(),540,1130,1,-4)
        dp=eo(prog(lt,0.2,0.7))
        if dp>0:
            d.line([(330,1450),(330,1450)],fill=CH); x0,x1=360,720
            d.line([(x0,1480),(x0+(x1-x0)*dp,1480)],fill=CH,width=2); d.line([(x0,1465),(x0,1495)],fill=CH,width=2)
            if dp>=1: d.line([(x1,1465),(x1,1495)],fill=CH,width=2); d.text((540,1520),'ورقة صغيرة… بتضيع بسهولة',font=font('MONO',24) if False else font('L',28),fill=(110,105,95),anchor='mm',direction='rtl')
            d.line([(800,840),(800,840+580*dp)],fill=CH,width=2)
        ws=[dict(t=w,k='L' if j<2 else 'B',s=70,c=CH if j<3 else TEAL,on=S[1]+(TM[1]['words'][j][1] if len(TM[1]['words'])==3 else j*0.5)) for j,w in enumerate(['الورقة','اللي','أعطيتها'])]
        draw_words(c,ws[:3],W/2,450,t); draw_words(c,[dict(t='لزبونك…',k='B',s=84,c=TEAL,on=S[1]+1.2)],W/2,580,t)
        sc2,bl=entry(t,s0); return zoom(c,sc2*(1+0.03*lt),blur=bl)
    if i==2:
        fp=eio(prog(lt,0.0,0.5)); ip=eio(prog(lt,0.5,1.1))
        pocket(c,540,1230,eo(prog(lt,0,0.3)))
        tk=ticket(fold=fp*0.95); y=lerp(1050,1180,ip)
        lay=Image.new('RGBA',(W,H),(0,0,0,0)); put(lay,tk,540,y,lerp(1,0.8,ip),-4)
        if ip>0:
            m=Image.new('L',(W,H),255); ImageDraw.Draw(m).rectangle((0,1060,W,H),fill=int(255*(1-ip)))
            lay.putalpha(ImageChops.multiply(lay.getchannel('A'),m))
        c.alpha_composite(lay)
        draw_words(c,[dict(t='انطوت',k='X',s=120,c=CH,on=S[2]),dict(t='بجيبته…',k='L',s=80,c=CH,on=S[2]+0.45)],W/2,520,t)
        sc2,bl=entry(t,s0); return zoom(c,sc2*(1+0.03*lt),blur=bl)
    if i==3:
        n=len(TM[3]['words'])
        fp=eo(prog(lt,0,0.8)); x=lerp(150,540,fp); y=lerp(1500,1180,fp)-260*math.sin(fp*math.pi); rot=lerp(160,-8,fp)
        for k in range(4):
            yy=900+k*90; a=int(160*(1-prog(lt,0.5,1.0)))
            if a>0: d.line([(80+k*30,yy),(420+k*40,yy-20)],fill=CH+(a,),width=3)
        tb=S[3]+TM[3]['dur']*0.55; stn=eo(prog(t,tb,tb+0.4))
        shadow(c,x,1450,300,40,0.2); put(c,ticket(stain=stn),x,y,0.9,rot)
        cp=eo(prog(t,tb-0.35,tb)); put(c,sprite('cup_white',300),840,1520,1,lerp(0,-35,cp))
        draw_words(c,[dict(t='طارت',k='B',s=84,c=CH,on=S[3]),dict(t='عالطاولة…',k='L',s=72,c=CH,on=S[3]+0.4)],W/2,420,t)
        draw_words(c,[dict(t='وانكبّ',k='L',s=72,c=CH,on=tb-0.3),dict(t='عليها',k='L',s=72,c=CH,on=tb-0.1),dict(t='قهوة',k='X',s=100,c=RED,on=tb+0.1,pop=0.3)],W/2,560,t)
        sc2,bl=entry(t,s0); return zoom(c,sc2*(1+0.03*lt),blur=bl)
    if i==4:
        rr=random.Random(8)
        for k,num in enumerate(['46','52','38','49','61','44','55']):
            x=180+(k%3)*360+rr.uniform(-40,40)+(180 if k>=6 else 0); y=900+(k//3)*330+rr.uniform(-30,30)
            put(c,ticket(num),x,y,0.42,rr.uniform(-25,25))
        mp=eio(prog(lt,0.1,TM[4]['dur']+0.3)); mx=lerp(250,830,mp); my=lerp(950,1350,mp)+90*math.sin(mp*6)
        R=246; mask=Image.new('L',(W,H),0); ImageDraw.Draw(mask).ellipse((mx-R,my-R,mx+R,my+R),fill=255)
        zc=zoom(c,1.4,mx,my).transform((W,H),Image.AFFINE,(1,0,W/2-mx,0,1,H/2-my),Image.BILINEAR)
        put(c,sprite('magnifier',720,thr=200),mx+52,my+52,1); c.paste(zc,(0,0),mask)
        n=len(TM[4]['words'])
        draw_words(c,[dict(t='وهو؟',k='L',s=80,c=CH,on=S[4])],W/2,420,t)
        draw_words(c,[dict(t='ما',k='X',s=110,c=CH,on=S[4]+0.6),dict(t='سمع',k='X',s=110,c=CH,on=S[4]+0.8),dict(t='رقمه',k='X',s=110,c=TEAL,on=S[4]+1.1,hl=dict(c=LIME))],W/2,600,t)
        sc2,bl=entry(t,s0); return zoom(c,sc2*(1+0.02*lt),blur=bl)
    if i==5:
        ws=TM[5]['words']
        draw_words(c,[dict(t='مع',k='L',s=76,c=CH,on=S[5]),dict(t='رنّة،',k='X',s=100,c=TEAL,on=S[5]+0.3)],W/2,400,t)
        draw_words(c,[dict(t=w,k='L',s=60,c=CH,on=S[5]+0.8+j*0.25) for j,w in enumerate(['رقمه','على','تليفونه…'])],W/2,520,t)
        draw_words(c,[dict(t='ما',k='X',s=84,c=TEAL,on=S[5]+2.0,hl=dict(c=LIME)),dict(t='بيضيع',k='X',s=84,c=TEAL,on=S[5]+2.2,hl=dict(c=LIME))],W/2,650,t)
        bw=eo(prog(lt,0,0.4))
        for (x,y,sx,sy) in ((250,800,1,1),(830,800,-1,1),(250,1720,1,-1),(830,1720,-1,-1)):
            d.line([(x,y),(x+sx*70*bw,y)],fill=CH,width=4); d.line([(x,y),(x,y+sy*70*bw)],fill=CH,width=4)
        pdp=eo5(prog(lt,0.25,0.65)); y=lerp(-500,1270,pdp)
        shadow(c,540,1690,380*lerp(0.4,1,pdp),50,0.3*pdp); put(c,sprite('phone47',800),540,y,1,lerp(-8,0,pdp))
        return zoom(c,lerp(1.15,1.0,eo(prog(lt,0,0.5)))*(1+0.02*lt))
    # CTA
    d=ImageDraw.Draw(c,'RGBA'); cx,cy=540,1030; ang=t*25
    ap=eo(prog(lt,0,0.4))
    for k in range(72):
        if k%2: continue
        a0=math.radians(ang+k*5); r=330*lerp(0.7,1,ap)
        d.arc((cx-r,cy-r,cx+r,cy+r),math.degrees(a0),math.degrees(a0)+3,fill=CH+(int(200*ap),),width=3)
    r2=380*lerp(0.7,1,ap)
    for k in range(24):
        a=math.radians(-ang*0.5+k*15); d.line([(cx+r2*math.cos(a),cy+r2*math.sin(a)),(cx+(r2-18)*math.cos(a),cy+(r2-18)*math.sin(a))],fill=TEAL+(int(220*ap),),width=3)
    put(c,sprite('qrstand',470),cx,cy+10,lerp(0.7,1,back(prog(lt,0.05,0.45))),a=ap)
    ws=TM[6]['words']; n=8
    draw_words(c,[dict(t='بدك',k='B',s=74,c=CH,on=on(6,0)),dict(t='تجرّبها',k='B',s=74,c=CH,on=on(6,0.1)),dict(t='ببلاش',k='B',s=74,c=TEAL,on=on(6,0.22)),dict(t='لمحلّك؟',k='B',s=74,c=CH,on=on(6,0.32))],W/2,380,t)
    draw_words(c,[dict(t='اكتب',k='L',s=66,c=CH,on=on(6,0.5)),dict(t='«رنّة»',k='X',s=84,c=TEAL,on=on(6,0.6),hl=dict(c=LIME)),dict(t='بالكومنت',k='L',s=66,c=CH,on=on(6,0.72))],W/2,520,t)
    pp=eo(prog(lt,0.4,0.8)); 
    if pp>0:
        y=1470; d.rounded_rectangle((180,y-55,900,y+55),55,fill=(255,255,255,int(255*pp)),outline=(200,195,185,int(255*pp)),width=2)
        typed='رنّة'[:int(clamp((t-on(6,0.62))/0.5)*4+0.0001)] if t>on(6,0.62) else ''
        if typed: d.text((820,y),typed,font=font('B',50),fill=CH,anchor='rm',direction='rtl')
        tw=font('B',50).getlength(typed,direction='rtl') if typed else 0
        if int(t*2.5)%2==0: d.line([(820-tw-8,y-30),(820-tw-8,y+30)],fill=TEAL,width=3)
        if not typed: d.text((820,y),'أضف تعليق…',font=font('L',40),fill=(160,155,145,int(255*pp)),anchor='rm',direction='rtl')
        d.ellipse((205,y-38,281,y+38),fill=TEAL+(int(255*pp),)); d.polygon([(258,y),(228,y-17),(228,y+17)],fill=LIME)
    return zoom(c,lerp(1.15,1.0,eo(prog(lt,0,0.45))))
def audio():
    b=beat(END,bpm=100,amp=0.33); v=vo_track(TM,S,END); fx=abuf(END)
    addsig(fx,paper(0.22,0.3),0.1); addsig(fx,trans('soft_hit',0.16),0.4)
    kinds=['flick','air','slide','air','swell','tape']
    for k,s in enumerate(S[1:]): addsig(fx,trans(kinds[k],0.11),s-(0.45 if kinds[k]=='swell' else 0.2))
    addsig(fx,paper(0.25,0.5),S[2]+0.05); addsig(fx,trans('air',0.1),S[3]+0.1)
    tb=S[3]+TM[3]['dur']*0.55; addsig(fx,trans('soft_hit',0.14),tb); addsig(fx,paper(0.15,0.3),tb)
    addsig(fx,trans('soft_hit',0.18),S[5]+0.65); addsig(fx,chime(0.35),S[5]+0.75)
    for k in range(4): addsig(fx,click(0.12),on(6,0.62)+k*0.125)
    addsig(fx,chime(0.25),END-1.2)
    m=ducked(b,v,0.55); return (m+v+fx*0.7)[:int(END*SR)]
if __name__=='__main__':
    out=sys.argv[1]; only=sys.argv[2:] 
    if only:
        for tt in only: frame(float(tt)).convert('RGB').save(f'/tmp/w/stillC_{tt}.jpg',quality=85)
        sys.exit()
    write_wav('/tmp/w/C.wav',audio())
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-i','/tmp/w/C.wav','-c:v','libx264','-preset','medium','-crf','20','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',out],stdin=subprocess.PIPE)
    N=int(END*FPS)
    for f in range(N):
        im=grain(frame(f/FPS),f,0.35); p.stdin.write(im.tobytes())
    p.stdin.close(); p.wait(); print('END',END)
