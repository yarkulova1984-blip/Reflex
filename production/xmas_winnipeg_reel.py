"""Reel — "Winnipeg is getting ready for Christmas" — Reflexology gift cards · The Pure Escape.

A ~58 s photo film from the owner's 24 ChatGPT frames (brand/photos/xmas-wpg/frames) + the REAL gift-card
design (cropped from the owner's gift-card poster, never AI-redrawn). Each still is alive: slow camera
moves (push / pull / pan across wide frames), soft cross-dissolves with a light blur, falling snow on the
exterior shots, warm light leaks. Text (§49 safe area): Playfair Display + Josefin Sans.
Audio: silent AAC track on purpose — the owner adds "I'm Alive" (Celine Dion) from Instagram's music
library at upload (copyrighted song, never embedded in the file).

  python3 production/xmas_winnipeg_reel.py stills [t ...] | video
"""
import math
import os
import subprocess
import sys
from multiprocessing import Pool

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import oct16_amt_thanksgiving as base  # noqa: E402
from doctor_story_reel import put_shine  # noqa: E402
from oct16_amt_thanksgiving import Text, ease_in_out, ease_out, letters, line, prog, put, put_c, rise, sharp_in, wash, wipe  # noqa: E402

ROOT = base.ROOT
FONTS = base.FONTS
FD = os.path.join(ROOT, "brand", "photos", "xmas-wpg", "frames")
CARD = os.path.join(ROOT, "brand", "photos", "xmas-wpg", "giftcard-front-back-poster.jpg")
LOGO = os.path.join(ROOT, "brand", "locations", "the-pure-escape-logo.png")
OUT_DIR = base.OUT_DIR
NAME = "2026-12-xmas-winnipeg-gift-cards"
W, H, FPS = 1080, 1920, 30
IVORY = (252, 247, 238)
NIGHT = (10, 8, 8)
GOLD_LINE = (226, 194, 136)
base.GOLDS["champ"] = ((252, 238, 208), (226, 194, 140), (168, 130, 78))

# (file key, duration, move (u0, v0, z0, u1, v1, z1), snow)
SHOTS = [
    ("01", 2.4, (0.50, 0.55, 1.00, 0.50, 0.52, 1.12), True),
    ("02", 1.9, (0.50, 0.40, 1.08, 0.50, 0.42, 1.00), True),
    ("03", 1.9, (0.50, 0.60, 1.10, 0.50, 0.40, 1.10), True),
    ("04", 1.9, (0.45, 0.55, 1.10, 0.55, 0.55, 1.10), True),
    ("05", 1.9, (0.55, 0.45, 1.00, 0.62, 0.38, 1.12), True),
    ("06", 2.2, (0.50, 0.40, 1.00, 0.50, 0.35, 1.10), False),
    ("07", 1.9, (0.50, 0.40, 1.12, 0.50, 0.42, 1.00), True),
    ("08", 1.9, (0.56, 0.45, 1.08, 0.44, 0.45, 1.08), False),
    ("09", 1.9, (0.45, 0.40, 1.00, 0.45, 0.35, 1.10), True),
    ("10", 2.6, (0.22, 0.50, 1.00, 0.62, 0.50, 1.00), True),
    ("11", 2.0, (0.55, 0.60, 1.00, 0.65, 0.62, 1.10), False),
    ("12", 2.2, (0.50, 0.50, 1.00, 0.50, 0.48, 1.08), False),
    ("13", 2.0, (0.40, 0.50, 1.00, 0.50, 0.50, 1.04), False),
    ("14", 1.9, (0.50, 0.55, 1.00, 0.50, 0.55, 1.10), False),
    ("15", 2.4, (0.28, 0.50, 1.00, 0.66, 0.50, 1.00), False),
    ("card", 3.4, None, False),
    ("17", 2.2, (0.50, 0.45, 1.00, 0.50, 0.42, 1.10), True),
    ("18", 2.0, (0.40, 0.55, 1.00, 0.50, 0.55, 1.04), False),
    ("19", 2.4, (0.28, 0.50, 1.00, 0.68, 0.50, 1.00), False),
    ("20", 2.4, (0.40, 0.50, 1.00, 0.50, 0.50, 1.06), False),
    ("21", 2.6, (0.42, 0.45, 1.00, 0.45, 0.45, 1.06), False),
    ("23", 2.2, (0.30, 0.50, 1.00, 0.70, 0.50, 1.00), False),
    ("22", 2.2, (0.46, 0.45, 1.00, 0.66, 0.45, 1.04), True),
    ("24", 2.6, (0.55, 0.55, 1.00, 0.60, 0.62, 1.10), False),
    ("25", 5.2, (0.36, 0.50, 1.00, 0.70, 0.50, 1.00), True),
]
STARTS = [float(x) for x in np.cumsum([0] + [s[1] for s in SHOTS])[:-1]]
DURATION = float(sum(s[1] for s in SHOTS))
XF = 0.28            # half-length of each cross-dissolve


