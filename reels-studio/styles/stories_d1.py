"""Daily stories, day 1 (13 Dec)."""
from common import *
from style5_collage import paper_bg, strip, kase_sprite, BG as PAPER, LOGO as LOGO_ST, burst_sprite
from style1_kinetic import LOGO as LOGO_LIGHT
import sys
OUT = sys.argv[1]
def save(im, n): im.convert("RGB").save(f"{OUT}/story{n}.png")
# 1 question of the day
im = Image.new("RGBA", (W, H), TEAL + (255,)); d = ImageDraw.Draw(im)
place(im, text_sprite("سؤال اليوم", 64, TEAL, pad=10), W/2, 420) if False else None
place(im, strip("سؤال اليوم", 60, TEAL, LIME, 3), W/2, 400, rot=-3)
place(im, text_sprite("؟", 520, LIME), W/2, 760)
place(im, text_sprite("شو أطول مدة", 100, LIGHT), W/2, 1080); place(im, text_sprite("استنيت فيها طلبك؟", 100, LIGHT), W/2, 1220)
place(im, text_sprite("ردّ عالستوري بعدد الدقايق", 56, LIME), W/2, 1420)
place(im, LOGO_LIGHT, W/2, 1660, 0.45)
save(grain(im, 6, 0), 1)
# 2 new reel (kase)
im = PAPER.copy().convert("RGBA")
place(im, strip("ريل جديد نزل", 76, LIGHT, CHARCOAL, 5), W/2, 380, rot=-3)
place(im, kase_sprite("happy"), W/2, 950, 1.0, rot=3)
place(im, strip("أنا الكاسة، وهاي ٣ أشياء بكرهها", 52, TEAL, LIME, 6), W/2, 1440, rot=2)
place(im, strip("شوفه عالبروفايل", 50, CHARCOAL, (252, 250, 244), 7), W/2, 1600, rot=-2)
save(grain(im, 8, 0), 2)
# 3 this or that
im = Image.new("RGBA", (W, H), LIME + (255,)); d = ImageDraw.Draw(im)
d.rectangle([0, H/2, W, H], fill=TEAL)
place(im, text_sprite("وإنت بتستنى طلبك:", 60, TEAL), W/2, 330)
place(im, text_sprite("١", 300, TEAL), W/2, 580); place(im, text_sprite("واقف عالكاونتر", 100, CHARCOAL), W/2, 790)
place(im, text_sprite("٢", 300, LIME), W/2, 1140); place(im, text_sprite("قاعد ومرتاح", 100, LIGHT), W/2, 1350)
place(im, strip("ردّ بـ ١ أو ٢", 54, CHARCOAL, (252, 250, 244), 9), W/2, 1580, rot=-3)
place(im, text_sprite("رنّة", 54, LIME), W/2, 1760)
save(grain(im, 6, 0), 3)
# 4 evening reel
im = Image.new("RGBA", (W, H), CHARCOAL + (255,)); d = ImageDraw.Draw(im)
place(im, strip("ريل المسا", 64, TEAL, LIME, 11), W/2, 380, rot=-2)
place(im, text_sprite("قهوتك بتبرد", 150, LIGHT), W/2, 760)
place(im, text_sprite("وإنت لسا مستني دورك", 80, LIME), W/2, 940)
place(im, text_sprite("مين صار معه هيك؟", 70, LIGHT), W/2, 1250)
place(im, text_sprite("شوف الريل عالبروفايل", 54, LIME), W/2, 1400)
place(im, LOGO_LIGHT, W/2, 1660, 0.45)
save(grain(im, 6, 0), 4)
