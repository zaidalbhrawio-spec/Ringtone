"""Cut the chosen lines out of the raw takes, tighten the gaps, and write vo.wav + words.json (word start times)."""
import json, subprocess, wave, numpy as np
SR = 44100; SPEED = 1.05
def load(p):
    return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-ac','1','-ar',str(SR),'-f','s16le','-'],capture_output=True,check=True).stdout,np.int16)/32768
SRC = {k: load(f'/tmp/w/v/{k}.mp3') for k in ('t1','r1')}
# (take, from, to, gap after, [(word key, time inside the take)])
CUTS = [
 ('t1',0.04,3.14,.24,[('farq',.08),('zahme',.82),('rahme',1.70),('nuqta',2.68)]),
 ('t1',3.74,4.40,.14,[('zahme2',3.80)]),
 ('t1',4.62,8.06,.26,[('zboon',4.72),('waqef',5.08),('talab',5.66),('byobrod',6.04),('mwazzaf',6.76),('soto',7.40),('rah',7.68)]),
 ('r1',0.00,1.64,.30,[('wnuqta',.06),('hay',.90),('ranneh',1.24)]),
 ('t1',10.62,13.30,.30,[('zboonak',10.76),('yimsah',11.24),('code',11.62),('yoqod',12.30),('mirtah',12.80)]),
 ('t1',13.98,14.82,.22,[('jehez',14.06),('talabo',14.40)]),
 ('t1',15.38,17.22,.26,[('byousalo',15.44),('ishaar',16.02),('ala',16.44),('telefono',16.64)]),
 ('t1',17.52,19.90,.32,[('cafe',17.58),('matam',18.34),('iyada',19.24)]),
 ('t1',20.52,22.68,.34,[('sheel',20.62),('zahme3',20.84),('khalli',21.76),('rahme3',22.22)]),
 ('r1',4.74,5.24,.16,[('ranneh2',4.80)]),
 ('t1',24.31,27.20,1.5,[('jarrib',24.38),('mahal',24.84),('shahr',25.72),('kamel',26.16),('balash',26.60)]),
]
out=[]; words={}; ends=[]; T=0.
for take,a,b,gap,ws in CUTS:
    x=SRC[take][int(a*SR):int(b*SR)].copy(); f=int(.02*SR); x[:f]*=np.linspace(0,1,f); x[-f:]*=np.linspace(1,0,f)
    x*=.13/np.sqrt(np.mean(x[np.abs(x)>.02]**2))
    for k,t in ws: words[k]=round((T+t-a)/SPEED,3)
    out+=[x,np.zeros(int(gap*SR))]; T+=len(x)/SR; ends.append(round(T/SPEED,3)); T+=int(gap*SR)/SR
y=np.concatenate(out); y=y/np.abs(y).max()*.9
f=wave.open('/tmp/w/raw.wav','wb'); f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes((y*32767).astype(np.int16)); f.close()
subprocess.run(['ffmpeg','-v','error','-y','-i','/tmp/w/raw.wav','-af',f'atempo={SPEED}','/tmp/w/vo.wav'],check=True)
words['END']=round(T/SPEED,3); json.dump(dict(w=words,ends=ends),open('/tmp/w/words.json','w'),indent=0); print(words,ends)
