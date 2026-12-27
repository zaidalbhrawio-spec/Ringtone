import sys,wave,numpy as np
from scipy.signal import butter,sosfilt,resample
sys.path.insert(0,'/home/user/Ringtone/reels-studio')
import lib
from tl import *
SR=44100; N=int(END*SR); t=np.arange(N)/SR; rng=np.random.default_rng(7)
bp=lambda x,a,b: sosfilt(butter(2,(a,b),'band',fs=SR,output='sos'),x)
lp=lambda x,f: sosfilt(butter(2,f,fs=SR,output='sos'),x)
def add(b,s,at,g=1.): i=int(at*SR); s=s[:max(0,N-i)]; b[i:i+len(s)]+=s*g
def env(d): return np.arange(int(d*SR))/SR
def scratch(d,rate,g):                                          # wax crayon dragged over paper, strokes at `rate` per second
    x=env(d); n=bp(rng.normal(0,1,len(x)),1100,5200); m=.45+.55*np.abs(np.sin(np.pi*rate*x+.6*np.sin(x*3.1))); gr=np.interp(x,np.linspace(0,d,int(d*70)),rng.uniform(.4,1,int(d*70))); return n*m*gr*np.minimum(1,np.minimum(x/.05,(d-x)/.09))*g
def step(g): x=env(.12); return (np.sin(2*np.pi*95*x)*np.exp(-x*45)+.25*bp(rng.normal(0,1,len(x)),400,2200)*np.exp(-x*60))*g
def tok(f,g): x=env(.16); return (np.sin(2*np.pi*f*x)+.4*np.sin(2*np.pi*f*2.7*x))*np.exp(-x*38)*g       # wooden tap
def brush(d,g): x=env(d); return bp(rng.normal(0,1,len(x)),350,3800)*np.sin(np.pi*x/d)**1.5*g
def thud(g): x=env(.5); return np.sin(2*np.pi*(48*x+22*(1-np.exp(-x*20))/20*2))*np.exp(-x*8)*g
def note(m,d,g): x=env(d); f=440*2**((m-69)/12); return (np.sin(2*np.pi*f*x)+.35*np.sin(4*np.pi*f*x)*np.exp(-x*3)+.12*np.sin(6*np.pi*f*x)*np.exp(-x*6))*np.exp(-x*2.6)*np.minimum(1,x/.006)*g
def pad(ch,d,g): x=env(d); e=np.minimum(1,np.minimum(x/.5,(d-x)/.6)); return sum(np.sin(2*np.pi*440*2**((m-69)/12)*x*(1+k))+.3*np.sin(4*np.pi*440*2**((m-69)/12)*x) for m in ch for k in (-.0015,.0015))*e*g/len(ch)
mu=np.zeros(N); B=60/100
# act 1: tense plucks that crowd up; act 2 (after the pull): open and warm
A1=[(57,60,64),(55,59,62),(53,57,60),(52,56,59)]; A2=[(60,64,67),(55,59,62),(57,60,64),(53,57,60)]
bar=0; T0=0.
while T0<CUT[4]-.05:
    ch=A1[bar%4]; add(mu,pad([ch[0]-12,*ch],4*B+.5,.05),T0); dens=1 if T0<CUT[1] else 2
    for k in range(4*dens): (T0+k*B/dens<CUT[4]-.1) and add(mu,note(ch[k%3]+(12 if k%4==3 else 0),.8,.05+.008*bar),T0+k*B/dens)
    T0+=4*B; bar+=1
mu[int((CUT[4]+.0)*SR):]*=0
x=env(CUT[5]-CUT[4]); add(mu,(np.sin(2*np.pi*55*x)+.5*np.sin(2*np.pi*82.4*x))*np.minimum(1,x/.4)*.07,CUT[4])
T0=CUT[5]; bar=0
while T0<END-.2:
    ch=A2[bar%4]; add(mu,pad([ch[0]-12,*ch],4*B+.5,.06),T0)
    for k in range(8): T0+k*B/2<END-1 and add(mu,note((ch[0],ch[1],ch[2],ch[1]+12)[k%4],1.,.075),T0+k*B/2)
    if T0<CUT[10]:
        for k in range(4): add(mu,lib.kick(.16) if k%2==0 else lib.hat(.05),T0+k*B); add(mu,lib.hat(.03),T0+(k+.5)*B)
    T0+=4*B; bar+=1
fx=np.zeros(N)
add(fx,scratch(3.0,2.6,.16),0); add(fx,scratch(.6,2,.10),CUT[1]-.05)
for i,q in enumerate([P1,P2]+[P2+.95+.13*i for i in range(7)]+[P10-.05]): add(fx,tok((300,340,290,360,320,380,310,350,330,270)[i],.2 if i<2 else .13),q)
x=env(.55); add(fx,np.sin(2*np.pi*np.cumsum(620*np.exp(-x*2.2))/SR)*np.exp(-x*3)*.09,P10+1.95)
add(fx,scratch(2.9,5.5,.13),CUT[2]); [add(fx,tok(300+20*i,.08),w(3,4)-.25+.08*i) for i in range(7)]
add(fx,brush(.5,.42),CUT[4]-.02); add(fx,thud(.35),CUT[4]+.3)
a=ST[4]+W_[4][2]-.1; add(fx,scratch(CUT[5]-a,9,.10),a); [add(fx,step(.3),a+.35*i) for i in range(5)]
add(fx,brush(.25,.16),CUT[5]-.05); add(fx,lib.tick(.16,1500),SCAN+.5); add(fx,lib.pop(.16),SCAN+.58)
add(fx,scratch(.95,2,.10),CUT[6]-.2); [add(fx,tok(260+25*i,.12),CUT[6]+.12+.13*i) for i in range(6)]
add(fx,brush(.3,.14),CUT[7]-.05); add(fx,lib.chime(.5),DING); 
for k in range(3): x=env(.28); add(fx,np.sin(2*np.pi*150*x)*(np.sin(2*np.pi*24*x)>0)*np.minimum(1,(.28-x)/.05)*.07,DING+k*.42)
k=CUT[8]+.05
while k<CUT[9]-.15: add(fx,step(.34),k); k+=.267
add(fx,scratch(2.35,2.2,.15),CUT[9]); add(fx,scratch(.6,9,.17),CUT[10]+.05); add(fx,thud(.5),CUT[10]+.62); add(fx,lib.chime(.3),CUT[10]+.66); add(fx,lib.pop(.16),ST[9]+W_[9][4]+.4)
vo=np.zeros(N)
for p,s in zip(WAV,ST): f=wave.open(p); v=np.frombuffer(f.readframes(-1),np.int16)/32768; add(vo,v/np.sqrt(np.mean(v[np.abs(v)>.02]**2))*.14,s)
e=np.clip(lp(np.abs(vo),5)*14,0,1); m=(vo+mu*1.15*(1-.5*e)+fx*(1-.35*e))*np.clip((END-t)/.8,0,1); m=np.tanh(m*1.15); m=m/np.abs(m).max()*.94
print('vo end',[round(s+wave.open(p).getnframes()/SR,2) for p,s in zip(WAV,ST)],'rms vo/mu/fx',[round(float(np.sqrt(np.mean(z**2))),3) for z in (vo,mu,fx)])
f=wave.open('mix.wav','wb'); f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes((m*32767).astype(np.int16)); f.close()
