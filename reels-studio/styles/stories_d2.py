"""Daily stories, day 2 (14 Dec)."""
from common import *
from style5_collage import strip, kase_sprite, BG as PAPER
from style1_kinetic import LOGO as LOGO_LIGHT
import sys
OUT = sys.argv[1]
def save(im, n): im.convert("RGB").save(f"{OUT}/story{n}.png")
CREAM = (252, 250, 244)
# 1 question: weirdest name on your cup (outline style on charcoal)
im = Image.new("RGBA", (W, H), CHARCOAL + (255,)); d = ImageDraw.Draw(im)
for i in range(4):
    place(im, outline_sprite("اسمك؟", 150, (42, 107, 107), width=3), W/2, 200 + i * 110)
    place(im, outline_sprite("اسمك؟", 150, (42, 107, 107), width=3), W/2, 1380 + i * 110)
place(im, strip("سؤال اليوم", 58, CHARCOAL, LIME, 21), W/2, 620, rot=-2)
place(im, text_sprite("شو أغرب اسم", 110, LIGHT), W/2, 860)
place(im, text_sprite("انكتب عكاسة قهوتك؟", 96, LIME), W/2, 1010)
place(im, text_sprite("ردّ عالستوري، وأحلى جواب بننشره", 52, LIGHT), W/2, 1200)
place(im, LOGO_LIGHT, W/2, 1640, 0.42)
save(grain(im, 6, 0), 1)
# 2 teaser: types of customers ep3 (collage)
im = PAPER.copy().convert("RGBA")
place(im, strip("حلقة جديدة نزلت", 70, LIGHT, CHARCOAL, 22), W/2, 360, rot=2)
place(im, strip("أنواع الزباين  |  ح٣", 64, TEAL, LIME, 23), W/2, 520, rot=-3)
for k, (m, x, y, r) in enumerate([("angry", 300, 900, -6), ("sleepy", 780, 900, 5), ("sad", 300, 1340, 4), ("love", 780, 1340, -5)]):
    place(im, kase_sprite(m), x, y, 0.55, rot=r)
    place(im, strip("١٢٣٤"[k], 60, CHARCOAL, CREAM, 30 + k), x - 170, y - 170, rot=-r)
place(im, strip("إنت أي رقم؟ شوف الريل عالبروفايل", 48, CHARCOAL, CREAM, 27), W/2, 1700, rot=-2)
save(grain(im, 8, 0), 2)
# 3 this or that: same order every time?
im = Image.new("RGBA", (W, H), LIGHT + (255,)); d = ImageDraw.Draw(im)
d.rounded_rectangle([70, 520, W - 70, 980], 60, fill=TEAL)
d.rounded_rectangle([70, 1060, W - 70, 1520], 60, fill=LIME)
place(im, text_sprite("بتطلب نفس الطلب كل مرة؟", 70, CHARCOAL), W/2, 360)
place(im, text_sprite("١", 160, LIME), W/2, 640); place(im, text_sprite("آه، دايماً نفس الإشي", 76, LIGHT), W/2, 840)
place(im, text_sprite("٢", 160, TEAL), W/2, 1180); place(im, text_sprite("كل مرة بجرّب إشي جديد", 76, CHARCOAL), W/2, 1380)
place(im, text_sprite("ردّ بـ ١ أو ٢", 60, TEAL), W/2, 1640)
save(grain(im, 5, 0), 3)
# 4 teaser 6pm reel: how many hours a year?
im = Image.new("RGBA", (W, H), LIME + (255,)); d = ImageDraw.Draw(im)
place(im, text_sprite("حسبناها:", 80, TEAL), W/2, 420)
place(im, text_sprite("كم ساعة بتضيع", 120, CHARCOAL), W/2, 640)
place(im, text_sprite("وإنت واقف عالكاونتر", 90, CHARCOAL), W/2, 790)
place(im, text_sprite("بالسنة؟", 120, CHARCOAL), W/2, 940)
place(im, text_sprite("؟؟", 360, TEAL), W/2, 1250)
place(im, strip("الجواب بريل الساعة ٦", 56, LIME, TEAL, 41), W/2, 1580, rot=-2)
save(grain(im, 5, 0), 4)
