"""THE PURE ESCAPE — Available appointments: Saturday, January 2, 2027 · 9:00 a.m. · 12:30 p.m. · 1:45 p.m.
Weekday verified (Jan 2, 2027 = Saturday). Times exactly as the owner's note (format unified per §25).
No services given by the owner -> none shown. Official PE logo on a soft edgeless light glow (black line art on dark, §38).
Background: owner's "Little Italy · Corydon Ave" New Year poster (its own text kept; never animated over),
fitted 9:16 over its blurred copy; living: street lights and fireworks twinkle, snowfall, push-in; then a warm
bokeh of the same street for the hero time reveals.
Type (new): Bellefair + Oswald + EB Garamond Italic. Music (§46, new): F major, 104 BPM, "Little Italy":
mandolin-like tremolo lead, accordion-like reed pad, tambourine, distant fireworks pops, strummed chord on each reveal.

  python3 production/jan2_pe_little_italy.py stills [t ...] | video
"""
import math, os, subprocess, sys, wave
from multiprocessing import Pool
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFilter, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import oct16_amt_thanksgiving as base  # noqa: E402
from doctor_story_reel import put_shine  # noqa: E402
from oct16_amt_thanksgiving import Text, ease_in_out, ease_out, letters, line, prog, put, rise, sharp_in, wash, wipe  # noqa: E402
from oct15_pe_thu_sat import ks  # noqa: E402

ROOT = base.ROOT
POSTER = os.path.join(ROOT, "brand", "photos", "pe-jan2", "little-italy-poster.png")
LOGO = os.path.join(ROOT, "brand", "locations", "the-pure-escape-logo.png")
OUT_DIR = base.OUT_DIR
NAME = "2027-01-02-pe-little-italy"
W, H, FPS = 1080, 1920, 30
DUR = 25.0
IV, NIGHT, GL = (252, 246, 236), (8, 6, 4), (226, 190, 128)
base.GOLDS["ital"] = ((255, 238, 200), (232, 190, 118), (160, 112, 46))
S_POST = (0.0, 7.2)
S_TIME = (6.8, 17.6)
S_END = (17.2, DUR)
T_HOOK = 2.4
T_DATE = 7.4
T_TIMES = [9.2, 11.4, 13.6]
T_SUM = 15.4
T_END = 17.8
TIMES = [("9:00", "a.m."), ("12:30", "p.m."), ("1:45", "p.m.")]


def bf(size):
    return ImageFont.truetype(os.path.join(base.FONTS, "Bellefair-Regular.ttf"), size)


def osw(size, wght=500):
    f = ImageFont.truetype(os.path.join(base.FONTS, "Oswald[wght].ttf"), size)
    f.set_variation_by_axes([wght])
    return f


def md(size, wght=500):
    f = ImageFont.truetype(os.path.join(base.FONTS, "EBGaramond-Italic[wght].ttf"), size)
    f.set_variation_by_axes([wght])
    return f


def Tx(s, f, c, tr=0):
    return Text(s, f, c, tracking=tr, shadow=NIGHT)


def fitT(s, mk, size, maxw, c, tr=0):
    return base.fit(lambda z: Tx(s, mk(z), c, tr), size, maxw)


