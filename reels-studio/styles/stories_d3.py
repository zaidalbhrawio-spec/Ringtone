"""Daily stories, day 3 (15 Dec) - owner-targeted."""
from common import *
from style5_collage import strip
from style1_kinetic import LOGO as LOGO_LIGHT
from style2_neon import glow
import sys
OUT = sys.argv[1]
def save(im, n): im.convert("RGB").save(f"{OUT}/story{n}.png")
CREAM = (252, 250, 244)
# 1 owner question: biggest peak-hour headache (numbered cards)
im = Image.new("RGBA", (W, H), TEAL + (255,)); d = ImageDraw.Draw(im)
place(im, strip("يا صاحب المحل", 56, TEAL, LIME, 51), W/2, 330, rot=-2)
place(im, text_sprite("شو أكثر إشي", 100, LIGHT), W/2, 520); place(im, text_sprite("بيوجع راسك وقت الذروة؟", 84, LIME), W/2, 650)
for k, s in enumerate(["الزحمة عالكاونتر", "صريخ الأسامي والأرقام", "طلبات بتنسحب غلط"]):
    y = 860 + k * 200; d.rounded_rectangle([110, y - 75, W - 110, y + 75], 40, fill=CREAM)
    d.ellipse([W - 230, y - 50, W - 130, y + 50], fill=LIME); place(im, text_sprite("١٢٣"[k], 64, TEAL), W - 180, y)
    place(im, text_sprite(s, 58, CHARCOAL), W/2 - 50, y)
place(im, text_sprite("ردّ عالستوري بالرقم", 58, LIME), W/2, 1520)
save(grain(im, 6, 0), 1)
# 2 teaser 1pm reel: 3 steps (phone mockup)
im = Image.new("RGBA", (W, H), LIME + (255,)); d = ImageDraw.Draw(im)
place(im, text_sprite("هيك بتشتغل رنّة", 96, TEAL), W/2, 330); place(im, text_sprite("بمحلك، بـ ٣ خطوات", 70, CHARCOAL), W/2, 450)
d.rounded_rectangle([W/2 - 280, 560, W/2 + 280, 1420], 70, fill=CHARCOAL); d.rounded_rectangle([W/2 - 255, 590, W/2 + 255, 1390], 52, fill=LIGHT)
for k, s in enumerate(["الزبون بيمسح QR", "بتكبس «جاهز»", "تلفونه برن"]):
    y = 760 + k * 220; d.rounded_rectangle([W/2 - 230, y - 80, W/2 + 230, y + 80], 30, fill=TEAL if k < 2 else LIME)
    place(im, text_sprite(s, 46, LIGHT if k < 2 else TEAL), W/2, y)
place(im, strip("الريل نزل، شوفه عالبروفايل", 50, LIME, TEAL, 52), W/2, 1560, rot=-2)
save(grain(im, 5, 0), 2)
# 3 this-or-that x3: how do you call orders now?
im = Image.new("RGBA", (W, H), CHARCOAL + (255,)); d = ImageDraw.Draw(im)
place(im, text_sprite("محلك هلأ كيف", 96, LIGHT), W/2, 340); place(im, text_sprite("بنادي عالطلبات؟", 96, LIME), W/2, 470)
for k, (s, sub) in enumerate([("بالصوت", "الموظف بيصرّخ"), ("بيجر هزّاز", "أجهزة عالطاولة"), ("شاشة أرقام", "والزبون بيراقب")]):
    y = 720 + k * 250; d.rounded_rectangle([110, y - 100, W - 110, y + 100], 40, outline=LIME, width=5)
    place(im, text_sprite("١٢٣"[k], 110, LIME), W - 200, y); place(im, text_sprite(s, 66, LIGHT), W/2 - 40, y - 28); place(im, text_sprite(sub, 42, (170, 190, 186)), W/2 - 40, y + 45)
place(im, text_sprite("ردّ بالرقم، وبنحكيلك الأسهل", 54, LIME), W/2, 1520)
save(grain(im, 6, 0), 3)
# 4 teaser 6pm reel: neon clock
base = Image.new("RGB", (W, H), (8, 18, 18)); neon = Image.new("RGBA", (W, H), (0, 0, 0, 255))
place(neon, text_sprite("زبونك الساعة", 80, LIGHT), W/2, 420)
place(neon, text_sprite("07:55", 280, (255, 80, 70)), W/2, 680)
place(neon, text_sprite("ودوامه الساعة ٨", 80, LIGHT), W/2, 940)
place(neon, text_sprite("رح يرجعلك؟", 130, LIME), W/2, 1140)
place(neon, text_sprite("الجواب بريل الساعة ٦", 56, LIME), W/2, 1420)
save(grain(glow(base, neon.convert("RGB")), 6, 0), 4)
