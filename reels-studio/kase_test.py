import sys; sys.path.insert(0,'.')
from kase import *
c=C(TEAL)
for i,m in enumerate(["happy","sad","angry","shock","bored","love"]):
    kase(c,180+ (i%3)*360, 800+(i//3)*800, 0.75, m, t=0.5, steam=0.6)
c.frame().resize((540,960)).save('/tmp/kt.png')
