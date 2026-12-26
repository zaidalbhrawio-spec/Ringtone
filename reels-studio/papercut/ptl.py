import json
V='/tmp/w/p/'
FILES=[V+f'vo/f{i}.wav' for i in range(8)]
ST=[.5,3.55,6.6,12.05,16.0,19.85,22.5,25.4]; END=28.9
CUT=[0,6.3,11.75,15.75,19.6,22.25,25.1,END]
SUB=[6.3,8.2,9.72]                     # coffee, fries, cheese
DING=ST[4]+1.36
W_=json.load(open(V+'words.json'))
ROWS=[["شايف هالبخار؟","هاد طعم شغلك."],["بس إذا برد الطلب،","راح الطعم معه."],["القهوة بتصير مُرّة.","البطاطا بتطرى.","والجبنة بتجمد."],["وزبونك ما بيذوق","اللي طلع من عندك.","بيذوق اللي وصله."],["مع رنّة، بيوصله إشعار","أول ما يجهز طلبه."],["بيستلمه سخن،","وبخاره طالع."],["وبيرجع،","لأنه الطعم بيرجّع."]]
K=[{'طعم'},{'راح','الطعم'},{'مُرّة','بتطرى','بتجمد'},{'وصله'},{'رنّة'},{'سخن'},{'وبيرجع'}]
CAPS=[]
for i,rows in enumerate(ROWS):
    k=0; out=[]
    for r in rows:
        row=[]
        for w in r.split(): row.append((w,ST[i]+W_[i][k][1]-.05,w.strip('.،؟') in K[i])); k+=1
        out.append(row)
    assert k==len(W_[i]),(i,k)
    if i==2:                            # one line per picture
        for j,row in enumerate(out): CAPS.append(([row],row[0][1]-.1,(SUB+[CUT[2]])[j+1]))
    else: CAPS.append((out,ST[i]-.1,min(ST[i+1]-.05,CUT[i+1] if i else ST[1]-.05,ST[i]+W_[i][-1][2]+.7)))
