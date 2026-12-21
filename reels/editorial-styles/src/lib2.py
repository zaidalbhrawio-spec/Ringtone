import math, json, random, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
W,H,FPS=1080,1920,30
F='/tmp/w/fonts/'; OBJ='/tmp/w/obj/'
TEAL=(0,70,70); LIME=(214,255,0); TG=(42,107,107); LG=(245,247,246); CH=(26,26,26); CREAM=(242,238,229); RED=(158,27,27)
FN={'L':'Tajawal-Light.ttf','R':'Tajawal-Regular.ttf','M':'/home/user/repo/reels-studio/fonts/Tajawal-500.ttf','B':'Tajawal-Bold.ttf','X':'/home/user/repo/reels-studio/fonts/Tajawal-800.ttf',
    'S':'Amiri-Regular.ttf','SB':'Amiri-Bold.ttf','Q':'ArefRuqaa-Bold.ttf','K':'ReemKufi.ttf','O':'Oswald.ttf','P':'PlayfairItalic.ttf','MONO':'IBMPlexMono-Regular.ttf','PL':'IBMPlexSansArabic-Light.ttf','PB':'IBMPlexSansArabic-Bold.ttf'}
_fc={}
def font(k,s):
    key=(k,s)
    if key not in _fc: p=FN[k]; _fc[key]=ImageFont.truetype(p if p.startswith('/') else F+p,s)
    return _fc[key]
def clamp(x,a=0.,b=1.): return max(a,min(b,x))
def prog(t,a,b): return clamp((t-a)/(b-a)) if b>a else float(t>=a)
def eo(x): x=clamp(x); return 1-(1-x)**3
def eo5(x): x=clamp(x); return 1-(1-x)**5
def eio(x): x=clamp(x); return x*x*(3-2*x)
def back(x,s=1.7): x=clamp(x); x-=1; return x*x*((s+1)*x+s)+1
def lerp(a,b,x): return a+(b-a)*x
def isar(s): return any('\u0600'<=c<='\u06ff' for c in s)
_wc={}
def word_img(txt,k,size,col):
    key=(txt,k,size,col)
    if key in _wc: return _wc[key]
    f=font(k,size); d='rtl' if isar(txt) else 'ltr'
    bb=f.getbbox(txt,direction=d,anchor='ls'); pad=int(size*0.3)
    im=Image.new('RGBA',(bb[2]-bb[0]+2*pad,bb[3]-bb[1]+2*pad),(0,0,0,0))
    ImageDraw.Draw(im).text((pad-bb[0],pad-bb[1]),txt,font=f,fill=col,anchor='ls',direction=d)
    r=(im,pad-bb[0],pad-bb[1],f.getlength(txt,direction=d)); _wc[key]=r; return r
def paste(c,im,x,y,a=1.0):
    if a<=0: return
    if a<1: im=im.copy(); im.putalpha(im.getchannel('A').point(lambda v:int(v*a)))
    c.alpha_composite(im,(int(round(x)),int(round(y))))
def layout(words, cx, y, align='c', gap=0.28, rtl=True):
    """words: list of dict(t,k,s,c). returns list of (x_left_of_word, baseline y, w) positions"""
    ws=[word_img(w['t'],w['k'],w['s'],w['c'])[3] for w in words]
    sp=[w['s']*gap for w in words]
    tot=sum(ws)+sum(sp[:-1])
    if align=='c': xr=cx+tot/2
    elif align=='r': xr=cx
    else: xr=cx+tot
    pos=[]; x=xr
    if rtl:
        for w,wd,s in zip(words,ws,sp): pos.append((x-wd,y,wd)); x-=wd+s
    else:
        x=xr-tot
        for w,wd,s in zip(words,ws,sp): pos.append((x,y,wd)); x+=wd+s
    return pos,tot
def draw_words(c,words,cx,y,t,align='c',rtl=True,dy=26,dur=0.22,blur=True,gap=0.28):
    pos,tot=layout(words,cx,y,align,gap,rtl)
    for w,(x,by,wd) in zip(words,pos):
        t0=w.get('on',0); p=prog(t,t0,t0+dur)
        if p<=0: continue
        im,ox,oy,_=word_img(w['t'],w['k'],w['s'],w['c'])
        e=eo(p); sc=w.get('pop',0)
        if sc and p<1:
            s=1+sc*(1-back(p)) if False else lerp(1+sc,1,eo(p))
            im=im.resize((max(1,int(im.width*s)),max(1,int(im.height*s))),Image.BILINEAR); ox*=s; oy*=s
        if blur and p<0.6: im=im.filter(ImageFilter.GaussianBlur(4*(1-p/0.6)))
        hl=w.get('hl')
        if hl:  # highlight bar behind word
            hp=eo(prog(t,t0+hl.get('d',0.1),t0+hl.get('d',0.1)+0.3)); f=font(w['k'],w['s'])
            asc=w['s']*0.82; x1=x+wd+12; x0=x1-(wd+24)*hp
            if hp>0: ImageDraw.Draw(c).rectangle((x0,by-asc,x1,by+w['s']*0.22),fill=hl['c'])
        paste(c,im,x-ox if True else x,by-oy+dy*(1-e),e)
    return pos,tot
