from common import *
from style1_kinetic import LOGO as LOGO_LIGHT
AR = str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩')
E1 = text_sprite("جرّبها ببلاش لمحلك", 92, LIME)
E2 = text_sprite("اكتبلنا عالواتساب، الرابط بالبايو", 50, LIGHT)
def endcard(im, u, y0=760):
    d = ImageDraw.Draw(im)
    for i in range(3):
        p = (u * 0.9 + i / 3) % 1; r = 80 + p * 300
        d.ellipse([W/2 - r, y0 - r, W/2 + r, y0 + r], outline=mix(LIME, TEAL, p), width=int(10 * (1 - p)) + 1)
    place(im, LOGO_LIGHT, W/2, y0 + 60, max(0.01, back(prog(u, 0, 0.35))))
    place(im, E1, W/2, y0 + 480 + (1 - eo(prog(u, 0.3, 0.6))) * 50, alpha=eo(prog(u, 0.3, 0.6)))
    place(im, E2, W/2, y0 + 600, alpha=eo(prog(u, 0.6, 0.9)))
