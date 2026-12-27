"""«قرارات أبو كرم لـ2027» timing. Y = the New Year take; N, J, D = lines reused from earlier reels."""
SEG=[('i1','Y',0,.9,.12),('i2','Y',1.16,3.24,.4),('r1','Y',3.66,5.24,.45),('r2','Y',5.5,7.68,.4),('r3','Y',7.9,9.68,.6),('day2','Y',10.0,11.28,.3),('moh','N',7.17,8.7,.75),
('one','Y',11.6,13.69,.4),('rn','N',18.58,19.06,.45),('press','J',26.63,27.45,.12),('notif','J',27.62,29.65,.45),('hot','Y',13.98,15.56,.45),('wish','Y',15.96,17.92,.5),('cta1','D',2.82,4.45,0)]
AT={};SRC={};t=.15
for k,f,a,b,g in SEG: AT[k]=t; SRC[k]=(f,a,b); t+=b-a+g
END=t+2.3; FPS=30
def w(k,src): return AT[k]+src-SRC[k][1]
def fr(k,q): return AT[k]+q*(SRC[k][2]-SRC[k][1])
