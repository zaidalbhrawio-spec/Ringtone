"""«قرارات أبو كرم لـ2027». 'X' = line not voiced yet (draft timing only)."""
SEG=[('i1','X',0,.95,.1),('i2','X',0,1.75,.4),('r1','X',0,1.9,.35),('r2','X',0,2.0,.35),('r3','X',0,1.8,.55),('day2','X',0,1.4,.3),('moh','N',7.17,8.7,.75),
('one','X',0,1.6,.4),('rn','N',18.58,19.06,.45),('press','J',26.63,27.45,.12),('notif','J',27.62,29.65,.45),('hot','X',0,1.6,.45),('wish','X',0,1.7,.6),('cta1','D',2.82,4.45,0)]
AT={};SRC={};t=.15
for k,f,a,b,g in SEG: AT[k]=t; SRC[k]=(f,a,b); t+=b-a+g
END=t+2.3; FPS=30
def w(k,src): return AT[k]+src-SRC[k][1]
def fr(k,q): return AT[k]+q*(SRC[k][2]-SRC[k][1])
