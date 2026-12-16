"""Daily stories, day 4 (16 Dec) - owner-targeted, series «مين نادى؟» ep1 day. Western digits."""
from common import *
from style5_collage import strip
from style2_neon import glow
import sys
OUT = sys.argv[1]
def save(im, n): im.convert("RGB").save(f"{OUT}/story{n}.png")
CREAM = (252, 250, 244)
def card(d, im, y, num, label, fill, numfill, numcol, txtcol, outline=None):
    if outline: d.rounded_rectangle([110, y-80, W-110, y+80], 40, outline=outline, width=5)
    else: d.rounded_rectangle([110, y-80, W-110, y+80], 40, fill=fill)
    d.ellipse([W-240, y-52, W-136, y+52], fill=numfill)
    place(im, text_sprite(num, 64, numcol), W-188, y)
    place(im, text_sprite(label, 58, txtcol), W/2, y)
# 1 12:00 owner question
im = Image.new("RGBA", (W, H), TEAL+(255,)); d = ImageDraw.Draw(im)
place(im, strip("سؤال لصاحب المحل", 56, TEAL, LIME, 51), W/2, 360, rot=-2)
place(im, text_sprite("كم مرة باليوم", 100, LIGHT), W/2, 560)
place(im, text_sprite("بينادى عالطلبات بصوت عالي؟", 76, LIME), W/2, 690)
for k, s in enumerate(["أقل من 20 مرة", "بين 20 و 100", "أكثر من 100"]):
    card(d, im, 900+k*200, str(k+1), s, CREAM, LIME, TEAL, CHARCOAL)
place(im, text_sprite("ردّ عالستوري بالرقم", 58, LIME), W/2, 1540)
save(grain(im, 6, 0), 1)
# 2 13:15 teaser ep1a
im = Image.new("RGBA", (W, H), LIME+(255,)); d = ImageDraw.Draw(im)
place(im, strip("مين نادى؟  |  الحلقة 1", 54, LIME, TEAL, 52), W/2, 360, rot=-2)
place(im, text_sprite("الباريستا صرّخ:", 80, CHARCOAL), W/2, 600)
place(im, text_sprite("«محمّد!»", 190, TEAL), W/2, 790)
place(im, text_sprite("وقاموا 3", 110, CHARCOAL), W/2, 1010)
d.rounded_rectangle([W/2-330, 1300, W/2+330, 1440], 70, fill=TEAL)
place(im, text_sprite("الريل نزل، شوفه هلأ", 60, LIME), W/2, 1370)
save(grain(im, 5, 0), 2)
# 3 16:00 vote next episode
im = Image.new("RGBA", (W, H), CHARCOAL+(255,)); d = ImageDraw.Draw(im)
place(im, text_sprite("الحلقة 2", 96, LIME), W/2, 340)
place(im, text_sprite("إنت بتختار!", 96, LIGHT), W/2, 470)
place(im, text_sprite("سامي رح ينادي عـ…", 62, (170, 190, 186)), W/2, 600)
for k, s in enumerate(["«أبو أحمد»", "«لانا»", "«الأستاذ»"]):
    card(d, im, 820+k*210, str(k+1), s, None, LIME, CHARCOAL, LIGHT, outline=LIME)
place(im, text_sprite("ردّ بالرقم، والأكثر بيصير حلقة", 54, LIME), W/2, 1520)
save(grain(im, 6, 0), 3)
# 4 18:15 teaser ep1b (neon)
base = Image.new("RGB", (W, H), (8, 18, 18)); neon = Image.new("RGBA", (W, H), (0, 0, 0, 255))
place(neon, text_sprite("3 قاموا عالاسم…", 84, LIGHT), W/2, 480)
place(neon, text_sprite("والرابع؟", 200, (255, 80, 70)), W/2, 720)
place(neon, text_sprite("كان برّا ومش سامع", 84, LIGHT), W/2, 960)
place(neon, text_sprite("الحل بريل الساعة 6", 70, LIME), W/2, 1300)
save(grain(glow(base, neon.convert("RGB")), 6, 0), 4)
