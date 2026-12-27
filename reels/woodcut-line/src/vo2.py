import json,os,re,subprocess,urllib.request,difflib,wave
from concurrent.futures import ThreadPoolExecutor
K=os.environ['XI_API_KEY']; V='LBWTcQo7Ie6Rzp2s8Xff'; os.makedirs('v2',exist_ok=True)
S={0:("ارسم زحمة محلك بخط واحد",["اُرْسُم زَحْمِة مَحَلَّك بْخَطّ واحَد.","ارسم زحمة محلَّك بِخَطّ واحد."]),
1:("اول زبون وقف يستنى الثاني وقف وراه والعاشر ما لقى وين يوقف",["أوّل زبون وِقِف يِستَنّى. الثاني وِقِف وَراه. والعاشر… ما لَقى وين يوقَف.","أول زبون وقف يستنّى. الثاني وقف وراه. والعاشر ما لقى وين يُوقَف!"]),
2:("موظفك بينادي وما حدا سامعه",["مُوَظَّفَك بِينادي… وما حَدا سامْعُه.","موظَّفَك بينادي، وما حدا سامعُه."]),
3:("هاي مش زحمة شغل هاي زحمة ناس بتستنى",["هاي مِش زَحْمِة شُغُل. هاي زَحْمِة ناس بتِستَنّى.","هاي مش زحمة شُغُل… هاي زحمة ناس بتستنّى."]),
4:("طيب واذا فكينا هالعقدة",["طيّب… وإذا فَكّينا هَالعُقْدِة؟","طَيِّب، وإذا فكّينا هالعُقدة؟"]),
5:("مع رنة زبونك بيمسح الكود وبيقعد مرتاح",["مع رَنَّة، زبونَك بيِمسَح الكود وبيُقعُد مِرتاح.","مع رَنَّة، زبونك بيمسح الكود، وبيقعد مرتاح."]),
6:("ولما يجهز طلبه بيوصله اشعار على تليفونه",["ولمّا يِجهَز طَلَبُه، بيوصَلُه إشعار على تليفونُه.","ولمّا يجهز طلبُه، بيوصله إشعار على تليفونه."]),
7:("وبيروح يستلم طلبه دغري",["وبيروح يِستِلم طَلَبُه دُغري.","وبيروح يستلم طلبُه… دُغري."]),
8:("نفس الزباين بس بدون زحمة",["نفس الزَّباين، بَسّ بِدون زَحْمِة.","نفس الزباين… بس بدون زحمة."]),
9:("جربها بمحلك شهر كامل ببلاش",["جَرِّبها بمَحَلَّك… شَهر كامِل، بَبَلاش.","جرّبها بمحلَّك، شهر كامل ببلاش!"])}
def norm(s):
    s=re.sub(r'[\u064B-\u0652\u0670ـ]','',s.lower().replace('الـ code','الكود').replace('ال code','الكود').replace('code','كود').replace('telephone','تليفون')); s=re.sub(r'[^\u0621-\u064A ]',' ',s)
    for a,b in (('أ','ا'),('إ','ا'),('آ','ا'),('ة','ه'),('ى','ي'),('تلفون','تليفون')): s=s.replace(a,b)
    return ' '.join(s.split())
def go(a):
    k,j,seed=a; p=f'v2/{k}_{j}_{seed}'
    if not os.path.exists(p+'.mp3'):
        b=json.dumps({"text":S[k][1][j],"model_id":"eleven_v3","seed":seed,"voice_settings":{"stability":.5,"similarity_boost":.8}}).encode()
        r=urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{V}?output_format=mp3_44100_128",data=b,headers={"xi-api-key":K,"Content-Type":"application/json"}); open(p+'.mp3','wb').write(urllib.request.urlopen(r,timeout=100).read())
    subprocess.run(['ffmpeg','-v','error','-y','-i',p+'.mp3','-af','silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse,loudnorm=I=-15:TP=-1.5','-ar','44100','-ac','1',p+'.wav'],check=True)
    c=['curl','-s','https://api.elevenlabs.io/v1/speech-to-text','-H','xi-api-key: '+K,'-F','model_id=scribe_v1','-F','file=@'+p+'.wav']
    x,y=[json.loads(subprocess.run(c+e,capture_output=True,text=True).stdout) for e in (['-F','language_code=ara'],[])]
    ws=[w for w in x.get('words',[]) if w['type']=='word']; lp=[w.get('logprob',0) for w in ws]; g=[round(b['start']-a_['end'],2) for a_,b in zip(ws,ws[1:])]
    sc=min(difflib.SequenceMatcher(None,norm(z.get('text','')),norm(S[k][0])).ratio() for z in (x,y)); d=wave.open(p+'.wav'); d=d.getnframes()/44100
    return dict(id=p,k=k,score=round(sc,3),lp=round(min(lp or [-9]),2),worst=ws[lp.index(min(lp))]['text'] if lp else '',dur=round(d,2),gaps=g,text=x.get('text'),auto=y.get('text'),words=[(w['text'],w['start'],w['end']) for w in ws])
R=[]
with ThreadPoolExecutor(3) as ex:
    for r in ex.map(go,[(7,0,21),(7,1,21),(7,0,22),(7,1,22),(1,1,21),(1,1,22),(1,1,23),(1,1,24)]): R.append(r); print({a:b for a,b in r.items() if a not in('words','k')},flush=True)
json.dump(R,open('v2/more2.json','w'),ensure_ascii=False)
