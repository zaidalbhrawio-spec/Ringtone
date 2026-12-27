from PIL import Image
import numpy as np, cv2
im=np.array(Image.open('/tmp/w/img/s4.png').convert('RGBA')); a=(im[...,3]>40).astype('uint8')
n,l,st,_=cv2.connectedComponentsWithStats(a); big=sorted([j for j in range(1,n) if st[j,4]>8000],key=lambda j:st[j,0]); print([tuple(st[j]) for j in big])
for nm,j in zip(['hike','search','tired','beach','cross'],big):
    x,y,w,h=st[j,:4]; m=cv2.dilate((l==j).astype('uint8'),np.ones((5,5))); c=im.copy(); c[...,3]=c[...,3]*m
    if nm=='tired':  # keep loose sweat drops
        c=im.copy(); c[...,3][:, :x-3]=0; c[...,3][:, x+w+3:]=0
    Image.fromarray(c[max(0,y-3):y+h+3,max(0,x-3):x+w+3]).save(f'/tmp/w/img/{nm}.png')
