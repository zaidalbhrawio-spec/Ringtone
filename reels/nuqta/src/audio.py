"""Music (100 BPM-ish pulse locked to the cuts), soft varied effects, and the voice on top -> /tmp/w/mix.wav"""
import wave, numpy as np
from scipy.signal import butter, sosfilt
from film import CUT, w, END, J
SR=44100; N=int(END*SR); rng=np.random.default_rng(5)
flt=lambda x,f,k: sosfilt(butter(2,f,k,fs=SR,output='sos'),x)
E=lambda d: np.arange(int(d*SR))/SR
def add(b,s,at,g=1.):
    i=int(at*SR)
    if i<0: s=s[-i:]; i=0
    s=s[:max(0,N-i)]; b[i:i+len(s)]+=s*g
hz=lambda m: 440*2**((m-69)/12)
def pluck(m,d=.5): x=E(d); return (np.sin(2*np.pi*hz(m)*x)+.3*np.sin(4*np.pi*hz(m)*x)*np.exp(-x*8))*np.exp(-x*8)*np.minimum(1,x/.004)
def bass(m,d=.42): x=E(d); return np.tanh(1.6*np.sin(2*np.pi*hz(m)*x)+.4*np.sin(4*np.pi*hz(m)*x))*np.exp(-x*3.5)*np.minimum(1,x/.006)*np.minimum(1,(d-x)/.03)
def kick(): x=E(.28); return np.sin(2*np.pi*(46*x+7.5*(1-np.exp(-x*34))))*np.exp(-x*13)
def hat(): x=E(.05); return flt(rng.normal(0,1,len(x)),8000,'high')*np.exp(-x*90)
def snap(): x=E(.14); return flt(rng.normal(0,1,len(x)),(1300,4200),'band')*np.exp(-x*38)
def pad(ch,d): x=E(d); e=np.minimum(1,np.minimum(x/.35,(d-x)/.4)); return sum(np.sin(2*np.pi*hz(m)*x*(1+k)) for m in ch for k in (-.002,.002))*e/len(ch)
def whoosh(d,lo,hi): x=E(d); return flt(rng.normal(0,1,len(x)),(lo,hi),'band')*np.sin(np.pi*x/d)**2
def blip(f,d=.12): x=E(d); return np.sin(2*np.pi*(f*x+f*.25*(1-np.exp(-x*40))/40))*np.exp(-x*34)
def bounce(f): x=E(.2); return np.sin(2*np.pi*(f*x+f*.9*(1-np.exp(-x*26))/26))*np.exp(-x*20)
def bell(f,d=1.3): x=E(d); return sum(a*np.sin(2*np.pi*f*r*x)*np.exp(-x*k) for r,a,k in ((1,1,3.2),(2.0,.45,4.5),(3.01,.22,7),(4.2,.1,10)))*np.minimum(1,x/.003)
mu=np.zeros(N); fx=np.zeros(N)
CH=[(57,60,64),(53,57,60),(48,55,64),(55,59,62)]                                   # Am F C G
B=.6; T1=CUT[8]; T2=CUT[16]                                                          # sparse until the brand appears, full after
off=T1-round(T1/B)*B
k=0; t=off if off>=0 else off+B
while t<END-.9:
    beat=int(round((t-off)/B)); ch=CH[(beat//4)%4]; full=t>=T1-.05; quiet=CUT[7]-.05<t<T1-.05
    if beat%4==0: add(mu,pad([ch[0]-12,*ch],4*B+.35),t,.050 if full else .035)
    if not quiet:
        add(mu,kick(),t,.30 if full else .20)
        for h in range(4 if full else 2): add(mu,bass(ch[0]-24+(12 if h==3 else 0),.16),t+h*B/4+B/8*0,.085 if h else .05)
        if full: beat%2==1 and add(mu,snap(),t,.10); add(mu,hat(),t+B/2,.055); add(mu,hat(),t+B*.75,.025)
        for h in (0,1): add(mu,pluck(ch[(beat*2+h)%3]+12),t+h*B/2,.05 if full else .035)
    t+=B
# effects: one per event, all different and quiet
add(fx,blip(520),w['zahme'],.10)
add(fx,bounce(300),CUT[1],.22); add(fx,blip(880),CUT[2]+.26,.14); add(fx,bounce(180),CUT[2]+.26,.20)
for i in range(9): add(fx,blip(240+rng.uniform(-40,90),.06),CUT[3]+.05+.045*i,.07)
for i in range(6): add(fx,bounce(260),CUT[4]+.42+i*np.pi/11,.07) if CUT[4]+.42+i*np.pi/11<CUT[5] else None
add(fx,whoosh(.8,3500,7000),w['byobrod'],.06); add(fx,bell(2100,.5),w['byobrod']+.45,.03)
x=E(1.0); add(fx,np.sin(2*np.pi*np.cumsum(420*np.exp(-x*1.6))/SR)*np.exp(-x*2.4)*np.minimum(1,x/.03),w['rah']+.1,.05)
add(fx,bounce(330),CUT[7]+.34,.24); add(fx,bounce(330),CUT[7]+.58,.10)
add(fx,whoosh(.45,500,1800),CUT[8],.12); [add(fx,bell(f,1.4),w['ranneh']+o,g) for f,o,g in ((1318.5,0,.09),(1760,.13,.09))]
add(fx,whoosh(.5,900,3200),CUT[9],.10); add(fx,bell(1568,.35),CUT[9]+1.3,.05)
add(fx,bounce(120),CUT[10]+.30,.34); add(fx,whoosh(.5,200,700),CUT[10]+.3,.10)
for i in range(9): add(fx,flt(rng.normal(0,1,1300),(1800,5200),'band')*np.exp(-np.arange(1300)/170),CUT[11]+.05+.069*i,.09)
D=w['ishaar']+.02; [add(fx,bell(f,1.2),D+o,.11) for f,o in ((1318.5,0),(1760,.12))]
for o in (0,.45): x=E(.3); add(fx,np.sin(2*np.pi*155*x)*(.6+.4*np.sin(2*np.pi*26*x))*np.exp(-x*7),D+o,.09)
for i,q in enumerate(('cafe','matam','iyada')): add(fx,whoosh(.26,700+500*i,2600+900*i),w[q]-.16,.09); add(fx,blip(400+90*i),w[q],.08)
add(fx,whoosh(.55,300,2600)*np.linspace(.2,1,int(.55*SR)),CUT[15]-.6,.26); add(fx,bounce(90),CUT[15],.36)
add(fx,blip(700),CUT[15]+.5,.07); [add(fx,bell(f,1.8),CUT[16]+.3+o,g) for f,o,g in ((1046.5,0,.06),(1318.5,.1,.07),(1760,.2,.09))]
add(fx,bounce(220),w['shahr'],.18); add(fx,blip(980),J['ends'][-1]+.05,.05)
f=wave.open('/tmp/w/vo.wav'); v=np.frombuffer(f.readframes(-1),np.int16)[::f.getnchannels()]/32768; vo=np.zeros(N); add(vo,v/np.sqrt(np.mean(v[np.abs(v)>.02]**2))*.15,0)
e=np.clip(flt(np.abs(vo),5,'low')*13,0,1); t=np.arange(N)/SR; g=np.clip((END-t)/.7,0,1)
m=np.tanh((vo+mu*1.0*(1-.45*e)+fx*(1-.3*e))*g*1.15); m=m/np.abs(m).max()*.93
q=wave.open('/tmp/w/mix.wav','wb'); q.setnchannels(1); q.setsampwidth(2); q.setframerate(SR); q.writeframes((m*32767).astype(np.int16)); q.close()
print('rms vo/mu/fx',[round(float(np.sqrt(np.mean(z**2))),3) for z in (vo,mu,fx)])
