import json, wave, sys
sys.path.insert(0, '/tmp/s7/py'); from cfg import R
FPS = 24
def build(k):
    L = R[k]['lines']; d = []
    for i in range(len(L)):
        with wave.open(f'/tmp/s7/r/{k}/vo/t{i:02d}.wav') as w: d.append(w.getnframes()/w.getframerate())
    seg = []; t = 0.0
    for i, (tt, plain, shot) in enumerate(L):
        vo = t + (0.25 if i == 0 else 0.15)
        Ld = max(2.0, (vo - t) + d[i] + 0.45)
        if shot is None or i == len(L)-1: Ld = (vo-t) + d[i] + 1.8
        seg.append(dict(i=i, t=t, L=Ld, vo=vo, shot=shot, txt=plain)); t += Ld
    END = t
    plan = []
    for s in seg:
        if s['shot'] is None: continue
        a, b = round(s['t']*FPS), round((s['t']+s['L'])*FPS)
        if '|' in s['shot']:
            x, y = s['shot'].split('|'); m = round((s['t']+s['L']*0.5)*FPS); plan += [[x, m-a], [y, b-m]]
        else: plan.append([s['shot'], b-a])
    # unique names if repeated shot
    seen = {}; out = []
    for nm, n in plan:
        c = seen.get(nm, 0); seen[nm] = c+1; out.append([nm, n, f'{nm}' if c == 0 else f'{nm}~{c}'])
    json.dump(dict(seg=seg, END=END, plan=out, durs=d), open(f'/tmp/s7/r/{k}/timing.json', 'w'), ensure_ascii=False, indent=1)
    json.dump([[nm, n, al] for nm, n, al in out], open(f'/tmp/s7/r/{k}/plan.json', 'w'))
    print(k, round(END, 1), [(nm, n) for nm, n, _ in out])
for k in (sys.argv[1:] or R): build(k)
