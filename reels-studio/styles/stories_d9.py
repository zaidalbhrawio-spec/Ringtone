"""Daily stories, day 9 (21 Dec) - owner-targeted. Western digits, centered text."""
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
# 1 12:00 owner question: orders per rush hour
im = Image.new("RGBA", (W, H), CREAM+(255,)); d = ImageDraw.Draw(im)
place(im, strip("سؤال لصاحب المحل", 56, CREAM, TEAL, 51), W/2, 360, rot=-2)
place(im, text_sprite("كم طلب بيطلع عندك", 92, TEAL), W/2, 560)
place(im, text_sprite("بساعة الزحمة؟", 104, CHARCOAL), W/2, 690)
for k, s in enumerate(["أقل من 20", "بين 20 و 50", "أكثر من 50"]):
    card(d, im, 900+k*200, str(k+1), s, TEAL, LIME, TEAL, LIGHT)
place(im, text_sprite("ردّ عالستوري بالرقم", 58, TEAL), W/2, 1540)
save(grain(im, 4, 0), 1)
# 2 13:15 teaser r25 whiteboard 3 steps
im = Image.new("RGBA", (W, H), (248, 248, 244, 255)); d = ImageDraw.Draw(im)
place(im, text_sprite("رنّة لمحلك", 120, TEAL), W/2, 380)
place(im, text_sprite("بـ 3 خطوات", 96, CHARCOAL), W/2, 520)
for k, s in enumerate(["الزبون بيمسح الكود", "إنت بتكبس جاهز", "تلفونه بيرن"]):
    y = 760 + k*220
    d.rounded_rectangle([140, y-80, W-140, y+80], 40, outline=TEAL, width=6)
    d.ellipse([W-275, y-55, W-165, y+55], fill=LIME)
    place(im, text_sprite(str(k+1), 64, TEAL), W-220, y)
    place(im, text_sprite(s, 56, CHARCOAL), W/2-40, y)
place(im, text_sprite("الريل نزل، شوفه هلأ", 60, TEAL), W/2, 1500)
save(grain(im, 4, 0), 2)
# 3 16:00 light this-or-that: coffee type
im = Image.new("RGBA", (W, H), TEAL+(255,)); d = ImageDraw.Draw(im)
place(im, text_sprite("قهوتك", 110, LIGHT), W/2, 380)
place(im, text_sprite("كيف بتحبها؟", 110, LIME), W/2, 510)
d.rounded_rectangle([110, 680, W-110, 960], 50, fill=CREAM)
place(im, text_sprite("1", 90, TEAL), W/2, 750); place(im, text_sprite("سادة وبس", 62, CHARCOAL), W/2, 880)
place(im, text_sprite("ولا", 70, LIGHT), W/2, 1040)
d.rounded_rectangle([110, 1120, W-110, 1400], 50, fill=LIME)
place(im, text_sprite("2", 90, TEAL), W/2, 1190); place(im, text_sprite("بحليب وسكر", 62, TEAL), W/2, 1320)
place(im, text_sprite("ردّ بـ 1 أو 2", 58, LIME), W/2, 1560)
save(grain(im, 5, 0), 3)
# 4 18:15 teaser r24 split screen
im = Image.new("RGBA", (W, H), CHARCOAL+(255,)); d = ImageDraw.Draw(im)
place(im, text_sprite("نفس الكافيه، نفس الساعة", 72, LIGHT), W/2, 330)
d.rounded_rectangle([90, 470, W/2-20, 1150], 40, fill=TEAL)
d.rounded_rectangle([W/2+20, 470, W-90, 1150], 40, fill=(120, 40, 36))
place(im, text_sprite("بدون رنّة", 60, LIGHT), W*3/4-25, 560); place(im, text_sprite("مع رنّة", 60, LIME), W/4+25, 560)
place(im, text_sprite("8:00", 110, LIGHT), W*3/4-25, 760); place(im, text_sprite("8:00", 110, LIME), W/4+25, 760)
for k in range(7): d.rectangle([W/2+70+k*52, 1060-k*30-40, W/2+100+k*52, 1060], fill=(255, 110, 90))
for k in range(7): d.rectangle([130+k*52, 1060-(10 if k < 2 else 4), 160+k*52, 1060], fill=LIME)
place(im, text_sprite("الصوت", 46, LIGHT), W*3/4-25, 920); place(im, text_sprite("الصوت", 46, LIME), W/4+25, 920)
d.rounded_rectangle([W/2-330, 1300, W/2+330, 1440], 70, fill=LIME)
place(im, text_sprite("الفرق الساعة 6", 64, TEAL), W/2, 1370)
save(grain(im, 4, 0), 4)
