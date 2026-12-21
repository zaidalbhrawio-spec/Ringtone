import os,json,requests,subprocess,sys
K=os.environ['XI']; O='EVftsp1lNFaT7U9yajKK'; S='JC6hpk4WNpF5sOaAJy8W'
L={'cry':(S,'[battle cry] うおおおおおおっ！'),
   'l1':(S,'[shouting] お客さんのスマホに通知が届く！！アプリもいらない！！'),
   'l2':(O,'[screaming] な、なにィィィ！？アプリ……いらないだとォォ！？'),
   'l3':(S,'[excited shouting] しかも待ってる間に、店のメニューもキャンペーンも見られるんだ！'),
   'l4':(O,'[crying loudly] 俺は十年間……ずっと叫んでたのにぃぃぃ！'),
   'win':(O,'[triumphant laugh] わははははは！'),}
for k,(v,t) in L.items():
  for take in range(2):
    r=requests.post(f'https://api.elevenlabs.io/v1/text-to-speech/{v}',headers={'xi-api-key':K},json={'text':t,'model_id':'eleven_v3','language_code':'ja','voice_settings':{'stability':0.0}})
    p=f'/tmp/an/vo2/{k}_{take}'; open(p+'.mp3','wb').write(r.content)
    subprocess.run(['ffmpeg','-v','0','-y','-i',p+'.mp3','-af','silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse','-ar','44100','-ac','1',p+'.wav'])
    s=requests.post('https://api.elevenlabs.io/v1/speech-to-text',headers={'xi-api-key':K},data={'model_id':'scribe_v1','language_code':'jpn'},files={'file':open(p+'.mp3','rb')}).json()
    d=float(subprocess.check_output(['ffprobe','-v','0','-show_entries','format=duration','-of','csv=p=0',p+'.wav']))
    print(k,take,round(d,2),s.get('text'))