_sp={}
def sprite(name,h,thr=8):
    key=(name,h,thr)
    if key not in _sp:
        im=Image.open(OBJ+name+'.png').convert('RGBA'); bb=im.getchannel('A').point(lambda v:255 if v>thr else 0).getbbox(); im=im.crop(bb)
        if thr>8: im.putalpha(im.getchannel('A').point(lambda v:0 if v<thr else v))
        _sp[key]=im.resize((int(im.width*h/im.height),h),Image.LANCZOS)
    return _sp[key]
def put(c,im,cx,cy,s=1.0,rot=0,a=1.0,blur=0):
    if s!=1: im=im.resize((max(1,int(im.width*s)),max(1,int(im.height*s))),Image.BILINEAR)
    if rot: im=im.rotate(rot,Image.BICUBIC,expand=True)
    if blur>0.5: im=im.filter(ImageFilter.GaussianBlur(blur))
    paste(c,im,cx-im.width/2,cy-im.height/2,a)
def shadow(c,cx,cy,w,h,a=0.35,blur=30):
    l=Image.new('L',(int(w+4*blur),int(h+4*blur)),0); ImageDraw.Draw(l).ellipse((2*blur,2*blur,2*blur+w,2*blur+h),fill=int(255*a))
    l=l.filter(ImageFilter.GaussianBlur(blur)); im=Image.new('RGBA',l.size,(0,0,0,0)); im.putalpha(l); paste(c,im,cx-l.width/2,cy-l.height/2)
def zoom(c,s,cx=W/2,cy=H/2,blur=0):
    if abs(s-1)<1e-3 and blur<0.5: return c
    w,h=W/s,H/s; box=(cx-w/2*1,cy-h/2,cx+w/2,cy+h/2)
    out=c.transform((W,H),Image.EXTENT,box,Image.BILINEAR)
    if blur>0.5: out=out.filter(ImageFilter.GaussianBlur(blur))
    return out