def build():
    rng = np.random.default_rng(2)
    A = {}
    im = Image.open(POSTER).convert("RGB")
    k = W / im.width
    ph = round(im.height * k)
    p = np.asarray(im.resize((W, ph), Image.LANCZOS), np.float32)
    top = (H - ph) // 2
    bg = cv2.resize(cv2.GaussianBlur(cv2.resize(p, (W // 8, ph // 8)), (0, 0), 4), (W, H), interpolation=cv2.INTER_LINEAR) * 0.5
    m = np.ones((ph, 1, 1), np.float32)
    fe = 60
    m[:fe, 0, 0] = np.linspace(0, 1, fe)
    m[-fe:, 0, 0] = np.linspace(1, 0, fe)
    full = bg.copy()
    full[top:top + ph] = bg[top:top + ph] * (1 - m) + p * m
    A["post"] = full
    lum = full.mean(-1)
    warm = np.clip((full[..., 0] - full[..., 2] - 15) / 40, 0, 1)
    bright = np.clip((lum - 150) / 60, 0, 1)
    keep = np.ones((H, W), np.float32)
    for (x0, y0, x1, y1) in ((120, 120, 940, 610), (280, 1140, 790, 1450)):   # the poster's own lettering: never twinkle
        keep[int(top + y0 * k):int(top + y1 * k), int(x0 * k):int(x1 * k)] = 0
    keep = cv2.GaussianBlur(keep, (0, 0), 8)
    A["tw"] = (bright * warm * keep)[..., None]
    A["bloom_src"] = A["tw"]
    A["phase"] = cv2.resize(rng.uniform(0, 6.283, (H // 12, W // 12)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC)[..., None]
    # bokeh street (middle of the poster, no lettering): zoomed and defocused
    y0, y1 = int(640 * k), int(1120 * k)
    mid = p[y0:y1]
    sc = H / mid.shape[0]
    wide = cv2.resize(mid, (int(W * sc), H))
    x0 = (wide.shape[1] - W) // 2
    A["bokeh"] = cv2.GaussianBlur(wide[:, x0:x0 + W], (0, 0), 14)
    A["grain"] = [rng.normal(0, 1.6, (H, W, 1)).astype(np.float32) for _ in range(3)]
    n = 260
    A["fl"] = {"x": rng.uniform(0, W, n), "y": rng.uniform(0, H, n), "r": rng.choice([1.0, 1.5, 2.2, 3.0, 4.2], n, p=[.3, .3, .2, .13, .07]),
               "ph": rng.uniform(0, 6.28, n), "dr": rng.uniform(10, 30, n), "a": rng.uniform(0.4, 0.9, n)}
    A["fl"]["v"] = rng.uniform(40, 95, n) * (0.5 + A["fl"]["r"] / 3.5)
    lg = Image.open(LOGO).convert("RGBA")
    lg = lg.crop(lg.getchannel("A").getbbox())
    A["logo"] = lg.resize((430, round(lg.height * 430 / lg.width)), Image.LANCZOS)
    pad = 180
    g = Image.new("L", (A["logo"].width + 2 * pad, A["logo"].height + 2 * pad), 0)
    ImageDraw.Draw(g).ellipse((pad - 50, pad - 40, g.width - pad + 50, g.height - pad + 40), fill=245)
    A["glow"] = Image.new("RGBA", g.size, (252, 246, 236, 0))
    A["glow"].putalpha(g.filter(ImageFilter.GaussianBlur(52)))
    X = {}
    X["h1"] = Tx("3 OPENINGS", osw(96, 600), IV, 10)
    X["h2"] = fitT("your first Saturday of 2027", md, 76, 860, "ital")
    X["sat"] = Tx("SATURDAY", osw(56, 500), IV, 22)
    X["jan"] = Tx("January 2", bf(150), "ital")
    X["times"] = [(Tx(a, bf(230), "ital"), Tx(b, osw(56, 500), IV, 6)) for a, b in TIMES]
    X["sum"] = [Tx(f"{a} {b}", bf(92), "ital") for a, b in TIMES]
    X["e_hny"] = fitT("Happy New Year", md, 104, 860, "ital")
    X["e_day"] = Tx("SATURDAY · JANUARY 2", osw(46, 500), IV, 8)
    X["e_t"] = fitT("9:00 a.m.  ·  12:30 p.m.  ·  1:45 p.m.", bf, 64, 880, "ital")
    X["e_z"] = Tx("Zarina, RCRT", bf(76), IV)
    X["e_ad"] = fitT("The Pure Escape · 698 Corydon Ave", lambda z: osw(z, 400), 38, 860, IV, 3)
    X["e_cta"] = Tx("DM US TO CLAIM YOUR SATURDAY TIME", osw(40, 600), "ital", 5)
    A["X"] = X
    return A


def cam(img, t, s0, e0, z0, z1, cx0, cx1, cy0, cy1, extra=0.0):
    p = ease_in_out(prog(t, s0, e0 - s0))
    z = z0 + (z1 - z0) * p + extra
    cw, ch = W / z, H / z
    ox = min(max((cx0 + (cx1 - cx0) * p) * W - cw / 2, 0), W - cw)
    oy = min(max((cy0 + (cy1 - cy0) * p) * H - ch / 2, 0), H - ch)
    M = np.float32([[z, 0, -ox * z], [0, z, -oy * z]])
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


def snow(img, A, t, amt=1.0):
    fk = A["fl"]
    can = np.zeros((H // 2, W // 2), np.float32)
    ys = (fk["y"] + fk["v"] * t) % H
    xs = fk["x"] + fk["dr"] * np.sin(t * 0.8 + fk["ph"])
    for x, y, r, a in zip(xs, ys, fk["r"], fk["a"]):
        cv2.circle(can, (int(x) // 2, int(y) // 2), max(1, int(r / 2 + 0.5)), float(a), -1, cv2.LINE_AA)
    can = cv2.resize(cv2.GaussianBlur(can, (0, 0), 0.9), (W, H), interpolation=cv2.INTER_LINEAR)[..., None] * 0.75 * amt
    return img * (1 - can) + can * 245


def soft(f, y0, y1, k, a, col=NIGHT):
    q = (y1 - y0) * 0.3
    wash(f, y0, y0 + q, col, 0.0, k * a)
    wash(f, y0 + q, y1 - q, col, k * a, k * a)
    wash(f, y1 - q, y1, col, k * a, 0.0)


def fade(t, s, e, fi=0.5, fo=0.45):
    return ease_out(prog(t, s, fi)) * (1 - ease_in_out(prog(t, e - fo, fo)))


def cxp(tx):
    return W / 2 - tx.adv / 2


def to_img(img, A, t):
    return Image.fromarray(np.clip(img + A["grain"][int(t * 15) % 3], 0, 255).astype(np.uint8)).convert("RGBA")


def sc_post(t, A):
    img = A["post"].copy()
    tw = 0.5 + 0.5 * np.sin(t * 3.4 + A["phase"])
    img += A["tw"] * (tw * 85 - 25) * np.array([1.0, 0.85, 0.6], np.float32)
    img += cv2.GaussianBlur(img * A["tw"], (0, 0), 12) * (0.35 + 0.15 * math.sin(t * 1.7))
    img = cam(img, t, *S_POST, 1.0, 1.08, .5, .5, .5, .55)
    img = snow(img, A, t)
    f = to_img(img, A, t)
    X = A["X"]
    a = fade(t, T_HOOK - 0.2, S_POST[1] - 0.3, 0.4, 0.4)
    if a > 0.003:   # in the street, between the poster's own lettering
        soft(f, 900, 1270, 0.5, a)
        sharp_in(f, X["h1"], cxp(X["h1"]), 1060, prog(t, T_HOOK, 0.6), a, scale_from=1.18, blur=16)
        p = prog(t, T_HOOK + 0.6, 1.0)
        if p > 0:
            put_shine(f, X["h2"], cxp(X["h2"]), 1180, a * ease_out(p), prog(t, T_HOOK + 1.1, 1.3))
    return f


def sc_time(t, A):
    extra = 0.025 * sum(ease_out(prog(t, tt, 0.9)) for tt in T_TIMES)
    img = cam(A["bokeh"] * 0.62, t, *S_TIME, 1.02, 1.10, .45, .55, .5, .5, extra)
    img = snow(img, A, t + 7, 0.7)
    f = to_img(img, A, t)
    X = A["X"]
    a = fade(t, T_DATE - 0.2, S_TIME[1] - 0.3, 0.4, 0.4)
    if a <= 0.003:
        return f
    letters(f, X["sat"], cxp(X["sat"]), 560, T_DATE, t, a, step=0.04)
    sharp_in(f, X["jan"], cxp(X["jan"]), 720, prog(t, T_DATE + 0.4, 0.8), a, blur=14)
    line(f, W / 2, 760, 420 * ease_in_out(prog(t, T_DATE + 1.0, 0.7)), GL, a * 0.85)
    for q, tt in enumerate(T_TIMES):
        end = T_TIMES[q + 1] - 0.05 if q < 2 else T_SUM - 0.05
        b = fade(t, tt - 0.1, end, 0.35, 0.35)
        if b <= 0.003:
            continue
        big, small = X["times"][q]
        gap = 26
        x = W / 2 - (big.adv + gap + small.adv) / 2
        [lambda: rise(f, big, x, 1130, prog(t, tt, 0.6), a * b),
         lambda: sharp_in(f, big, x, 1130, prog(t, tt, 0.6), a * b, scale_from=0.86, blur=14),
         lambda: wipe(f, big, x, 1130, prog(t, tt, 0.7), a * b, soft=70)][q]()
        if t > tt + 0.5:
            put_shine(f, big, x, 1130, a * b, prog(t, tt + 0.5, 1.1))
        sharp_in(f, small, x + big.adv + gap, 1130, prog(t, tt + 0.3, 0.5), a * b, blur=6)
    b = fade(t, T_SUM - 0.1, S_TIME[1] + 1, 0.4, 0.3)
    for q, tx in enumerate(X["sum"]):
        sharp_in(f, tx, cxp(tx), 960 + q * 130, prog(t, T_SUM + q * 0.2, 0.5), a * b, blur=8)
    return f


def sc_end(t, A):
    img = cam(A["bokeh"] * 0.40, t, *S_END, 1.10, 1.16, .55, .5, .5, .5)
    img = snow(img, A, t + 14, 0.6)
    f = to_img(img, A, t)
    X = A["X"]
    a = ease_out(prog(t, T_END - 0.2, 0.5))
    lg, gw = A["logo"], A["glow"]
    pl = ease_out(prog(t, T_END, 0.9))
    yl = 300
    put(f, gw, W / 2 - gw.width / 2, yl + lg.height / 2 - gw.height / 2, a * pl * 0.95)
    put(f, lg, W / 2 - lg.width / 2, yl + 14 * (1 - pl), a * pl)
    p = prog(t, T_END + 0.5, 0.9)
    if p > 0:
        put_shine(f, X["e_hny"], cxp(X["e_hny"]), 820, a * ease_out(p), prog(t, T_END + 1.0, 1.3))
    rows = [("e_day", 960), ("e_t", 1060), ("e_z", 1215), ("e_ad", 1285)]
    for q, (key, y) in enumerate(rows):
        sharp_in(f, X[key], cxp(X[key]), y, prog(t, T_END + 0.8 + q * 0.2, 0.5), a, blur=8)
    line(f, W / 2, 1120, 320 * ease_in_out(prog(t, T_END + 1.4, 0.6)), GL, a * 0.75)
    p = prog(t, T_END + 1.9, 0.7)
    if p > 0:
        put_shine(f, X["e_cta"], cxp(X["e_cta"]), 1430, a * ease_out(p), prog(t, T_END + 2.3, 1.2))
    return f


SCENES = [(S_POST, sc_post), (S_TIME, sc_time), (S_END, sc_end)]


def frame_at(t, A):
    act = [i for i, ((s, e), _) in enumerate(SCENES) if s <= t < e] or [len(SCENES) - 1]
    if len(act) == 1:
        f = SCENES[act[0]][1](t, A)
    else:
        i, j = act[:2]
        s, e = SCENES[j][0][0], SCENES[i][0][1]
        p = ease_in_out(prog(t, s, e - s))
        a, b = SCENES[i][1](t, A), SCENES[j][1](t, A)
        if i == 0:   # zoom-through into the street lights
            za = 1 + 0.25 * p
            aa = a.resize((int(W * za), int(H * za)), Image.BILINEAR).filter(ImageFilter.GaussianBlur(10 * p))
            a = aa.crop((int((aa.width - W) / 2), int((aa.height - H) * 0.5), int((aa.width - W) / 2) + W, int((aa.height - H) * 0.5) + H))
        else:
            a = a.filter(ImageFilter.GaussianBlur(12 * p))
            b = b.filter(ImageFilter.GaussianBlur(12 * (1 - p)))
        f = Image.blend(a, b, p)
        f.alpha_composite(Image.new("RGBA", (W, H), (255, 214, 150, int(70 * math.sin(math.pi * p)))))
    bi = 1 - ease_out(prog(t, 0.0, 1.0))
    bo = ease_in_out(prog(t, DUR - 1.5, 1.5))
    b = max(bi, bo)
    if b > 0.01:
        f = f.filter(ImageFilter.GaussianBlur(22 * b))
        if bo > 0.01:
            f.alpha_composite(Image.new("RGBA", (W, H), (255, 240, 220, int(60 * bo))))
    return np.asarray(f.convert("RGB"))


_A = None


def _init():
    global _A
    _A = build()


def _render(i):
    return frame_at(i / FPS, _A).tobytes()


def synth_audio(path, sr=48000):
    n = int(DUR * sr)
    t = np.arange(n) / sr
    rng = np.random.default_rng(104)
    mus = np.zeros(n)

    def add(at_, sig, g=1.0):
        i = int(at_ * sr)
        if 0 <= i < n:
            k = min(len(sig), n - i)
            mus[i:i + k] += g * sig[:k]
    hz = lambda m: 440.0 * 2 ** ((m - 69) / 12)   # noqa: E731

    def reed(f0, d):
        L = int(d * sr)
        tt = np.arange(L) / sr
        env = np.clip(tt / 0.06, 0, 1) * np.clip((d - tt) / 0.1, 0, 1)
        s = np.zeros(L)
        for det in (-0.004, 0.0, 0.004):   # accordion: detuned reeds, odd-rich square-ish tone
            ph = 2 * np.pi * f0 * (1 + det) * tt
            s += sum(np.sin(k * ph) / k for k in (1, 3, 5, 7)) + 0.3 * np.sin(2 * ph)
        return s / 3 * env * (1 + 0.15 * np.sin(2 * np.pi * 5.5 * tt))

    def mandolin(f0, d):
        out = np.zeros(int(d * sr) + sr)
        step = 1 / 13.0
        q = 0
        while q * step < d:
            p1 = ks(f0, 0.35, sr, bright=0.85, decay=0.992, seed=q)
            p2 = ks(f0 * 1.003, 0.35, sr, bright=0.85, decay=0.992, seed=q + 50)
            L_ = min(len(p1), len(p2))
            pl = p1[:L_] + p2[:L_]
            i = int(q * step * sr)
            kk = min(len(pl), len(out) - i)
            out[i:i + kk] += pl[:kk] * (0.8 + 0.2 * (q % 2))
            q += 1
        return out

    def tamb(g):
        L = int(0.18 * sr)
        tt = np.arange(L) / sr
        nz = rng.normal(0, 1, L)
        nz = np.diff(np.concatenate([[0], nz]))
        return g * nz * np.exp(-tt * 30)

    def pop(g):
        L = int(0.6 * sr)
        tt = np.arange(L) / sr
        X = np.fft.rfft(rng.normal(0, 1, L) * np.exp(-tt * 9))
        X *= np.exp(-np.fft.rfftfreq(L, 1 / sr) / 700)
        return g * np.fft.irfft(X, L)

    BEAT = 60 / 104
    BAR = 4 * BEAT
    # F major: F · Dm · B-flat · C7
    CH = [(41, [57, 60, 65]), (38, [57, 62, 65]), (46, [58, 62, 65]), (36, [58, 60, 64])]
    MEL = [[(0, 72, 1), (1, 74, .5), (1.5, 72, .5), (2, 69, 2)], [(0, 74, 1.5), (1.5, 72, .5), (2, 69, 1), (3, 65, 1)],
           [(0, 70, 1), (1, 72, 1), (2, 74, 1), (3, 77, 1)], [(0, 76, 2), (2, 72, 2)]]
    for b in range(int(DUR / BAR) + 1):
        root, voi = CH[b % 4]
        t0 = b * BAR
        for bt in range(4):   # oom-pah: bass on 1 & 3, chord on 2 & 4
            if bt % 2 == 0:
                add(t0 + bt * BEAT, 0.07 * ks(hz(root if bt == 0 else root + 7), 0.6, sr, bright=0.4, decay=0.996, seed=b * 4 + bt))
            else:
                for nn in voi:
                    add(t0 + bt * BEAT, 0.022 * reed(hz(nn), BEAT * 0.8))
            add(t0 + bt * BEAT + BEAT / 2, tamb(0.02))
        add(t0 + 3 * BEAT + BEAT * 0.75, tamb(0.012))
        if b >= 1:
            for (bt, m, d) in MEL[b % 4]:
                add(t0 + bt * BEAT, 0.035 * mandolin(hz(m), d * BEAT))
    for _ in range(9):
        add(rng.uniform(0.2, DUR - 1), pop(0.08))
    for tt in [T_DATE] + T_TIMES + [T_END]:   # strummed chord on reveals
        for q, m in enumerate([65, 69, 72, 77]):
            add(tt + 0.03 * q, 0.04 * ks(hz(m), 1.2, sr, bright=0.8, decay=0.995, seed=200 + q))
    st = np.stack([mus, np.roll(mus, int(0.012 * sr))], 1)
    st *= (np.clip((DUR - t) / 2.0, 0, 1) * np.clip(t / 0.3, 0, 1))[:, None]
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
        for s in [float(x) for x in sys.argv[2:]] or [1.5, 4.0, 8.5, 10.0, 12.2, 16.2, 22.0]:
            Image.fromarray(frame_at(s, A)).save(os.path.join(OUT_DIR, "qc", f"li-{s:05.2f}s.png"))
        return
    tmp = os.path.join(OUT_DIR, f".{NAME}.render.mp4")
    wav = os.path.join(OUT_DIR, f".{NAME}.wav")
    synth_audio(wav)
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-i", wav, "-af", "loudnorm=I=-14:TP=-1.5:LRA=9", "-ar", "48000", "-c:v", "libx264", "-preset", "slow", "-crf", "20",
           "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", tmp]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    with Pool(4, initializer=_init) as pool:
        for buf in pool.imap(_render, range(int(DUR * FPS)), chunksize=4):
            proc.stdin.write(buf)
    proc.stdin.close()
    proc.wait()
    os.remove(wav)
    out = os.path.join(OUT_DIR, f"{NAME}.mp4")
    os.replace(tmp, out)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", out, "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "128k", "-shortest", "-movflags", "+faststart",
                    os.path.join(OUT_DIR, f"{NAME}-no-music.mp4")], check=True)
    A = build()
    Image.fromarray(frame_at(22.5, A)).save(os.path.join(OUT_DIR, f"{NAME}-story.jpg"), quality=94)
    print(NAME)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "video")
