"""THE PURE ESCAPE — Available Appointments: Tue Dec 29 · Wed Dec 30 · Sat Jan 2 ("Crystal Snowflakes").
Times exactly as the owner's note (weekdays verified): Tue 11:00 a.m., 12:15 p.m., 1:30 p.m. · Wed 11:00 a.m.,
12:15 p.m., 1:30 p.m., 2:45 p.m., 4:00 p.m. · Sat 9:00 a.m., 10:15 a.m., 11:30 a.m., 12:45 p.m., 2:00 p.m.
Services: same four as the owner's Dec 17 PE post. Zarina, RCRT · 698 Corydon Ave · DM to book · Happy New Year.
Background: owner's crystal snowflakes photo: each facet sparkles on its own, ornaments sway, bokeh drifts.
Type (new): Bodoni Moda + Manrope + Ephesis. Logo on a soft edgeless light glow (§38).
Music (§46, new): A major, 108 BPM, celesta lead, pizzicato-like plucks, soft claps, glass harmonica pad.

  python3 production/dec29_pe_newyear.py stills [t ...] | video
"""
import math, os, subprocess, sys, wave
from multiprocessing import Pool
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import oct16_amt_thanksgiving as base  # noqa: E402
from doctor_story_reel import put_shine, slide  # noqa: E402
from oct16_amt_thanksgiving import Text, bilinear, ease_in_out, ease_out, letters, line, prog, put, put_c, rise, sharp_in, wash, wipe  # noqa: E402
from oct15_pe_thu_sat import ks  # noqa: E402

ROOT = base.ROOT
FONTS = base.FONTS
BG = os.path.join(ROOT, "brand", "photos", "pe-dec29", "crystal-snowflakes.jpg")
LOGO = os.path.join(ROOT, "brand", "locations", "the-pure-escape-logo.png")
OUT_DIR = base.OUT_DIR
NAME = "2026-12-29-pe-tue-wed-sat-available-appointments"
W, H, FPS = 1080, 1920, 30
DURATION = 33.0
IVORY = (252, 246, 234)
NIGHT = (4, 4, 4)
GOLD_LINE = (226, 190, 128)
base.GOLDS["xmas"] = ((255, 236, 198), (230, 186, 120), (164, 116, 58))

HOOK = (0.0, 3.4)
DAYS = [("TUESDAY", "December 29", [("11:00", "a.m."), ("12:15", "p.m."), ("1:30", "p.m.")], 3.2, 8.4),
        ("WEDNESDAY", "December 30", [("11:00", "a.m."), ("12:15", "p.m."), ("1:30", "p.m."), ("2:45", "p.m."), ("4:00", "p.m.")], 8.2, 14.8),
        ("SATURDAY", "January 2", [("9:00", "a.m."), ("10:15", "a.m."), ("11:30", "a.m."), ("12:45", "p.m."), ("2:00", "p.m.")], 14.6, 21.2)]
SVC = (21.0, 26.0)
END = (25.8, DURATION)
T_THU, T_SAT = 5.0, 10.0


def cz(size, wght=500):
    f = ImageFont.truetype(os.path.join(FONTS, "BodoniModa[opsz,wght].ttf"), size)
    f.set_variation_by_axes([wght, 96 if size > 60 else 28])
    return f


def jo(size, wght=500):
    f = ImageFont.truetype(os.path.join(FONTS, "Manrope[wght].ttf"), size)
    f.set_variation_by_axes([wght])
    return f


def ab(size):
    return ImageFont.truetype(os.path.join(FONTS, "Ephesis-Regular.ttf"), size)


def T(txt, fnt, fill, tracking=0):
    return Text(txt, fnt, fill, tracking=tracking, shadow=NIGHT)


KEYS = [(0.0, 1.06, 0.50, 0.50), (3.2, 1.10, 0.48, 0.52), (8.2, 1.15, 0.52, 0.48), (14.6, 1.10, 0.50, 0.53),
        (21.0, 1.16, 0.49, 0.50), (25.8, 1.08, 0.50, 0.50), (DURATION, 1.04, 0.50, 0.50)]


