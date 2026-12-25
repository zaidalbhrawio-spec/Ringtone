"""«تابع رنّة» follow end card (~3.3 s) appended to reels. usage: card.py vo.wav out.mp4"""
import sys, math, subprocess, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont
W, H, FPS = 1080, 1920, 30
TEAL = (0, 70, 70); LIME = (214, 255, 0); LG = (245, 247, 246)
FT = '/home/user/Ringtone/reels-studio/fonts/Tajawal-%d.ttf'
vo, out = sys.argv[1], sys.argv[2]
with wave.open(vo) as w: vd = w.getnframes() / w.getframerate()
D = round(vd + 0.55, 2); N = int(D * FPS)
logo = Image.open('/mnt/project-files/brand/vertical_light.png').convert('RGBA')
logo = logo.resize((int(logo.width * 330 / logo.height), 330), Image.LANCZOS)
fT, fS = ImageFont.truetype(FT % 800, 74), ImageFont.truetype(FT % 500, 46)
def ease(x): x = max(0, min(1, x)); return 1 - (1 - x) ** 3
def back(x): x = max(0, min(1, x)); c = 1.7; return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2
def bell(d, cx, cy, s, ang, col):
    pts = []
    for k in range(21):  # bell dome + flare
        u = k / 20; x = -1 + 2 * u; y = -1.0 + 1.6 * (abs(x) ** 2.2) * 0.0 + 0  # placeholder
    body = [(-0.55, 0.35), (-0.5, -0.25), (-0.3, -0.62), (0, -0.72), (0.3, -0.62), (0.5, -0.25), (0.55, 0.35), (0.8, 0.55), (-0.8, 0.55)]
    ca, sa = math.cos(ang), math.sin(ang)
    P = lambda x, y: (cx + s * (x * ca - y * sa), cy + s * (x * sa + y * ca))
    d.polygon([P(x, y) for x, y in body], fill=col)
    bx, by = P(0, 0.72); d.ellipse([bx - s * 0.16, by - s * 0.16, bx + s * 0.16, by + s * 0.16], fill=col)
    tx, ty = P(0, -0.82); d.ellipse([tx - s * 0.1, ty - s * 0.1, tx + s * 0.1, ty + s * 0.1], fill=col)
def T(d, xy, s, f, fill): d.text(xy, s, font=f, fill=fill, anchor='mm', direction='rtl', language='ar')
tl = ImageDraw.Draw(Image.new('L', (1, 1))).textlength('تابع رنّة', font=fT, direction='rtl', language='ar')
ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', vo,
    '-filter_complex', f'[1:a]adelay=250:all=1,apad,atrim=0:{D},aformat=sample_rates=44100:channel_layouts=stereo[a]', '-map', '0:v', '-map', '[a]',
    '-c:v', 'libx264', '-crf', '20', '-pix_fmt', 'yuv420p', '-r', str(FPS), '-c:a', 'aac', '-b:a', '192k', '-t', str(D), out], stdin=subprocess.PIPE)
for i in range(N):
    t = i / FPS; im = Image.new('RGB', (W, H), TEAL); d = ImageDraw.Draw(im)
    for k in range(3):  # soft rings behind logo
        p = (t * 0.6 + k / 3) % 1; r = 140 + p * 260; c = tuple(int(LIME[j] * (1 - p) * 0.35 + TEAL[j] * (1 - (1 - p) * 0.35)) for j in range(3))
        d.ellipse([W / 2 - r, 640 - r, W / 2 + r, 640 + r], outline=c, width=4)
    s = 0.6 + 0.4 * back(t / 0.45); lg = logo.resize((int(logo.width * s), int(logo.height * s)))
    im.paste(lg, (int(W / 2 - lg.width / 2), int(640 - lg.height / 2)), lg)
    a = ease((t - 0.25) / 0.35)
    if a > 0:
        y = 1010 + (1 - a) * 30; pw = tl + 150
        d.rounded_rectangle([W / 2 - pw / 2, y - 62, W / 2 + pw / 2, y + 62], 62, fill=LIME)
        T(d, (W / 2 - 34, y + 2), 'تابع رنّة', fT, TEAL)
        ang = math.sin(t * 14) * 0.35 * math.exp(-max(0, t - 0.4) * 1.5)
        bell(d, W / 2 + tl / 2 + 20, y - 4, 40, ang, TEAL)
    a2 = ease((t - 0.9) / 0.35)
    if a2 > 0:
        c = tuple(int(TEAL[j] + (LG[j] - TEAL[j]) * a2) for j in range(3)); T(d, (W / 2, 1135), 'كل يوم فكرة لمحلك', fS, c)
    ff.stdin.write(im.tobytes())
ff.stdin.close(); ff.wait(); print('card', D)
