import json,re,os,sys,urllib.request,subprocess,difflib
K=os.environ['XI_API_KEY']
L=json.load(open('/tmp/w/lines.json'))
for i,vs in enumerate(L):
  for j,t in enumerate(vs):
    p=f'/tmp/w/vo/l{i}_{j}.mp3'
    if os.path.exists(p): continue
    b=json.dumps({"text":t,"model_id":"eleven_v3","voice_settings":{"stability":0.5,"similarity_boost":0.8}}).encode()
    r=urllib.request.Request("https://api.elevenlabs.io/v1/text-to-speech/LBWTcQo7Ie6Rzp2s8Xff?output_format=mp3_44100_128",data=b,headers={"xi-api-key":K,"Content-Type":"application/json"})
    open(p,'wb').write(urllib.request.urlopen(r,timeout=120).read())
    w=p[:-4]+'.wav'
    subprocess.run(['ffmpeg','-v','error','-y','-i',p,'-af','silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse','-ac','1','-ar','44100',w],check=True)
    d=(os.path.getsize(w)-44)/88200
    s=subprocess.run(['curl','-s','https://api.elevenlabs.io/v1/speech-to-text','-H','xi-api-key: '+K,'-F','model_id=scribe_v1','-F','language_code=ara','-F','file=@'+p],capture_output=True,text=True).stdout
    print(i,j,round(d,2),json.loads(s).get('text',s),flush=True)