rng=np.random.default_rng(1)
GRAIN=[Image.fromarray((rng.normal(0,1,(H//2,W//2))*9+128).clip(0,255).astype(np.uint8)).resize((W,H)) for _ in range(4)]
def grain(c,i,amt=0.5):
    g=GRAIN[i%4]; rgb=c.convert('RGB')
    return ImageChops.add(ImageChops.subtract(rgb,Image.merge('RGB',[g.point(lambda v:max(0,128-v)*amt)]*3)),Image.merge('RGB',[g.point(lambda v:max(0,v-128)*amt)]*3))
# ---- audio ----
SR=44100
def abuf(d): return np.zeros(int(d*SR)+SR)
def addsig(b,s,t,g=1.0):
    i=int(t*SR); n=min(len(s),len(b)-i)
    if n>0 and i>=0: b[i:i+n]+=s[:n]*g
def wav_read(p):
    import wave; w=wave.open(p); a=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768
    return a
def env(n,a=0.003,d=0.3):
    t=np.arange(n)/SR; return np.minimum(1,t/a)*np.exp(-t/d)
def noise(d): return rng.normal(0,1,int(d*SR))
def lp(x,k):  # simple one-pole lowpass k in (0,1)
    y=np.empty_like(x); acc=0
    from scipy.signal import lfilter
    return lfilter([k],[1,k-1],x)
def hit(amp=0.8):  # sub impact
    n=int(1.2*SR); t=np.arange(n)/SR; f=55*np.exp(-t*3)+35
    return amp*np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*3.2)+0.15*amp*lp(noise(1.2),0.3)[:n]*np.exp(-t*25)
def whoosh(d=0.5,amp=0.35,rev=False):
    n=int(d*SR); t=np.arange(n)/SR; e=np.sin(np.pi*t/d)**2
    from scipy.signal import lfilter
    x=noise(d); out=np.zeros(n); 
    for i,k in enumerate(np.linspace(0.02,0.4,8)):
        seg=slice(i*n//8,(i+1)*n//8); out[seg]=lfilter([k],[1,k-1],x)[seg]
    out=out*e*amp*3; return out[::-1] if rev else out
def shatter(amp=0.5):
    n=int(0.9*SR); t=np.arange(n)/SR; x=noise(0.9); x=x-lp(x,0.5)
    tink=sum(np.sin(2*np.pi*f*t)*np.exp(-t*(8+i))*0.2 for i,f in enumerate([3100,4300,5200,6900,2500]))
    return amp*(x*np.exp(-t*7)*0.6+tink*(np.arange(n)>0))
def paper(amp=0.4,d=0.35):
    x=noise(d); x=x-lp(x,0.3); m=(rng.random(len(x))<0.02).astype(float); m=lp(m,0.05)*30
    return amp*x*np.clip(m,0,1)*np.sin(np.pi*np.arange(len(x))/len(x))
def click(amp=0.3):
    n=int(0.05*SR); t=np.arange(n)/SR; return amp*np.sin(2*np.pi*1800*t)*np.exp(-t*120)
def chime(amp=0.45):
    n=int(1.6*SR); t=np.arange(n)/SR
    return amp*sum(a*np.sin(2*np.pi*f*t)*np.exp(-t*d) for f,a,d in ((1318.5,1,2.2),(1975.5,.6,2.8),(2637,.35,3.5),(659.25,.4,2)))
def ding(amp=0.5):
    n=int(2.0*SR); t=np.arange(n)/SR
    return amp*sum(a*np.sin(2*np.pi*f*t)*np.exp(-t*d) for f,a,d in ((2093,1,1.6),(2093*2.76,.35,3),(2093*5.4,.12,5),(1046,.2,1.5)))
def beat(d,bpm=92,dark=False,amp=0.5):
    b=abuf(d); spb=60/bpm; t=0; k=0
    from scipy.signal import lfilter
    while t<d:
        n=int(0.35*SR); tt=np.arange(n)/SR
        if k%4 in (0,) or k%8==6: addsig(b,0.9*np.sin(2*np.pi*(50+70*np.exp(-tt*30))*tt)*np.exp(-tt*7),t)
        if k%4==2: addsig(b,0.35*lfilter([0.5],[1,-0.5],noise(0.2))*np.exp(-np.arange(int(0.2*SR))/SR*22),t)
        addsig(b,0.06*(noise(0.05)-lp(noise(0.05),0.6))*np.exp(-np.arange(int(0.05*SR))/SR*60),t+spb/2)
        t+=spb; k+=1
    # pad
    tt=np.arange(len(b))/SR; root=[45,41,48,43] if not dark else [40,36,43,38]
    pad=np.zeros(len(b)); bar=spb*4
    for i in range(int(d/bar)+2):
        for m in (root[i%4],root[i%4]+3 if dark else root[i%4]+4,root[i%4]+7,root[i%4]+12):
            f=440*2**((m-69)/12); s=int(i*bar*SR); e=min(len(b),int((i+1)*bar*SR))
            seg=tt[s:e]-i*bar; pad[s:e]+=0.03*np.sin(2*np.pi*f*seg)*np.minimum(1,seg/0.4)*np.minimum(1,(bar-seg)/0.3)
    return (b*0.6+lp(pad,0.2)*3)*amp
def write_wav(p,b):
    import wave; b=b/max(1,np.abs(b).max()/0.95); w=wave.open(p,'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((b*32767).astype(np.int16).tobytes()); w.close()
def vo_track(L,starts,d):
    b=abuf(d)
    for l,s in zip(L,starts): addsig(b,wav_read(l['wav']),s)
    return b
def ducked(music,vo,amt=0.45):
    e=np.abs(vo); e=lp(e,0.0008); g=1-amt*np.clip(e/0.05,0,1); return music*g
def trans(kind,amp=0.12):
    """soft, varied transition sounds"""
    from scipy.signal import lfilter
    if kind=='air':
        d=0.32; n=int(d*SR); t=np.arange(n)/SR; x=noise(d); x=x-lfilter([0.15],[1,-0.85],x); e=np.sin(np.pi*t/d)**3; return amp*x*e*0.6
    if kind=='swell':
        d=0.5; n=int(d*SR); t=np.arange(n)/SR; x=lfilter([0.06],[1,-0.94],noise(d)); e=(t/d)**2*np.exp(-(t-d)**2*0); return amp*x*e*4*np.minimum(1,(d-t)/0.03)
    if kind=='flick':
        d=0.12; n=int(d*SR); t=np.arange(n)/SR; x=noise(d); x=x-lfilter([0.3],[1,-0.7],x); return amp*x*np.exp(-t*45)*1.2
    if kind=='slide':
        d=0.4; n=int(d*SR); t=np.arange(n)/SR; x=lfilter([0.04],[1,-0.96],noise(d)); return amp*x*np.sin(np.pi*t/d)*5
    if kind=='tape':
        d=0.35; n=int(d*SR); t=np.arange(n)/SR; f=600*np.exp(-t*6)+120; return amp*0.5*np.sin(2*np.pi*np.cumsum(f)/SR)*np.sin(np.pi*t/d)
    if kind=='soft_hit':
        d=0.8; n=int(d*SR); t=np.arange(n)/SR; f=48+30*np.exp(-t*20); return amp*2.2*np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*5)
    return np.zeros(10)
