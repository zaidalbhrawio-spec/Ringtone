"""Cut the ink art into sprites + build textures. Output: spr/*.png, tex/*.png"""
import cv2, numpy as np, os, skia
from concurrent.futures import ThreadPoolExecutor
A='/tmp/w/a/'; os.makedirs('spr',exist_ok=True); os.makedirs('tex',exist_ok=True)
CREAM=np.array([240,235,222],np.float32); INK=np.array([22,18,16],np.float32); TERRA=np.array([198,92,60],np.float32); RED=np.array([190,48,30],np.float32)
def outside(rgb,big):                                   # paper that surrounds the figure (plus big enclosed gaps)
    white=(rgb.min(2)>215).astype(np.uint8); n,lab,st,_=cv2.connectedComponentsWithStats(white,connectivity=4)
    H,W=white.shape; keep=np.zeros(n,bool)
    for i in range(1,n):
        x,y,w,h,a=st[i]; keep[i]=(x==0 or y==0 or x+w==W or y+h==H) or a>big
    return keep[lab]
def crisp(rgb,pal_src,pal_dst,k,T=1500.):               # upscale and snap softly to the print inks
    up=cv2.resize(rgb,None,fx=k,fy=k,interpolation=cv2.INTER_CUBIC).astype(np.float32)
    d=np.stack([((up-np.array(p,np.float32))**2).sum(2) for p in pal_src],-1); d[...,-1]+=np.maximum(0,95-(up.max(2)-up.min(2)))**2*8; w=np.exp(-(d-d.min(-1,keepdims=True))/T); w/=w.sum(-1,keepdims=True)
    return w@np.stack(pal_dst),w
def cut(name,k,big,boxes=None,skin=(200,96,63),skin_dst=TERRA):
    rgb=cv2.cvtColor(cv2.imread(A+name+'.png'),cv2.COLOR_BGR2RGB); out=outside(rgb,big).astype(np.uint8)
    col,_=crisp(rgb,[(12,12,12),(255,255,255),skin],[INK,CREAM,skin_dst],k)
    o=cv2.resize(cv2.erode(out,np.ones((2,2),np.uint8))*255,None,fx=k,fy=k,interpolation=cv2.INTER_CUBIC)
    al=np.clip((255-cv2.GaussianBlur(o,(0,0),1.2).astype(np.float32)-95)*2.6,0,255).astype(np.uint8)
    im=np.dstack([col.clip(0,255).astype(np.uint8),al])
    if boxes is None: return im
    fg=cv2.morphologyEx((1-out).astype(np.uint8),cv2.MORPH_CLOSE,np.ones((boxes,boxes),np.uint8)); n,lab,st,_=cv2.connectedComponentsWithStats(fg)
    bs=[tuple(st[i][:4]) for i in range(1,n) if st[i][4]>1500]; bs.sort(key=lambda b:(b[1]+b[3]>380,b[0])); r=[]
    for x,y,w,h in bs: r.append(im[max(0,y-2)*k:(y+h+2)*k,max(0,x-2)*k:(x+w+2)*k])
    return r
def save(n,im): cv2.imwrite(f'spr/{n}.png',cv2.cvtColor(im,cv2.COLOR_RGBA2BGRA))
def do_sheet(a):
    n,k,big,b=a; r=cut(n,k,big,b); print(n,[x.shape[:2] for x in r]); [save(f'{n}{i}',x) for i,x in enumerate(r)]
def hand():
    rgb=cv2.cvtColor(cv2.imread(A+'hand.png'),cv2.COLOR_BGR2RGB)
    for nm,c in (('hand_red',RED),('hand_teal',np.array([8,104,100],np.float32))): save(nm,cut('hand',2,10**9,skin=(222,50,28),skin_dst=c))
def phone():
    rgb=cv2.cvtColor(cv2.imread(A+'phone.png'),cv2.COLOR_BGR2RGB); g=((rgb[...,1]>150)&(rgb[...,0]<110)&(rgb[...,2]<110)).astype(np.uint8)
    im=cut('phone',2,10**9,skin=(0,255,0),skin_dst=np.array([0,255,0],np.float32)); c=max(cv2.findContours(g,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)[0],key=cv2.contourArea)[:,0]
    rect=cv2.boxPoints(cv2.minAreaRect(c)); print('screen',(rect*2).round().tolist())
    m=cv2.resize(cv2.dilate(g,np.ones((3,3),np.uint8))*255,None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC); im[...,3]=np.where(m>127,0,im[...,3]); im[m>127,:3]=INK; save('phone',im); cv2.imwrite('spr/phone_mask.png',m)
def rough_noise(seed,h,w,s): r=np.random.default_rng(seed); n=cv2.resize(r.normal(0,1,(int(h/s[0])+3,int(w/s[1])+3)).astype(np.float32),(w,h),interpolation=cv2.INTER_CUBIC); return n
def crayon(nm,base,hi,lo,seed):                         # waxy strokes with paper showing through
    n=1400; st=rough_noise(seed,n,n,(3,60))+.7*rough_noise(seed+1,n,n,(2,2)); M=cv2.getRotationMatrix2D((n/2,n/2),38,1.45); st=cv2.warpAffine(st,M,(n,n),borderMode=cv2.BORDER_REFLECT)[100:1124,100:1124]
    v=rough_noise(seed+2,1024,1024,(26,26)); c=np.array(base,np.float32)[None,None]*np.ones((1024,1024,1),np.float32)
    c=np.where((st>1.55)[...,None],np.array(hi,np.float32),c); c=np.where((st<-1.35)[...,None],np.array(lo,np.float32),c); c*=1+.06*v[...,None]
    a=np.where(st+.35*v>2.25,40,255).astype(np.uint8); cv2.imwrite(f'tex/{nm}.png',cv2.cvtColor(np.dstack([c.clip(0,255).astype(np.uint8),a]),cv2.COLOR_RGBA2BGRA))
