import sys, subprocess, numpy as np
sys.path.insert(0,'/tmp/w/src'); sys.argv=[sys.argv[0]]+sys.argv[1:]
src=open('/tmp/an/build.py').read().split("base=[]")[0]
exec(src)
from PIL import Image
A='/tmp/an/'
logo=Image.open('/mnt/project-files/brand/vertical_light.png'); logo=logo.resize((420,int(420*logo.height/logo.width)),Image.LANCZOS)
def endtxt():
    im=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(im)
    l1=[{'t':'جرّبها','k':'R','s':66,'c':LG},{'t':'ببلاش','k':'M','s':66,'c':LIME},{'t':'لمحلّك','k':'R','s':66,'c':LG}]
    pos,_=layout(l1,W/2,0)
    for w,(x,_,wd) in zip(l1,pos):
        g,gx,gy,_=word_img(w['t'],w['k'],w['s'],w['c']); im.alpha_composite(g,(int(x-gx),int(1180-gy)))
    l2=[{'t':'اكتب','k':'R','s':60,'c':LG},{'t':'رنّة','k':'M','s':60,'c':CH},{'t':'بالكومنت','k':'R','s':60,'c':LG}]
    pos,_=layout(l2,W/2,0,gap=0.4)
    for w,(x,_,wd) in zip(l2,pos):
        if w['c']==CH: d.rounded_rectangle((x-16,1300-58,x+wd+16,1300+22),14,fill=LIME)
        g,gx,gy,_=word_img(w['t'],w['k'],w['s'],w['c']); im.alpha_composite(g,(int(x-gx),int(1300-gy)))
    return im
ENDT=endtxt()

# scenes: clip, start, dur, sub index, sub y
SC=[(1,0.0,4.6,110,4.6),(2,4.6,6.5,1150,5.04),(3,11.1,6.0,1150,5.04),(4,17.1,4.5,1150,4.5),(5,21.6,4.8,110,4.8),(6,26.4,5.8,110,5.04)]
END0,D=32.2,37.6
VO=[('vo3/o0_1',0.30,0),('vo3/cry_1',4.65,None),('vo3/s1_1',6.5,1),('vo3/o2a_1',11.3,2),('vo3/o2b_0',15.55,3),('vo3/s3_0',17.25,4),('vo3/o4_1',21.75,5),('vo3/o6a_1',26.5,None),('vo3/o6b_0',28.95,6),('vo3/s5_1',32.6,None)]
SUB=[(OWN,[[('يعني',0),('بدون',0),('ما',0),('أصرّخ',1)],[('الزبون',0),('بيعرف',0),('إنّه',0),('طلبه',0),('جاهز؟',1)]]),
 (SAL,[[('إشعار',1),('على',0),('تليفون',0),('الزبون',0)],[('وبدون',0),('تطبيق!',1)]]),
 (OWN,[[('بدون',0),('تطبيق؟',1)]]),
 (OWN,[[('شوووو؟!',1)]]),
 (SAL,[[('وكمان',0),('وهو',0),('مستني',0)],[('بيشوف',0),('منيو',1),('محلّك',0),('وعروضك!',1)]]),
 (OWN,[[('وأنا',0),('صرلي',0),('عشر',1),('سنين',1),('بصرّخ؟!',0)]]),
 (OWN,[[('رنّة',2),('أحلى',0),('شي!',1)]])]
SUBI=[sub_img(n,l) for n,l in SUB]
def wpath(k): return A+('vo/'+k if '/' not in k else k)+'.wav'
VD={k:len(wav_read(wpath(k)))/SR for k,_,_ in VO}
# background stream via ffmpeg
fl=[];inp=[]
for i,(c,s,d,_,u) in enumerate(SC):
    inp+=['-i',A+f'clip{c}.mp4']
    f=d/u
    fl.append(f'[{i}:v]trim=0:{u},setpts=PTS*{f:.4f},fps=30,scale=1080:1920,setsar=1,trim=0:{d},setpts=PTS-STARTPTS[v{i}]')
