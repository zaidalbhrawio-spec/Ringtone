"""Daily stories, day 5 (17 Dec) - owner-targeted. Western digits, centered text."""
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
# 1 12:00 owner question: how long does a customer wait at peak
im = Image.new("RGBA", (W, H), CHARCOAL+(255,)); d = ImageDraw.Draw(im)
place(im, strip("سؤال لصاحب المحل", 56, CHARCOAL, LIME, 51), W/2, 360, rot=2)
place(im, text_sprite("وقت الذروة،", 96, LIGHT), W/2, 560)
place(im, text_sprite("زبونك كم بيستنى واقف؟", 84, LIME), W/2, 690)
for k, s in enumerate(["أقل من 5 دقايق", "بين 5 و 10 دقايق", "أكثر من 10"]):
    card(d, im, 900+k*200, str(k+1), s, None, LIME, CHARCOAL, LIGHT, outline=LIME)
place(im, text_sprite("ردّ عالستوري بالرقم", 58, LIME), W/2, 1540)
save(grain(im, 6, 0), 1)
# 2 13:15 teaser r15: POV group chat waiting for you
im = Image.new("RGBA", (W, H), (236, 229, 221, 255)); d = ImageDraw.Draw(im)
d.rectangle([0, 0, W, 230], fill=TEAL); place(im, text_sprite("الشلة ☕".replace(" ☕",""), 64, LIGHT), W/2, 130)
msgs = [("وينك؟؟", False), ("طلبت قهوتي ومستني", True), ("صرلنا ساعة بنستناك 😅".replace(" 😅",""), False), ("لسا ما نادوا اسمي", True)]
for k, (t, me) in enumerate(msgs):
    y = 420 + k*190; spr = text_sprite(t, 56, CHARCOAL); w2 = spr.width//2 + 60
    x = W-140-w2 if me else 140+w2
    d.rounded_rectangle([x-w2, y-65, x+w2, y+65], 34, fill=(220, 248, 198) if me else (255, 255, 255))
    place(im, spr, x, y)
d.rounded_rectangle([W/2-380, 1300, W/2+380, 1440], 70, fill=TEAL)
place(im, text_sprite("الريل نزل، شوفه هلأ", 58, LIME), W/2, 1370)
save(grain(im, 4, 0), 2)
# 3 16:00 this-or-that for owners
im = Image.new("RGBA", (W, H), TEAL+(255,)); d = ImageDraw.Draw(im)
place(im, text_sprite("لو إنت صاحب المحل", 80, LIGHT), W/2, 380)
place(im, text_sprite("شو بتختار؟", 110, LIME), W/2, 520)
d.rounded_rectangle([110, 680, W-110, 960], 50, fill=CREAM)
place(im, text_sprite("1", 90, TEAL), W/2, 750); place(im, text_sprite("موظف بينادي بصوته", 60, CHARCOAL), W/2, 880)
place(im, text_sprite("ولا", 70, LIGHT), W/2, 1040)
d.rounded_rectangle([110, 1120, W-110, 1400], 50, fill=LIME)
place(im, text_sprite("2", 90, TEAL), W/2, 1190); place(im, text_sprite("تلفون الزبون بيرن", 60, TEAL), W/2, 1320)
place(im, text_sprite("ردّ بـ 1 أو 2", 58, LIME), W/2, 1560)
save(grain(im, 5, 0), 3)
# 4 18:15 teaser r17: pixel game
im = Image.new("RGBA", (W, H), (20, 20, 40, 255)); d = ImageDraw.Draw(im)
for x in range(0, W, 60):
    for y in range(0, H, 60):
        if (x//60 + y//60) % 7 == 0: d.rectangle([x, y, x+8, y+8], fill=(60, 60, 110))
place(im, text_sprite("LEVEL 1", 140, LIME), W/2, 500)
place(im, text_sprite("الكاونتر", 110, LIGHT), W/2, 700)
d.rectangle([140, 900, W-140, 1060], outline=LIME, width=8)
place(im, text_sprite("رنّة ولا صريخ؟", 76, LIME), W/2, 980)
place(im, text_sprite("الحلقة 2 الساعة 6", 64, (255, 120, 110)), W/2, 1240)
save(grain(im, 4, 0), 4)
