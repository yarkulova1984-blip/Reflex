"""Reel — "All I want for Christmas is you" — Zarina's family Christmas greeting for her clients (Dec 2026).

The owner's 17 ChatGPT stills + 3 animated clips (tree with Brian, kiss for Brian, the house window),
ending on Zarina's real portrait in her treatment room with the greeting typed in editing.
Living layers: slow push / pull / pans across wide frames, soft blur dissolves, falling snow on the
exterior shots and over the end card, warm light leaks on the emotional beats, film grain.
Cuts sit on a 0.8 s grid (2 beats of the ~150 BPM song) so they follow the track the owner adds.
Audio: silent AAC on purpose — the owner adds Mariah Carey "All I Want for Christmas Is You" in Instagram.
Type (new): Libre Caslon Display + Hanken Grotesk + Allura.

  python3 production/xmas_family_reel.py stills [t ...] | video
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
FD = os.path.join(ROOT, "brand", "photos", "xmas-family", "frames")
PORTRAIT = os.path.join(ROOT, "brand", "photos", "xmas-family", "frames", "22-mirror-portrait.png")   # owner's choice for the end card
SCR = "/tmp/claude-0/-home-user-Reflex/f74b54ed-c929-5941-94f0-7201420216f3/scratchpad/xf_frames"
OUT_DIR = base.OUT_DIR
NAME = "2026-12-christmas-family-greeting"
W, H, FPS = 1080, 1920, 30
IVORY = (252, 247, 238)
NIGHT = (10, 8, 8)
GOLD_LINE = (226, 194, 136)
base.GOLDS["champ"] = ((252, 238, 208), (226, 194, 140), (168, 130, 78))

# (key, kind, file, duration, move (u0, v0, z0, u1, v1, z1), snow)
SHOTS = [
    ("city", "img", "01-city.png", 3.2, (0.50, 0.55, 1.00, 0.50, 0.50, 1.10), True),
    ("street", "img", "02-street.png", 2.4, (0.30, 0.55, 1.04, 0.40, 0.55, 1.12), True),
    ("tree", "clip", "03-tree.mp4", 3.2, (0.50, 0.50, 1.00, 0.50, 0.50, 1.05), False),
    ("ornament", "img", "04-ornament.png", 2.4, (0.55, 0.55, 1.00, 0.55, 0.55, 1.10), False),
    ("kitchen", "img", "05-kitchen.png", 3.2, (0.50, 0.45, 1.06, 0.50, 0.45, 1.00), False),
    ("salad", "img", "06-salad.png", 2.4, (0.50, 0.55, 1.00, 0.50, 0.55, 1.10), False),
    ("mirror", "img", "07-mirror.png", 2.4, (0.45, 0.40, 1.08, 0.45, 0.40, 1.00), False),
    ("blazer", "img", "08-blazer.png", 2.4, (0.45, 0.40, 1.00, 0.45, 0.40, 1.08), False),
    ("candles", "img", "09-candles.png", 2.4, (0.55, 0.45, 1.00, 0.60, 0.45, 1.08), False),
    ("pandora", "img", "10-pandora.png", 3.2, (0.45, 0.50, 1.00, 0.50, 0.58, 1.12), False),
    ("necklace", "img", "11-necklace.png", 2.4, (0.55, 0.50, 1.08, 0.55, 0.55, 1.00), False),
    ("son", "img", "12-son.png", 3.2, (0.45, 0.45, 1.00, 0.45, 0.45, 1.08), False),
    ("champagne", "img", "14-champagne.png", 2.4, (0.40, 0.50, 1.00, 0.60, 0.50, 1.00), False),
    ("brian", "clip", "15-brian.mp4", 3.2, (0.45, 0.45, 1.00, 0.45, 0.45, 1.06), False),
    ("skating", "img", "16-skating.png", 2.4, (0.50, 0.55, 1.08, 0.50, 0.55, 1.00), True),
    ("fall", "img", "17-fall.png", 2.4, (0.28, 0.50, 1.00, 0.40, 0.50, 1.00), True),
    ("selfie", "img", "18-selfie.png", 2.4, (0.38, 0.50, 1.00, 0.50, 0.50, 1.00), True),
    ("walk", "img", "19-walk.png", 2.4, (0.42, 0.50, 1.00, 0.56, 0.50, 1.00), True),
    ("window", "fitclip", "21-window.mp4", 3.2, None, True),
    ("portrait", "img", None, 8.8, (0.66, 0.40, 1.00, 0.65, 0.38, 1.03), False),
]
STARTS = [float(x) for x in np.cumsum([0] + [s[3] for s in SHOTS])[:-1]]
DURATION = float(sum(s[3] for s in SHOTS))
XF = 0.3


def T0(key):
    return STARTS[[s[0] for s in SHOTS].index(key)]


def cas(size):
    return ImageFont.truetype(os.path.join(FONTS, "LibreCaslonDisplay-Regular.ttf"), size)


def hk(size, wght=600):
    f = ImageFont.truetype(os.path.join(FONTS, "HankenGrotesk[wght].ttf"), size)
    f.set_variation_by_axes([wght])
    return f


def alr(size):
    return ImageFont.truetype(os.path.join(FONTS, "Allura-Regular.ttf"), size)


def T(txt, fnt, fill, tracking=0):
    return Text(txt, fnt, fill, tracking=tracking, shadow=NIGHT)


def grade(im):
    a = np.asarray(im.convert("RGB"), np.float32)
    a = (a - 128) * 1.03 + 128
    a *= np.array([1.03, 1.0, 0.96], np.float32)
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


class Clip:
    def __init__(self, fn):
        src = os.path.join(FD, fn)
        w, h = [int(x) for x in subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
                                                "-of", "csv=p=0", src], capture_output=True, text=True).stdout.strip().split(",")]
        os.makedirs(SCR, exist_ok=True)
        p = os.path.join(SCR, fn + ".rgb")
        if not os.path.exists(p):
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-f", "rawvideo", "-pix_fmt", "rgb24", p + ".part"], check=True)
            os.replace(p + ".part", p)
        n = os.path.getsize(p) // (w * h * 3)
        self.f = np.memmap(p, dtype=np.uint8, mode="r", shape=(n, h, w, 3))
        self.n, self.w, self.h = n, w, h

    def frame(self, t):
        L = (self.n - 1) / 24.0
        x = (t * 0.8) % (2 * L)                       # slowed, ping-pong so it never jumps
        x = x if x <= L else 2 * L - x
        k = x * 24.0
        i = min(int(k), self.n - 2)
        a = k - i
        fr = self.f[i].astype(np.float32) * (1 - a) + self.f[i + 1].astype(np.float32) * a
        return Image.fromarray(fr.astype(np.uint8))


def crop_move(im, mv, p):
    u0, v0, z0, u1, v1, z1 = mv
    e = ease_in_out(p)
    u, v, z = u0 + (u1 - u0) * e, v0 + (v1 - v0) * e, z0 + (z1 - z0) * e
    s = max(W / im.width, H / im.height) * z
    cw, ch = W / s, H / s
    cx = min(max(u * im.width, cw / 2), im.width - cw / 2)
    cy = min(max(v * im.height, ch / 2), im.height - ch / 2)
    return im.resize((W, H), Image.BILINEAR, box=(cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2))


def fit_width(im, p):
    """§49.5: whole landscape frame visible; a blurred, darker copy fills the rest."""
    bg = crop_move(im, (0.5, 0.5, 1.0, 0.5, 0.5, 1.0), 0).resize((W // 8, H // 8)).filter(ImageFilter.GaussianBlur(4)).resize((W, H))
    bg = Image.fromarray((np.asarray(bg, np.float32) * 0.5).astype(np.uint8))
    z = 1.0 + 0.06 * ease_in_out(p)
    fw = int(W * z)
    fh = int(im.height * fw / im.width)
    sm = im.resize((fw, fh), Image.BILINEAR)
    m = np.ones((fh, fw), np.float32)
    r = np.clip(np.arange(fh, dtype=np.float32) / 80, 0, 1)
    m *= (r * r[::-1])[:, None]
    bg.paste(sm, ((W - fw) // 2, int(H * 0.56 - fh / 2)), Image.fromarray((m * 255).astype(np.uint8)))
    return bg


def frame_img(A, i, t):
    key, kind, fn, dur, mv, _ = SHOTS[i]
    p = min(1.0, max(0.0, (t - STARTS[i] + XF) / (dur + 2 * XF)))
    if kind == "img":
        return crop_move(A["img"][key], mv, p)
    fr = grade(A["clip"][key].frame(t - STARTS[i]))
    return fit_width(fr, p) if kind == "fitclip" else crop_move(fr, mv, p)


def background(A, t):
    act = [i for i in range(len(SHOTS)) if STARTS[i] - XF <= t < STARTS[i] + SHOTS[i][3] + XF]
    if len(act) >= 2:
        i1, i2 = act[0], act[1]
        p = (t - (STARTS[i2] - XF)) / (2 * XF)
        a = frame_img(A, i1, t).filter(ImageFilter.GaussianBlur(9 * p))
        b = frame_img(A, i2, t).filter(ImageFilter.GaussianBlur(9 * (1 - p)))
        img = Image.blend(a, b, ease_in_out(p))
        snow = SHOTS[i1][5] * (1 - p) + SHOTS[i2][5] * p
    else:
        img = frame_img(A, act[0], t)
        snow = 1.0 if SHOTS[act[0]][5] else 0.0
    arr = np.asarray(img, np.float32) * A["vig"] + A["grain"][int(t * 15) % 3]
    f = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).convert("RGBA")
    if snow > 0.02:
        for (x, y, spd, ph, al, k) in A["flakes"]:
            put(f, A["flake"][k], (x + 24 * math.sin(t * 0.7 + ph)) % W, (y + spd * t) % (H + 80) - 40, al * snow)
    for c0 in (T0("pandora"), T0("son"), T0("portrait")):
        lp = prog(t, c0, 2.4)
        if 0 < lp < 1:
            put(f, A["leak"], -420 + 950 * lp, 260, 0.32 * math.sin(math.pi * lp))
    return f


def build():
    A = {"img": {}, "clip": {}}
    for key, kind, fn, *_ in SHOTS:
        if kind == "img":
            A["img"][key] = grade(Image.open(fn and os.path.join(FD, fn) or PORTRAIT))
        else:
            A["clip"][key] = Clip(fn)
    rng = np.random.default_rng(2512)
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
    A["flakes"] = [(rng.uniform(0, W), rng.uniform(0, H), rng.uniform(50, 160), rng.uniform(0, 6.28), rng.uniform(0.3, 0.8),
                    int(rng.choice([3, 5, 5, 8, 12]))) for _ in range(100)]
    m = Image.new("L", (900, 1300), 0)
    ImageDraw.Draw(m).ellipse((100, 100, 800, 1200), fill=200)
    A["leak"] = Image.new("RGBA", m.size, (255, 196, 128, 0))
    A["leak"].putalpha(m.filter(ImageFilter.GaussianBlur(160)))

    A["xmas"] = T("CHRISTMAS", hk(100, 700), IVORY, tracking=24)
    A["coming"] = T("is coming to Winnipeg", alr(118), "champ")
    A["all1"] = T("All I want for Christmas", cas(78), IVORY)
    A["all2"] = T("is you", alr(160), "champ")
    A["dear"] = T("Dear clients,", alr(124), "champ")
    A["w1"] = T("wishing you family warmth", cas(66), IVORY)
    A["w2"] = T("joyful holidays", cas(76), IVORY)
    A["w3"] = T("& every wish come true", alr(104), "champ")
    A["love"] = T("With love and care,", alr(108), "champ")
    A["zr"] = T("Zarina, RCRT", cas(96), IVORY)
    A["ther"] = T("YOUR REFLEXOLOGY THERAPIST", hk(32, 600), IVORY, tracking=8)
    return A


def fade(t, s, e, fi=0.5, fo=0.4):
    return ease_out(prog(t, s, fi)) * (1 - ease_in_out(prog(t, e - fo, fo)))


def frame_at(t, A):
    f = background(A, t)
    cx = W / 2
    # hook — over the night sky of the city
    s, e = 0.3, T0("street") + 0.4
    if t < e:
        a = fade(t, s, e, 0.6, 0.45)
        wash(f, 230, 760, NIGHT, 0.35 * a, 0.0)
        letters(f, A["xmas"], cx - A["xmas"].adv / 2, 420, 0.5, t, a, step=0.06)
        wipe(f, A["coming"], cx - A["coming"].adv / 2, 560, prog(t, 1.2, 1.2), a)
    # the window — text in the blurred band above the house
    s, e = T0("window"), T0("portrait") + 0.2
    if s <= t < e:
        a = fade(t, s + 0.2, e, 0.5, 0.4)
        wash(f, 250, 820, NIGHT, 0.4 * a, 0.0)
        sharp_in(f, A["all1"], cx - A["all1"].adv / 2, 450, prog(t, s + 0.3, 0.8), a, blur=10)
        p = prog(t, s + 1.0, 0.9)
        if p > 0:
            put_shine(f, A["all2"], cx - A["all2"].adv / 2, 620 + 10 * (1 - ease_out(p)), a * ease_out(p), prog(t, s + 1.6, 1.3))
    # end card — Zarina's portrait; greeting in the lower third, two lines at a time
    s = T0("portrait")
    if t >= s:
        a = ease_out(prog(t, s + 0.2, 0.6))
        wash(f, 1180, 1340, NIGHT, 0.0, 0.62 * a)
        wash(f, 1340, H, NIGHT, 0.62 * a, 0.7 * a)
        b1, b2, b3 = s + 0.4, s + 3.0, s + 5.4
        a1 = 1 - ease_in_out(prog(t, b2 - 0.35, 0.35))
        a2 = ease_out(prog(t, b2, 0.4)) * (1 - ease_in_out(prog(t, b3 - 0.35, 0.35)))
        wipe(f, A["dear"], cx - A["dear"].adv / 2, 1420, prog(t, b1, 0.9), a * a1)
        rise(f, A["w1"], cx - A["w1"].adv / 2, 1525, prog(t, b1 + 0.8, 0.7), a * a1)
        sharp_in(f, A["w2"], cx - A["w2"].adv / 2, 1425, prog(t, b2, 0.6), a * a2, blur=10)
        p = prog(t, b2 + 0.6, 0.9)
        if p > 0:
            put_shine(f, A["w3"], cx - A["w3"].adv / 2, 1530 + 10 * (1 - ease_out(p)), a * a2 * ease_out(p), prog(t, b2 + 1.1, 1.2))
        wipe(f, A["love"], cx - A["love"].adv / 2, 1395, prog(t, b3, 0.9), a)
        sharp_in(f, A["zr"], cx - A["zr"].adv / 2, 1495, prog(t, b3 + 0.7, 0.7), a, blur=10)
        line(f, cx, 1520, 360 * ease_in_out(prog(t, b3 + 1.1, 0.7)), GOLD_LINE, 0.85, thick=2)
        letters(f, A["ther"], cx - A["ther"].adv / 2, 1572, b3 + 1.3, t, a, step=0.02)
    # from blur into reality; back into a soft warm blur
    bi = 1 - ease_out(prog(t, 0.0, 1.1))
    bo = ease_in_out(prog(t, DURATION - 1.4, 1.4))
    b = max(bi, bo)
    if b > 0.01:
        f = f.filter(ImageFilter.GaussianBlur(26 * b))
        if bo > 0.01:
            f.alpha_composite(Image.new("RGBA", (W, H), (244, 232, 214, int(70 * bo))))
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
        ts = [float(x) for x in sys.argv[2:]] or [1.8, 7.0, 21.0, 29.0, 40.0, 49.5, 52.0, 54.5, 57.8]
        for s in ts:
            Image.fromarray(frame_at(s, A)).save(os.path.join(OUT_DIR, "qc", f"xf-{s:05.2f}s.png"))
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
    Image.fromarray(frame_at(1.8, A)).save(os.path.join(OUT_DIR, f"{NAME}-cover.jpg"), quality=92)
    print(NAME, DURATION)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "video")
