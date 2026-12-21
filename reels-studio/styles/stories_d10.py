"""Daily stories, day 10 (22 Dec) - owner-targeted. Western digits, centered text."""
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
# 1 12:00 owner question: staff at rush
im = Image.new("RGBA", (W, H), CREAM+(255,)); d = ImageDraw.Draw(im)
place(im, strip("سؤال لصاحب المحل", 56, CREAM, TEAL, 51), W/2, 360, rot=-2)
place(im, text_sprite("كم موظف عندك", 96, TEAL), W/2, 560)
place(im, text_sprite("وقت الزحمة؟", 110, CHARCOAL), W/2, 690)
for k, s in enumerate(["واحد بس", "اثنين أو تلاتة", "أربعة وأكثر"]):
    card(d, im, 900+k*200, str(k+1), s, TEAL, LIME, TEAL, LIGHT)
place(im, text_sprite("ردّ عالستوري بالرقم", 58, TEAL), W/2, 1540)
save(grain(im, 4, 0), 1)
# 2 13:15 teaser r26 blueprint
BP = (18, 58, 96)
im = Image.new("RGBA", (W, H), BP+(255,)); d = ImageDraw.Draw(im)
for x in range(0, W, 60): d.line([(x, 0), (x, H)], fill=(40, 84, 126), width=1)
for y in range(0, H, 60): d.line([(0, y), (W, y)], fill=(40, 84, 126), width=1)
place(im, text_sprite("مخطط محلك", 110, LIGHT), W/2, 360)
place(im, text_sprite("الساعة 9 الصبح", 80, LIME), W/2, 490)
d.rectangle([140, 620, W-140, 1260], outline=LIGHT, width=6)
d.rectangle([140, 620, W-140, 720], fill=(90, 120, 150))
place(im, text_sprite("الكاونتر", 50, LIGHT), W/2, 670)
d.rectangle([150, 730, W-150, 900], fill=(255, 90, 80, 255))
place(im, text_sprite("منطقة الزحمة", 60, LIGHT), W/2, 815)
for k in range(3):
    for j in range(2): d.ellipse([230+k*240, 970+j*150, 330+k*240, 1070+j*150], outline=LIME, width=6)
place(im, text_sprite("والطاولات فاضية", 54, LIME), W/2, 1340)
place(im, text_sprite("الريل نزل، شوفه هلأ", 60, LIGHT), W/2, 1520)
save(grain(im, 4, 0), 2)
# 3 16:00 light this-or-that: seat
im = Image.new("RGBA", (W, H), TEAL+(255,)); d = ImageDraw.Draw(im)
place(im, text_sprite("بالكافيه", 100, LIGHT), W/2, 380)
place(im, text_sprite("وين بتقعد؟", 120, LIME), W/2, 510)
d.rounded_rectangle([110, 680, W-110, 960], 50, fill=CREAM)
place(im, text_sprite("1", 90, TEAL), W/2, 750); place(im, text_sprite("جنب الشباك", 62, CHARCOAL), W/2, 880)
place(im, text_sprite("ولا", 70, LIGHT), W/2, 1040)
d.rounded_rectangle([110, 1120, W-110, 1400], 50, fill=LIME)
place(im, text_sprite("2", 90, TEAL), W/2, 1190); place(im, text_sprite("بالزاوية بعيد عن الكل", 62, TEAL), W/2, 1320)
place(im, text_sprite("ردّ بـ 1 أو 2", 58, LIME), W/2, 1560)
save(grain(im, 5, 0), 3)
# 4 18:15 teaser r27 + 9 PM carousel
im = Image.new("RGBA", (W, H), (10, 14, 16, 255)); d = ImageDraw.Draw(im)
place(im, text_sprite("كل يوم الساعة 8", 100, LIGHT), W/2, 480)
place(im, text_sprite("نفس الزبون", 120, LIME), W/2, 620)
place(im, text_sprite("لحد ما بيوم… ما إجا", 80, LIGHT), W/2, 780)
d.rounded_rectangle([W/2-330, 940, W/2+330, 1080], 70, fill=LIME)
place(im, text_sprite("القصة الساعة 6", 64, TEAL), W/2, 1010)
d.rounded_rectangle([120, 1230, W-120, 1430], 40, outline=LIME, width=5)
place(im, text_sprite("والساعة 9 بالليل", 52, LIME), W/2, 1285)
place(im, text_sprite("5 أشياء بتخلّي زبونك يرجع", 56, LIGHT), W/2, 1370)
save(grain(im, 5, 0), 4)
