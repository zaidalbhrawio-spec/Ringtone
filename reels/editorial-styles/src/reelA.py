import sys, json, math, random, subprocess, numpy as np
sys.path.insert(0,'/tmp/w/src')
from lib2 import *
TM=json.load(open('/tmp/w/vo/timing.json'))['A']
GAP=[0.3,0.25,0.3,0.3,0.3,0.7]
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
def frame(t):
    c=BG.copy(); i=sum(1 for s in S if t>=s)-1; i=max(0,i); s0=S[i]; lt=t-s0
    if i==0:
        n=7; ws=[W_('محلّك','L',60,CH,0,0,n),W_('صوته','L',60,CH,0,1,n),W_('عالي…','B',60,CH,0,2,n)]
        draw_words(c,ws,W/2,430,t)
        ws2=[W_('وزبونك','B',70,CH,0,3,n),W_('مش','X',88,TEAL,0,4,n,hl=dict(c=LIME)),W_('سامع','X',88,TEAL,0,5,n,hl=dict(c=LIME)),W_('اسمه','B',70,CH,0,6,n)]
        tb=wt(0,5,n)
        draw_words(c,ws2,W/2,590,t)
        p=prog(t,0,0.35); amp=3*(1-prog(t,tb,tb+0.2))
        rot=amp*math.sin(t*40); sc=lerp(0.6,1,back(p))*(1-0.25*eo(prog(t,tb,tb+0.4)))
        if t<tb+0.5:
            d=ImageDraw.Draw(c)
            for k in range(3):
                r=120+((t*2.2+k/3)%1)*260; al=int(200*(1-((t*2.2+k/3)%1)))
                d.arc((300-r+520,1150-r,300+r+520,1150+r),150,210,fill=TEAL+(al,),width=6) if False else None
            shadow(c,540,1460,560,70,0.25)
            put(c,sprite('megaphone',640),540,1150,sc,rot,a=1-prog(t,tb+0.1,tb+0.5),blur=10*prog(t,tb,tb+0.5))
            # sound waves out of horn (horn points right)
            for k in range(3):
                ph=(t*2.5+k/3)%1; r=60+ph*220; al=int(230*(1-ph)*(1-prog(t,tb,tb+0.2)))
                ImageDraw.Draw(c,'RGBA').arc((860-r,1110-r,860+r,1110+r),-40,40,fill=TEAL+(al,),width=7)
        shards(c,t,540,1150,tb+0.05)
        sc2,bl=entry(t,0)
        return zoom(c,sc2*(1+0.03*lt),blur=bl)
    if i==1:
        shards(c,t+0.6,540,1150,S[1]-1.2,slow=0.3)
        n=3; ws=[W_('والمشكلة','L',72,CH,1,0,n),W_('مش','L',72,CH,1,1,n)]
        draw_words(c,ws,W/2,760,t)
        w3=[W_('بالموظف','X',130,CH,1,2,n)]; pos,tot=draw_words(c,w3,W/2,960,t)
        x,y,wd=pos[0]; marker_line(c,x+wd+20,x-20,925,eo(prog(t,w3[0]['on']+0.3,w3[0]['on']+0.6)),col=TEAL,w=12)
        ImageDraw.Draw(c).text((W/2,1090),'— مش الحلّ إنك تغيّر موظفينك',font=font('L',34),fill=(110,105,95),anchor='mm',direction='rtl') if lt>0.8 else None
        sc2,bl=entry(t,s0); return zoom(c,sc2*(1+0.03*lt),blur=bl)
    if i==2:
        n=2; draw_words(c,[W_('المشكلة','L',72,CH,2,0,n)],W/2,430,t)
        draw_words(c,[W_('بالطريقة','X',140,TEAL,2,1,n,pop=0.25)],W/2,620,t)
        tb=wt(2,1,n)+0.15
        pd=eo5(prog(lt,0.0,0.35)); y=lerp(-300,1180,pd)
        sp=eo(prog(t,tb,tb+0.5)); im=sprite('pager',560)
        shadow(c,540,1470,500*lerp(0.5,1,pd),60,0.28)
        if sp<=0: put(c,im,540,y)
        else:
            hw=im.width//2; L=im.crop((0,0,hw,im.height)); R=im.crop((hw,0,im.width,im.height))
            put(c,L,540-hw/2-140*sp,y+40*sp,1,10*sp); put(c,R,540+hw/2+140*sp,y+60*sp,1,-14*sp)
            ImageDraw.Draw(c).text((W/2,1600),'الطريقة القديمة: بيجر + صريخ',font=font('L',34),fill=(110,105,95),anchor='mm',direction='rtl')
        sc2,bl=entry(t,s0); return zoom(c,sc2*(1+0.03*lt),blur=bl)
    if i==3:
        n=len(TM[3]['words']); 
        # note paper
        pe=eo(prog(lt,0,0.35)); note=Image.new('RGBA',(820,560),(0,0,0,0)); dn=ImageDraw.Draw(note)
        dn.rectangle((0,0,819,559),fill=(253,252,249)); [dn.line([(40,120+k*70),(780,120+k*70)],fill=(215,225,232),width=2) for k in range(6)]
        dn.line([(90,0),(90,559)],fill=(235,190,190),width=2)
        ws=[dict(t='إذا',k='R',s=62,c=CH,on=on(3,0.0)),dict(t='زبونك',k='R',s=62,c=CH,on=on(3,0.06))]
        ws2=[dict(t='مش',k='B',s=78,c=TEAL,on=on(3,0.16)),dict(t='عارف',k='B',s=78,c=TEAL,on=on(3,0.24)),dict(t='دوره',k='B',s=78,c=CH,on=on(3,0.33))]
        sh=Image.new('RGBA',(W,H),(0,0,0,0)); shadow(sh,540,760,820,560,0.18,40); c.alpha_composite(sh)
        nr=note.rotate(-2.5,Image.BICUBIC,expand=True); put(c,nr,540,lerp(1000,720,pe),lerp(0.9,1,pe),a=pe)
        d=ImageDraw.Draw(c); d.ellipse((520,470,560,510),fill=TEAL); d.ellipse((530,478,544,492),fill=LIME)
        if pe>0.9:
            draw_words(c,ws,W/2,650,t); pos,tot=draw_words(c,ws2,W/2,800,t)
            x0=min(p[0] for p in pos[:2])-30; x1=max(p[0]+p[2] for p in pos[:2])+30
            marker_ellipse(c,(x0+18,708,x1+5,838),eo(prog(t,on(3,0.36),on(3,0.55))))
        ws3=[dict(t='أطيب',k='B',s=96,c=CH,on=on(3,0.55)),dict(t='قهوة',k='B',s=96,c=CH,on=on(3,0.62))]
        ws4=[dict(t='ما',k='X',s=112,c=TEAL,on=on(3,0.72),hl=dict(c=LIME)),dict(t='رح',k='X',s=112,c=TEAL,on=on(3,0.78),hl=dict(c=LIME)),dict(t='تفرق',k='X',s=112,c=TEAL,on=on(3,0.85),hl=dict(c=LIME))]
        draw_words(c,ws3,W/2,1170,t); draw_words(c,ws4,W/2,1320,t)
        cp=eo(prog(lt,0.6,1.0)); shadow(c,800,1640,300,40,0.2*cp); put(c,sprite('cup_white',300),810,1530,1,4,a=cp)
        sc2,bl=entry(t,s0); return zoom(c,sc2*(1+0.025*lt),blur=bl)
    if i==4:
        # blocks
        lay=Image.new('RGBA',(W,H),(0,0,0,0)); dl=ImageDraw.Draw(lay); hid=Image.new('RGBA',(W,H),(0,0,0,0)); dh=ImageDraw.Draw(hid)
        bp=eo(prog(lt,0,0.4))
        for r in range(5):
            for k in range(3 if r%2==0 else 4):
                bw=300; off=0 if r%2==0 else -150
                x=90+off+k*(bw+12)+ (0 if r%2==0 else 0); y=760+r*150+int(60*(1-bp)*(r+1))
                box=(max(70,x),y,min(W-70,x+bw),y+138)
                if box[2]>box[0]: dl.rounded_rectangle(box,10,fill=(48,48,50,int(255*bp))); dh.rounded_rectangle(box,10,fill=(34,34,36,255))
        c.alpha_composite(lay)
        for k,txt in enumerate(['زبون ما رجع','طلب ضايع','موظف تعبان']):
            dh.text((W/2,860+k*260),txt,font=font('X',92),fill=LIME,anchor='mm',direction='rtl')
        n=3; draw_words(c,[W_('الصريخ','X',130,CH,4,0,n)],W/2,470,t); draw_words(c,[W_('بيخبّي','L',66,CH,4,1,n),W_('المشكلة','B',66,TEAL,4,2,n)],W/2,610,t)
        mp=eio(prog(lt,0.3,TM[4]['dur']+0.3)); mx=lerp(330,750,mp); my=lerp(950,1200,mp)+80*math.sin(mp*3.14)
        R=228; mask=Image.new('L',(W,H),0); ImageDraw.Draw(mask).ellipse((mx-R,my-R,mx+R,my+R),fill=255)
        mg=sprite('magnifier',720,thr=200); put(c,mg,mx+52,my+52,1)
        lens=Image.new('RGBA',(W,H),(30,30,32,255)); dz=ImageDraw.Draw(lens)
        for r in range(5):
            for k in range(-1,5):
                off=0 if r%2==0 else -150; x=90+off+k*312; y=760+r*150
                dz.rounded_rectangle((x,y,x+300,y+138),10,fill=(44,44,47))
        lens=zoom(lens,1.2,mx,my); dz=ImageDraw.Draw(lens)
        txt='زبون ما رجع' if mp<0.5 else 'طلب ضايع'
        dz.text((W/2,H/2),txt,font=font('X',62),fill=LIME,anchor='mm',direction='rtl')
        lens=lens.transform((W,H),Image.AFFINE,(1,0,W/2-mx,0,1,H/2-my),Image.BILINEAR)
        c.paste(lens,(0,0),mask)
        sc2,bl=entry(t,s0); return zoom(c,sc2*(1+0.02*lt),blur=bl)
    if i==5:
        n=len(TM[5]['words']); tb=TB5()
        draw_words(c,[dict(t='والحلّ',k='L',s=84,c=CH,on=S[5]),dict(t='اسمه',k='L',s=84,c=CH,on=S[5]+TM[5]['words'][1][1])],W/2,420,t)
        draw_words(c,[dict(t='رنّة',k='X',s=210,c=TEAL,on=tb,pop=0.4)],W/2,660,t,dur=0.3)
        up=eo(prog(t,tb+0.15,tb+0.45))
        if up>0: ImageDraw.Draw(c).line([(W/2+200*up,700),(W/2-200*up,700)],fill=LIME,width=16)
        d=ImageDraw.Draw(c); bw=eo(prog(lt,0,0.4))
        for (x,y,sx,sy) in ((250,800,1,1),(830,800,-1,1),(250,1720,1,-1),(830,1720,-1,-1)):
            d.line([(x,y),(x+sx*70*bw,y)],fill=CH,width=4); d.line([(x,y),(x,y+sy*70*bw)],fill=CH,width=4)
        pdp=eo5(prog(t,tb+0.1,tb+0.5)); y=lerp(-500,1270,pdp)
        shadow(c,540,1690,380*lerp(0.4,1,pdp),50,0.3*pdp); put(c,sprite('phone',800),540,y,1,lerp(-8,0,pdp))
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
    b=beat(END,bpm=96,amp=0.33)
    v=vo_track(TM,S,END); fx=abuf(END)
    tb=wt(0,5,7); addsig(fx,shatter(0.22),tb+0.03); addsig(fx,trans('soft_hit',0.18),tb)
    kinds=['air','slide','flick','swell','air','tape']
    for k,s in enumerate(S[1:]): addsig(fx,trans(kinds[k],0.11),s-0.2)
    addsig(fx,trans('soft_hit',0.16),S[2]+0.33); addsig(fx,shatter(0.15),wt(2,1,2)+0.15)
    addsig(fx,paper(0.25),S[3]); addsig(fx,paper(0.2,0.6),S[3]+TM[3]['dur']*0.36)
    tb5=TB5(); addsig(fx,trans('soft_hit',0.2),tb5); addsig(fx,trans('soft_hit',0.14),tb5+0.45); addsig(fx,chime(0.35),tb5+0.55)
    for k in range(4): addsig(fx,click(0.12),on(6,0.62)+k*0.125)
    addsig(fx,chime(0.25),END-1.2)
    m=ducked(b,v,0.55)
    return (m+v*1.0+fx*0.7)[:int(END*SR)]
if __name__=='__main__':
    out=sys.argv[1]; only=sys.argv[2:] 
    if only:
        for tt in only: frame(float(tt)).convert('RGB').save(f'/tmp/w/stillA_{tt}.jpg',quality=85)
        sys.exit()
    write_wav('/tmp/w/A.wav',audio())
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-i','/tmp/w/A.wav','-c:v','libx264','-preset','medium','-crf','20','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',out],stdin=subprocess.PIPE)
    N=int(END*FPS)
    for f in range(N):
        im=grain(frame(f/FPS),f,0.35); p.stdin.write(im.tobytes())
    p.stdin.close(); p.wait(); print('END',END)
