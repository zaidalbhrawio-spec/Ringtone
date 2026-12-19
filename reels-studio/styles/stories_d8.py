"""Daily stories, day 8 (20 Dec) - owner-targeted. Western digits, centered text."""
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
# 1 12:00 owner question: what tires staff most at rush
im = Image.new("RGBA", (W, H), CREAM+(255,)); d = ImageDraw.Draw(im)
place(im, strip("سؤال لصاحب المحل", 56, CREAM, TEAL, 51), W/2, 360, rot=-2)
place(im, text_sprite("شو أكثر إشي بيتعب", 92, TEAL), W/2, 560)
place(im, text_sprite("موظفك وقت الزحمة؟", 96, CHARCOAL), W/2, 690)
for k, s in enumerate(["ينادي أسماء", "زحمة عالكاونتر", "خلص طلبي؟"]):
    card(d, im, 900+k*200, str(k+1), s, TEAL, LIME, TEAL, LIGHT)
place(im, text_sprite("ردّ عالستوري بالرقم", 58, TEAL), W/2, 1540)
save(grain(im, 4, 0), 1)
# 2 13:15 teaser r22 collage 3 things
im = Image.new("RGBA", (W, H), CHARCOAL+(255,)); d = ImageDraw.Draw(im)
place(im, text_sprite("3 أشياء", 170, LIME), W/2, 520)
place(im, text_sprite("بتخلّي زبونك", 96, LIGHT), W/2, 700)
place(im, text_sprite("ما يرجع", 120, (255, 90, 80)), W/2, 840)
d.rounded_rectangle([140, 1010, W-140, 1170], 40, fill=TEAL)
place(im, text_sprite("رقم 2 بتصير كل يوم", 62, LIME), W/2, 1090)
place(im, text_sprite("الريل نزل، شوفه هلأ", 60, LIGHT), W/2, 1400)
save(grain(im, 5, 0), 2)
# 3 16:00 light this-or-that: morning coffee
im = Image.new("RGBA", (W, H), TEAL+(255,)); d = ImageDraw.Draw(im)
place(im, text_sprite("قهوتك الصبح", 100, LIGHT), W/2, 380)
place(im, text_sprite("من وين؟", 120, LIME), W/2, 510)
d.rounded_rectangle([110, 680, W-110, 960], 50, fill=CREAM)
place(im, text_sprite("1", 90, TEAL), W/2, 750); place(im, text_sprite("كافيه عالطريق", 62, CHARCOAL), W/2, 880)
place(im, text_sprite("ولا", 70, LIGHT), W/2, 1040)
d.rounded_rectangle([110, 1120, W-110, 1400], 50, fill=LIME)
place(im, text_sprite("2", 90, TEAL), W/2, 1190); place(im, text_sprite("بعملها بالبيت", 62, TEAL), W/2, 1320)
place(im, text_sprite("ردّ بـ 1 أو 2", 58, LIME), W/2, 1560)
save(grain(im, 5, 0), 3)
# 4 18:15 teaser r23 staff group chat
im = Image.new("RGBA", (W, H), (236, 229, 221, 255)); d = ImageDraw.Draw(im)
d.rectangle([0, 0, W, 300], fill=TEAL)
place(im, text_sprite("جروب شغيلة الكافيه", 70, LIGHT), W/2, 200)
d.rounded_rectangle([300, 470, W-110, 620], 36, fill=(255, 255, 255)); place(im, text_sprite("الساعة 9 وصارت الزحمة", 52, CHARCOAL), (300+W-110)/2, 545)
d.rounded_rectangle([110, 680, 780, 830], 36, fill=(217, 253, 211)); place(im, text_sprite("صوتي راح", 56, CHARCOAL), 445, 755)
d.rounded_rectangle([300, 890, W-110, 1040], 36, fill=(255, 255, 255)); place(im, text_sprite("مين طلبه هاد؟؟", 56, CHARCOAL), (300+W-110)/2, 965)
d.rounded_rectangle([140, 1200, W-140, 1400], 60, fill=TEAL)
place(im, text_sprite("شو صار بعدها؟", 70, LIME), W/2, 1300)
place(im, text_sprite("الساعة 6 بتعرف", 64, TEAL), W/2, 1520)
save(grain(im, 4, 0), 4)
