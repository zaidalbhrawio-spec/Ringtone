"""أبو كرم series follow card"""
SEG=[('f','FK',0,2.88,.0)]
AT={'f':.2,'cta1':.2}; SRC={'f':('FK',0,2.88)}; END=3.9; FPS=30
def w(k,src): return AT[k]+src-SRC[k][1]
def fr(k,q): return AT[k]+q*(SRC[k][2]-SRC[k][1])
