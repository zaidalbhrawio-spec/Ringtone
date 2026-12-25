from reel import *
def tx(s,f,sz,c,y,pill=None):
    im=Image.new('RGBA',(1080,1920),(0,0,0,0));d=ImageDraw.Draw(im);ff=ImageFont.truetype(f'/tmp/f/Tajawal-{f}.ttf',sz);kw=dict(font=ff,anchor='mm',direction='rtl',language='ar');w=ff.getlength(s,direction='rtl')
    if pill: d.rounded_rectangle((540-w/2-60,y-65,540+w/2+60,y+55),60,fill=pill)
    d.text((540,y),s,fill=c,**kw);return im
L=[(tx('بابا نويل وصل عمّان','Medium',76,WHITE,340),0),(tx('ومعه هدية لكافيه واحد','Bold',68,LIME,440),.7),(tx('الريل نزل','Bold',62,TEAL,1330,LIME),1.8)]
p=subprocess.Popen('ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s 1080x1920 -r 24 -i - -ss 0 -t 10 -i mus.wav -c:v libx264 -crf 18 -pix_fmt yuv420p -c:a aac -b:a 160k -ac 2 -shortest -movflags +faststart story4_santa.mp4'.split(),stdin=subprocess.PIPE)
for n in range(240):
    t=n/24;im=sA((int(t*12)/12)%5,5).resize((1080,1920),0)
    for a,s in L:
        if t>=s: k=ease((t-s)/.35) if s else 1;im.paste(a,(0,int((1-k)*40)),a.getchannel('A').point(lambda v:int(v*k)))
    p.stdin.write(im.tobytes())
p.stdin.close();p.wait()
