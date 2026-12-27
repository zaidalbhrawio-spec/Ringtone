import sys,wave,numpy as np
sys.path.insert(0,'/home/user/Ringtone/reels-studio'); import lib
from scipy.signal import butter,sosfilt
from tl import *
SR=44100;N=int(END*SR);T=np.arange(N)/SR;rng=np.random.default_rng(4);np.random.seed(4)
rd=lambda p:np.frombuffer(wave.open(p).readframes(-1),np.int16)/32768
f=lambda x,fc,k='low':sosfilt(butter(2,fc,k,fs=SR,output='sos'),x)
def add(b,s,t,g=1.):
    i=int(max(0,t)*SR); s=s[:max(0,N-i)]; b[i:i+len(s)]+=s*g
def paper(d,g): n=int(d*SR); e=np.sin(np.pi*np.linspace(0,1,n))**1.4*np.interp(np.arange(n),np.linspace(0,n,20),rng.uniform(.4,1,20)); return f(f(rng.normal(0,1,n),6000),900,'high')*e*g
def air(d,g,a,b): n=int(d*SR); x=rng.normal(0,1,n); m=np.linspace(0,1,n); return (f(x,a)*(1-m)+f(x,b)*m)*np.sin(np.pi*m)**2*g
def bub(g,p=1.): n=int(.11*SR); t=np.arange(n)/SR; return g*np.sin(2*np.pi*np.cumsum(p*(330+2600*t))/SR)*np.exp(-t*34)*np.minimum(1,t/.004)
def blip(g,fr): n=int(.3*SR); t=np.arange(n)/SR; return g*np.sin(2*np.pi*fr*t)*np.exp(-t*16)*np.minimum(1,t/.003)
vo=np.zeros(N); V={k:rd(f'/tmp/w/a/{k}.wav') for k in 'BD'}
g={k:.115/np.sqrt(np.mean(v[np.abs(v)>.02]**2)) for k,v in V.items()}
for k,s,a,b,_ in SEG:
    x=V[s][int(a*SR):int(b*SR)].copy()*g[s]; n=int(.018*SR); x[:n]*=np.linspace(0,1,n); x[-n:]*=np.linspace(1,0,n); add(vo,x,AT[k])
def win(a,b,i=.15,o=.15): return np.clip((T-a)/i,0,1)*np.clip((b-T)/o,0,1)
m=np.zeros(N+3*SR); lib.music(m,0,END,bpm=100,chords=((60,64,67),(57,60,64),(65,69,72),(55,59,62)),amp=1,drums=False,mel=[0,7,12,7,16,12,7,4]); m=m[:N]
rush=np.zeros(N); b0=.3
for k in range(int((AT['twelve']-AT['q1'])/b0)): add(rush,lib.kick(.22) if k%2==0 else lib.hat(.05),AT['q1']+k*b0)
beat=np.zeros(N)
for a,b in ((0,AT['his']-.1),(AT['try'],END-1.2)):
    k=0
    while a+k*.6<b: add(beat,lib.kick(.2),a+k*.6); add(beat,lib.hat(.04),a+k*.6+.3); k+=1
full=win(-1,AT['his'],.1,.3)+win(AT['eight'],AT['twelve'],.3,.3)+win(AT['try'],END+2,.3)
bed=m*np.clip(full,0,1)+f(m,380)*(1-np.clip(full,0,1))*.55*(1-win(AT['zero']-.35,AT['zero']+.7,.1,.4))
fx=np.zeros(N); A=AT
add(fx,paper(.45,.10),0); add(fx,bub(.2),w('intro',.62)); add(fx,paper(.3,.12),A['all']-.2)
for i in range(3): add(fx,bub(.10,1.2+.2*i),w('all',2.1)+i*.13)
for i in range(10): add(fx,blip(.05,520*1.0595**(i*2)),A['200']+i*.1)
add(fx,paper(.35,.08),A['his']-.08); add(fx,lib.kick(.5),A['zero']); add(fx,air(.35,.10,500,2500),A['zero']+.38)
add(fx,air(.5,.16,300,1800),A['watch']-.3); add(fx,paper(.6,.05),A['watch']+.5)
add(fx,paper(.3,.10),A['eight']-.12); add(fx,lib.tick(.10,1500),A['eight']+.1)
n=int(.75*SR); tt=np.arange(n)/SR; add(fx,f(rng.normal(0,1,n),1400)*.05*np.sin(np.pi*tt/.75)+.03*np.sin(2*np.pi*np.cumsum(500+500*tt+60*np.sin(40*tt))/SR)*np.sin(np.pi*tt/.75),w('eight',9.8))
for i,k in enumerate(('q1','q2','q3')): add(fx,bub(.17,.8+.25*i),A[k]-.03)
for i in range(3): add(fx,bub(.09,1.5+.2*i),A['q3']+.16+.09*i)
add(fx,air(.8,.2,400,3000),A['left']+.1)
for i in range(6): add(fx,lib.tick(.07,320),A['left']+.12+i*.13)
for i,k in enumerate(('call1','call2','call3')): add(fx,bub(.13,.7),A[k]+.03)
for i in range(11): add(fx,lib.tick(.09,1900 if i%2 else 1500),A['twelve']-.05+i*.085)
for i,q in enumerate((2093,2637,3136,3951)): add(fx,blip(.055,q),w('ice',20.74)-.1+i*.05)
add(fx,paper(.25,.09),w('ice',20.74)-.12)
for i,q in enumerate((784,988,1175)): add(fx,blip(.07,q),w('try',1.95)+i*.07)
add(fx,lib.tick(.2,1100),w('press',22.95)); add(fx,blip(.06,660),w('press',22.95)+.02)
add(fx,lib.chime(.30),w('notif',24.52)); add(fx,paper(.3,.09),A['noA']-.1)
for k,q in (('noA',26.4),('noB',27.34)): add(fx,air(.18,.13,1500,4500),w(k,q)+.03); add(fx,air(.18,.11,2500,1200),w(k,q)+.17)
add(fx,paper(.3,.08),A['today']-.1); add(fx,air(.6,.13,400,3500),A['hot']-.2)
for i,q in enumerate((523,659,784,1047)): add(fx,blip(.08,q),w('hot',31.26)+.03+i*.075)
add(fx,air(.45,.11,1800,300),A['cta1']-.25); add(fx,lib.chime(.16),A['cta1']-.05); add(fx,bub(.15),A['cta2']+1.2)
env=np.clip(f(np.abs(vo),5)*13,0,1); mix=vo+(bed*1.05+beat*.45+rush*.5)*(1-.5*env)+fx*(1-.25*env); mix*=np.clip((END-T)/.8,0,1)
o=wave.open('/tmp/w/a/mix.wav','wb');o.setnchannels(1);o.setsampwidth(2);o.setframerate(SR);o.writeframes((np.tanh(mix*1.1)/np.abs(np.tanh(mix*1.1)).max()*.95*32767).astype(np.int16));o.close()
