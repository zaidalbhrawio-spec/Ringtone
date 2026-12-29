from kit3b import *
import kit3b
Y1,Y2=300,430; A=AT; RED=(206,52,44); S2=2
sc=lambda *p:tuple(v*S2 for v in p)
def canvas(w,h,fill=(0,0,0,0)): im=Image.new('RGBA',(int(w*S2),int(h*S2)),fill); return im,ImageDraw.Draw(im)
def fin(im): return im.resize((im.width//S2,im.height//S2),Image.LANCZOS)
def sp(n,h,**k):
    key=(n,h)
    if key not in SP: SP[key]=load(n,h) if not k else sticker(Image.open(I+n+'.png'),h,**k)
    return key
def bgim(im,grain=True):
    a=np.array(im.convert('RGB')).astype('int16'); return np.clip(a+(BG['p'].astype('int16')-np.array(CREAM))//2 if grain else a,0,255).astype('uint8')
def stamp(s,col=RED,size=120):
    f=font('b',size*2); l=f.getlength(s,direction='rtl'); w,h=int(l+110*2),int(size*2*1.55); im=Image.new('RGBA',(w,h),(0,0,0,0)); g=ImageDraw.Draw(im); g.rounded_rectangle((8,8,w-9,h-9),44,fill=(255,250,238,255),outline=col,width=18); g.rounded_rectangle((36,36,w-37,h-37),26,outline=col,width=6); g.text((w/2,h/2),s,font=f,fill=col,anchor='mm',direction='rtl')
    return sticker(im.resize((w//2,h//2),Image.LANCZOS),border=0)
def slam(C,t,n,t0,x,y,rot=-12,s=1.):
    if t<t0-.12: return
    p=pr(t,t0-.12,.14); draw(C,SP[n],x,y,s=s*(2.1-1.1*eio(p)),a=cl(p*1.4),rot=rot,anchor='c')
def shake(C,t,t0,amp=16,d=.3):
    u=t-t0
    if 0<=u<d: k=amp*(1-u/d); C=cv2.warpAffine(C,np.float32([[1.03,0,-16+k*math.sin(u*90)],[0,1.03,-28+k*math.cos(u*71)]]),(W,H),borderMode=cv2.BORDER_REPLICATE)
    return C
def person(C,t,key,t0,x,y=FY,s=1.,amp=7,pop=True,shadow=True,**k):
    p=pr(t,t0,.4); q=back(p,2.4) if pop else 1
    if shadow: ground(C,x,y-4,360*s)
    draw(C,SP[key],x,y,s=s,sx=1.12-.12*q,sy=(.8+.2*q)*(1+.007*math.sin(t*3.3+x)),bend=amp*math.sin(t*2.1+x*.01),**k)
def run(C,t,key,x,y,s=1.,f=13,flip=False): b=abs(math.sin(t*f)); ground(C,x,y,330*s*(1-.25*b)); draw(C,SP[key],x,y-40*s*b,s=s,rot=4*math.sin(t*f),flip=flip)
def card(lines,w,h,fill=WHITE,r=34,border=8):
    im,g=canvas(w,h); g.rounded_rectangle(sc(0,0,w-1,h-1),r*S2,fill=fill)
    for s,x,y,z,col,an in lines: g.text(sc(x,y),s,font=font('b',z*S2),fill=col,anchor=an,direction='rtl' if isar(s) else 'ltr')
    return sticker(fin(im),border=border)
def waves(C,t,x,y,ang,col,bgc,n=3,mx=340):
    for k in range(n):
        r=(t*1.6+k/n)%1; cv2.ellipse(C,(x,y),(int(50+mx*r),int(50+mx*r)),ang,-28,28,tuple(int(bgc[j]+(col[j]-bgc[j])*(1-r)) for j in range(3)),9,cv2.LINE_AA)
def notif(C,t,g,t0,wds,key='للزبون',tk=None,ink=INK,x=540):
    sk=0 if t<g else 6*math.sin(t*50)*max(0,1-(t-g)*1.8); man(C,t,'c3big',t0,x=x+sk,s=.84)
    if t>g: draw(C,SP['notif'],540,600-(1-back(pr(t,g,.38),1.8))*160,s=.6+.4*eo(pr(t,g,.25)),a=eo(pr(t,g,.1)),rot=-2+1.2*math.sin(t*2),anchor='c')
    words(C,t,wds,Y1-20,62,ink); hl(C,t,key,tk or g,Y2-18,size=100)
def strike(C,x,y,w,p,col=RED,th=15):
    if p>0: cv2.line(C,(int(x-w/2),int(y+16)),(int(x-w/2+w*p),int(y+16-32*p)),col,th,cv2.LINE_AA)
def cta(C,t,t0,hero,y,extra=None,s=1.):
    kit3b.HLH=1.42
    draw(C,SP['logo'],540,440,s=.8+.2*back(pr(t,t0,.4)),a=eo(pr(t,t0,.2)),anchor='c'); a=A['cta1']; k=(SRC['cta1'][2]-SRC['cta1'][1])
    words(C,t,[('جرّب',a),('رنّة',a+.2*k)],735,72,CREAM); hl(C,t,'شهر ببلاش',a+.42*k,868,size=112)
    if extra: words(C,t,extra,1000,58,CREAM)
    person(C,t,hero,t0+.05,540,y,s,shadow=False); popin(C,t,'cmt',END-1.75,540,1610,rot=-2,wob=.8)
def confetti(C,t,t0,x,y,n=30):
    for i in range(n):
        u=t-t0
        if 0<u<1.8: a=i*2.4; v=380+(i*83%340); draw(C,SP[('hl','hc')[i%2]],x+math.cos(a)*v*u*1.3,y+math.sin(a)*v*u*1.3+520*u*u,s=.62,rot=i*40+t*140,a=1-pr(u,1.1,.6),anchor='c')
def punch(C,t,cuts):
    last=max([v for v in cuts if v<=t] or [0]); z=1+.022*(1-eo(pr(t,last,.22)))
    return cv2.warpAffine(C,np.float32([[z,0,540*(1-z)],[0,z,960*(1-z)]]),(W,H),borderMode=cv2.BORDER_REPLICATE) if z>1.001 else C
init(); BG['p']=paper(CREAM,(226,216,186)); BG['d']=paper(TEAL,(8,82,80),3)
def main(frame):
    m=sys.argv[1]
    if m=='s':
        ts=[float(x) for x in sys.argv[3:]]; o=Image.new('RGB',(6*300,((len(ts)+5)//6)*533))
        for i,t in enumerate(ts): f=Image.fromarray(frame(t)).resize((300,533),Image.LANCZOS); ImageDraw.Draw(f).text((4,4),f'{t:.2f}',fill=(255,0,0)); o.paste(f,(i%6*300,i//6*533))
        o.save(sys.argv[2],quality=88)
    else:
        a,b,out=int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
        p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-c:v','libx264','-preset','medium','-crf','17','-threads','1','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vf','scale=out_color_matrix=bt709',out],stdin=subprocess.PIPE)
        for i in range(a,b): p.stdin.write(frame(i/30).tobytes())
        p.stdin.close(); sys.exit(p.wait())
