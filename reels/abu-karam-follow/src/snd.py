import sys,os,wave,importlib,numpy as np
sys.path.insert(0,'/home/user/Ringtone/reels-studio'); import lib
from scipy.signal import butter,sosfilt
R=sys.argv[1]; TLm=importlib.import_module('tl'+R); AT=A=TLm.AT; SEG=TLm.SEG; END=TLm.END; w=TLm.w
SR=44100;N=int(END*SR);T=np.arange(N)/SR;rng=np.random.default_rng(7);np.random.seed(7)
rd=lambda p:np.frombuffer(wave.open(p).readframes(-1),np.int16)/32768
f=lambda x,fc,k='low':sosfilt(butter(2,fc,k,fs=SR,output='sos'),x)
fx=np.zeros(N); beat=np.zeros(N)
def add(s,t,g=1.,b=None):
    b=fx if b is None else b; i=int(max(0,t)*SR); s=s[:max(0,N-i)]; b[i:i+len(s)]+=s*g
def tt(d): return np.arange(int(d*SR))/SR
def paper(d,g): n=int(d*SR); e=np.sin(np.pi*np.linspace(0,1,n))**1.4*np.interp(np.arange(n),np.linspace(0,n,20),rng.uniform(.4,1,20)); return f(f(rng.normal(0,1,n),6000),900,'high')*e*g
def air(d,g,a,b): n=int(d*SR); x=rng.normal(0,1,n); m=np.linspace(0,1,n); return (f(x,a)*(1-m)+f(x,b)*m)*np.sin(np.pi*m)**2*g
def bub(g,p=1.): t=tt(.11); return g*np.sin(2*np.pi*np.cumsum(p*(330+2600*t))/SR)*np.exp(-t*34)*np.minimum(1,t/.004)
def blip(g,fr,d=16): t=tt(.4); return g*np.sin(2*np.pi*fr*t)*np.exp(-t*d)*np.minimum(1,t/.003)
def step(g): t=tt(.09); return f(rng.normal(0,1,len(t)),2200)*np.exp(-t*55)*g+g*.5*np.sin(2*np.pi*95*t)*np.exp(-t*40)
def thud(g): t=tt(.22); return g*(np.sin(2*np.pi*np.cumsum(120*np.exp(-t*14)+48)/SR)*np.exp(-t*17)+.35*f(rng.normal(0,1,len(t)),1800)*np.exp(-t*60))
def sing(d,g,fr):   # soft vibrato "aaah" formant tone, far behind the voice
    t=tt(d); ph=2*np.pi*np.cumsum(fr*(1+.018*np.sin(2*np.pi*5.6*t)*np.minimum(1,t*3)))/SR; x=sum(np.sin(k*ph)/k for k in range(1,14)); x=sosfilt(butter(2,[620,1250],'band',fs=SR,output='sos'),x); return g*x*np.sin(np.pi*np.linspace(0,1,len(t)))**.6
def flap(g): return air(.13,g,500,1500)
def steps(a,b,hz,g):
    k=0
    while a+k/hz<b: add(step(g*(1 if k%2 else .8)),a+k/hz); k+=1
def ding(t,notes,g=.07,gap=.07): [add(blip(g,q),t+i*gap) for i,q in enumerate(notes)]
def win(a,b,i=.15,o=.15): return np.clip((T-a)/i,0,1)*np.clip((b-T)/o,0,1)
def music(bpm,ch,mel): m=np.zeros(N+3*SR); lib.music(m,0,END,bpm=bpm,chords=ch,amp=1,drums=False,mel=mel); return m[:N]
def beats(a,b,bpm):
    k=0; q=60/bpm
    while a+k*q<b: add(lib.kick(.2),a+k*q,b=beat); add(lib.hat(.04),a+(k+.5)*q,b=beat); k+=1
def finish(bed,hush=None):
    if hush is not None: hush=np.clip(hush,0,1); bed=bed*(1-hush)+f(bed,320)*hush*.4
    vo=np.zeros(N); V={k:rd(f'/tmp/w/a/{k}.wav') for k in {s[1] for s in SEG} if k!='X'}; g={k:.115/np.sqrt(np.mean(v[np.abs(v)>.02]**2)) for k,v in V.items()}
    for k,s,a,b,_ in SEG:
        if s=='X': continue   # draft: line not voiced yet
        x=V[s][int(a*SR):int(b*SR)].copy()*g[s]; n=int(.018*SR); x[:n]*=np.linspace(0,1,n); x[-n:]*=np.linspace(1,0,n); add(x,AT[k],b=vo)
    env=np.clip(f(np.abs(vo),5)*13,0,1); mix=vo+(bed*1.05+beat*.45)*(1-.5*env)+fx*(1-.25*env); mix*=np.clip((END-T)/.8,0,1); mix=np.tanh(mix*1.1); mix=mix/np.abs(mix).max()*.95
    o=wave.open(f'/tmp/w/a/mix_{R}.wav','wb');o.setnchannels(1);o.setsampwidth(2);o.setframerate(SR);o.writeframes((mix*32767).astype(np.int16));o.close()