fl.append(''.join(f'[v{i}]' for i in range(6))+'concat=n=6:v=1:a=0[out]')
bg=subprocess.Popen(['ffmpeg','-v','error']+inp+['-filter_complex',';'.join(fl),'-map','[out]','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
NB=int(END0*FPS)
endbg_=Image.open(A+'f6.png').convert('RGB').resize((W,H)).filter(ImageFilter.GaussianBlur(18))
endbg_=Image.blend(endbg_,Image.new('RGB',(W,H),TEAL),0.78).convert('RGBA')
last=None
rng2=np.random.default_rng(7)
def frame(n,raw):
    global last
    t=n/FPS
    if t>=END0:
        u=prog(t,END0,END0+0.5); c=endbg_.copy()
        if u<1: c=Image.blend(last.convert('RGBA'),c,eo(u))
        lp_=prog(t,END0+0.2,END0+0.8)
        if lp_>0:
            s=lerp(0.85,1,back(lp_)); lg=logo.resize((int(logo.width*s),int(logo.height*s)))
            paste(c,lg,W/2-lg.width/2,560-lg.height/2,eo(lp_))
        tp=prog(t,END0+0.7,END0+1.2)
        if tp>0: paste(c,ENDT,0,lerp(30,0,eo(tp)),eo(tp))
        return c.convert('RGB')
    c=Image.frombuffer('RGB',(W,H),raw); last=c
    i=max(k for k in range(6) if SC[k][1]<=t+1e-6); s0=SC[i][1]
    sh=0
    for a0,a1,amp in ((4.6,5.2,10),(9.0,9.6,24),(15.55,16.4,26),(28.95,29.4,10)):
        if a0<=t<a1: sh=amp*(1-(t-a0)/(a1-a0))
    if sh>0:
        dx,dy=rng2.normal()*sh,rng2.normal()*sh; z=1.04
        c=c.transform((W,H),Image.EXTENT,(W*(1-1/z)/2+dx,H*(1-1/z)/2+dy,W*(1+1/z)/2+dx,H*(1+1/z)/2+dy),Image.BILINEAR)
    if i in (1,2,5) and t-s0<0.15:
        c=Image.blend(c,Image.new('RGB',(W,H),(255,250,230)),0.85*(1-(t-s0)/0.15))
    c=c.convert('RGBA')
    for k,vs,si in VO:
        if si is None: continue
        d=VD[k]; y=[sc for sc in SC if sc[1]<=vs+0.01][-1][3]
        a=prog(t,vs-0.08,vs+0.12)*(1-prog(t,vs+d+0.15,vs+d+0.3)) if si<6 else prog(t,vs-0.08,vs+0.12)*(1-prog(t,END0-0.2,END0))
        if a>0: paste(c,SUBI[si],0,y+lerp(16,0,eo(prog(t,vs-0.08,vs+0.2))),a)
    return c.convert('RGB')
if 'stills' in sys.argv:
    want=[int(float(x)*FPS) for x in sys.argv[2:]]
    for n in range(max(want)+1):
        raw=bg.stdout.read(W*H*3) if n<NB else None
        if n in want: frame(n,raw).save(f'/tmp/an/s3_{n/FPS:.1f}.jpg',quality=85)
    bg.kill(); sys.exit()
b=abuf(D)
for k,vs,_ in VO: addsig(b,wav_read(wpath(k)),vs,1.0)
vo=b.copy()
mus=beat(D,bpm=110,amp=0.5); t=np.arange(len(mus))/SR; mus*=np.clip((D-0.3-t)/1.5,0,1)
mus=ducked(mus,vo,0.6)*0.22
sfx=abuf(D)
for tt,kind,a in [(0,'air',.1),(4.3,'swell',.13),(4.6,'soft_hit',.2),(9.0,'soft_hit',.26),(11.1,'flick',.1),(15.5,'soft_hit',.24),(17.0,'slide',.09),(21.5,'tape',.11),(26.4,'flick',.1),(26.4,'soft_hit',.12),(END0,'air',.09)]:
    addsig(sfx,trans(kind,a),tt)
addsig(sfx,whoosh(1.4,0.14),8.4); addsig(sfx,shatter(0.12),9.05); addsig(sfx,chime(0.06),17.3); addsig(sfx,chime(0.16),END0+0.3)
write_wav(A+'mix3.wav',(vo+mus+sfx)[:int(D*SR)])
p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i',A+'mix3.wav',
  '-c:v','libx264','-crf','21','-preset','medium','-pix_fmt','yuv420p','-maxrate','9M','-bufsize','18M','-af','loudnorm=I=-14:TP=-1.5','-c:a','aac','-b:a','160k','-shortest',A+'anime_motion_v2.mp4'],stdin=subprocess.PIPE)
for n in range(int(D*FPS)):
    raw=bg.stdout.read(W*H*3) if n<NB else None
    if n<NB and len(raw)<W*H*3: raw=last.tobytes()
    p.stdin.write(frame(n,raw).tobytes())
p.stdin.close(); p.wait()
