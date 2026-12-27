"""Timeline: voice line starts, cuts, captions"""
import json
V='/tmp/w/v/'
WAV=[f'{V}{k}_0_1.wav' for k in range(10)]
ST=[.12,3.95,11.05,14.35,18.15,21.0,25.1,29.05,31.75,35.35]; END=39.6
CUT=[0,3.7,10.95,14.2,17.75,20.75,23.45,25.0,28.85,31.55,34.6]      # draw,queue,shout,knot,dark pull,scan,sit,notify,walk,logo,card
B=json.load(open(V+'best.json')); W_=[[w[1] for w in B[str(k)]['words']] for k in range(10)]
W_[5]=W_[5][:4]+W_[5][5:]                                    # STT split «الكود» in two
# rows of words; * = calligraphic accent word
T=[[["ارسم","*زحمة","محلّك"],["بخط","*واحد."]],
   [["أول","زبون","وقف","*يستنّى."]],[["الثاني","وقف","*جنبه."]],[["والعاشر…","ما","لقى"],["وين","*يوقف."]],
   [["موظفك","*بينادي…"],["وما","حدا","*سامع."]],
   [["هاي","مش","زحمة","*شغل."]],[["هاي","زحمة","ناس","*بتستنّى."]],
   [["طيب…","لو","سحبنا","*الخط؟"]],
   [["مع","*رنّة،","زبونك"],["بيمسح","الكود"]],[["وبيقعد","*مرتاح."]],
   [["ولمّا","يجهز","*طلبه،"],["بيوصله","إشعار","على","*تليفونه."]],
   [["بيمشي","لطلبه…"],["*دُغري."]],
   [["نفس","*الزباين…"],["بس","بدون","*زحمة."]]]
L=[(0,0),(1,0),(1,4),(1,7),(2,0),(3,0),(3,4),(4,0),(5,0),(5,5),(6,0),(7,0),(8,0)]          # (voice line, first word)
OUT=[CUT[1],None,None,CUT[2],CUT[3],None,CUT[4]+.35,CUT[5],CUT[6],CUT[7],CUT[8],CUT[9],CUT[10]]
CAPS=[]
for i,(rows,(l,w0)) in enumerate(zip(T,L)):
    k=w0; r=[]
    for row in rows:
        q=[]
        for w in row: q.append((w.lstrip('*'),ST[l]+W_[l][k]-.06,w[0]=='*')); k+=1
        r.append(q)
    CAPS.append([r,r[0][0][1],OUT[i]])
for i,c in enumerate(CAPS):
    if c[2] is None: c[2]=CAPS[i+1][1]-.04
w=lambda l,k: ST[l]+W_[l][k]
P1,P2,P10=w(1,1),w(1,4),w(1,7); SIT=w(5,5); DING=w(6,4); SCAN=w(5,3)