def end():
    add(air(.45,.10,1800,300),A['cta1']-.25); add(lib.chime(.16),A['cta1']-.05); add(bub(.15),END-1.75)
C1=((60,64,67),(57,60,64),(65,69,72),(67,71,74)); 
if R=='j':
    m=music(112,((60,64,67),(65,69,72),(62,65,69),(67,71,74)),[0,4,7,4,9,7,4,2]); q=A['a4']-.1
    beats(0,A['r3'],112); beats(A['press'],END-1.2,112); add(paper(.4,.1),0); add(bub(.13),A['i2'])
    for k,b in (('a1','a1b'),('a2','a2b'),('a3','a3b')): add(air(.4,.1,400,1800),A[k]-.2); add(bub(.16),A[b]-.03)
    add(sing(2.,.05,392),A['r1']+.1); steps(A['r1b'],A['r1b']+1.,11,.08)
    for t in (A['r1b']+.95,A['r2c']+.62,A['r3b']+1.05): add(thud(.42),t)
    steps(A['a2'],A['a2']+.8,8,.1); steps(A['r2'],A['r2c']-.1,8,.08); add(air(.3,.1,2200,400),A['r2c']-.2); add(thud(.3),A['r2c']+.08)
    for i in range(3): add(blip(.03,1568-120*i),A['r2c']+.3+i*.1)
    for i in range(16): add(flap(.13),A['r3']-.05+i*.1)
    for i in range(12): add(lib.tick(.07,1700 if i%2 else 1450),A['r3b']-.2+i*.1)
    for i in range(6): add(blip(.02,4200,40),A['a4']+.75+i*.06+.35*(i//3))
    for i in range(3): add(bub(.1,.7),A['a4']+.5+i*.22)
    add(lib.tick(.2,1100),w('press',27.05)); add(blip(.06,660),w('press',27.07)); add(lib.chime(.3),w('notif',27.97))
    for k in ('n1','n2','n3'): add(bub(.13),A[k]-.03); add(air(.2,.12,1500,4500),A[k]+.44)
    add(thud(.4),A['hire']+.3); ding(A['hire']+.35,(784,988,1175,1568)); add(paper(.6,.07),A['hire']+.35); end(); finish(m,win(q,A['press']-.05))
if R=='m':
    m=music(92,((57,60,64),(53,57,60),(60,64,67),(55,59,62)),[0,7,12,16,14,12,7,3]); beats(A['here'],A['q']-.1,92); beats(A['mic'],A['how'],92); beats(A['press'],A['ask'],92); beats(A['cta1'],END-1.2,92)
    for i,d in enumerate((0,.09,.2,.45)): add(blip(.03,120+i*3,8),d); add(lib.tick(.05,2400),d)
    add(air(1.,.08,200,1200),.1); steps(A['trip']-.05,A['trip']+.6,7,.07); add(air(.5,.09,300,1500),A['here']-.25); add(thud(.18),A['cnt'])
    for i in range(3): add(thud(.12),A['old']+i*.05)
    add(bub(.2,.7),A['q']); add(paper(.3,.08),A['yes']-.12); add(air(.4,.09,300,1500),A['mic']-.25)
    t=tt(.5); add(.018*np.sin(2*np.pi*np.cumsum(1700+300*t)/SR)*np.sin(np.pi*t/.5),A['moh']-.25); add(bub(.14),A['moh'])
    for i in range(5): add(bub(.13,.8+.12*i),A['five']+i*.09)
    for i in range(7): add(blip(.022,900+rng.uniform(-150,350),22),A['five']+.95+i*.085)
    add(air(.4,.09,300,1500),A['pg']-.25); [add(f(np.sign(np.sin(2*np.pi*95*tt(.12))),700)*.05,A['pg']+.35+i*.2) for i in range(3)]
    add(air(.3,.12,2500,500),w('lost',18.02)); add(thud(.38),w('lost',17.96)+.42); add(bub(.18,.7),A['how']); add(lib.tick(.2,1100),w('press',21.4)); add(air(.9,.12,400,3200),w('press',21.4)); add(lib.chime(.3),w('notif',22.49))
    add(air(.6,.09,250,900),A['ask']-.3); ding(A['cafe']-.05,(659,784,988)); add(thud(.4),A['mus']-.08); add(air(1.2,.07,900,200),A['mus']); end(); finish(m,win(A['q']-.1,A['mic']-.2)+win(A['ask']-.1,A['cafe']-.05)+win(A['mus']-.1,A['cta1']-.2))
if R=='d':
    m1=music(88,((57,60,64),(62,65,69),(55,59,62),(57,60,64)),[0,3,7,3,8,7,3,2]); m2=music(110,((60,64,67),(65,69,72),(67,71,74),(60,64,67)),[0,4,7,12,16,12,7,4]); s=np.clip((T-A['cure']+.1)/.3,0,1); m=m1*(1-s)+m2*s
    beats(A['doc'],A['said']-.1,88); beats(A['exam'],A['diag']-.1,88); beats(A['cure'],END-1.2,110)
    add(air(.8,.07,800,200),.2); [add(blip(.045,1000,10),A['doc']+.1+i*.42) for i in range(3)]; steps(A['doc']-.1,A['doc']+.45,6,.09)
    add(bub(.13),A['open']-.05); add(sing(.6,.045,294),w('open',4.8)); M=A['moh']; add(thud(.45),M); add(air(1.5,.16,300,2200),M-.05); [add(lib.tick(.05,900+60*i),M+.1+i*.07) for i in range(12)]
    for i in range(5): add(step(.10),A['exam']+i*.42); add(step(.07),A['exam']+i*.42+.13)
    for i in range(14): add(lib.tick(.05,1200+45*i),A['press_']+i*.075)
    [add(blip(.045,1320,14),A['press_']+1.05+i*.16) for i in range(3)]; steps(A['leave'],A['back']+.5,5,.08)
    add(paper(.4,.12),A['diag']-.15); add(thud(.45),A['chr']+.06); add(paper(.45,.12),A['cure']-.1); add(bub(.18),A['rn']-.03); ding(A['rn'],(784,988,1175)); add(lib.tick(.2,1100),w('btn',19.85)); add(lib.chime(.3),w('notif',22.33)); add(air(.5,.1,400,3000),A['rest']-.25); ding(w('rest',24.22),(523,659,784,1047),.08)
    end(); finish(m,win(A['said']-.1,A['moh']-.03,.1,.05)+win(A['diag']-.1,A['cure']-.15))

if R=='y':
    m=music(118,((60,64,67),(57,60,64),(65,69,72),(67,71,74)),[12,7,16,12,19,16,12,7]); beats(0,A['day2']-.1,118); beats(A['one'],END-1.2,118)
    def boom(t,g=.13): add(thud(g),t); [add(f(rng.normal(0,1,500),7000)*np.exp(-np.arange(500)/90)*.05,t+.12+rng.uniform(0,.5)) for _ in range(14)]
    for t in (.35,1.75,3.15): boom(t)
    for i in range(4): add(bub(.13,.9+.1*i),.02+i*.09)
    add(air(.4,.1,300,1500),A['r1']-.55); add(paper(.4,.12),A['r1']-.42)
    for k in ('r1','r2','r3'): add(bub(.15),A[k]-.05); [add(f(rng.normal(0,1,1500),5200)*np.hanning(1500)*.035,A[k]+.05+i*.09) for i in range(6)]
    steps(A['r2'],A['r2']+1.9,8,.07); add(paper(.3,.14),A['day2']-.12); add(thud(.2),A['day2']+.05)
    M=A['moh']; add(thud(.42),M); add(air(1.4,.14,300,2200),M-.05); [add(paper(.14,.16),M+.55+i*.14) for i in range(3)]; add(thud(.45),M+1.12)
    add(air(.4,.09,300,1500),A['one']-.25); ding(A['rn']-.03,(659,784,988,1319)); add(lib.tick(.2,1100),w('press',27.05)); add(blip(.06,660),w('press',27.07)); add(lib.chime(.3),w('notif',27.97))
    add(air(.3,.07,900,300),A['hot']+.2); boom(A['wish'],.2); boom(A['wish']+.7); [add(bub(.12,.9+.1*i),A['wish']-.1+i*.09) for i in range(4)]; end(); finish(m,win(A['day2']-.1,A['one']-.15))
def sea(a,b,g=.05): n=np.zeros(N); x=f(f(rng.normal(0,1,N),1400),180,'high'); return x*g*(.55+.45*np.sin(2*np.pi*T/3.6))*win(a,b,.4,.4)
if R=='h':
    m=music(104,((65,69,72),(60,64,67),(62,65,69),(67,71,74)),[12,9,7,9,16,14,12,7]); fx+=sea(0,A['cta1']-.2)
    beats(0,A['h3']-.1,104); beats(A['h7'],END-1.2,104)
    for i,k in enumerate((A['h2']-.05,w('h2',2.68),w('h2',3.2))): add(bub(.14,.9+.15*i),k)
    steps(A['h3']-.1,A['h3']+.4,6,.06); M=A['moh']; add(thud(.36),M); add(air(1.3,.12,300,2200),M-.05)
    t=tt(.45); add(.05*np.sin(2*np.pi*np.cumsum(260+1500*t)/SR)*np.sin(np.pi*t/.45),A['h4']+.05); add(thud(.36),A['h4b']-.08); ding(A['h4b'],(988,1319),.06)
    for i in range(7): add(blip(.05*(1-i/9),2093 if i%2 else 1760,9),A['h5']-.1+i*.13)
    steps(A['h5b']-.1,A['h5b']+1.2,9,.09); [add(bub(.1,.7+.15*i),w('h6',14.36)-.1+i*.08) for i in range(3)]; add(lib.tick(.09,1500),w('h6',14.76)); add(paper(.35,.12),w('h7',17.5)-.1); add(bub(.14),w('h7',18.52)); add(lib.chime(.3),w('h8',20.05)); add(air(.8,.08,400,1600),A['h9']-.2); end(); finish(m,win(A['h3']-.1,A['h4']-.05,.3))
if R=='b':
    m=music(96,((60,64,67),(57,60,64),(62,65,69),(67,71,74)),[7,4,0,4,9,7,4,2]); beats(0,A['b6']-.2,96); beats(A['b8'],A['b9']-.15,96); beats(A['cta1'],END-1.2,96)
    steps(0,.8,5,.08); g=w('b2',2.72); add(air(.4,.14,2400,400),g-.42); add(thud(.55),g); [add(lib.tick(.05,1800+90*i),g+.04+i*.05) for i in range(5)]
    [add(blip(.028,2600+300*i,30),A['b3']+.05+i*.11) for i in range(5)]; add(thud(.3),A['b4']); add(air(.8,.1,300,1800),A['b4']-.05); add(blip(.05,1568,9),A['b4']+.02)
    add(bub(.15,.8),w('b5',.7)); [add(f(rng.normal(0,1,1200),5200)*np.hanning(1200)*.05,w('b5b',2.6)+i*.06) for i in range(7)]
    def snore(t0): n=int(.8*SR); add(f(rng.normal(0,1,n),420)*np.sin(np.pi*np.linspace(0,1,n))**2*(.6+.4*np.sign(np.sin(2*np.pi*26*np.arange(n)/SR)))*.16,t0)
    snore(A['b6']-.1); snore(A['b6']+1.); M=A['moh']; add(thud(.5),M); add(air(1.4,.14,300,2200),M-.05); [add(lib.tick(.05,700+70*i),M+.1+i*.09) for i in range(8)]
    g=w('b7',16.0); add(air(.7,.16,400,2600),g); ding(A['b8']-.03,(659,784,988)); q=w('b8b',19.5); add(lib.tick(.2,1100),q); add(lib.chime(.3),q+.3); snore(A['b9']+.35); snore(A['b9']+1.45); end(); finish(m,win(A['b6']-.15,A['b7']-.1)+win(A['b9']-.15,A['cta1']-.25))
if R=='g':
    m=music(84,((57,60,64),(62,65,69),(64,68,71),(57,60,64)),[0,3,7,8,7,3,2,0]); fx+=f(f(rng.normal(0,1,N),7000),1500,'high')*.012*(win(0,A['g3']-.15)+win(A['g8']-.14,A['cta1']-.25))
    beats(A['g3']-.1,A['g6']-.15,84); beats(A['press'],A['g8']-.15,84); beats(A['cta1'],END-1.2,84)
    add(thud(.3),A['g2']-.12); add(blip(.05,110,5),A['g2']-.1)
    for i in range(5): add(step(.07),A['g2b']-.1+i*.24)
    for k in ('g3','g4','g5'): add(air(.3,.12,500,2000),A[k]-.2); add(paper(.18,.1),A[k]-.05); add(lib.tick(.09,900),A[k]+.05)
    for i in range(3): [add(blip(.05,q,12),A['g5b']-.1+i*.42+j*.09) for j,q in enumerate((1319,1568))]
    [add(bub(.12,.9+.1*i),A['g5c']+i*.39) for i in range(4)]; add(paper(.4,.14),A['g6']-.14); add(thud(.5),A['g6b']+.05); ding(A['g7']-.03,(659,784,988,1319)); add(lib.tick(.2,1100),w('press',27.05)); add(lib.chime(.3),w('notif',27.97)); add(thud(.34),A['g8']-.12); add(bub(.14,.7),A['g8']-.05); end(); finish(m,win(A['g1b']+.1,A['g2']-.12)+win(A['g8']-.14,A['cta1']-.25))
if R=='f':
    m=music(110,((60,64,67),(65,69,72),(67,71,74),(60,64,67)),[7,9,12,16,14,12,16,19]); beats(.2,END-.6,110)
    ding(.03,(1319,1568),.06,.1); add(bub(.14),.12); add(bub(.15,.8),w('f',2.44)); add(lib.chime(.14),w('f',2.5)); finish(m)
