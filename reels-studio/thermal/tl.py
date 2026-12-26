import json
V='/tmp/w/vo/'
FILES=[V+f'final{i}.wav' for i in range(8)]
ST=[.45, 3.95, 7.25, 11.85, 16.2, 20.9, 24.5, 27.65]; END=31.0
CUT=[0, 7.0, 11.6, 15.95, 20.3, 24.2, 27.35, END]           # cup, plate, cold sip, phone, contrast+hot sip, comes back, end card
DING=ST[4]+2.35
W_=json.load(open(V+'words.json'))
K={0:{'سخنة'},1:{'وصلت'},2:{'سخن','بارد'},3:{'مش','زاكي'},4:{'رنّة','إشعار'},5:{'سخنة','سخن'},6:{'وبيرجع'},7:{'رنّة','ببلاش'}}
ROWS=[["هاي قهوتك أول ما تجهز.","سخنة ومزبوطة."],["وهاي هي نفسها،","لما وصلت لإيد الزبون."],["والأكل نفس الشي.","طلع سخن، ووصل بارد."],["الزبون ما رح يقول بردت.","رح يقول أكلهم مش زاكي."],["مع رنّة، أول ما يجهز الطلب،","بيوصله إشعار على تليفونه."],["بيستلم قهوته سخنة،","وأكله سخن."],["وبيرجع. لأنه ذاقها","زي ما إنت عملتها."],[]]
CAPS=[]
for i,rows in enumerate(ROWS):
    k=0; out=[]
    for r in rows:
        row=[]
        for w in r.split(): row.append((w, ST[i]+W_[i][k][1]-.05, w.strip('.،') in K[i])); k+=1
        out.append(row)
    if rows: assert k==len(W_[i]),(i,k,len(W_[i])); CAPS.append((out, ST[i]-.1, min(ST[i+1]-.05, ST[i]+W_[i][-1][2]+.55, CUT[i+1])))