def flow(nm,w,h,bg,pal,n,seed,ang=0.,amp=.55,wid=(2,7),ln=(60,190),alpha=1.):          # Van-Gogh like carved strokes
    r=np.random.default_rng(seed); f=rough_noise(seed,h,w,(170,420)); a=np.zeros((h,w,4),np.uint8); s=skia.Surface(a); c=s.getCanvas()
    c.clear(skia.Color(*bg) if bg else 0); L=[]
    for i in range(n):
        x,y=r.uniform(-60,w),r.uniform(0,h); p=skia.Path(); p.moveTo(x,y); m=int(r.uniform(*ln)/12)
        for j in range(m):
            t=ang+amp*f[int(np.clip(y,0,h-1)),int(np.clip(x,0,w-1))]; x+=12*np.cos(t); y+=12*np.sin(t); p.lineTo(x,y)
        q=pal[r.integers(len(pal))]; c.drawPath(p,skia.Paint(Color=skia.Color(*[int(v) for v in np.clip(np.array(q)+r.normal(0,7),0,255)]),Style=skia.Paint.kStroke_Style,StrokeWidth=r.uniform(*wid),StrokeCap=skia.Paint.kRound_Cap,AntiAlias=True))
    s.flushAndSubmit(); g=rough_noise(seed+5,h,w,(2,5)); a[...,3]=np.where(g>1.9,a[...,3]//5,a[...,3]) if bg is None else a[...,3]
    if bg is None: yy=np.arange(h); a[...,3]=(a[...,3]*np.clip(np.minimum(yy/260,(h-yy)/260),0,1)[:,None]).astype(np.uint8)
    cv2.imwrite(f'tex/{nm}.png',a if skia.kN32_ColorType==skia.kBGRA_8888_ColorType else cv2.cvtColor(a,cv2.COLOR_RGBA2BGRA))
def paper():
    W,H=1080,1920; b=np.ones((H,W,3),np.float32)*CREAM; n=1.6*rough_noise(1,H,W,(1,1))+1.8*rough_noise(2,H,W,(3,3))+2.2*rough_noise(3,H,W,(90,90)); y,x=np.mgrid[0:H,0:W]; v=np.clip(np.hypot((x-540)/760,(y-960)/1250)-.55,0,1)
    b=b+n[...,None]-v[...,None]*np.array([34,36,42]); cv2.imwrite('tex/paper.png',b.clip(0,255).astype(np.uint8)[...,::-1])
def wipe():                                             # order in which a diagonal black brush covers the frame, 0..255
    W,H=1080,1920; r=np.random.default_rng(4); y,x=np.mgrid[0:H,0:W].astype(np.float32); u=(x*.82+y*.57); v=(-x*.57+y*.82); vi=((v-v.min())/(v.max()-v.min())); prof=cv2.GaussianBlur(r.normal(0,1,(1,2400)).astype(np.float32),(0,0),2.2)[0]*3+cv2.GaussianBlur(r.normal(0,1,(1,2400)).astype(np.float32),(0,0),40)[0]*14
    k=prof[(vi*2399).astype(int)]; o=vi*.8+k*.012+((u-u.min())/(u.max()-u.min()))*.12; o=(o-o.min())/(o.max()-o.min()); cv2.imwrite('tex/wipe.png',(o*254).astype(np.uint8))
def dark(nm,bg,pal,seed): flow(nm,1080,1920,bg,pal,520,seed,-.9,.12,(1,2.6),(14,60))
O=[(214,196,146),(196,176,120),(228,214,176),(180,158,104),(236,226,200)]
J=[lambda:do_sheet(('stand',3,260,9)),lambda:do_sheet(('sit',3,300,31)),lambda:do_sheet(('walk',4,260,9)),lambda:do_sheet(('barista',2,10**9,31)),hand,phone,paper,wipe,
 lambda:crayon('red',(190,48,30),(226,104,58),(140,26,22),10),lambda:crayon('teal',(6,92,90),(38,150,136),(0,62,62),20),lambda:crayon('lime',(214,255,0),(240,255,140),(170,214,0),30),lambda:crayon('cream',(240,235,222),(255,252,240),(214,204,176),40),
 lambda:flow('ground',1300,900,(226,212,172),O,2600,3),lambda:flow('sky',1300,1200,None,[(226,210,166),(214,188,134),(236,222,186),(222,176,130)],760,8,-.12,.7,(2,8)),
 lambda:flow('olive',1300,2100,(92,94,44),[(116,116,58),(78,80,36),(140,136,72),(196,190,130),(66,68,30)],5600,5,1.25,.25,(2,6)),lambda:flow('night',1100,900,(30,38,52),[(44,54,72),(22,28,40),(66,78,98),(120,130,140)],1500,6,.9,.2,(2,5)),
 lambda:flow('glow',900,900,(250,232,170),[(255,244,200),(240,212,132),(252,238,186)],700,7,1.4,.2,(3,9)),lambda:dark('ink',(20,17,15),[(40,34,30),(58,50,42),(84,74,60)],9),lambda:dark('teald',(0,62,63),[(0,78,78),(10,96,92),(0,48,50),(60,130,118)],12)]
with ThreadPoolExecutor(4) as ex: [f.result() for f in [ex.submit(j) for j in J]]