def T0(key):
    return float(STARTS[[s[0] for s in SHOTS].index(key)])


def pf(size, wght=500, italic=False):
    f = ImageFont.truetype(os.path.join(FONTS, "PlayfairDisplay-Italic[wght].ttf" if italic else "PlayfairDisplay[wght].ttf"), size)
    f.set_variation_by_axes([wght])
    return f


def jo(size, wght=600):
    f = ImageFont.truetype(os.path.join(FONTS, "JosefinSans[wght].ttf"), size)
    f.set_variation_by_axes([wght])
    return f


def T(txt, fnt, fill, tracking=0):
    return Text(txt, fnt, fill, tracking=tracking, shadow=NIGHT)


def load(key):
    im = Image.open(os.path.join(FD, f"frame-{key}.png")).convert("RGB")
    # unified grade: a touch warmer, gentle contrast — one film, one look
    a = np.asarray(im, np.float32)
    a = (a - 128) * 1.04 + 128
    a *= np.array([1.03, 1.0, 0.96], np.float32)
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def card_plate():
    """The REAL gift card (front + back) from the owner's design, on a soft blurred copy of its own poster."""
    po = Image.open(CARD).convert("RGB")
    k = max(W / po.width, H / po.height)
    bg = po.resize((int(po.width * k), int(po.height * k)), Image.LANCZOS)
    bg = bg.crop(((bg.width - W) // 2, (bg.height - H) // 2, (bg.width - W) // 2 + W, (bg.height - H) // 2 + H))
    bg = bg.filter(ImageFilter.GaussianBlur(34))
    bg = Image.fromarray((np.asarray(bg, np.float32) * 0.55).astype(np.uint8))
    crop = po.crop((80, 185, 925, 1060))
    s = 1010 / crop.width
    crop = crop.resize((1010, int(crop.height * s)), Image.LANCZOS)
    return bg, crop


def frame_img(A, i, t):
    key, dur, mv, _ = SHOTS[i]
    s0 = STARTS[i]
    p = min(1.0, max(0.0, (t - s0 + XF) / (dur + 2 * XF)))
    if key == "card":
        bg, crop = A["card"]
        f = bg.copy()
        e = ease_in_out(p)
        ff = f.convert("RGBA")
        wash(ff, 1350, H, NIGHT, 0.0, 0.75)
        f = ff.convert("RGB")
        sc = 0.96 + 0.05 * e
        c = crop.resize((int(crop.width * sc), int(crop.height * sc)), Image.LANCZOS)
        f.paste(c, ((W - c.width) // 2, int(520 - 20 * e)))
        return f
    im = A["img"][key]
    u0, v0, z0, u1, v1, z1 = mv
    e = ease_in_out(p)
    u, v, z = u0 + (u1 - u0) * e, v0 + (v1 - v0) * e, z0 + (z1 - z0) * e
    s = max(W / im.width, H / im.height) * z
    cw, ch = W / s, H / s
    cx = min(max(u * im.width, cw / 2), im.width - cw / 2)
    cy = min(max(v * im.height, ch / 2), im.height - ch / 2)
    return im.resize((W, H), Image.BILINEAR, box=(cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2))


def background(A, t):
    act = [i for i in range(len(SHOTS)) if STARTS[i] - XF <= t < STARTS[i] + SHOTS[i][1] + XF]
    if len(act) >= 2:
        i1, i2 = act[0], act[1]
        b = STARTS[i2]
        p = (t - (b - XF)) / (2 * XF)
        a = frame_img(A, i1, t).filter(ImageFilter.GaussianBlur(8 * p))
        c = frame_img(A, i2, t).filter(ImageFilter.GaussianBlur(8 * (1 - p)))
        img = Image.blend(a, c, ease_in_out(p))
        snow = (SHOTS[i1][3] * (1 - p)) + (SHOTS[i2][3] * p)
    else:
        img = frame_img(A, act[0], t)
        snow = 1.0 if SHOTS[act[0]][3] else 0.0
    arr = np.asarray(img, np.float32) * A["vig"] + A["grain"][int(t * 15) % 3]
    f = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).convert("RGBA")
    if snow > 0.02:
        for (x, y, spd, ph, al, k) in A["flakes"]:
            sx = (x + 26 * math.sin(t * 0.7 + ph)) % W
            sy = (y + spd * t) % (H + 80) - 40
            put(f, A["flake"][k], sx, sy, al * snow)
    # warm light leak drifting across on the emotional beats
    for c0 in (T0("12"), T0("20"), T0("24")):
        lp = prog(t, c0, 2.2)
        if 0 < lp < 1:
            put(f, A["leak"], -400 + 900 * lp, 300, 0.35 * math.sin(math.pi * lp))
    return f


def build():
    A = {"img": {s[0]: load(s[0]) for s in SHOTS if s[0] != "card"}, "card": card_plate()}
    rng = np.random.default_rng(1225)
    A["grain"] = [rng.normal(0, 2.2, (H, W, 1)).astype(np.float32) for _ in range(3)]
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    A["vig"] = (1 - 0.22 * np.clip(((xx - W / 2) / W) ** 2 * 2.4 + ((yy - H / 2) / H) ** 2 * 2.0, 0, 1))[..., None]
    A["flake"] = {}
    for k in (3, 5, 8, 12):
        m = Image.new("L", (k * 4, k * 4), 0)
        ImageDraw.Draw(m).ellipse((k, k, 3 * k, 3 * k), fill=235)
        sp = Image.new("RGBA", m.size, (255, 255, 255, 0))
        sp.putalpha(m.filter(ImageFilter.GaussianBlur(k * 0.45 + (3 if k == 12 else 0))))
        A["flake"][k] = sp
    A["flakes"] = [(rng.uniform(0, W), rng.uniform(0, H), rng.uniform(50, 170), rng.uniform(0, 6.28), rng.uniform(0.35, 0.85),
                    int(rng.choice([3, 5, 5, 8, 12]))) for _ in range(110)]
    m = Image.new("L", (900, 1300), 0)
    ImageDraw.Draw(m).ellipse((100, 100, 800, 1200), fill=200)
    A["leak"] = Image.new("RGBA", m.size, (255, 196, 128, 0))
    A["leak"].putalpha(m.filter(ImageFilter.GaussianBlur(160)))
    logo = Image.open(LOGO).convert("RGBA")
    logo = logo.crop(logo.getchannel("A").getbbox())
    A["logo"] = logo.resize((400, round(logo.height * 400 / logo.width)), Image.LANCZOS)
    pad = 200
    g = Image.new("L", (A["logo"].width + 2 * pad, A["logo"].height + 2 * pad), 0)
    ImageDraw.Draw(g).ellipse((pad - 50, pad - 40, g.width - pad + 50, g.height - pad + 40), fill=235)
    A["logo_g"] = Image.new("RGBA", g.size, (252, 246, 236, 0))
    A["logo_g"].putalpha(g.filter(ImageFilter.GaussianBlur(55)))   # soft edgeless light, no plate (§38)

    A["wpg"] = T("WINNIPEG", jo(118, 700), IVORY, tracking=26)
    A["ready"] = T("is getting ready for Christmas", pf(62, 400, italic=True), "champ")
    A["cory"] = T("CORYDON AVE  ·  WINNIPEG", jo(38, 700), IVORY, tracking=10)
    A["list"] = T("Who's on your list?", pf(92, 500, italic=True), IVORY)
    A["pause1"] = T("Everyone deserves", pf(78, 500), IVORY)
    A["pause2"] = T("a pause", pf(110, 500, italic=True), "champ")
    A["give1"] = T("Give the gift", pf(84, 500), IVORY)
    A["give2"] = T("of calm", pf(118, 500, italic=True), "champ")
    A["hour"] = T("An hour of calm", pf(96, 500, italic=True), "champ")
    A["hour2"] = T("REFLEXOLOGY WITH ZARINA, RCRT", jo(34, 700), IVORY, tracking=8)
    A["e1"] = T("Reflexology gift cards", pf(84, 500), IVORY)
    A["e2"] = T("available now", pf(76, 500, italic=True), "champ")
    A["e3"] = T("THE PURE ESCAPE  ·  698 CORYDON AVE", jo(34, 700), IVORY, tracking=6)
    A["e4"] = T("SEND US A DM", jo(48, 700), IVORY, tracking=16)
    A["drama"] = T("Dramatized story", jo(24, 400), IVORY, tracking=2)
    return A


def fade(t, s, e, fi=0.5, fo=0.4):
    return ease_out(prog(t, s, fi)) * (1 - ease_in_out(prog(t, e - fo, fo)))


def frame_at(t, A):
    f = background(A, t)
    cx = W / 2
    # hook — over the city + the girl: sky / upper band
    if t < T0("03"):
        a = fade(t, 0.3, T0("03"), 0.6, 0.45)
        wash(f, 200, 760, NIGHT, 0.0, 0.0)
        letters(f, A["wpg"], cx - A["wpg"].adv / 2, 420, 0.45, t, a, step=0.06)
        wipe(f, A["ready"], cx - A["ready"].adv / 2, 520, prog(t, 1.2, 1.2), a)
    # Who's on your list? — Emma by the window: lower third over the table
    s, e = T0("07"), T0("08")
    if s <= t < e:
        a = fade(t, s + 0.2, e)
        wash(f, 1150, H, NIGHT, 0.0, 0.55 * a)
        sharp_in(f, A["list"], cx - A["list"].adv / 2, 1450, prog(t, s + 0.35, 0.8), a, blur=10)
    # Corydon label
    s, e = T0("10"), T0("11")
    if s <= t < e:
        a = fade(t, s + 0.2, e)
        wash(f, 1250, H, NIGHT, 0.0, 0.5 * a)
        letters(f, A["cory"], cx - A["cory"].adv / 2, 1470, s + 0.35, t, a, step=0.03)
    # Everyone deserves a pause — faces/feet low → upper band
    s, e = T0("11"), T0("13")
    if s <= t < e:
        a = fade(t, s + 0.3, e)
        wash(f, 0, 640, NIGHT, 0.5 * a, 0.0)
        sharp_in(f, A["pause1"], cx - A["pause1"].adv / 2, 380, prog(t, s + 0.5, 0.8), a, blur=10)
        p = prog(t, s + 1.3, 0.9)
        if p > 0:
            put_shine(f, A["pause2"], cx - A["pause2"].adv / 2, 510 + 10 * (1 - ease_out(p)), a * ease_out(p), prog(t, s + 1.9, 1.3))
    # the real gift card — text above it
    s, e = T0("card"), T0("17")
    if s - XF <= t < e + XF:
        a = fade(t, s, e + XF, 0.5, 0.5)
        sharp_in(f, A["give1"], cx - A["give1"].adv / 2, 330, prog(t, s + 0.2, 0.7), a, blur=10)
        p = prog(t, s + 0.8, 0.9)
        if p > 0:
            put_shine(f, A["give2"], cx - A["give2"].adv / 2, 460 + 10 * (1 - ease_out(p)), a * ease_out(p), prog(t, s + 1.4, 1.3))
    # An hour of calm — feet/hands mid-low → upper band
    s, e = T0("24"), T0("25")
    if s <= t < e:
        a = fade(t, s + 0.3, e)
        wash(f, 0, 600, NIGHT, 0.45 * a, 0.0)
        wipe(f, A["hour"], cx - A["hour"].adv / 2, 370, prog(t, s + 0.4, 1.0), a)
        letters(f, A["hour2"], cx - A["hour2"].adv / 2, 450, s + 0.9, t, a, step=0.02)
    # end card — night sky
    s = T0("25")
    if t >= s:
        a = ease_out(prog(t, s + 0.3, 0.8))
        lg = A["logo"]
        pl = ease_out(prog(t, s + 0.4, 0.9))
        gw = A["logo_g"]
        put(f, gw, cx - gw.width / 2, 300 + lg.height / 2 - gw.height / 2, a * pl * 0.95)
        put(f, lg, cx - lg.width / 2, 300 + 12 * (1 - pl), a * pl)
        y0 = 300 + lg.height + 150
        sharp_in(f, A["e1"], cx - A["e1"].adv / 2, y0, prog(t, s + 1.0, 0.8), a, blur=10)
        p = prog(t, s + 1.5, 0.9)
        if p > 0:
            put_shine(f, A["e2"], cx - A["e2"].adv / 2, y0 + 100 + 10 * (1 - ease_out(p)), a * ease_out(p), prog(t, s + 2.1, 1.3))
        line(f, cx, y0 + 150, 420 * ease_in_out(prog(t, s + 2.0, 0.8)), GOLD_LINE, a * 0.85, thick=2)
        p = ease_out(prog(t, s + 2.3, 0.6))
        put_c(f, A["e3"], y0 + 225, a * p, dy=10 * (1 - p))
        letters(f, A["e4"], cx - A["e4"].adv / 2, y0 + 320, s + 2.7, t, a, step=0.04)
    # small note on the dramatized people scenes
    da = fade(t, T0("06"), T0("25"), 0.6, 0.4) * 0.55
    if da > 0.01 and not (T0("card") - XF <= t < T0("17") + XF):
        put_c(f, A["drama"], 1650, da)
    # opening: from blur into reality; ending: back into a soft blur
    bi = 1 - ease_out(prog(t, 0.0, 1.1))
    bo = ease_in_out(prog(t, DURATION - 1.5, 1.5))
    b = max(bi, bo)
    if b > 0.01:
        f = f.filter(ImageFilter.GaussianBlur(26 * b))
        if bo > 0.01:
            f.alpha_composite(Image.new("RGBA", (W, H), (240, 232, 222, int(70 * bo))))
    return np.asarray(f.convert("RGB"))


_A = None


def _init():
    global _A
    _A = build()


def _render(i):
    return frame_at(i / FPS, _A).tobytes()


def main(mode):
    os.makedirs(os.path.join(OUT_DIR, "qc"), exist_ok=True)
    if mode == "stills":
        A = build()
        ts = [float(x) for x in sys.argv[2:]] or [1.6, 3.4, 11.4, 18.8, 21.2, 31.8, 51.8, 56.0]
        for s in ts:
            Image.fromarray(frame_at(s, A)).save(os.path.join(OUT_DIR, "qc", f"xw-{s:05.2f}s.png"))
        return
    tmp = os.path.join(OUT_DIR, f".{NAME}.render.mp4")
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-f", "lavfi", "-i", "anullsrc=channel_layout=stereo:sample_rate=48000",
           "-c:v", "libx264", "-preset", "slow", "-crf", "21", "-profile:v", "high", "-level", "4.1", "-pix_fmt", "yuv420p",
           "-c:a", "aac", "-b:a", "128k", "-shortest", "-movflags", "+faststart", tmp]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    with Pool(4, initializer=_init) as pool:
        for buf in pool.imap(_render, range(int(DURATION * FPS)), chunksize=4):
            proc.stdin.write(buf)
    proc.stdin.close()
    proc.wait()
    os.replace(tmp, os.path.join(OUT_DIR, f"{NAME}.mp4"))
    A = build()
    Image.fromarray(frame_at(1.6, A)).save(os.path.join(OUT_DIR, f"{NAME}-cover.jpg"), quality=92)
    print(NAME, DURATION)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "video")
