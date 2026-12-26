import os,json,subprocess,urllib.request,base64,wave,sys
import numpy as np
from concurrent.futures import ThreadPoolExecutor
K=os.environ['XI_API_KEY']
R0="أوَّل ما تِجْهَز. سُخْنِة، ومَزْبوطَة."; R5="سُخْنِة، وأَكْلُه سُخُن."
T={'K0a':("هاي كَهْوِتَك "+R0,'ك'),'K0b':("هاي كهوتك "+R0,'ك'),'K5a':("بيستلم كَهْوِتُه "+R5,'ك'),
'Q0a':("هاي قَهْوِتَك "+R0,'ق'),'Q0b':("هاي قَهْوِتَك "+R0,'ق'),'Q0c':("هاي، قَهْوتَك "+R0,'ق'),'Q0d':("هاي قَهوَتَك "+R0,'ق'),'Q0e':("هاي قَّهْوِتَك "+R0,'ق'),'Q0f':("هاي… قهوتك "+R0,'ق'),
'Q5a':("بيستلم قَهْوِتُه "+R5,'ق'),'Q5b':("بيستلم قهوته سُخنة، وأكله سُخن.",'ق'),'Q5c':("بيستلم قَهوَتُه "+R5,'ق'),'Q5d':("بيستلم قَّهْوِتُه "+R5,'ق')}
def go(k):
    j=f'q/{k}.json'
    if not os.path.exists(j):
        b=json.dumps({"text":T[k][0],"model_id":"eleven_v3","voice_settings":{"stability":0.5,"similarity_boost":0.8}}).encode()
        r=urllib.request.Request("https://api.elevenlabs.io/v1/text-to-speech/LBWTcQo7Ie6Rzp2s8Xff/with-timestamps?output_format=mp3_44100_128",data=b,headers={"xi-api-key":K,"Content-Type":"application/json"})
        d=json.load(urllib.request.urlopen(r,timeout=120)); open(f'q/{k}.mp3','wb').write(base64.b64decode(d.pop('audio_base64'))); json.dump(d,open(j,'w'))
    return k
def stt(p):
    r=json.loads(subprocess.run(['curl','-s','https://api.elevenlabs.io/v1/speech-to-text','-H','xi-api-key: '+K,'-F','model_id=scribe_v1','-F','language_code=ara','-F','timestamps_granularity=character','-F','file=@'+p],capture_output=True,text=True).stdout)
    return r
def load(p):
    return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-ac','1','-ar','16000','-f','s16le','-'],capture_output=True).stdout,np.int16)/32768
def lpcF(x):
    x=np.append(x[0],x[1:]-.95*x[:-1])*np.hamming(len(x)); r=np.correlate(x,x,'full')[len(x)-1:][:17]; r[0]*=1.0001
    from scipy.linalg import solve_toeplitz
    a=solve_toeplitz(r[:-1],r[1:]); z=np.roots(np.r_[1,-a]); z=z[z.imag>0]; f=np.angle(z)*8000/np.pi; b=-np.log(abs(z))*16000/np.pi
    return [int(v) for v in sorted(f[(b<500)&(f>200)])[:3]]
def feat(p,t0,t1):
    x=load(p); a=max(0,int((t0-.12)*16000)); s=x[a:int((t1)*16000)]; h=80
    e=np.array([np.sqrt(np.mean(s[i:i+160]**2)) for i in range(0,len(s)-160,h)]); n=len(e)
    lo=np.argmin(e[:max(4,int(n*.6))]); th=max(e[lo:])*.35                       # stop closure, then vowel onset
    v=lo+np.argmax(e[lo:]>th); b=lo+np.argmax(e[lo:]>e[lo]*2.5+1e-4); vs=v*h
    bu=s[max(0,b*h-40):b*h+280]; S=np.abs(np.fft.rfft(bu*np.hanning(len(bu)),1024))**2; f=np.fft.rfftfreq(1024,1/16000); m=(f>600)&(f<6000)
    return dict(closure=round(20*np.log10(e[lo]+1e-6)),burst_cent=int((S[m]*f[m]).sum()/S[m].sum()),burst_pk=int(f[m][S[m].argmax()]),vot=int((v-b)*5),F=[lpcF(s[vs+o:vs+o+400]) for o in (80,240,400) if vs+o+400<len(s)])
if __name__=='__main__':
    with ThreadPoolExecutor(3) as ex: list(ex.map(go,T))
    old=[('OLD0','vo/cand/l0_0_eleven_v3.mp3'),('OLD0b','vo/cand/l0_1_eleven_v3.mp3'),('OLD5','vo/cand/l5_1_eleven_v3.mp3'),('OLD5b','vo/cand/l5_0_eleven_v3.mp3')]
    items=[(k,f'q/{k}.mp3') for k in T]+old
    with ThreadPoolExecutor(3) as ex: rs=list(ex.map(lambda i:stt(i[1]),items))
    for (k,p),r in zip(items,rs):
        w=[w for w in r['words'] if w['type']=='word'][1]
        print(k,w['text'],w['start'],w['end'],feat(p,w['start'],w['end']),'|',r['text'])
