import sys,wave,numpy as np
sys.path.insert(0,'/home/user/Ringtone/reels-studio'); import lib
from scipy.signal import butter,sosfilt
from tl2 import *
SR=44100;N=int(END*SR);T=np.arange(N)/SR;rng=np.random.default_rng(4);np.random.seed(4)
rd=lambda p:np.frombuffer(wave.open(p).readframes(-1),np.int16)/32768
f=lambda x,fc,k='low':sosfilt(butter(2,fc,k,fs=SR,output='sos'),x)
def add(b,s,t,g=1.):
    i=int(max(0,t)*SR); s=s[:max(0,N-i)]; b[i:i+len(s)]+=s*g
def paper(d,g): n=int(d*SR); e=np.sin(np.pi*np.linspace(0,1,n))**1.4*np.interp(np.arange(n),np.linspace(0,n,20),rng.uniform(.4,1,20)); return f(f(rng.normal(0,1,n),6000),900,'high')*e*g
def air(d,g,a,b): n=int(d*SR); x=rng.normal(0,1,n); m=np.linspace(0,1,n); return (f(x,a)*(1-m)+f(x,b)*m)*np.sin(np.pi*m)**2*g
def bub(g,p=1.): n=int(.11*SR); t=np.arange(n)/SR; return g*np.sin(2*np.pi*np.cumsum(p*(330+2600*t))/SR)*np.exp(-t*34)*np.minimum(1,t/.004)
def blip(g,fr): n=int(.3*SR); t=np.arange(n)/SR; return g*np.sin(2*np.pi*fr*t)*np.exp(-t*16)*np.minimum(1,t/.003)
def step(g): n=int(.09*SR); t=np.arange(n)/SR; return f(rng.normal(0,1,n),2200)*np.exp(-t*55)*g+g*.5*np.sin(2*np.pi*95*t)*np.exp(-t*40)
vo=np.zeros(N); V={k:rd(f'/tmp/w/a/{k}.wav') for k in 'QD'}
g={k:.115/np.sqrt(np.mean(v[np.abs(v)>.02]**2)) for k,v in V.items()}
for k,s,a,b,_ in SEG:
    x=V[s][int(a*SR):int(b*SR)].copy()*g[s]; n=int(.018*SR); x[:n]*=np.linspace(0,1,n); x[-n:]*=np.linspace(1,0,n); add(vo,x,AT[k])
def win(a,b,i=.15,o=.15): return np.clip((T-a)/i,0,1)*np.clip((b-T)/o,0,1)
A=AT; m=np.zeros(N+3*SR); lib.music(m,0,END,bpm=108,chords=((62,65,69),(60,64,67),(58,62,65),(57,61,64)),amp=1,drums=False,mel=[0,3,7,12,10,7,3,7]); m=m[:N]
mb=np.zeros(N+3*SR); lib.music(mb,0,END,bpm=108,chords=((60,64,67),(65,69,72),(67,71,74),(60,64,67)),amp=1,drums=False,mel=[0,4,7,12,16,12,7,4]); mb=mb[:N]
sw=np.clip((T-(A['try']-.2))/.3,0,1); m=m*(1-sw)+mb*sw
beat=np.zeros(N); b0=60/108
for a,b in ((0,A['shop']-.05),(A['each'],A['arr']+1.1),(A['try'],A['abu']-.1),(A['real'],END-1.2)):
    k=0
    while a+k*b0<b: add(beat,lib.kick(.2),a+k*b0); add(beat,lib.hat(.04),a+(k+.5)*b0); k+=1
hush=np.clip(win(A['shop']-.02,A['each']-.05,.03,.2)+win(A['abu']-.1,A['real']-.05,.1,.1),0,1); bed=m*(1-hush)+f(m,320)*hush*.4
fx=np.zeros(N)
def steps(a,b,hz,g):
    k=0
    while a+k/hz<b: add(fx,step(g*(1 if k%2 else .8)),a+k/hz); k+=1
steps(.1,A['shop']-.1,2.87,.12); add(fx,air(1.6,.035,500,1200),.2)
n=int(.28*SR); tt=np.arange(n)/SR; add(fx,f(rng.normal(0,1,n),3500)*.10*np.sin(np.pi*tt/.28)*(1+np.sin(2*np.pi*(38-60*tt)*tt))/2,A['shop']-.06)  # soft scratch
add(fx,paper(.55,.15),A['shop']); add(fx,lib.kick(.35),A['shop']+.5); add(fx,bub(.18,.7),A['how'])
add(fx,blip(.06,880),w('each',5.86)); add(fx,blip(.05,1175),w('each',5.86)+.09); steps(w('each',6.36),A['p1']-.15,3.5,.11)
for i,k in enumerate(('p1','p2','p3')): add(fx,paper(.28,.12),A[k]-.12); add(fx,bub(.12,.8+.25*i),A[k]+.1)
for q in (0,.16): add(fx,(lambda n:f(np.sign(np.sin(2*np.pi*415*np.arange(n)/SR))+np.sign(np.sin(2*np.pi*523*np.arange(n)/SR)),1500)*np.sin(np.pi*np.arange(n)/n)*.022)(int(.11*SR)),w('p3',10.55)+q)
steps(A['m55'],A['m55']+1.7,5,.08)
for i in range(18): add(fx,lib.tick(.05,1700 if i%2 else 1450),A['m55']+.05+i*.095)
add(fx,blip(.06,988),A['m55']+1.8)
for i in range(12): add(fx,bub(.07,1.+.07*i),A['d200']-.06+i*.06)
steps(A['d200'],A['km11']-.1,9,.06); add(fx,paper(.3,.09),A['km11']-.12)
for i in range(6): add(fx,lib.tick(.07,1500),w('km11',15.8)+i*.09)
add(fx,air(.55,.08,1400,400),w('km11',17.0)+.4); add(fx,air(.5,.10,400,2200),A['month']-.25)
d=A['arr']-.1-A['month']
for i in range(30): add(fx,lib.tick(.05,1300+20*i),A['month']+.15+d*(i/30))
for i,q in enumerate((587,740,880,1175)): add(fx,blip(.08,q),A['arr']+.02+i*.07)
add(fx,lib.kick(.35),A['arr']+.12); add(fx,paper(.5,.08),A['arr']+.1)
for i,q in enumerate((784,988,1175)): add(fx,blip(.07,q),w('try',1.95)+i*.07)
add(fx,lib.tick(.2,1100),w('press',24.5)); add(fx,blip(.06,660),w('press',24.5)+.02); add(fx,lib.chime(.30),w('notif',25.45)); steps(A['come'],A['come']+.8,4,.09)
add(fx,air(3.2,.075,350,1300),A['real']-.15); add(fx,air(2.2,.05,1200,350),A['real']+1.1)
for i,q in enumerate((523,659,784,1047)): add(fx,blip(.07,q),w('real',30.1)+i*.075)
add(fx,air(.45,.10,1800,300),A['cta1']-.25); add(fx,lib.chime(.16),A['cta1']-.05); add(fx,bub(.15),A['cta2']+1.0)
env=np.clip(f(np.abs(vo),5)*13,0,1); mix=vo+(bed*1.05+beat*.45)*(1-.5*env)+fx*(1-.25*env); mix*=np.clip((END-T)/.8,0,1)
o=wave.open('/tmp/w/a/mix.wav','wb');o.setnchannels(1);o.setsampwidth(2);o.setframerate(SR);o.writeframes((np.tanh(mix*1.1)/np.abs(np.tanh(mix*1.1)).max()*.95*32767).astype(np.int16));o.close()
