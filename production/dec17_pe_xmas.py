"""THE PURE ESCAPE — Available Appointments, Thu Dec 17 & Sat Dec 19, 2026 ("Twinkling Pine").
Thursday, December 17: 4:00 p.m. · Saturday, December 19: 12:00 p.m. (60 or 90 min each; weekdays verified)
Services (owner's list): Ultimate Escape Package · Spanish Massage · Facial Massage + Facial Reflexology ·
Foot & Hand Reflexology. Zarina, RCRT · 698 Corydon Ave, Winnipeg · DM to book · Merry Christmas.

Background: the owner's pine-and-fairy-lights photo, made alive in code: every light twinkles on its own
phase (bright-spot mask × slow per-light noise), bloom breathes, branches sway (masked warp), foreground
bokeh drifts with parallax, a slow camera push / pan, light snow. Push-in on each time reveal.
Type (new): Cinzel + Jost + Alex Brush. Logo: official PE file on a soft edgeless light glow (§38).
Music (§46, new): E-flat major, 100 BPM, nylon-like Karplus strums, low string pad, sleigh-bell shaker,
bell-tree swells on the time reveals.

  python3 production/dec17_pe_xmas.py stills [t ...] | video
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
BG = os.path.join(ROOT, "brand", "photos", "pe-dec17", "tree-lights.jpg")
LOGO = os.path.join(ROOT, "brand", "locations", "the-pure-escape-logo.png")
OUT_DIR = base.OUT_DIR
NAME = "2026-12-17-pe-thu-sat-available-appointments"
W, H, FPS = 1080, 1920, 30
DURATION = 26.0
IVORY = (252, 246, 234)
NIGHT = (4, 4, 4)
GOLD_LINE = (226, 190, 128)
base.GOLDS["xmas"] = ((255, 236, 198), (230, 186, 120), (164, 116, 58))

HOOK = (0.0, 3.8)
THU = (3.6, 9.4)
SAT = (9.2, 15.0)
SVC = (14.8, 20.4)
END = (20.2, DURATION)
T_THU, T_SAT = 5.6, 11.2


def cz(size, wght=500):
    f = ImageFont.truetype(os.path.join(FONTS, "Cinzel[wght].ttf"), size)
    f.set_variation_by_axes([wght])
    return f


def jo(size, wght=500):
    f = ImageFont.truetype(os.path.join(FONTS, "Jost[wght].ttf"), size)
    f.set_variation_by_axes([wght])
    return f


def ab(size):
    return ImageFont.truetype(os.path.join(FONTS, "AlexBrush-Regular.ttf"), size)


def T(txt, fnt, fill, tracking=0):
    return Text(txt, fnt, fill, tracking=tracking, shadow=NIGHT)


KEYS = [(0.0, 1.06, 0.52, 0.50), (HOOK[1], 1.10, 0.55, 0.46), (T_THU, 1.17, 0.57, 0.44), (THU[1], 1.09, 0.52, 0.52),
        (T_SAT, 1.16, 0.56, 0.56), (SAT[1], 1.08, 0.50, 0.50), (SVC[1], 1.12, 0.54, 0.48), (DURATION, 1.05, 0.52, 0.50)]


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
    lights = np.clip((lum - 150) / 80, 0, 1)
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
    A["pocket"] = (0.55 * np.exp(-((yy - 1000) / 640) ** 4) * np.exp(-((xx - W / 2) / 560) ** 4))[..., None]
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

    A["few"] = T("ONLY A FEW SPOTS", cz(76, 700), IVORY, tracking=8)
    A["week"] = T("left this week", ab(130), "xmas")
    A["thu"] = T("THURSDAY", jo(50, 600), IVORY, tracking=22)
    A["dec17"] = T("December 17", cz(92, 600), IVORY)
    A["sat"] = T("SATURDAY", jo(50, 600), IVORY, tracking=22)
    A["dec19"] = T("December 19", cz(92, 600), IVORY)
    A["t4"] = T("4:00", jo(240, 300), "xmas")
    A["t12"] = T("12:00", jo(240, 300), "xmas")
    A["pm"] = T("p.m.", jo(64, 600), IVORY, tracking=3)
    A["mins"] = T("60 OR 90 MINUTES", jo(36, 600), IVORY, tracking=10)
    A["svc"] = [(T("Ultimate Escape Package", cz(62, 600), IVORY), T("Spanish Massage", cz(62, 600), IVORY)),
                (T("Facial Massage + Facial Reflexology", cz(46, 600), IVORY), T("Foot & Hand Reflexology", cz(62, 600), IVORY))]
    A["choose"] = T("choose your escape", ab(110), "xmas")
    A["s_thu"] = T("THU · DEC 17  ·  4:00 p.m.", jo(46, 600), IVORY, tracking=3)
    A["s_sat"] = T("SAT · DEC 19  ·  12:00 p.m.", jo(46, 600), IVORY, tracking=3)
    A["s_min"] = T("60 or 90 minutes", ab(84), "xmas")
    A["zr"] = T("Zarina, RCRT", cz(70, 600), IVORY)
    A["ther"] = T("YOUR REFLEXOLOGY THERAPIST", jo(28, 600), IVORY, tracking=8)
    A["merry"] = T("Merry Christmas", ab(130), "xmas")
    A["addr"] = T("698 Corydon Ave  ·  Winnipeg", jo(34, 500), IVORY, tracking=3)
    A["dm"] = T("SEND US A DM TO BOOK", jo(40, 700), IVORY, tracking=10)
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
        letters(f, A["few"], cx - A["few"].adv / 2, 860, 0.4, t, a, step=0.04)
        p = prog(t, 1.4, 1.0)
        if p > 0:
            put_shine(f, A["week"], cx - A["week"].adv / 2, 1020 + 10 * (1 - ease_out(p)), a * ease_out(p), prog(t, 2.0, 1.3))
    for (s, e), dk, dd, tk, tt in ((THU, "thu", "dec17", "t4", T_THU), (SAT, "sat", "dec19", "t12", T_SAT)):
        if s <= t < e + 0.05:
            a = fade(t, s, e)
            letters(f, A[dk], cx - A[dk].adv / 2, 600, s + 0.15, t, a, step=0.045)
            if dk == "thu":
                wipe(f, A[dd], cx - A[dd].adv / 2, 730, prog(t, s + 0.5, 0.9), a)
            else:
                slide(f, A[dd], cx - A[dd].adv / 2, 730, prog(t, s + 0.5, 0.8), a, dx=90)
            time_reveal(f, A, tk, t, tt, a, 1080)
            rise(f, A["mins"], cx - A["mins"].adv / 2, 1230, prog(t, tt + 1.0, 0.6), a)
    if SVC[0] <= t < SVC[1] + 0.05:
        a = fade(t, *SVC)
        sw = SVC[0] + 2.7
        for k, (l1, l2) in enumerate(A["svc"]):
            b0 = SVC[0] + 0.2 if k == 0 else sw
            ak = a * ease_out(prog(t, b0, 0.4)) * ((1 - ease_in_out(prog(t, sw - 0.35, 0.35))) if k == 0 else 1.0)
            if ak <= 0.003:
                continue
            sharp_in(f, l1, cx - l1.adv / 2, 880, prog(t, b0, 0.6), ak, blur=10)
            sharp_in(f, l2, cx - l2.adv / 2, 990, prog(t, b0 + 0.4, 0.6), ak, blur=10)
        wipe(f, A["choose"], cx - A["choose"].adv / 2, 1150, prog(t, SVC[0] + 0.8, 1.0), a)
    if t >= END[0]:
        a = ease_out(prog(t, END[0], 0.7))
        wash(f, 250, 1600, NIGHT, 0.3 * a, 0.3 * a)
        p = prog(t, END[0] + 0.1, 0.9)
        if p > 0:
            put_shine(f, A["merry"], cx - A["merry"].adv / 2, 380, a * ease_out(p), prog(t, END[0] + 0.8, 1.3))
        lg, gw = A["logo"], A["logo_g"]
        pl = ease_out(prog(t, END[0] + 0.4, 0.8))
        put(f, gw, cx - gw.width / 2, 450 + lg.height / 2 - gw.height / 2, a * pl * 0.95)
        put(f, lg, cx - lg.width / 2, 450 + 10 * (1 - pl), a * pl)
        y0 = 450 + lg.height + 110
        sharp_in(f, A["s_thu"], cx - A["s_thu"].adv / 2, y0, prog(t, END[0] + 0.8, 0.6), a, blur=8)
        sharp_in(f, A["s_sat"], cx - A["s_sat"].adv / 2, y0 + 80, prog(t, END[0] + 1.1, 0.6), a, blur=8)
        wipe(f, A["s_min"], cx - A["s_min"].adv / 2, y0 + 170, prog(t, END[0] + 1.4, 0.8), a)
        line(f, cx, y0 + 215, 400 * ease_in_out(prog(t, END[0] + 1.6, 0.7)), GOLD_LINE, a * 0.85, thick=2)
        sharp_in(f, A["zr"], cx - A["zr"].adv / 2, y0 + 315, prog(t, END[0] + 1.9, 0.7), a, blur=8)
        letters(f, A["ther"], cx - A["ther"].adv / 2, y0 + 370, END[0] + 2.2, t, a, step=0.015)
        p = ease_out(prog(t, END[0] + 2.6, 0.6))
        put_c(f, A["addr"], y0 + 445, a * p, dy=10 * (1 - p))
        letters(f, A["dm"], cx - A["dm"].adv / 2, y0 + 530, END[0] + 2.9, t, a, step=0.025)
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
    BPM = 100
    BEAT = 60 / BPM
    BAR = 4 * BEAT
    hz = lambda m_: 440.0 * 2 ** ((m_ - 69) / 12)   # noqa: E731
    # E-flat major: E♭maj7 · Cm7 · A♭maj7 · B♭sus
    CH = [(39, [51, 55, 58, 62, 67]), (36, [51, 55, 58, 60, 67]), (44, [51, 56, 60, 63, 67]), (46, [53, 58, 63, 65, 70])]

    def strings(f0, L):
        tt = np.arange(L) / sr
        vib = 1 + 0.003 * np.sin(2 * np.pi * 5.0 * tt)
        ph = 2 * np.pi * f0 * np.cumsum(vib) / sr
        return sum(np.sin(k * ph) * (0.7 ** k) for k in range(1, 7))

    def sleigh():
        L = int(0.14 * sr)
        x = rng.normal(0, 1, L)
        X = np.fft.rfft(x)
        fr = np.fft.rfftfreq(L, 1 / sr)
        X *= np.exp(-((fr - 7500) / 2500) ** 2)
        y = np.fft.irfft(X, L)
        tt = np.arange(L) / sr
        jingle = sum(np.sin(2 * np.pi * f_ * tt) for f_ in (5400, 6600, 8100)) * 0.18
        return (y / (np.abs(y).max() + 1e-9) + jingle) * np.exp(-tt * 30)

    def belltree():
        s_ = np.zeros(int(1.8 * sr))
        for k in range(14):
            f0 = hz(96 - k)
            L = int(1.2 * sr)
            tt = np.arange(L) / sr
            b = np.sin(2 * np.pi * f0 * tt) * np.exp(-tt * 4)
            i = int(k * 0.035 * sr)
            s_[i:i + L] += b[:len(s_) - i]
        return s_

    nb = int(DURATION / BAR) + 1
    for b in range(nb):
        root, voi = CH[b % 4]
        t0 = b * BAR
        L = int((BAR + 1.0) * sr)
        tt = np.arange(L) / sr
        env = np.clip(tt / 0.9, 0, 1) * np.clip((BAR + 1.0 - tt) / 0.9, 0, 1)
        for nn in voi[:3]:
            add(t0, 0.010 * env * strings(hz(nn), L))
        add(t0, 0.18 * ks(hz(root), 2.0, sr, bright=0.3, decay=0.994, seed=b))
        for j, beat in enumerate((0, 1, 1.5, 2, 3, 3.5)):
            for q, nn in enumerate(voi[1:]):
                add(t0 + beat * BEAT + q * 0.012, 0.035 * ks(hz(nn), 1.4, sr, bright=0.5, decay=0.996, seed=b * 40 + j * 5 + q))
        if t0 >= 1.0:
            for k in range(8):
                add(t0 + k * BEAT / 2, (0.05 if k % 2 else 0.03) * sleigh())
    for tr in (T_THU, T_SAT):
        add(tr - 0.1, 0.09 * belltree())
    for at_ in (0.4, SVC[0], END[0]):
        add(at_, 0.06 * belltree())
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
        ts = [float(x) for x in sys.argv[2:]] or [2.6, 7.6, 13.2, 16.4, 19.0, 24.5]
        for s in ts:
            Image.fromarray(frame_at(s, A)).save(os.path.join(OUT_DIR, "qc", f"d17-{s:05.2f}s.png"))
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
    Image.fromarray(frame_at(24.5, A)).save(os.path.join(OUT_DIR, f"{NAME}-story.jpg"), quality=94)
    print(NAME, DURATION)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "video")
