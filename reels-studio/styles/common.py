"""Shared helpers for the motion-style samples (styles/*.py)."""
import os, sys, math, subprocess
SDIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(SDIR))
from lib import *          # noqa
from kase import kase      # noqa
from PIL import ImageFilter, ImageChops

def rgba_canvas(w=W, h=H):
    """A C canvas with a transparent background (for sprites)."""
    c = C.__new__(C)
    c.bg = LIGHT
    c.im = Image.new("RGBA", (int(w * S), int(h * S)), (0, 0, 0, 0))
    c.d = ImageDraw.Draw(c.im)
    return c

def text_sprite(s, size, color, w=900, stroke=0, stroke_color=None, pad=20):
    """Render Arabic text to a tight RGBA image at final (1x) resolution."""
    f = ImageFont.truetype(f"{os.path.dirname(SDIR)}/fonts/Tajawal-{w}.ttf", int(size * 2), layout_engine=ImageFont.Layout.RAQM)
    tmp = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    bb = tmp.textbbox((0, 0), s, font=f, direction="rtl", stroke_width=int(stroke * 2))
    pw = int(pad * 2)
    im = Image.new("RGBA", (bb[2] - bb[0] + pw * 2, bb[3] - bb[1] + pw * 2), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((pw - bb[0], pw - bb[1]), s, font=f, fill=color, direction="rtl",
                            stroke_width=int(stroke * 2), stroke_fill=stroke_color if stroke_color else color)
    return im.resize((im.width // 2, im.height // 2), Image.LANCZOS)

def outline_sprite(s, size, color, width=5, w=900, pad=20):
    """Hollow outlined text."""
    f = ImageFont.truetype(f"{os.path.dirname(SDIR)}/fonts/Tajawal-{w}.ttf", int(size * 2), layout_engine=ImageFont.Layout.RAQM)
    sw = int(width * 2)
    tmp = ImageDraw.Draw(Image.new("L", (10, 10)))
    bb = tmp.textbbox((0, 0), s, font=f, direction="rtl", stroke_width=sw)
    pw = int(pad * 2)
    size_ = (bb[2] - bb[0] + pw * 2, bb[3] - bb[1] + pw * 2)
    a = Image.new("L", size_, 0); b = Image.new("L", size_, 0)
    o = (pw - bb[0], pw - bb[1])
    ImageDraw.Draw(a).text(o, s, font=f, fill=255, direction="rtl", stroke_width=sw, stroke_fill=255)
    ImageDraw.Draw(b).text(o, s, font=f, fill=255, direction="rtl")
    out = Image.new("RGBA", size_, color + (0,))
    out.putalpha(ImageChops.subtract(a, b))
    return out.resize((size_[0] // 2, size_[1] // 2), Image.LANCZOS)

def place(base, sprite, x, y, sx=1.0, sy=None, rot=0.0, alpha=1.0):
    """Paste sprite centred at (x,y) with scale/rotation/alpha onto RGB(A) base image (1x)."""
    if sy is None: sy = sx
    if sx <= 0.01 or sy <= 0.01 or alpha <= 0.01: return
    sp = sprite
    nw, nh = max(1, int(sp.width * sx)), max(1, int(sp.height * sy))
    if (nw, nh) != sp.size: sp = sp.resize((nw, nh), Image.BILINEAR)
    if abs(rot) > 0.05: sp = sp.rotate(rot, resample=Image.BICUBIC, expand=True)
    if alpha < 1:
        sp = sp.copy(); sp.putalpha(sp.getchannel("A").point(lambda v: int(v * alpha)))
    base.paste(sp, (int(x - sp.width / 2), int(y - sp.height / 2)), sp)

def sticker(sprite, border=10, shadow=(10, 14), border_col=WHITE, shadow_alpha=90):
    """Cut-out sticker look: white paper border + soft drop shadow."""
    a = sprite.getchannel("A")
    pad = border + max(shadow) + 12
    big = Image.new("L", (sprite.width + pad * 2, sprite.height + pad * 2), 0)
    big.paste(a, (pad, pad))
    grown = big.filter(ImageFilter.MaxFilter(border * 2 + 1)).filter(ImageFilter.GaussianBlur(1.2)).point(lambda v: 255 if v > 110 else 0)
    out = Image.new("RGBA", big.size, (0, 0, 0, 0))
    sh = grown.filter(ImageFilter.GaussianBlur(6)).point(lambda v: int(v * shadow_alpha / 255))
    out.paste(Image.new("RGBA", big.size, (0, 0, 0, 255)), shadow, sh)
    out.paste(Image.new("RGBA", big.size, border_col + (255,)), (0, 0), grown)
    out.paste(sprite, (pad, pad), sprite)
    return out

def hard_shadow(sprite, dx=14, dy=14, col=CHARCOAL):
    """Neo-brutalist solid offset shadow."""
    a = sprite.getchannel("A")
    out = Image.new("RGBA", (sprite.width + abs(dx), sprite.height + abs(dy)), (0, 0, 0, 0))
    out.paste(Image.new("RGBA", sprite.size, col + (255,)), (max(dx, 0), max(dy, 0)), a)
    out.paste(sprite, (max(-dx, 0), max(-dy, 0)), sprite)
    return out

def sprite_from(draw_fn, w, h):
    """Draw with the C API into a w x h transparent sprite, returned at 1x."""
    c = rgba_canvas(w, h)
    draw_fn(c)
    return c.im.resize((int(w), int(h)), Image.LANCZOS)

_rng = np.random.default_rng(3)
_GRAIN = [(_rng.standard_normal((H, W)) * 1.0).astype(np.float32) for _ in range(6)]
def grain(img, amount=14, t=0.0):
    a = np.asarray(img.convert("RGB")).astype(np.float32)
    g = _GRAIN[int(t * 24) % len(_GRAIN)]
    a += g[..., None] * amount
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))

def vignette_mask(strength=0.35):
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.sqrt(((x - W / 2) / (W / 2)) ** 2 + ((y - H / 2) / (H / 2)) ** 2)
    return np.clip(1 - strength * d ** 2, 0, 1)[..., None]

def glitch(img, amt, seed):
    """Horizontal slice offsets + RGB split."""
    if amt <= 0: return img
    rng = np.random.default_rng(seed)
    a = np.asarray(img).copy()
    for _ in range(int(14 * amt)):
        y = rng.integers(0, H - 80); h = rng.integers(8, 90); dx = int(rng.integers(-120, 120) * amt)
        a[y:y + h] = np.roll(a[y:y + h], dx, axis=1)
    sh = int(18 * amt)
    a[..., 0] = np.roll(a[..., 0], sh, axis=1); a[..., 2] = np.roll(a[..., 2], -sh, axis=1)
    return Image.fromarray(a)

def render_img(path, dur, fn, audio_path, fps=30):
    """Like lib.render but fn(t) returns a 1080x1920 PIL image."""
    n = int(dur * fps)
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(fps), "-i", "-",
                          "-i", audio_path, "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p",
                          "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", path], stdin=subprocess.PIPE)
    for i in range(n):
        p.stdin.write(fn(i / fps).convert("RGB").tobytes())
    p.stdin.close(); p.wait()

def main(name, dur, frame_fn, audio_fn):
    """python3 styleN.py            -> renders out/<name>.mp4
       python3 styleN.py 1.2 3.4    -> saves preview frames to /tmp"""
    if len(sys.argv) > 1:
        for a in sys.argv[1:]:
            frame_fn(float(a)).convert("RGB").save(f"/tmp/{name}_{a}.png")
        return
    out = os.path.join(os.path.dirname(SDIR), "out")
    os.makedirs(out, exist_ok=True)
    wav = f"/tmp/{name}.wav"
    write_wav(wav, audio_fn())
    render_img(f"{out}/{name}.mp4", dur, frame_fn, wav)
    print("wrote", f"{out}/{name}.mp4")
