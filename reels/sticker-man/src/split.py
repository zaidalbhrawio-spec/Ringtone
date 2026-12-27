from PIL import Image
import numpy as np, cv2
names={1:['stand','tray','sad','panic','shout'],2:['run','pour','tablet','sip','present'],3:['c1','c2','c3','cup','ice']}
sh=Image.new('RGB',(1400,1576),(247,241,222)); k=0
for i in (1,2,3):
    im=np.array(Image.open(f'/tmp/w/img/s{i}.png').convert('RGBA')); a=(im[...,3]>40).astype('uint8')
    n,l,st,_=cv2.connectedComponentsWithStats(a); big=[j for j in range(1,n) if st[j,4]>8000]; big.sort(key=lambda j:st[j,0]); print(i,[tuple(st[j]) for j in big])
    for nm,j in zip(names[i],big):
        x,y,w,h=st[j,:4]; m=cv2.dilate((l==j).astype('uint8'),np.ones((5,5))); c=im.copy(); c[...,3]=c[...,3]*m
        Image.fromarray(c[max(0,y-3):y+h+3,max(0,x-3):x+w+3]).save(f'/tmp/w/img/{nm}.png')
    if i>1:
        t=Image.fromarray(im).resize((1400,788)); sh.paste(t,(0,788*(i-2)),t)
sh.save('/tmp/w/img/p.jpg')
