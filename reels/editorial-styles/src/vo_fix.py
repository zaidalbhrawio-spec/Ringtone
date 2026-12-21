# regenerate lines; process (trim+loudnorm) then STT twice; keep variant whose BOTH transcripts match dialect target best
import json,os,sys,subprocess,difflib,re,urllib.request
KEY=os.environ['XI_API_KEY']; VOICE='LBWTcQo7Ie6Rzp2s8Xff'
spec=json.load(open(sys.argv[1])); out=sys.argv[2]; os.makedirs(out,exist_ok=True)
def norm(s):
    s=s.lower().replace('comment','كومنت').replace('telephone','تليفونه')
    s=re.sub(r'[\u064B-\u0652\u0670ـ]','',s); s=re.sub(r'[^\u0621-\u064A0-9 ]',' ',s)
    for a,b in (('أ','ا'),('إ','ا'),('آ','ا'),('ة','ه'),('ى','ي'),('ـ','')): s=s.replace(a,b)
    return ' '.join(s.split())
def tts(text,p,seed):
    body=json.dumps({"text":text,"model_id":"eleven_v3","seed":seed,"voice_settings":{"stability":0.5,"similarity_boost":0.8}}).encode()
    r=urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{VOICE}?output_format=mp3_44100_128",data=body,headers={"xi-api-key":KEY,"Content-Type":"application/json"})
    open(p,'wb').write(urllib.request.urlopen(r,timeout=120).read())
def proc(src,dst):
    subprocess.run(['ffmpeg','-v','error','-y','-i',src,'-af','silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse,loudnorm=I=-15:TP=-1.5','-ar','44100','-ac','1',dst],check=True)
def stt(p,lang=True):
    a=['curl','-s','-X','POST','https://api.elevenlabs.io/v1/speech-to-text','-H','xi-api-key: '+KEY,'-F','model_id=scribe_v1','-F','file=@'+p]
    if lang: a[-2:-2]=['-F','language_code=ara']
    j=json.loads(subprocess.run(a,capture_output=True,text=True).stdout); return j.get('text',''),[(w['text'],w['start'],w['end']) for w in j.get('words',[]) if w.get('type')=='word']
res={}
for key,item in spec.items():
    target=norm(item['target']); best=None
    for j,text in enumerate(item['cands']):
        for seed in item.get('seeds',[1,2]):
            mp=f'{out}/{key}_{j}_{seed}.mp3'; wv=f'{out}/{key}_{j}_{seed}.wav'
            if not os.path.exists(mp): tts(text,mp,seed)
            proc(mp,wv); t1,words=stt(wv); t2,_=stt(wv,False)
            sc=min(difflib.SequenceMatcher(None,norm(t1),target).ratio(),difflib.SequenceMatcher(None,norm(t2),target).ratio())
            print(key,j,seed,round(sc,3),'|',t1,'|',t2,flush=True)
            if best is None or sc>best[0]: best=(sc,wv,words,t1,t2)
            if sc>=0.97: break
        if best[0]>=0.97: break
    res[key]=dict(score=best[0],wav=best[1],words=best[2],t=best[3]); print('BEST',key,round(best[0],3),best[1],flush=True)
json.dump(res,open(out+'/best.json','w'),ensure_ascii=False,indent=1)
