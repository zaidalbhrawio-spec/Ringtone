"""Re-render a style reel slower: python3 slow.py <module> <factor> [preview times...]"""
import sys, importlib
from common import *
name, K = sys.argv[1], float(sys.argv[2]); sys.argv = [sys.argv[0]] + sys.argv[3:]
m = importlib.import_module(name)
_add, _music = m.add, m.music
m.add = lambda b, sig, t: _add(b, sig, t * K)
m.music = lambda b, t0, t1, *a, **k: _music(b, t0 * K, t1 * K, *a, **k)
def audio():
    import lib
    old = m.buf
    m.buf = lambda d: old(d * K)
    return m.audio()
main(name + "_slow", m.DUR * K, lambda t: m.frame(t / K), audio)
