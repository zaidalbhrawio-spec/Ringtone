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
SC=[(1,0.0,6.4,110),(2,6.4,5.0,1150),(3,11.4,6.0,1150),(4,17.4,5.0,1150),(5,22.4,5.0,110),(6,27.4,5.6,110)]
END0,D=33.0,35.6
VO=[('l0',0.30,0),('vo2/cry_0',6.45,None),('vo2/l1_0',7.75,1),('vo2/l2_1',11.5,2),('vo2/l3_0',17.55,3),('vo2/l4_0',22.5,4),('vo2/win_1',27.45,None),('l5',28.8,5)]
SUB[2]=(OWN,[[('شو؟!',1)],[('بدون',0),('تطبيق؟!',1)]])
SUBI=[sub_img(n,l) for n,l in SUB]
def wpath(k): return A+('vo/'+k if '/' not in k else k)+'.wav'
VD={k:len(wav_read(wpath(k)))/SR for k,_,_ in VO}
# background stream via ffmpeg
fl=[];inp=[]
for i,(c,s,d,_) in enumerate(SC):
    inp+=['-i',A+f'clip{c}.mp4']
    f=d/5.0
    fl.append(f'[{i}:v]trim=0:5.0,setpts=PTS*{f:.4f},fps=30,scale=1080:1920,setsar=1,trim=0:{d},setpts=PTS-STARTPTS[v{i}]')
fl.append(''.join(f'[v{i}]' for i in range(6))+'concat=n=6:v=1:a=0[out]')
bg=subprocess.Popen(['ffmpeg','-v','error']+inp+['-filter_complex',';'.join(fl),'-map','[out]','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
NB=int(END0*FPS)
endbg_=Image.open(A+'f6.png').convert('RGB').resize((W,H)).filter(ImageFilter.GaussianBlur(18))
endbg_=Image.blend(endbg_,Image.new('RGB',(W,H),TEAL),0.78).convert('RGBA')
last=None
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
    if i in (1,2,5) and t-s0<0.15:
        c=Image.blend(c,Image.new('RGB',(W,H),(255,250,230)),0.85*(1-(t-s0)/0.15))
    c=c.convert('RGBA')
    for k,vs,si in VO:
        if si is None: continue
        d=VD[k]; y=[sc for sc in SC if sc[1]<=vs+0.01][-1][3]
        a=prog(t,vs-0.08,vs+0.12)*(1-prog(t,vs+d+0.15,vs+d+0.3)) if si<5 else prog(t,vs-0.08,vs+0.12)*(1-prog(t,END0-0.2,END0))
        if a>0: paste(c,SUBI[si],0,y+lerp(16,0,eo(prog(t,vs-0.08,vs+0.2))),a)
    return c.convert('RGB')
if 'stills' in sys.argv:
    want=[int(float(x)*FPS) for x in sys.argv[2:]]
    for n in range(max(want)+1):
        raw=bg.stdout.read(W*H*3) if n<NB else None
        if n in want: frame(n,raw).save(f'/tmp/an/s2_{n/FPS:.1f}.jpg',quality=85)
    bg.kill(); sys.exit()
b=abuf(D)
for k,vs,_ in VO: addsig(b,wav_read(wpath(k)),vs,1.0)
vo=b.copy()
mus=beat(D,bpm=110,amp=0.5); t=np.arange(len(mus))/SR; mus*=np.clip((D-0.3-t)/1.5,0,1)
mus=ducked(mus,vo,0.6)*0.22
sfx=abuf(D)
for tt,kind,a in [(0,'air',.1),(6.0,'swell',.12),(6.4,'soft_hit',.2),(8.9,'soft_hit',.22),(11.4,'flick',.12),(11.4,'soft_hit',.14),(17.25,'slide',.09),(22.3,'tape',.12),(27.4,'flick',.1),(27.4,'soft_hit',.12),(END0,'air',.09)]:
    addsig(sfx,trans(kind,a),tt)
addsig(sfx,whoosh(1.2,0.12),8.6); addsig(sfx,chime(0.06),17.6); addsig(sfx,chime(0.16),END0+0.3)
write_wav(A+'mix2.wav',(vo+mus+sfx)[:int(D*SR)])
p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i',A+'mix2.wav',
  '-c:v','libx264','-crf','21','-preset','medium','-pix_fmt','yuv420p','-maxrate','9M','-bufsize','18M','-af','loudnorm=I=-14:TP=-1.5','-c:a','aac','-b:a','160k','-shortest',A+'anime_motion.mp4'],stdin=subprocess.PIPE)
for n in range(int(D*FPS)):
    raw=bg.stdout.read(W*H*3) if n<NB else None
    if n<NB and len(raw)<W*H*3: raw=last.tobytes()
    p.stdin.write(frame(n,raw).tobytes())
p.stdin.close(); p.wait()
