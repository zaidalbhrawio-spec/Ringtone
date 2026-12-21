import os,json,requests,subprocess,sys
K=os.environ['XI']; O='ZUGgdvOA3Ci1wlNYW0yJ'; S='Mw7z4OZeUftXQhplQJxC'
L={'o0':(O,'[skeptical] ほう……叫ばずに、客が「できた」って分かるってのか？'),
'cry':(S,'[battle cry] うおおおおおっ！'),
's1':(S,'[shouting] 客のスマホに通知が届くんだ！アプリもいらねぇ！'),
'o2a':(O,'[trembling whisper] ア、アプリ……いらない……だと……？'),
'o2b':(O,'[screaming] なにィィィィ！？'),
's3':(S,'[excited] しかも待ってる間に、店のメニューもキャンペーンも見られるんだぜ！'),
'o4':(O,'[crying loudly] 俺は十年間……ずっと叫んでたのにぃぃ！'),
'o6a':(O,'[triumphant laugh] わははははは！'),
'o6b':(O,'[shouting with joy] ランナ、最高だぁぁ！'),
's5':(S,'[cheerful] 無料で試してみな！コメントに「ランナ」って書いてくれよな！')}
for k,(v,t) in L.items():
  for take in range(2):
    r=requests.post(f'https://api.elevenlabs.io/v1/text-to-speech/{v}',headers={'xi-api-key':K},json={'text':t,'model_id':'eleven_v3','language_code':'ja','voice_settings':{'stability':0.0}})
    p=f'/tmp/an/vo3/{k}_{take}'; open(p+'.mp3','wb').write(r.content)
    subprocess.run(['ffmpeg','-v','0','-y','-i',p+'.mp3','-af','silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse','-ar','44100','-ac','1',p+'.wav'])
    s=requests.post('https://api.elevenlabs.io/v1/speech-to-text',headers={'xi-api-key':K},data={'model_id':'scribe_v1','language_code':'jpn'},files={'file':open(p+'.mp3','rb')}).json()
    d=float(subprocess.check_output(['ffprobe','-v','0','-show_entries','format=duration','-of','csv=p=0',p+'.wav']))
    print(k,take,round(d,2),s.get('text'))
