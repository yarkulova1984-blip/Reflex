"""Instagram Story — "A little card that warmed my heart" (Dec 2026).

A client's Christmas card ("Wishing You Peace") → Zarina's thank-you to all her clients.
Footage: the owner's REAL photo of the card + 2 AI frames she made (hands holding the card, the open card).
The two AI frames with baked-in text are NOT used: the thank-you is typeset in code (§22).
Living layers: snow falling over the painted winter scene, twinkling bokeh (bright-spot mask × per-light
phase), candle-glow breathing, slow camera moves, blur dissolves, warm light leak.
Type (new): Cormorant Garamond + Tenor Sans + Mrs Saint Delafield.
Music (§46, new): F major in 6/8, 58 BPM (dotted pulse), harp-like plucked arpeggios, soft flute-like sine
lead, high chimes on reveals, gentle wind texture.

  python3 production/thank_you_card_story.py stills [t ...] | video
"""
import math, os, subprocess, sys, wave
from multiprocessing import Pool
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import oct16_amt_thanksgiving as base  # noqa: E402
from doctor_story_reel import put_shine  # noqa: E402
from oct16_amt_thanksgiving import Text, ease_in_out, ease_out, letters, line, prog, put, put_c, rise, sharp_in, wash, wipe  # noqa: E402
from oct15_pe_thu_sat import ks  # noqa: E402

ROOT = base.ROOT
FONTS = base.FONTS
D = os.path.join(ROOT, "brand", "photos", "thank-you-card")
OUT_DIR = base.OUT_DIR
NAME = "2026-12-thank-you-card-story"
W, H, FPS = 1080, 1920, 30
DURATION = 20.0
IVORY = (252, 246, 234)
NIGHT = (16, 10, 6)
GOLD_LINE = (226, 190, 128)
base.GOLDS["warm"] = ((255, 238, 206), (232, 192, 132), (170, 124, 66))

# (key, file, start, end, move u0,v0,z0,u1,v1,z1, snow, fit)
SHOTS = [
    ("real", "real-card.jpg", 0.0, 4.4, (0.42, 0.5, 1.0, 0.40, 0.5, 1.10), True, True),
    ("hold", "ai-holding.png", 4.2, 9.0, (0.5, 0.40, 1.00, 0.5, 0.40, 1.08), True, False),
    ("inside", "ai-inside.png", 8.8, 13.6, (0.45, 0.32, 1.10, 0.45, 0.42, 1.04), False, False),
    ("end", "ai-holding.png", 13.4, DURATION, (0.5, 0.45, 1.10, 0.5, 0.45, 1.16), True, False),
]
XF = 0.3


def cg(size, wght=500, italic=False):
    f = ImageFont.truetype(os.path.join(FONTS, "CormorantGaramond-Italic[wght].ttf" if italic else "CormorantGaramond[wght].ttf"), size)
    f.set_variation_by_axes([wght])
    return f


def ts(size):
    return ImageFont.truetype(os.path.join(FONTS, "TenorSans-Regular.ttf"), size)


def ms(size):
    return ImageFont.truetype(os.path.join(FONTS, "MrsSaintDelafield-Regular.ttf"), size)


