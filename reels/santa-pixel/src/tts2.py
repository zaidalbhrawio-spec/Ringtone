import urllib.error,time,json,os,sys,urllib.request,subprocess
from concurrent.futures import ThreadPoolExecutor
K=os.environ['XI_API_KEY'];L=json.load(open('lines2.json'))
def job(a):
    i,j,k=a;p=f'vo2/l{i}_{j}_{k}.mp3';w=p[:-3]+'wav'
    if not os.path.exists(p):
        b=json.dumps({"text":L[i][j],"model_id":"eleven_v3","seed":100+k,"voice_settings":{"stability":0.5,"similarity_boost":0.8}}).encode()
        r=urllib.request.Request("https://api.elevenlabs.io/v1/text-to-speech/LBWTcQo7Ie6Rzp2s8Xff?output_format=mp3_44100_128",data=b,headers={"xi-api-key":K,"Content-Type":"application/json"})
        for z in range(8):
            try: D=urllib.request.urlopen(r,timeout=120).read();break
            except urllib.error.HTTPError as e:
                if e.code!=429 or z==7: raise
                time.sleep(2+z*2)
        open(p,'wb').write(D)
        subprocess.run(['ffmpeg','-v','error','-y','-i',p,'-af','silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse','-ac','1','-ar','44100',w],check=True)
    s=json.loads(subprocess.run(['curl','-s','https://api.elevenlabs.io/v1/speech-to-text','-H','xi-api-key: '+K,'-F','model_id=scribe_v1','-F','language_code=ara','-F','file=@'+p],capture_output=True,text=True).stdout)
    ws=[(x['text'],round(x.get('logprob',0),2)) for x in s.get('words',[]) if x['type']=='word']
    return a,round((os.path.getsize(w)-44)/88200,2),s.get('text',s),[x for x in ws if x[1]<-.15]
T=[tuple(map(int,x.split('_'))) for x in sys.argv[1:]] or [(i,j,k) for i in range(7) for j in range(2) for k in range(2)]
with ThreadPoolExecutor(2) as e:
    for r in e.map(job,T): print(*r,flush=True)
