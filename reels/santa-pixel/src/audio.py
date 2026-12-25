import numpy as np,wave,subprocess
from scipy.signal import lfilter,butter,fftconvolve
import reel as Rr
SR=44100;TOT=Rr.TOT;N=int(TOT*SR);T=Rr.T
mus=np.zeros(N+SR*3);sfx=np.zeros_like(mus);vo=np.zeros_like(mus);rng=np.random.default_rng(1)
def add(b,t,x,g=1): 
    i=int(t*SR);x=x[:max(0,len(b)-i)];b[i:i+len(x)]+=x*g
f=lambda m:440*2**((m-69)/12)
def note(m,d,duty=.25,dec=3,kind='sq'):
    t=np.arange(int(d*SR))/SR;p=(t*f(m)*(1+.003*np.sin(2*np.pi*5.5*t)*(t>.12)))%1
    x=np.where(p<duty,1.,-1.)-(2*duty-1) if kind=='sq' else 4*np.abs(p-.5)-1
    e=np.exp(-dec*t)*np.minimum(1,t/.004)*np.minimum(1,(d-t)/.015);return x*e
def bell(m,d=1.2,g=1):
    t=np.arange(int(d*SR))/SR;return g*sum(a*np.sin(2*np.pi*f(m)*r*t)*np.exp(-k*t) for r,a,k in((1,1,4),(2,.5,6),(3.01,.25,9),(5.4,.12,14)))
def noise(d,lo,hi,dec):
    n=int(d*SR);b,a=butter(2,[lo/(SR/2),hi/(SR/2)],'band');return lfilter(b,a,rng.standard_normal(n))*np.exp(-dec*np.arange(n)/SR)
B=(TOT-1.3)/66
C1=[(76,1),(76,1),(76,2),(76,1),(76,1),(76,2),(76,1),(79,1),(72,1.5),(74,.5),(76,4),(77,1),(77,1),(77,1.5),(77,.5),(77,1),(76,1),(76,1),(76,.5),(76,.5)]
A=C1+[(76,1),(74,1),(74,1),(76,1),(74,2),(79,2)];Z=C1+[(79,1),(79,1),(77,1),(74,1),(72,4)]
ch=[48,48,48,48,53,48,50,55,48,48,48,48,53,48,55,48]
b=0
for m,l in A+Z:
    add(mus,b*B,note(m,l*B*.92,.25,2.2),.16);add(mus,b*B,bell(m+12,.8),.05);b+=l
for bar in range(16):
    r=ch[bar]
    for k in range(4): add(mus,(bar*4+k)*B,note(r if k%2==0 else r+7,B*.8,kind='tri',dec=3),.3)
    for k in(1,3): 
        for q in(12,16 if r!=50 else 15,19): add(mus,(bar*4+k)*B,note(r+q,B*.4,.5,9),.045)
for k in range(128): add(mus,k*B/2,noise(.12,6000,14000,38),.10 if k%2==0 else .05)
for m in(48,60,64,67,72,84): add(mus,64*B,note(m,1.8,.25,2),.09);add(mus,64*B,bell(m,1.8),.06)
bb,aa=butter(2,6500/(SR/2));mus=lfilter(bb,aa,mus)
for (k,_),t in zip(Rr.VO,Rr.VS):
    x=np.frombuffer(wave.open(f'vo/l{k}.wav').readframes(10**8),np.int16)/32768;add(vo,t,x*.9/np.abs(x).max())
# sfx
for i in range(14): add(sfx,.05+i*.26,bell(96+(i%2)*3,.25),.05)
def whoosh(d,g):
    x=noise(d,500,4000,0);n=len(x);return x*np.sin(np.pi*np.arange(n)/n)**2*g
add(sfx,.0,whoosh(1.8,.35))
for i,(s,a,x,y) in enumerate(Rr.NM):
    t=np.arange(int(.13*SR))/SR;add(sfx,T[1]+a,np.sign(np.sin(2*np.pi*(300+i*40-900*t)*t))*np.exp(-14*t),.10)
add(sfx,T[2],whoosh(1.6,.4));add(sfx,T[2]+1.55,noise(.35,60,500,12),.9)
for i in range(6): add(sfx,T[2]+1.55+i*.05,bell(98,.2),.06)
for i in range(8): add(sfx,T[3]+.7+i*.08,noise(.05,800,3000,50),.35)
for i,m in enumerate((72,76,79,84,88,91)): add(sfx,T[3]+1.35+i*.055,bell(m,1),.16)
add(sfx,T[3]+1.33,noise(.25,200,2500,16),.6)
add(sfx,T[4]+Rr.PRESS,noise(.05,1500,6000,70),.9)
def chime(t):
    for i,m in enumerate((79,84,91)): add(sfx,t+i*.11,bell(m,1.3),.24)
    for i in range(4): add(sfx,t+.05+i*.12,note(38,.07,.5,2),.05)
chime(T[4]+1.75+.38);chime(T[5]+2.12);chime(T[6]+3.0)
sm=np.convolve(np.abs(vo),np.ones(4410)/4410,'same')[:len(mus)];duck=1-.62*np.clip(sm/.05,0,1)
mix=mus*.62*duck+sfx*.6+vo*1.0
mix=mix[:N];mix[-int(.25*SR):]*=np.linspace(1,0,int(.25*SR));mix=np.tanh(mix*.95)
w=wave.open('mix.wav','wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((mix/np.abs(mix).max()*.95*32767).astype(np.int16).tobytes())
m=mus[:10*SR].copy();m[-SR//2:]*=np.linspace(1,0,SR//2);w=wave.open('mus.wav','wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((m/np.abs(m).max()*.6*32767).astype(np.int16).tobytes())