def T(txt, fnt, fill, tracking=0):
    return Text(txt, fnt, fill, tracking=tracking, shadow=NIGHT)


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
    """Whole landscape card visible; a blurred, darker warm copy fills the frame (§49.5)."""
    bg = crop_move(im, (0.5, 0.5, 1.0, 0.5, 0.5, 1.0), 0).resize((W // 8, H // 8)).filter(ImageFilter.GaussianBlur(4)).resize((W, H))
    bg = Image.fromarray((np.asarray(bg, np.float32) * 0.42 + np.array([28, 14, 6], np.float32)).clip(0, 255).astype(np.uint8))
    z = 1.0 + 0.08 * ease_in_out(p)
    fw = int(W * 0.98 * z)
    fh = int(im.height * fw / im.width)
    sm = im.resize((fw, fh), Image.LANCZOS)
    m = np.ones((fh, fw), np.float32)
    r = np.clip(np.arange(fh, dtype=np.float32) / 40, 0, 1)
    c = np.clip(np.arange(fw, dtype=np.float32) / 40, 0, 1)
    m *= (r * r[::-1])[:, None] * (c * c[::-1])[None, :]
    bg.paste(sm, ((W - fw) // 2, int(H * 0.52 - fh / 2)), Image.fromarray((m * 255).astype(np.uint8)))
    return bg


def lights_mask(im):
    a = np.asarray(im, np.float32)
    lum = a.mean(-1)
    warm = np.clip((a[..., 0] - a[..., 2] - 10) / 60, 0, 1)
    return np.clip((lum - 185) / 50, 0, 1) * warm


def build():
    rng = np.random.default_rng(1218)
    A = {"img": {}}
    for key, fn, *_ in SHOTS:
        if fn not in A["img"]:
            im = Image.open(os.path.join(D, fn)).convert("RGB")
            if fn == "real-card.jpg":                      # keep the card, drop the tablecloth edges
                im = im.crop((int(im.width * 0.075), 0, int(im.width * 0.80), im.height))
            A["img"][fn] = im
    A["end_bg"] = None
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    A["vig"] = (1 - 0.24 * np.clip(((xx - W / 2) / W) ** 2 * 2.4 + ((yy - H / 2) / H) ** 2 * 2.0, 0, 1))[..., None]
    A["grain"] = [rng.normal(0, 2.0, (H, W, 1)).astype(np.float32) for _ in range(3)]
    small = rng.uniform(0, 1, (H // 20 + 2, W // 20 + 2)).astype(np.float32)
    A["phase"] = np.asarray(Image.fromarray((small * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC), np.float32)[..., None] / 255 * 6.283
    A["flake"] = {}
    for k in (3, 5, 8, 12):
        m = Image.new("L", (k * 4, k * 4), 0)
        ImageDraw.Draw(m).ellipse((k, k, 3 * k, 3 * k), fill=230)
        sp = Image.new("RGBA", m.size, (255, 255, 255, 0))
        sp.putalpha(m.filter(ImageFilter.GaussianBlur(k * 0.45 + (2 if k == 12 else 0))))
        A["flake"][k] = sp
    A["flakes"] = [(rng.uniform(0, W), rng.uniform(0, H), rng.uniform(40, 130), rng.uniform(0, 6.28), rng.uniform(0.3, 0.8), int(rng.choice([3, 5, 5, 8, 12]))) for _ in range(90)]
    m = Image.new("L", (900, 1300), 0)
    ImageDraw.Draw(m).ellipse((100, 100, 800, 1200), fill=200)
    A["leak"] = Image.new("RGBA", m.size, (255, 196, 130, 0))
    A["leak"].putalpha(m.filter(ImageFilter.GaussianBlur(160)))

    A["h1"] = T("A little card", cg(110, 600, True), IVORY)
    A["h2"] = T("that warmed my heart", ms(130), "warm")
    A["from"] = T("FROM ONE OF MY WONDERFUL CLIENTS", ts(30), IVORY, tracking=6)
    A["peace"] = T("“Wishing you peace”", cg(84, 500, True), "warm")
    A["words"] = T("and the kindest words", ms(120), "warm")
    A["t1"] = T("Thank you,", cg(110, 600), IVORY)
    A["t2"] = T("my dear clients,", cg(92, 500, True), IVORY)
    A["t3"] = T("for your kindness and thoughtfulness.", cg(52, 500), IVORY)
    A["t4"] = T("It truly means so much to me.", cg(52, 500), IVORY)
    A["love"] = T("With love, Zarina", ms(150), "warm")
    A["rcrt"] = T("ZARINA, RCRT  ·  YOUR REFLEXOLOGY THERAPIST", ts(26), IVORY, tracking=4)
    return A


def frame_img(A, i, t):
    key, fn, s, e, mv, snow, fit = SHOTS[i]
    p = min(1.0, max(0.0, (t - s + XF) / (e - s + 2 * XF)))
    im = A["img"][fn]
    if fit:
        return fit_width(im, p)
    out = crop_move(im, mv, p)
    if key == "end":
        out = out.filter(ImageFilter.GaussianBlur(14))
        out = Image.fromarray((np.asarray(out, np.float32) * 0.62).astype(np.uint8))
    return out


def background(A, t):
    act = [i for i in range(len(SHOTS)) if SHOTS[i][2] - XF <= t < SHOTS[i][3] + XF]
    if len(act) >= 2:
        i1, i2 = act[0], act[1]
        p = (t - (SHOTS[i2][2] - XF)) / (2 * XF)
        a = frame_img(A, i1, t).filter(ImageFilter.GaussianBlur(9 * p))
        b = frame_img(A, i2, t).filter(ImageFilter.GaussianBlur(9 * (1 - p)))
        img = Image.blend(a, b, ease_in_out(p))
        snow = SHOTS[i1][5] * (1 - p) + SHOTS[i2][5] * p
    else:
        img = frame_img(A, act[0], t)
        snow = 1.0 if SHOTS[act[0]][5] else 0.0
    arr = np.asarray(img, np.float32)
    L = lights_mask(img)[..., None]
    tw = 0.6 * np.sin(t * 3.0 + A["phase"]) + 0.4 * np.sin(t * 5.3 + 2 * A["phase"])
    arr = arr + L * (tw * 45 + 10) * np.array([1.0, 0.82, 0.55], np.float32)
    arr = arr * A["vig"] + A["grain"][int(t * 15) % 3]
    f = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).convert("RGBA")
    if snow > 0.02:
        for (x, y, spd, ph, al, k) in A["flakes"]:
            put(f, A["flake"][k], (x + 22 * math.sin(t * 0.6 + ph)) % W, (y + spd * t) % (H + 80) - 40, al * snow)
    for c0 in (4.0, 13.2):
        lp = prog(t, c0, 2.4)
        if 0 < lp < 1:
            put(f, A["leak"], -420 + 950 * lp, 260, 0.30 * math.sin(math.pi * lp))
    return f


def fade(t, s, e, fi=0.5, fo=0.45):
    return ease_out(prog(t, s, fi)) * (1 - ease_in_out(prog(t, e - fo, fo)))


def frame_at(t, A):
    f = background(A, t)
    cx = W / 2
    # 1 · real card — text in the warm blurred band above and below the card
    if t < 4.5:
        a = fade(t, 0.3, 4.4)
        sharp_in(f, A["h1"], cx - A["h1"].adv / 2, 470, prog(t, 0.4, 0.8), a, scale_from=1.05, blur=12)
        p = prog(t, 1.2, 1.1)
        if p > 0:
            put_shine(f, A["h2"], cx - A["h2"].adv / 2, 610 + 10 * (1 - ease_out(p)), a * ease_out(p), prog(t, 1.9, 1.3))
        letters(f, A["from"], cx - A["from"].adv / 2, 1450, 2.0, t, a, step=0.015)
    # 2 · hands holding the card — card fills the middle; text below on the table
    if 4.2 <= t < 9.05:
        a = fade(t, 4.2, 9.0)
        wash(f, 1300, H, NIGHT, 0.0, 0.55 * a)
        wipe(f, A["peace"], cx - A["peace"].adv / 2, 1430, prog(t, 4.6, 1.0), a)
    # 3 · the open card — the handwriting is the message; one small line below it
    if 8.8 <= t < 13.65:
        a = fade(t, 8.8, 13.6)
        wash(f, 1320, H, NIGHT, 0.0, 0.45 * a)
        p = prog(t, 9.8, 1.0)
        if p > 0:
            put_shine(f, A["words"], cx - A["words"].adv / 2, 1470 + 10 * (1 - ease_out(p)), a * ease_out(p), prog(t, 10.5, 1.3))
    # 4 · thank-you card typeset over the softly blurred scene
    if t >= 13.4:
        a = ease_out(prog(t, 13.4, 0.6))
        b = 13.6
        sharp_in(f, A["t1"], cx - A["t1"].adv / 2, 600, prog(t, b, 0.7), a, scale_from=1.05, blur=12)
        wipe(f, A["t2"], cx - A["t2"].adv / 2, 720, prog(t, b + 0.5, 0.9), a)
        rise(f, A["t3"], cx - A["t3"].adv / 2, 860, prog(t, b + 1.3, 0.7), a)
        rise(f, A["t4"], cx - A["t4"].adv / 2, 940, prog(t, b + 1.9, 0.7), a)
        line(f, cx, 1010, 380 * ease_in_out(prog(t, b + 2.4, 0.8)), GOLD_LINE, a * 0.85, thick=2)
        p = prog(t, b + 2.8, 1.2)
        if p > 0:
            put_shine(f, A["love"], cx - A["love"].adv / 2, 1160 + 10 * (1 - ease_out(p)), a * ease_out(p), prog(t, b + 3.6, 1.4))
        letters(f, A["rcrt"], cx - A["rcrt"].adv / 2, 1260, b + 3.4, t, a, step=0.012)
    bi = 1 - ease_out(prog(t, 0.0, 1.0))
    bo = ease_in_out(prog(t, DURATION - 1.3, 1.3))
    b = max(bi, bo)
    if b > 0.01:
        f = f.filter(ImageFilter.GaussianBlur(24 * b))
        if bo > 0.01:
            f.alpha_composite(Image.new("RGBA", (W, H), (244, 232, 214, int(70 * bo))))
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
    rng = np.random.default_rng(58)
    out = np.zeros(n)

    def add(at_, sig):
        i = int(at_ * sr)
        if i >= n:
            return
        k = min(len(sig), n - i)
        out[i:i + k] += sig[:k]
    BEAT = 60 / 58                 # dotted-quarter pulse, 6/8
    EIGHTH = BEAT / 3
    BAR = 2 * BEAT
    hz = lambda m_: 440.0 * 2 ** ((m_ - 69) / 12)   # noqa: E731
    # F major: Fmaj7 · Dm9 · B♭maj7 · C6
    CH = [(41, [53, 57, 60, 64, 69]), (38, [53, 57, 60, 64, 65]), (46, [53, 57, 62, 65, 69]), (48, [55, 60, 64, 67, 69])]
    MEL = [81, 79, 77, 76, 77, 72, 74, 76, 77, 79, 81, 84]

    def flute(f0, dur):
        L = int(dur * sr)
        tt = np.arange(L) / sr
        vib = 1 + 0.005 * np.sin(2 * np.pi * 5.0 * tt) * np.clip(tt / 0.3, 0, 1)
        ph = 2 * np.pi * f0 * np.cumsum(vib) / sr
        breath = rng.normal(0, 1, L) * 0.04
        env = np.clip(tt / 0.12, 0, 1) * np.clip((dur - tt) / 0.3, 0, 1)
        return (np.sin(ph) + 0.15 * np.sin(2 * ph) + breath) * env

    def chime(f0):
        L = int(2.5 * sr)
        tt = np.arange(L) / sr
        return (np.sin(2 * np.pi * f0 * tt) + 0.4 * np.sin(2 * np.pi * f0 * 2.76 * tt) * np.exp(-tt * 2)) * np.exp(-tt * 1.5)

    nb = int(DURATION / BAR) + 1
    for b in range(nb):
        root, voi = CH[b % 4]
        t0 = b * BAR
        add(t0, 0.16 * ks(hz(root), 2.5, sr, bright=0.35, decay=0.995, seed=b))
        arp = voi + voi[-2:0:-1]
        for j in range(6):
            add(t0 + j * EIGHTH, 0.06 * ks(hz(arp[j % len(arp)] + 12), 1.8, sr, bright=0.7, decay=0.997, seed=b * 9 + j))
        if b % 2 == 1 and t0 < DURATION - 3:
            add(t0, 0.03 * flute(hz(MEL[(b // 2) % len(MEL)]), BAR * 1.9))
    wind = rng.normal(0, 1, n)
    X = np.fft.rfft(wind)
    fr = np.fft.rfftfreq(n, 1 / sr)
    X *= np.exp(-((fr - 600) / 500) ** 2)
    wind = np.fft.irfft(X, n)
    out += wind / (np.abs(wind).max() + 1e-9) * (0.5 + 0.5 * np.sin(2 * np.pi * t / 6.0)) * 0.03
    for at_ in (0.4, 4.6, 9.8, 13.6, 16.4):
        add(at_, 0.08 * chime(hz(int(rng.choice([88, 91, 93])))))
    st = np.stack([out, np.roll(out, int(0.012 * sr))], 1)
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
        for s in [float(x) for x in sys.argv[2:]] or [3.0, 7.0, 11.5, 18.5]:
            Image.fromarray(frame_at(s, A)).save(os.path.join(OUT_DIR, "qc", f"ty-{s:05.2f}s.png"))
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
    print(NAME, DURATION)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "video")
