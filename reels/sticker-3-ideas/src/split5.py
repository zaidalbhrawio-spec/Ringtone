from PIL import Image
import numpy as np, cv2
NM={'j':['opera','runner','fallen','pigeon','tablet4'],'m':['guide','point','kids','kidslol','mic','pager'],'d':['bsick','bshout','bhappy','docear','docpaper']}
for s,names in NM.items():
    im=np.array(Image.open(f'/tmp/w/n/{s}.png').convert('RGBA')); a=(im[...,3]>40).astype('uint8')
    n,l,st,_=cv2.connectedComponentsWithStats(a); big=sorted([j for j in range(1,n) if st[j,4]>8000],key=lambda j:st[j,0]); print(s,len(big),[tuple(int(v) for v in st[j]) for j in big])
    for nm,j in zip(names,big):
        x,y,w,h=st[j,:4]; m=cv2.dilate((l==j).astype('uint8'),np.ones((5,5))); c=im.copy(); c[...,3]=c[...,3]*m
        Image.fromarray(c[max(0,y-3):y+h+3,max(0,x-3):x+w+3]).save(f'/tmp/w/img/{nm}.png')
def stone(n):
    im=np.array(Image.open(f'/tmp/w/img/{n}.png').convert('RGBA')); g=cv2.cvtColor(im[...,:3],cv2.COLOR_RGB2GRAY); g=cv2.createCLAHE(2.,(6,6)).apply(g); r=np.random.default_rng(1); nz=cv2.GaussianBlur(r.normal(0,60,g.shape).astype('float32'),(0,0),1.6)
    v=np.clip(75+g*.56+nz*.35,0,235); im[...,:3]=np.dstack([v*.97,v*.985,v]).astype('uint8'); Image.fromarray(im).save(f'/tmp/w/img/st_{n}.png')
for n in ('shout','c1','c2','c3','cross'): stone(n)
