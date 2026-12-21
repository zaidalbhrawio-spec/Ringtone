import sys,os,json,difflib,subprocess,wave,concurrent.futures as cf
sys.path.insert(0,'/tmp/s7/py')
from tts7 import tts, stt, norm
from cfg2 import T
old={(r[0],r[1]):r[2] for r in json.load(open('/tmp/s7/stt_all.json'))}
def dur(p):
    with wave.open(p) as w: return w.getnframes()/w.getframerate()
def job(ki):
    k,i=ki; t=T[k][i]; d=f'/tmp/s7/r/{k}/vo'; best=None
    seg=json.load(open(f'/tmp/s7/r/{k}/timing.json'))['seg'][i]; room=seg['L']-0.25
    for a in range(int(os.environ.get('TRIES','1'))):
        mp=f'{d}/n{i}_{a}.mp3'; wv=f'{d}/n{i}_{a}.wav'
        if not os.path.exists(mp):
            import time
            for z in range(6):
                try: tts(t,mp); break
                except Exception as e: time.sleep(4+4*z)
        subprocess.run(['ffmpeg','-v','error','-y','-i',mp,'-af','silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse','-ac','1','-ar','44100',wv],check=True)
        sc=difflib.SequenceMatcher(None,norm(stt(mp)),norm(t)).ratio(); L=dur(wv)
        if best is None or sc>best[0]: best=(sc,wv,L,a)
        if sc>=0.97: break
    return k,i,round(old[(k,i)],2),round(best[0],2),round(best[2],2),round(room,2),best[1]
keys=[tuple(x.split(':')) for x in sys.argv[1:]]; keys=[(k,int(i)) for k,i in keys]
with cf.ThreadPoolExecutor(2) as ex: res=list(ex.map(job,keys))
json.dump(res,open('/tmp/s7/redo_%s.json'%os.environ.get('TAG','a'),'w'),ensure_ascii=False)
for r in res: print(*r[:6], r[6].split('/')[-1])
