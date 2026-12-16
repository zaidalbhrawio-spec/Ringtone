"""Batch 08 helpers: centered word-by-word captions (high/middle of frame), end card, owner CTA."""
from common import *
from b5_common import endcard as _endcard
_w = {}
def wsp(w, size, col):
    k = (w, size, col)
    if k not in _w: _w[k] = text_sprite(w, size, col, stroke=4, stroke_color=(0, 0, 0), pad=6)
    return _w[k]

def say(im, t, t0, t1, s, y=820, size=84, band=True, hi=LIME):
    """Word-by-word caption centred on y (RTL, wraps at ~900 px); current word in lime."""
    if not (t0 <= t < t1): return
    ws = s.split(" "); n = len(ws); per = max(0.12, (t1 - t0 - 0.5) / n); shown = min(n, int((t - t0) / per) + 1)
    sps = [wsp(w, size, WHITE) for w in ws]
    lines = [[]]; acc = 0
    for k in range(n):
        if acc + sps[k].width > 900 and lines[-1]: lines.append([]); acc = 0
        lines[-1].append(k); acc += sps[k].width + 16
    lh = size * 1.3; top = y - lh * (len(lines) - 1) / 2
    if band:
        b = Image.new("RGBA", (W, int(lh * len(lines) + 70)), (0, 0, 0, 110))
        im.alpha_composite(b, (0, int(top - lh / 2 - 35))) if im.mode == "RGBA" else im.paste(Image.new("RGB", b.size, (0, 0, 0)), (0, int(top - lh / 2 - 35)), b)
    for li, line in enumerate(lines):
        tot = sum(sps[k].width + 16 for k in line) - 16; x = W / 2 + tot / 2
        for k in line:
            if k < shown:
                sp = wsp(ws[k], size, hi) if k == shown - 1 else sps[k]
                q = back(prog(t, t0 + k * per, t0 + k * per + 0.15))
                place(im, sp, x - sps[k].width / 2, top + li * lh + (1 - clamp(q)) * 16, max(0.05, q))
            x -= sps[k].width + 16

def endcard(t, u):
    im = Image.new("RGBA", (W, H), TEAL + (255,)); _endcard(im, u, 640)
    place(im, text_sprite("اكتب «رنّة» بالكومنتات", 58, WHITE), W / 2, 1420, alpha=eo(prog(u, 0.9, 1.2)))
    return grain(im, 6, t)

def bed(dur, bpm=100, chords=((57, 61, 64), (54, 57, 61), (50, 54, 57), (52, 56, 59)), drums=True, amp=0.45):
    b = buf(dur + 0.5); music(b, 0, dur, bpm, chords=chords, drums=drums, amp=amp); return b
