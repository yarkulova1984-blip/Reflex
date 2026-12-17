"""THE PURE ESCAPE — Available Appointments, Saturday, December 26, 2026 ("Candlelight & Orange").
Saturday, December 26 (weekday verified) · no times given by the owner: "Ask me in DM for available times".
Location confirmed by the owner: The Pure Escape, 698 Corydon Ave · official logo. Zarina, RCRT.
Merry Christmas + best wishes. No services listed (owner gave none for this post).

Background: owner's candles + orange + cinnamon photo made alive: each candle flame flickers on its own,
its warm halo breathes, glass and wax glints shimmer, warm embers drift up, slow camera pull / push.
Type (new): Marcellus + Outfit + Corinthia. Logo on a soft edgeless light glow (§38).
Music (§46, new): B-flat major, 72 BPM, glass-bowl tone lead, soft cello drone, brushed swirls on 2 & 4,
fireplace crackle, glass pings on the reveals.

  python3 production/dec26_pe_saturday.py stills [t ...] | video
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
BG = os.path.join(ROOT, "brand", "photos", "pe-dec26", "candles-orange.jpg")
LOGO = os.path.join(ROOT, "brand", "locations", "the-pure-escape-logo.png")
OUT_DIR = base.OUT_DIR
NAME = "2026-12-26-pe-saturday-available-appointments"
W, H, FPS = 1080, 1920, 30
DURATION = 24.0
IVORY = (252, 246, 234)
NIGHT = (4, 4, 4)
GOLD_LINE = (226, 190, 128)
base.GOLDS["xmas"] = ((255, 236, 198), (230, 186, 120), (164, 116, 58))

HOOK = (0.0, 3.6)
DAY = (3.4, 8.6)
ASK = (8.4, 13.8)
WISH = (13.6, 19.0)
END = (18.8, DURATION)
T_THU, T_SAT = 5.2, 9.4


def cz(size, wght=500):
    return ImageFont.truetype(os.path.join(FONTS, "Marcellus-Regular.ttf"), size)


def jo(size, wght=500):
    f = ImageFont.truetype(os.path.join(FONTS, "Outfit[wght].ttf"), size)
    f.set_variation_by_axes([wght])
    return f


def ab(size):
    return ImageFont.truetype(os.path.join(FONTS, "Corinthia-Regular.ttf"), size)


def T(txt, fnt, fill, tracking=0):
    return Text(txt, fnt, fill, tracking=tracking, shadow=NIGHT)


KEYS = [(0.0, 1.16, 0.55, 0.62), (HOOK[1], 1.08, 0.52, 0.58), (DAY[1], 1.14, 0.56, 0.55), (ASK[1], 1.06, 0.50, 0.52),
        (WISH[1], 1.12, 0.52, 0.50), (DURATION, 1.04, 0.50, 0.50)]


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
    lights = np.clip((lum - 175) / 60, 0, 1) * np.clip((arr[..., 0] - arr[..., 2] - 20) / 60, 0, 1)
    A["lights"] = np.asarray(Image.fromarray((lights * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(2)), np.float32)[..., None] / 255
    A["phase"] = smooth_noise(rng, lum.shape, 14)[..., None] * 6.283
    A["speed"] = (0.8 + 1.6 * smooth_noise(rng, lum.shape, 22))[..., None]
    # branches: textured, non-black area on the right — gets a gentle sway
    tex = np.asarray(Image.fromarray(np.clip(lum, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(18)), np.float32) / 255
    A["sway"] = np.clip((tex - 0.25) * 2.0, 0, 1) * 0.35
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    A["xx"], A["yy"] = xx, yy
    A["vig"] = (1 - 0.26 * np.clip(((xx - W / 2) / W) ** 2 * 2.4 + ((yy - H / 2) / H) ** 2 * 2.0, 0, 1))[..., None]
    A["grain"] = [rng.normal(0, 1.8, (H, W, 1)).astype(np.float32) for _ in range(3)]
    A["pocket"] = (0.6 * np.exp(-((yy - 760) / 520) ** 4) * np.exp(-((xx - W / 2) / 560) ** 4))[..., None]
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
        sp = Image.new("RGBA", m.size, (255, 196, 120, 0))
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

    A["hook1"] = T("Saturday after", cz(96), IVORY)
    A["hook2"] = T("Christmas?", ab(170), "xmas")
    A["sat"] = T("SATURDAY", jo(52, 600), IVORY, tracking=24)
    A["dec26"] = T("December 26", cz(120), "xmas")
    A["ask1"] = T("ASK ME IN DM", jo(70, 700), IVORY, tracking=16)
    A["ask2"] = T("for available times", ab(140), "xmas")
    A["merry"] = T("Merry Christmas", ab(170), "xmas")
    A["wish1"] = T("and all my very best wishes", cz(56), IVORY)
    A["wish2"] = T("to you and your family", cz(56), IVORY)
    A["s_day"] = T("SATURDAY  ·  DECEMBER 26", jo(42, 600), IVORY, tracking=5)
    A["s_ask"] = T("ask me in DM for available times", ab(88), "xmas")
    A["zr"] = T("Zarina, RCRT", cz(76), IVORY)
    A["ther"] = T("YOUR REFLEXOLOGY THERAPIST", jo(28, 600), IVORY, tracking=8)
    A["addr"] = T("698 Corydon Ave  ·  Winnipeg", jo(34, 500), IVORY, tracking=3)
    A["dm"] = T("SEND US A DM", jo(44, 700), IVORY, tracking=14)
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
    tw = 0.6 * np.sin(t * 7.0 * sp + ph) + 0.4 * np.sin(t * 13.0 * sp + 2 * ph)
    img = img + L * (tw * 55 + 15) * np.array([1.0, 0.78, 0.45], np.float32)
    # breathing bloom
    bloom = Image.fromarray(np.clip(L[..., 0] * 255 * (0.8 + 0.2 * np.sin(t * 5.3) * np.sin(t * 2.1)), 0, 255).astype(np.uint8)).resize((W // 6, H // 6)).filter(ImageFilter.GaussianBlur(5)).resize((W, H), Image.BILINEAR)
    img = img + (np.asarray(bloom, np.float32)[..., None] / 255) * np.array([120, 70, 25], np.float32)
    # focus pocket behind the text
    soft = np.asarray(Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).resize((W // 8, H // 8)).filter(ImageFilter.GaussianBlur(3)).resize((W, H), Image.BILINEAR), np.float32) * 0.45
    k = A["pocket"] * ease_out(prog(t, 0.4, 1.2))
    img = img * (1 - k) + soft * k
    img = img * A["vig"] + A["grain"][int(t * 15) % 3]
    f = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).convert("RGBA")
    for (x, y, r, ph0, dr) in A["bokeh"]:
        put(f, A["bk"][r], x + dr * math.sin(t * 0.35 + ph0) - r - (z - 1.05) * 300, y - dr * t * 0.6 % H - r, 0.10 + 0.08 * (0.5 + 0.5 * math.sin(t * 1.4 + ph0)))
    for (x, y, spd, ph0, al, kk) in A["flakes"]:
        put(f, A["flake"][kk], (x + 18 * math.sin(t * 0.8 + ph0)) % W, (y - spd * 0.5 * t) % (H + 80) - 40, al * (0.5 + 0.5 * math.sin(t * 2 + ph0)))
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
        sharp_in(f, A["hook1"], cx - A["hook1"].adv / 2, 620, prog(t, 0.3, 0.8), a, scale_from=1.06, blur=12)
        p = prog(t, 1.2, 1.0)
        if p > 0:
            put_shine(f, A["hook2"], cx - A["hook2"].adv / 2, 790 + 10 * (1 - ease_out(p)), a * ease_out(p), prog(t, 1.8, 1.2))
    if DAY[0] <= t < DAY[1] + 0.05:
        a = fade(t, *DAY)
        letters(f, A["sat"], cx - A["sat"].adv / 2, 560, DAY[0] + 0.15, t, a, step=0.05)
        p = prog(t, T_THU, 0.8)
        if p > 0:
            sharp_in(f, A["dec26"], cx - A["dec26"].adv / 2, 720, p, a, scale_from=1.12, blur=16)
            if t > T_THU + 0.8:
                put_shine(f, A["dec26"], cx - A["dec26"].adv / 2, 720, a, prog(t, T_THU + 0.8, 1.3))
        line(f, cx, 770, 460 * ease_in_out(prog(t, T_THU + 0.6, 0.8)), GOLD_LINE, a * 0.85, thick=2)
    if ASK[0] <= t < ASK[1] + 0.05:
        a = fade(t, *ASK)
        slide(f, A["ask1"], cx - A["ask1"].adv / 2, 620, prog(t, ASK[0] + 0.2, 0.6), a, dx=-90)
        wipe(f, A["ask2"], cx - A["ask2"].adv / 2, 780, prog(t, T_SAT, 1.1), a)
    if WISH[0] <= t < WISH[1] + 0.05:
        a = fade(t, *WISH)
        p = prog(t, WISH[0] + 0.2, 1.0)
        if p > 0:
            put_shine(f, A["merry"], cx - A["merry"].adv / 2, 640 + 10 * (1 - ease_out(p)), a * ease_out(p), prog(t, WISH[0] + 1.0, 1.4))
        rise(f, A["wish1"], cx - A["wish1"].adv / 2, 760, prog(t, WISH[0] + 1.3, 0.7), a)
        rise(f, A["wish2"], cx - A["wish2"].adv / 2, 835, prog(t, WISH[0] + 1.8, 0.7), a)
    if t >= END[0]:
        a = ease_out(prog(t, END[0], 0.7))
        wash(f, 250, 1600, NIGHT, 0.32 * a, 0.32 * a)
        lg, gw = A["logo"], A["logo_g"]
        pl = ease_out(prog(t, END[0] + 0.2, 0.8))
        put(f, gw, cx - gw.width / 2, 330 + lg.height / 2 - gw.height / 2, a * pl * 0.95)
        put(f, lg, cx - lg.width / 2, 330 + 10 * (1 - pl), a * pl)
        y0 = 330 + lg.height + 120
        sharp_in(f, A["s_day"], cx - A["s_day"].adv / 2, y0, prog(t, END[0] + 0.6, 0.6), a, blur=8)
        wipe(f, A["s_ask"], cx - A["s_ask"].adv / 2, y0 + 100, prog(t, END[0] + 0.9, 0.9), a)
        line(f, cx, y0 + 145, 400 * ease_in_out(prog(t, END[0] + 1.3, 0.7)), GOLD_LINE, a * 0.85, thick=2)
        sharp_in(f, A["zr"], cx - A["zr"].adv / 2, y0 + 250, prog(t, END[0] + 1.6, 0.7), a, blur=8)
        letters(f, A["ther"], cx - A["ther"].adv / 2, y0 + 310, END[0] + 1.9, t, a, step=0.015)
        p = ease_out(prog(t, END[0] + 2.3, 0.6))
        put_c(f, A["addr"], y0 + 390, a * p, dy=10 * (1 - p))
        letters(f, A["dm"], cx - A["dm"].adv / 2, y0 + 480, END[0] + 2.6, t, a, step=0.03)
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
    BPM = 72
    BEAT = 60 / BPM
    BAR = 4 * BEAT
    hz = lambda m_: 440.0 * 2 ** ((m_ - 69) / 12)   # noqa: E731
    # B-flat major: B♭maj9 · Gm7 · E♭maj7 · Fsus
    CH = [(46, [62, 65, 69, 72]), (43, [62, 65, 67, 70]), (39, [62, 63, 67, 70]), (41, [60, 65, 70, 72])]
    MEL = [77, 74, 72, 74, 77, 81, 79, 77, 74, 72, 70, 72]

    def bowl(f0, dur=3.0):
        L = int(dur * sr)
        tt = np.arange(L) / sr
        beat = 1 + 0.25 * np.sin(2 * np.pi * 3.1 * tt)
        sig = np.sin(2 * np.pi * f0 * tt) + 0.35 * np.sin(2 * np.pi * f0 * 2.71 * tt) * np.exp(-tt * 1.5) + 0.15 * np.sin(2 * np.pi * f0 * 5.2 * tt) * np.exp(-tt * 3)
        return sig * beat * np.exp(-tt * 1.1) * np.clip(tt / 0.01, 0, 1)

    def cello(f0, L):
        tt = np.arange(L) / sr
        vib = 1 + 0.003 * np.sin(2 * np.pi * 4.8 * tt)
        ph = 2 * np.pi * f0 * np.cumsum(vib) / sr
        return sum(np.sin(k * ph) * (0.72 ** k) for k in range(1, 8))

    def swirl(L=0.45):
        Ln = int(L * sr)
        x = rng.normal(0, 1, Ln)
        X = np.fft.rfft(x)
        fr = np.fft.rfftfreq(Ln, 1 / sr)
        X *= np.exp(-((fr - 4800) / 2400) ** 2)
        y = np.fft.irfft(X, Ln)
        return y / (np.abs(y).max() + 1e-9) * np.sin(np.pi * np.arange(Ln) / Ln) ** 2

    def ping(f0):
        L = int(1.6 * sr)
        tt = np.arange(L) / sr
        return (np.sin(2 * np.pi * f0 * tt) + 0.3 * np.sin(2 * np.pi * f0 * 3.2 * tt) * np.exp(-tt * 6)) * np.exp(-tt * 3) * np.clip(tt / 0.001, 0, 1)

    nb = int(DURATION / BAR) + 1
    for b in range(nb):
        root, voi = CH[b % 4]
        t0 = b * BAR
        L = int((BAR + 1.2) * sr)
        tt = np.arange(L) / sr
        env = np.clip(tt / 1.0, 0, 1) * np.clip((BAR + 1.2 - tt) / 1.0, 0, 1)
        add(t0, 0.05 * env * cello(hz(root + 12), L))
        for nn in voi[1:3]:
            add(t0, 0.010 * env * cello(hz(nn), L))
        for j in (0, 1, 2.5, 3):
            add(t0 + j * BEAT, 0.06 * bowl(hz(MEL[(b * 4 + int(j)) % len(MEL)])))
        if t0 >= 1.0:
            for j in (1, 3):
                add(t0 + j * BEAT - 0.12, 0.03 * swirl())
    crack = np.zeros(n)
    idx = rng.integers(0, n, int(DURATION * 18))
    crack[idx] = rng.normal(0, 0.5, len(idx))
    crack = np.convolve(crack, np.exp(-np.arange(90) / 12), mode="same") * 0.03
    out += crack
    for at_ in (0.3, T_THU, T_SAT, WISH[0] + 0.2, END[0]):
        add(at_, 0.10 * ping(hz(86)) + 0.06 * ping(hz(93)))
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
        ts = [float(x) for x in sys.argv[2:]] or [2.4, 7.0, 11.5, 16.5, 22.8]
        for s in ts:
            Image.fromarray(frame_at(s, A)).save(os.path.join(OUT_DIR, "qc", f"d26-{s:05.2f}s.png"))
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
    Image.fromarray(frame_at(22.8, A)).save(os.path.join(OUT_DIR, f"{NAME}-story.jpg"), quality=94)
    print(NAME, DURATION)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "video")
