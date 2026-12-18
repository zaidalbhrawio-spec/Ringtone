"""Daily stories, day 6 (18 Dec) - owner-targeted. Western digits, centered text."""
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
# 1 12:00 owner question: where do waiting customers stand
im = Image.new("RGBA", (W, H), LIME+(255,)); d = ImageDraw.Draw(im)
place(im, strip("سؤال لصاحب المحل", 56, LIME, TEAL, 51), W/2, 360, rot=-2)
place(im, text_sprite("زباينك وهم بيستنوا", 90, TEAL), W/2, 560)
place(im, text_sprite("وين بيوقفوا؟", 110, CHARCOAL), W/2, 690)
for k, s in enumerate(["قدام الكاونتر", "عالباب", "بيقعدوا عالطاولات"]):
    card(d, im, 900+k*200, str(k+1), s, TEAL, LIME, TEAL, LIGHT)
place(im, text_sprite("ردّ عالستوري بالرقم", 58, TEAL), W/2, 1540)
save(grain(im, 5, 0), 1)
# 2 13:15 teaser r18 blueprint
BP = (18, 52, 96); im = Image.new("RGBA", (W, H), BP+(255,)); d = ImageDraw.Draw(im)
for x in range(0, W, 60): d.line([x, 0, x, H], fill=(40, 80, 130), width=1)
for y in range(0, H, 60): d.line([0, y, W, y], fill=(40, 80, 130), width=1)
place(im, text_sprite("مخطط محلك", 110, LIGHT), W/2, 520)
place(im, text_sprite("الساعة 9 الصبح", 90, LIME), W/2, 660)
d.rectangle([200, 820, W-200, 1180], outline=LIGHT, width=6)
d.rectangle([260, 1060, 560, 1140], fill=(255, 90, 80))
place(im, text_sprite("زحمة", 44, LIGHT), 410, 1100)
for cx in (700, 820): d.ellipse([cx-50, 900, cx+50, 1000], outline=LIGHT, width=5)
d.rounded_rectangle([W/2-330, 1300, W/2+330, 1440], 70, fill=LIME)
place(im, text_sprite("الريل نزل، شوفه هلأ", 58, BP), W/2, 1370)
save(grain(im, 4, 0), 2)
# 3 16:00 ep1 result + ep2 vote again
im = Image.new("RGBA", (W, H), CHARCOAL+(255,)); d = ImageDraw.Draw(im)
place(im, text_sprite("«مين نادى؟» الحلقة 1", 64, (170, 190, 186)), W/2, 330)
place(im, text_sprite("1,600", 200, LIME), W/2, 520)
place(im, text_sprite("مشاهدة وأكثر! شكراً", 80, LIGHT), W/2, 680)
place(im, text_sprite("الحلقة 2: سامي بينادي على…", 58, LIGHT), W/2, 820)
for k, s in enumerate(["«أبو أحمد»", "«لانا»", "«الأستاذ»"]):
    card(d, im, 990+k*190, str(k+1), s, None, LIME, CHARCOAL, LIGHT, outline=LIME)
place(im, text_sprite("آخر فرصة للتصويت، ردّ بالرقم", 54, LIME), W/2, 1600)
save(grain(im, 6, 0), 3)
# 4 18:15 teaser r19 ascii/terminal
im = Image.new("RGBA", (W, H), (5, 10, 8, 255)); d = ImageDraw.Draw(im)
G = (90, 255, 140)
place(im, text_sprite("موظفك بيصرّخ", 100, G), W/2, 520)
place(im, text_sprite("200", 300, LIME), W/2, 760)
place(im, text_sprite("مرة باليوم", 100, G), W/2, 990)
place(im, text_sprite("الحل بكبسة وحدة، الساعة 6", 60, LIGHT), W/2, 1300)
save(grain(im, 6, 0), 4)