def cam(t):
    for (t0, z0, u0, v0), (t1, z1, u1, v1) in zip(KEYS, KEYS[1:]):
        if t0 <= t <= t1:
            p = ease_in_out((t - t0) / (t1 - t0))
            return z0 + (z1 - z0) * p, u0 + (u1 - u0) * p, v0 + (v1 - v0) * p
    return KEYS[-1][1:]


def smooth_noise(rng, shape, cell):
    small = rng.uniform(0, 1, (shape[0] // cell + 2, shape[1] // cell + 2)).astype(np.float32)
    im = Image.fromarray((small * 255).astype(np.uint8)).resize((shape[1], shape[0]), Image.BICUBIC)
    return np.asarray(im, np.float32) / 255.0


def build():
    rng = np.random.default_rng(1217)
    src = Image.open(BG).convert("RGB")
    s = 1.25 * max(W / src.width, H / src.height)
    big = src.resize((int(src.width * s), int(src.height * s)), Image.LANCZOS)
    arr = np.asarray(big, np.float32)
    A = {"arr": arr}
    lum = arr.mean(-1)
    lights = np.clip((lum - 170) / 60, 0, 1)
    A["lights"] = np.asarray(Image.fromarray((lights * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(2)), np.float32)[..., None] / 255
    A["phase"] = smooth_noise(rng, lum.shape, 14)[..., None] * 6.283
    A["speed"] = (0.8 + 1.6 * smooth_noise(rng, lum.shape, 22))[..., None]
    # branches: textured, non-black area on the right — gets a gentle sway
    tex = np.asarray(Image.fromarray(np.clip(lum, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(18)), np.float32) / 255
    A["sway"] = np.clip(tex * 3.0, 0, 1)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    A["xx"], A["yy"] = xx, yy
    A["vig"] = (1 - 0.26 * np.clip(((xx - W / 2) / W) ** 2 * 2.4 + ((yy - H / 2) / H) ** 2 * 2.0, 0, 1))[..., None]
    A["grain"] = [rng.normal(0, 1.8, (H, W, 1)).astype(np.float32) for _ in range(3)]
    A["pocket"] = (0.62 * np.exp(-((yy - 1000) / 640) ** 4) * np.exp(-((xx - W / 2) / 560) ** 4))[..., None]
    # foreground bokeh (parallax layer) + snow
    A["bk"] = {}
    for r in (36, 60, 95):
        m = Image.new("L", (2 * r, 2 * r), 0)
        ImageDraw.Draw(m).ellipse((r * 0.15, r * 0.15, r * 1.85, r * 1.85), fill=170)
        im = Image.new("RGBA", (2 * r, 2 * r), (255, 210, 150, 0))
        im.putalpha(m.filter(ImageFilter.GaussianBlur(r * 0.18)))
        A["bk"][r] = im
    A["bokeh"] = [(rng.uniform(-100, W + 100), rng.uniform(0, H), int(rng.choice([36, 60, 95])), rng.uniform(0, 6.28), rng.uniform(8, 28)) for _ in range(14)]
    A["flake"] = {}
    for k in (3, 5, 8):
        m = Image.new("L", (k * 4, k * 4), 0)
        ImageDraw.Draw(m).ellipse((k, k, 3 * k, 3 * k), fill=220)
        sp = Image.new("RGBA", m.size, (255, 255, 255, 0))
        sp.putalpha(m.filter(ImageFilter.GaussianBlur(k * 0.5)))
        A["flake"][k] = sp
    A["flakes"] = [(rng.uniform(0, W), rng.uniform(0, H), rng.uniform(40, 120), rng.uniform(0, 6.28), rng.uniform(0.25, 0.6), int(rng.choice([3, 5, 8]))) for _ in range(55)]
    logo = Image.open(LOGO).convert("RGBA")
    logo = logo.crop(logo.getchannel("A").getbbox())
    A["logo"] = logo.resize((360, round(logo.height * 360 / logo.width)), Image.LANCZOS)
    pad = 180
    g = Image.new("L", (A["logo"].width + 2 * pad, A["logo"].height + 2 * pad), 0)
    ImageDraw.Draw(g).ellipse((pad - 45, pad - 35, g.width - pad + 45, g.height - pad + 35), fill=235)
    A["logo_g"] = Image.new("RGBA", g.size, (252, 246, 236, 0))
    A["logo_g"].putalpha(g.filter(ImageFilter.GaussianBlur(50)))

    A["h1"] = T("NEW YEAR, NEW YOU", jo(64, 800), IVORY, tracking=12)
    A["h2"] = T("book your first reset of 2027", ab(104), "xmas")
    A["days"] = [(T(d, jo(48, 700), IVORY, tracking=20), T(dt, cz(96, 600), IVORY), [(T(hm, jo(104, 300), "xmas"), T(ap, jo(42, 600), IVORY, tracking=2)) for hm, ap in row]) for d, dt, row, _s, _e in DAYS]
    A["svc"] = [(T("Ultimate Escape Package", cz(60, 600), IVORY), T("Spanish Massage", cz(60, 600), IVORY)),
                (T("Facial Massage + Facial Reflexology", cz(46, 600), IVORY), T("Foot & Hand Reflexology", cz(60, 600), IVORY))]
    A["choose"] = T("60 or 90 minutes", ab(100), "xmas")
    A["rows"] = []
    for d, dt, row, _s, _e in DAYS:
        lab = T(f"{d[:3]} · {dt.upper()}", jo(34, 800), IVORY, tracking=4)
        parts = [row[:3], row[3:]] if len(row) > 3 else [row]
        tms = [T("  ·  ".join(f"{hm} {ap}" for hm, ap in pr), jo(42, 600), "xmas") for pr in parts]
        A["rows"].append((lab, tms))
    A["hny"] = T("Happy New Year", ab(120), "xmas")
    A["zr"] = T("Zarina, RCRT", cz(64, 600), IVORY)
    A["addr"] = T("698 Corydon Ave  ·  Winnipeg", jo(32, 600), IVORY, tracking=3)
    A["dm"] = T("SEND US A DM TO BOOK", jo(40, 800), IVORY, tracking=10)
    return A


def background(A, t):
    z, u, v = cam(t)
    arr = A["arr"]
    h, w = arr.shape[:2]
    s = max(W / w, H / h) * z
    cw, ch = W / s, H / s
    cx = min(max(u * w, cw / 2), w - cw / 2)
    cy = min(max(v * h, ch / 2), h - ch / 2)
    x0, y0 = cx - cw / 2, cy - ch / 2
    gx = x0 + A["xx"] * (cw / W)
    gy = y0 + A["yy"] * (ch / H)
    # branch sway: low-frequency horizontal/vertical displacement, masked to the textured tree area
    sw = bilinear(A["sway"][..., None], gx, gy)[..., 0]
    gx = gx + sw * (7 * np.sin(t * 0.9 + A["yy"] / 260) + 3 * np.sin(t * 1.7 + A["yy"] / 90))
    gy = gy + sw * 3 * np.sin(t * 0.7 + A["xx"] / 300)
    img = bilinear(arr, gx, gy)
    # twinkle: each light breathes on its own phase/speed
    L = bilinear(A["lights"], gx, gy)
    ph = bilinear(A["phase"], gx, gy)
    sp = bilinear(A["speed"], gx, gy)
    tw = np.sin(t * 2.2 * sp + ph)
    img = img + L * (tw * 70 + 25) * np.array([1.0, 0.86, 0.62], np.float32)
    # breathing bloom
    bloom = Image.fromarray(np.clip(L[..., 0] * 255 * (0.75 + 0.25 * np.sin(t * 1.1)), 0, 255).astype(np.uint8)).resize((W // 6, H // 6)).filter(ImageFilter.GaussianBlur(5)).resize((W, H), Image.BILINEAR)
    img = img + (np.asarray(bloom, np.float32)[..., None] / 255) * np.array([90, 66, 36], np.float32)
    # focus pocket behind the text
    soft = np.asarray(Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).resize((W // 8, H // 8)).filter(ImageFilter.GaussianBlur(3)).resize((W, H), Image.BILINEAR), np.float32) * 0.45
    k = A["pocket"] * ease_out(prog(t, 0.4, 1.2))
    img = img * (1 - k) + soft * k
    img = img * A["vig"] + A["grain"][int(t * 15) % 3]
    f = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).convert("RGBA")
    for (x, y, r, ph0, dr) in A["bokeh"]:
        put(f, A["bk"][r], x + dr * math.sin(t * 0.35 + ph0) - r - (z - 1.05) * 300, y - dr * t * 0.6 % H - r, 0.10 + 0.08 * (0.5 + 0.5 * math.sin(t * 1.4 + ph0)))
    for (x, y, spd, ph0, al, kk) in A["flakes"]:
        put(f, A["flake"][kk], (x + 20 * math.sin(t * 0.6 + ph0)) % W, (y + spd * t) % (H + 80) - 40, al)
    return f


def soft(f, y0, y1, k, a):
    """Feathered dark band (no hard edges, no box)."""
    q = (y1 - y0) * 0.3
    wash(f, y0, y0 + q, NIGHT, 0.0, k * a)
    wash(f, y0 + q, y1 - q, NIGHT, k * a, k * a)
    wash(f, y1 - q, y1, NIGHT, k * a, 0.0)


def fade(t, s, e, fi=0.5, fo=0.45):
    return ease_out(prog(t, s, fi)) * (1 - ease_in_out(prog(t, e - fo, fo)))


def time_reveal(f, A, key, t, t0, a, y):
    tx, sx = A[key], A["pm"]
    total = tx.adv + 16 + sx.adv
    x = W / 2 - total / 2
    p = prog(t, t0, 0.8)
    if p <= 0:
        return
    sharp_in(f, tx, x, y, p, a, scale_from=1.12, blur=18)
    if t > t0 + 0.8:
        put_shine(f, tx, x, y, a, prog(t, t0 + 0.8, 1.3))
    q = ease_out(prog(t, t0 + 0.45, 0.5))
    put(f, sx.img, x + tx.adv + 16 - sx.pad + 20 * (1 - q), y - sx.asc, a * q)
    line(f, W / 2, y + 52, 480 * ease_in_out(prog(t, t0 + 0.6, 0.8)), GOLD_LINE, a * 0.85, thick=2)


def frame_at(t, A):
    f = background(A, t)
    cx = W / 2
    if t < HOOK[1] + 0.05:
        a = fade(t, 0.2, HOOK[1], 0.6, 0.45)
        soft(f, 760, 1100, 0.45, a)
        letters(f, A["h1"], cx - A["h1"].adv / 2, 880, 0.4, t, a, step=0.035)
        wipe(f, A["h2"], cx - A["h2"].adv / 2, 1020, prog(t, 1.3, 1.1), a)
    for k, (d, dt, row, s0, e0) in enumerate(DAYS):
        if s0 <= t < e0 + 0.05:
            a = fade(t, s0, e0)
            soft(f, 360, 1480, 0.42, a)
            lab, date, times = A["days"][k]
            letters(f, lab, cx - lab.adv / 2, 470, s0 + 0.15, t, a, step=0.04)
            [wipe, rise, wipe][k](f, date, cx - date.adv / 2, 590, prog(t, s0 + 0.4, 0.8), a) if k != 1 else slide(f, date, cx - date.adv / 2, 590, prog(t, s0 + 0.4, 0.8), a, dx=90)
            line(f, cx, 640, 420 * ease_in_out(prog(t, s0 + 0.8, 0.8)), GOLD_LINE, a * 0.85, thick=2)
            n = len(times)
            gap = 150 if n <= 3 else 128
            y0 = 820 if n <= 3 else 790
            for q, (hm, ap) in enumerate(times):
                tq = s0 + 1.2 + 0.75 * q
                y = y0 + gap * q
                total = hm.adv + 14 + ap.adv
                x = cx - total / 2
                p = prog(t, tq, 0.7)
                if p > 0:
                    sharp_in(f, hm, x, y, p, a, scale_from=1.12, blur=14)
                    if t > tq + 0.7:
                        put_shine(f, hm, x, y, a, prog(t, tq + 0.7, 1.1))
                    qq = ease_out(prog(t, tq + 0.35, 0.4))
                    put(f, ap.img, x + hm.adv + 14 - ap.pad + 16 * (1 - qq), y - ap.asc, a * qq)
    if SVC[0] <= t < SVC[1] + 0.05:
        a = fade(t, *SVC)
        soft(f, 780, 1180, 0.45, a)
        sw = SVC[0] + 2.4
        for k, (l1, l2) in enumerate(A["svc"]):
            b0 = SVC[0] + 0.2 if k == 0 else sw
            ak = a * ease_out(prog(t, b0, 0.4)) * ((1 - ease_in_out(prog(t, sw - 0.35, 0.35))) if k == 0 else 1.0)
            if ak <= 0.003:
                continue
            sharp_in(f, l1, cx - l1.adv / 2, 880, prog(t, b0, 0.6), ak, blur=10)
            sharp_in(f, l2, cx - l2.adv / 2, 980, prog(t, b0 + 0.4, 0.6), ak, blur=10)
        wipe(f, A["choose"], cx - A["choose"].adv / 2, 1130, prog(t, SVC[0] + 0.8, 1.0), a)
    if t >= END[0]:
        a = ease_out(prog(t, END[0], 0.7))
        soft(f, 160, 1760, 0.62, a)
        lg, gw = A["logo"], A["logo_g"]
        pl = ease_out(prog(t, END[0] + 0.2, 0.8))
        put(f, gw, cx - gw.width / 2, 300 + lg.height / 2 - gw.height / 2, a * pl * 0.95)
        put(f, lg, cx - lg.width / 2, 300 + 10 * (1 - pl), a * pl)
        yk = 300 + lg.height + 90
        for k, (lab, tms) in enumerate(A["rows"]):
            p = ease_out(prog(t, END[0] + 0.5 + 0.3 * k, 0.6))
            put_c(f, lab, yk, a * p, dy=10 * (1 - p))
            for q, tm in enumerate(tms):
                sharp_in(f, tm, cx - tm.adv / 2, yk + 62 + 56 * q, prog(t, END[0] + 0.65 + 0.3 * k, 0.6), a, blur=8)
            yk += 62 + 56 * len(tms) + 40
        yz = yk + 10
        p = prog(t, END[0] + 1.7, 0.9)
        if p > 0:
            put_shine(f, A["hny"], cx - A["hny"].adv / 2, yz + 20, a * ease_out(p), prog(t, END[0] + 2.3, 1.2))
        sharp_in(f, A["zr"], cx - A["zr"].adv / 2, yz + 135, prog(t, END[0] + 2.0, 0.7), a, blur=8)
        p = ease_out(prog(t, END[0] + 2.4, 0.6))
        put_c(f, A["addr"], yz + 195, a * p, dy=10 * (1 - p))
        letters(f, A["dm"], cx - A["dm"].adv / 2, yz + 275, END[0] + 2.7, t, a, step=0.025)
    bi = 1 - ease_out(prog(t, 0.0, 1.0))
    bo = ease_in_out(prog(t, DURATION - 1.4, 1.4))
    b = max(bi, bo)
    if b > 0.01:
        f = f.filter(ImageFilter.GaussianBlur(24 * b))
        if bo > 0.01:
            f.alpha_composite(Image.new("RGBA", (W, H), (40, 30, 20, int(70 * bo))))
    return np.asarray(f.convert("RGB"))


_A = None


def _init():
    global _A
    _A = build()


def _render(i):
    return frame_at(i / FPS, _A).tobytes()


def synth_audio(path, sr=48000):
    n = int(DURATION * sr)
    t = np.arange(n) / sr
    rng = np.random.default_rng(1217)
    out = np.zeros(n)

    def add(at_, sig, g=1.0):
        i = int(at_ * sr)
        if i >= n:
            return
        if i < 0:
            sig, i = sig[-i:], 0
        k = min(len(sig), n - i)
        out[i:i + k] += g * sig[:k]
    BPM = 108
    BEAT = 60 / BPM
    BAR = 4 * BEAT
    hz = lambda m_: 440.0 * 2 ** ((m_ - 69) / 12)   # noqa: E731
    # A major: Amaj9 · F#m7 · Dmaj7 · E6
    CH = [(45, [57, 61, 64, 68]), (42, [57, 61, 64, 66]), (50, [57, 62, 66, 69]), (52, [56, 59, 61, 64])]
    MEL = [85, 88, 85, 83, 81, 83, 85, 80, 81, 85, 88, 90, 88, 85, 83, 81]

    def celesta(f0):
        L = int(1.4 * sr)
        tt = np.arange(L) / sr
        return (np.sin(2 * np.pi * f0 * tt) + 0.4 * np.sin(2 * np.pi * f0 * 3.0 * tt) * np.exp(-tt * 8)) * np.exp(-tt * 3.6) * np.clip(tt / 0.002, 0, 1)

    def glass(f0, L):
        tt = np.arange(L) / sr
        return (np.sin(2 * np.pi * f0 * tt) + 0.3 * np.sin(2 * np.pi * f0 * 2 * tt)) * (1 + 0.15 * np.sin(2 * np.pi * 4 * tt))

    def clap():
        L = int(0.16 * sr)
        x = rng.normal(0, 1, L)
        tt = np.arange(L) / sr
        env = np.exp(-tt * 30) + 0.6 * np.exp(-np.abs(tt - 0.012) * 300)
        X = np.fft.rfft(x * env)
        fr = np.fft.rfftfreq(L, 1 / sr)
        X *= np.exp(-((fr - 1700) / 1200) ** 2)
        return np.fft.irfft(X, L)

    nb = int(DURATION / BAR) + 1
    for b in range(nb):
        root, voi = CH[b % 4]
        t0 = b * BAR
        L = int((BAR + 0.8) * sr)
        tt = np.arange(L) / sr
        env = np.clip(tt / 0.7, 0, 1) * np.clip((BAR + 0.8 - tt) / 0.7, 0, 1)
        for nn in voi[1:3]:
            add(t0, 0.012 * env * glass(hz(nn + 12), L))
        for j in (0, 1.5, 2, 3.5):
            add(t0 + j * BEAT, 0.12 * ks(hz(root + (12 if j in (1.5, 3.5) else 0)), 0.6, sr, bright=0.6, decay=0.985, seed=b * 4 + int(j * 2)))
        for j in range(8):
            if j in (0, 1, 3, 4, 6):
                add(t0 + j * BEAT / 2, 0.06 * celesta(hz(MEL[(b * 8 + j) % len(MEL)])))
        if t0 >= 1.5:
            for j in (1, 3):
                add(t0 + j * BEAT, 0.07 * clap())
    for d_, dt_, row_, s0_, e0_ in DAYS:
        for q in range(len(row_)):
            add(s0_ + 1.2 + 0.75 * q, 0.06 * celesta(hz(93 + (q % 3) * 2)))
    st = np.stack([out, np.roll(out, int(0.010 * sr))], 1)
    st *= (np.clip((DURATION - t) / 1.6, 0, 1) * np.clip(t / 0.4, 0, 1))[:, None]
    st = st / np.max(np.abs(st)) * 10 ** (-1.5 / 20)
    with wave.open(path, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes((st * 32767).astype(np.int16).tobytes())


def main(mode):
    os.makedirs(os.path.join(OUT_DIR, "qc"), exist_ok=True)
    if mode == "stills":
        A = build()
        ts = [float(x) for x in sys.argv[2:]] or [2.6, 7.6, 14.0, 20.6, 22.0, 31.0]
        for s in ts:
            Image.fromarray(frame_at(s, A)).save(os.path.join(OUT_DIR, "qc", f"d29-{s:05.2f}s.png"))
        return
    tmp = os.path.join(OUT_DIR, f".{NAME}.render.mp4")
    wav = os.path.join(OUT_DIR, f".{NAME}.wav")
    synth_audio(wav)
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-i", wav, "-af", "loudnorm=I=-14:TP=-1.5:LRA=9", "-ar", "48000", "-c:v", "libx264", "-preset", "slow", "-crf", "21",
           "-profile:v", "high", "-level", "4.1", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest",
           "-movflags", "+faststart", tmp]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    with Pool(4, initializer=_init) as pool:
        for buf in pool.imap(_render, range(int(DURATION * FPS)), chunksize=4):
            proc.stdin.write(buf)
    proc.stdin.close()
    proc.wait()
    os.remove(wav)
    os.replace(tmp, os.path.join(OUT_DIR, f"{NAME}.mp4"))
    A = build()
    Image.fromarray(frame_at(31.0, A)).save(os.path.join(OUT_DIR, f"{NAME}-story.jpg"), quality=94)
    print(NAME, DURATION)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "video")
