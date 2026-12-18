"""Daily stories, day 7 (19 Dec) - owner-targeted. Western digits, centered text."""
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
    place(im, text_sprite(label, 56, txtcol), W/2, y)
# 1 12:00 owner question: busiest day
im = Image.new("RGBA", (W, H), CREAM+(255,)); d = ImageDraw.Draw(im)
place(im, strip("سؤال لصاحب المحل", 56, CREAM, TEAL, 51), W/2, 360, rot=-2)
place(im, text_sprite("أكثر يوم بينضغط", 96, TEAL), W/2, 560)
place(im, text_sprite("فيه محلك؟", 110, CHARCOAL), W/2, 690)
for k, s in enumerate(["الخميس", "الجمعة", "السبت"]):
    card(d, im, 900+k*200, str(k+1), s, TEAL, LIME, TEAL, LIGHT)
place(im, text_sprite("ردّ عالستوري بالرقم", 58, TEAL), W/2, 1540)
save(grain(im, 4, 0), 1)
# 2 13:15 teaser r21 neon pager vs ranneh
base = Image.new("RGB", (W, H), (8, 18, 18)); neon = Image.new("RGBA", (W, H), (0, 0, 0, 255))
place(neon, text_sprite("البيجر الهزّاز", 110, (255, 80, 70)), W/2, 560)
place(neon, text_sprite("ولا", 90, LIGHT), W/2, 740)
place(neon, text_sprite("رنّة؟", 170, LIME), W/2, 920)
place(neon, text_sprite("المقارنة نزلت، شوفها هلأ", 60, LIGHT), W/2, 1300)
save(grain(glow(base, neon.convert("RGB")), 6, 0), 2)
# 3 16:00 this-or-that
im = Image.new("RGBA", (W, H), TEAL+(255,)); d = ImageDraw.Draw(im)
place(im, text_sprite("زبونك بيفضّل", 90, LIGHT), W/2, 380)
place(im, text_sprite("شو؟", 120, LIME), W/2, 510)
d.rounded_rectangle([110, 680, W-110, 960], 50, fill=CREAM)
place(im, text_sprite("1", 90, TEAL), W/2, 750); place(im, text_sprite("يوقف عالكاونتر ويستنى", 58, CHARCOAL), W/2, 880)
place(im, text_sprite("ولا", 70, LIGHT), W/2, 1040)
d.rounded_rectangle([110, 1120, W-110, 1400], 50, fill=LIME)
place(im, text_sprite("2", 90, TEAL), W/2, 1190); place(im, text_sprite("يقعد ويجيه إشعار", 58, TEAL), W/2, 1320)
place(im, text_sprite("ردّ بـ 1 أو 2", 58, LIME), W/2, 1560)
save(grain(im, 5, 0), 3)
# 4 18:15 teaser r20 money math
im = Image.new("RGBA", (W, H), LIME+(255,)); d = ImageDraw.Draw(im)
place(im, text_sprite("احسبها معنا", 100, TEAL), W/2, 420)
d.rounded_rectangle([140, 560, W-140, 1060], 50, fill=CHARCOAL)
place(im, text_sprite("3 × 4 × 30", 130, LIGHT), W/2, 720)
place(im, text_sprite("كم؟", 150, LIME), W/2, 900)
place(im, text_sprite("زبون بيروح من محلك كل شهر", 58, CHARCOAL), W/2, 1180)
d.rounded_rectangle([W/2-330, 1330, W/2+330, 1470], 70, fill=TEAL)
place(im, text_sprite("الجواب الساعة 6", 60, LIME), W/2, 1400)
save(grain(im, 4, 0), 4)
