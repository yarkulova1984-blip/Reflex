"""THE PURE ESCAPE — "A little magic for your Tuesday": Tue Dec 29, 2026 (weekday verified) · 12:45 p.m. · 2:00 p.m.
Services (owner's list): Ultimate Escape Package · Spanish Massage. Zarina, RCRT · 698 Corydon Ave · DM to book.
Footage: the owner's animated golden-butterflies clip (5 s), slowed, then a gentle ping-pong hover on its last
second so the butterflies keep flying; twinkling glitter rises through the sky. Text sits in the open sky
below the butterflies (§49). Type (new): Italiana + Figtree + Great Vibes. Logo on a soft light glow (§38).
Music (§46, new): E major, 96 BPM, harp-like arpeggios, glass-harmonica pad, sparkle chimes, soft shaker.

  python3 production/dec29b_pe_magic.py stills [t ...] | video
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
SRC = os.path.join(ROOT, "brand", "photos", "pe-dec29b", "butterflies-video.mp4")
LOGO = os.path.join(ROOT, "brand", "locations", "the-pure-escape-logo.png")
RAW = "/tmp/claude-0/s/819048754333/scratchpad/pe29b.rgb"
OUT_DIR = base.OUT_DIR
NAME = "2026-12-29-pe-tuesday-magic"
W, H, FPS, DUR = 1080, 1920, 30, 25.0
IVORY, NIGHT, GOLD_LINE = (255, 250, 240), (18, 14, 12), (230, 196, 134)
base.GOLDS["magic"] = ((255, 240, 206), (234, 196, 128), (172, 126, 62))
HOOK, DAY, BODY, SVC, END = (2.8, 6.6), (6.4, 11.6), (11.4, 15.6), (15.4, 19.2), (19.0, DUR)
T1, T2 = 8.0, 9.4


def it(size):
    return ImageFont.truetype(os.path.join(base.FONTS, "Italiana-Regular.ttf"), size)


def fg(size, wght=600):
    f = ImageFont.truetype(os.path.join(base.FONTS, "Figtree[wght].ttf"), size)
    f.set_variation_by_axes([wght])
    return f


def gv(size):
    return ImageFont.truetype(os.path.join(base.FONTS, "GreatVibes-Regular.ttf"), size)


def T(s, f, c, tr=0):
    return Text(s, f, c, tracking=tr, shadow=NIGHT)


class Clip:
    def __init__(self):
        if not os.path.exists(RAW):
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", SRC, "-vf", f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}",
                            "-f", "rawvideo", "-pix_fmt", "rgb24", RAW + ".part"], check=True)
            os.replace(RAW + ".part", RAW)
        self.n = os.path.getsize(RAW) // (W * H * 3)
        self.f = np.memmap(RAW, dtype=np.uint8, mode="r", shape=(self.n, H, W, 3))

    def at(self, t):
        L = (self.n - 1) / 24.0
        if t < 6.0:
            s = t * (L / 6.0)
        else:                                   # hover: slow ping-pong over the last 1.2 s
            u = ((t - 6.0) * 0.35) % 2.4
            s = L - (u if u <= 1.2 else 2.4 - u)
        k = max(0.0, min(s * 24.0, self.n - 1.001))
        i = int(k)
        a = k - i
        return self.f[i].astype(np.float32) * (1 - a) + self.f[i + 1].astype(np.float32) * a


def build():
    rng = np.random.default_rng(1229)
    A = {"clip": Clip()}
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    A["vig"] = (1 - 0.2 * np.clip(((xx - W / 2) / W) ** 2 * 2.4 + ((yy - H / 2) / H) ** 2 * 2.0, 0, 1))[..., None]
    A["grain"] = [rng.normal(0, 1.8, (H, W, 1)).astype(np.float32) for _ in range(3)]
    A["dust"] = [(rng.uniform(80, W - 80), rng.uniform(0, H), rng.uniform(30, 110), rng.uniform(0, 6.28), rng.uniform(1.5, 4.5)) for _ in range(140)]
    logo = Image.open(LOGO).convert("RGBA")
    logo = logo.crop(logo.getchannel("A").getbbox())
    A["logo"] = logo.resize((380, round(logo.height * 380 / logo.width)), Image.LANCZOS)
    pad = 180
    g = Image.new("L", (A["logo"].width + 2 * pad, A["logo"].height + 2 * pad), 0)
    ImageDraw.Draw(g).ellipse((pad - 45, pad - 35, g.width - pad + 45, g.height - pad + 35), fill=235)
    A["logo_g"] = Image.new("RGBA", g.size, (252, 246, 236, 0))
    A["logo_g"].putalpha(g.filter(ImageFilter.GaussianBlur(50)))
    A["h1"] = T("A LITTLE MAGIC", fg(72, 800), IVORY, 16)
    A["h2"] = T("for your Tuesday", gv(140), "magic")
    A["day"] = T("TUESDAY", fg(52, 700), IVORY, 22)
    A["date"] = T("December 29", it(120), IVORY)
    A["few"] = T("only two times left", gv(96), "magic")
    A["t1"], A["t2"] = T("12:45", fg(170, 300), "magic"), T("2:00", fg(170, 300), "magic")
    A["pm"] = T("p.m.", fg(58, 600), IVORY, 3)
    A["b1"] = T("Lightness in your body", it(84), IVORY)
    A["b2"] = T("deep relaxation", gv(130), "magic")
    A["b3"] = T("REFLEXOLOGY", fg(64, 800), IVORY, 18)
    A["b4"] = T("the magic of reflexes", gv(120), "magic")
    A["s1"] = T("Ultimate Escape Package", it(80), IVORY)
    A["s2"] = T("Spanish Massage", it(80), IVORY)
    A["s3"] = T("choose your escape", gv(110), "magic")
    A["e1"] = T("TUESDAY  ·  DECEMBER 29", fg(42, 800), IVORY, 5)
    A["e2"] = T("12:45 p.m.  ·  2:00 p.m.", fg(72, 500), "magic")
    A["zr"] = T("Zarina, RCRT", it(84), IVORY)
    A["addr"] = T("698 Corydon Ave  ·  Winnipeg", fg(36, 600), IVORY, 3)
    A["dm"] = T("SEND US A DM TO BOOK", fg(44, 800), IVORY, 10)
    return A


def soft(f, y0, y1, k, a):
    q = (y1 - y0) * 0.3
    wash(f, y0, y0 + q, NIGHT, 0.0, k * a)
    wash(f, y0 + q, y1 - q, NIGHT, k * a, k * a)
    wash(f, y1 - q, y1, NIGHT, k * a, 0.0)


def fade(t, s, e, fi=0.5, fo=0.45):
    return ease_out(prog(t, s, fi)) * (1 - ease_in_out(prog(t, e - fo, fo)))


def glow(f, x, y, r, a):
    R = int(r * 4)
    im = Image.new("L", (2 * R, 2 * R), 0)
    ImageDraw.Draw(im).ellipse((R - r, R - r, R + r, R + r), fill=255)
    im = im.filter(ImageFilter.GaussianBlur(r * 0.9))
    rgba = Image.new("RGBA", im.size, (255, 226, 160, 0))
    rgba.putalpha(im.point(lambda v: int(v * a)))
    f.alpha_composite(rgba, (int(x - R), int(y - R)))


def frame_at(t, A):
    img = A["clip"].at(t)
    z = 1.0 + 0.05 * ease_in_out(prog(t, 6.0, DUR - 6.0))
    if z > 1.0005:
        im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))
        cw, ch = W / z, H / z
        img = np.asarray(im.resize((W, H), Image.BILINEAR, box=((W - cw) / 2, (H - ch) * 0.35, (W + cw) / 2, (H - ch) * 0.35 + ch)), np.float32)
    img = img * A["vig"] + A["grain"][int(t * 15) % 3]
    f = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).convert("RGBA")
    if t > 4.5:
        k = ease_out(prog(t, 4.5, 1.5))
        for (x, y, spd, ph, r) in A["dust"]:
            yy_ = (y - spd * t) % H
            a = k * (0.25 + 0.75 * max(0.0, math.sin(t * 3 + ph)) ** 3)
            if a > 0.05:
                glow(f, x + 14 * math.sin(t * 0.8 + ph), yy_, r, a * 0.8)
    cx = W / 2
    if HOOK[0] <= t < HOOK[1] + 0.05:
        a = fade(t, *HOOK)
        soft(f, 1180, 1620, 0.42, a)
        letters(f, A["h1"], cx - A["h1"].adv / 2, 1340, HOOK[0] + 0.1, t, a, step=0.04)
        p = prog(t, HOOK[0] + 0.9, 1.0)
        if p > 0:
            put_shine(f, A["h2"], cx - A["h2"].adv / 2, 1500 + 10 * (1 - ease_out(p)), a * ease_out(p), prog(t, HOOK[0] + 1.6, 1.3))
    if DAY[0] <= t < DAY[1] + 0.05:
        a = fade(t, *DAY)
        soft(f, 820, 1660, 0.5, a)
        letters(f, A["day"], cx - A["day"].adv / 2, 930, DAY[0] + 0.1, t, a, step=0.05)
        wipe(f, A["date"], cx - A["date"].adv / 2, 1060, prog(t, DAY[0] + 0.5, 0.9), a)
        line(f, cx, 1105, 440 * ease_in_out(prog(t, DAY[0] + 0.9, 0.8)), GOLD_LINE, a * 0.85, thick=2)
        for k, (key, tt, y) in enumerate((("t1", T1, 1290), ("t2", T2, 1470))):
            tx, sx = A[key], A["pm"]
            x = cx - (tx.adv + 14 + sx.adv) / 2
            p = prog(t, tt, 0.8)
            if p > 0:
                sharp_in(f, tx, x, y, p, a, scale_from=1.14, blur=18)
                if t > tt + 0.8:
                    put_shine(f, tx, x, y, a, prog(t, tt + 0.8, 1.3))
                q = ease_out(prog(t, tt + 0.4, 0.5))
                put(f, sx.img, x + tx.adv + 14 - sx.pad + 18 * (1 - q), y - sx.asc, a * q)
        wipe(f, A["few"], cx - A["few"].adv / 2, 1580, prog(t, T2 + 1.0, 0.9), a)
    if BODY[0] <= t < BODY[1] + 0.05:
        a = fade(t, *BODY)
        soft(f, 960, 1640, 0.5, a)
        sw = BODY[0] + 2.1
        a1 = a * (1 - ease_in_out(prog(t, sw - 0.35, 0.35)))
        a2 = a * ease_out(prog(t, sw, 0.45))
        sharp_in(f, A["b1"], cx - A["b1"].adv / 2, 1180, prog(t, BODY[0] + 0.1, 0.7), a1, blur=10)
        p = prog(t, BODY[0] + 0.7, 0.9)
        if p > 0:
            put_shine(f, A["b2"], cx - A["b2"].adv / 2, 1330, a1 * ease_out(p), prog(t, BODY[0] + 1.2, 1.2))
        letters(f, A["b3"], cx - A["b3"].adv / 2, 1180, sw + 0.05, t, a2, step=0.05)
        p = prog(t, sw + 0.6, 0.9)
        if p > 0:
            put_shine(f, A["b4"], cx - A["b4"].adv / 2, 1330, a2 * ease_out(p), prog(t, sw + 1.1, 1.2))
    if SVC[0] <= t < SVC[1] + 0.05:
        a = fade(t, *SVC)
        soft(f, 960, 1640, 0.5, a)
        sharp_in(f, A["s1"], cx - A["s1"].adv / 2, 1160, prog(t, SVC[0] + 0.2, 0.6), a, blur=10)
        sharp_in(f, A["s2"], cx - A["s2"].adv / 2, 1270, prog(t, SVC[0] + 0.6, 0.6), a, blur=10)
        wipe(f, A["s3"], cx - A["s3"].adv / 2, 1420, prog(t, SVC[0] + 1.1, 1.0), a)
    if t >= END[0]:
        a = ease_out(prog(t, END[0], 0.7))
        soft(f, 640, 1700, 0.5, a)
        lg, gw = A["logo"], A["logo_g"]
        pl = ease_out(prog(t, END[0] + 0.2, 0.8))
        put(f, gw, cx - gw.width / 2, 760 + lg.height / 2 - gw.height / 2, a * pl * 0.95)
        put(f, lg, cx - lg.width / 2, 760 + 10 * (1 - pl), a * pl)
        y0 = 760 + lg.height + 110
        sharp_in(f, A["e1"], cx - A["e1"].adv / 2, y0, prog(t, END[0] + 0.6, 0.6), a, blur=8)
        sharp_in(f, A["e2"], cx - A["e2"].adv / 2, y0 + 100, prog(t, END[0] + 0.9, 0.6), a, blur=8)
        line(f, cx, y0 + 145, 400 * ease_in_out(prog(t, END[0] + 1.2, 0.7)), GOLD_LINE, a * 0.85, thick=2)
        sharp_in(f, A["zr"], cx - A["zr"].adv / 2, y0 + 255, prog(t, END[0] + 1.5, 0.7), a, blur=8)
        p = ease_out(prog(t, END[0] + 1.9, 0.6))
        put_c(f, A["addr"], y0 + 330, a * p, dy=10 * (1 - p))
        letters(f, A["dm"], cx - A["dm"].adv / 2, y0 + 420, END[0] + 2.2, t, a, step=0.025)
    bi = 1 - ease_out(prog(t, 0.0, 0.9))
    bo = ease_in_out(prog(t, DUR - 1.3, 1.3))
    b = max(bi, bo)
    if b > 0.01:
        f = f.filter(ImageFilter.GaussianBlur(22 * b))
        if bo > 0.01:
            f.alpha_composite(Image.new("RGBA", (W, H), (246, 236, 220, int(70 * bo))))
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
    rng = np.random.default_rng(96)
    out = np.zeros(n)

    def add(at_, sig):
        i = int(at_ * sr)
        if i >= n:
            return
        k = min(len(sig), n - i)
        out[i:i + k] += sig[:k]
    BEAT = 60 / 96
    BAR = 4 * BEAT
    hz = lambda m_: 440.0 * 2 ** ((m_ - 69) / 12)   # noqa: E731
    CH = [(40, [52, 56, 59, 63, 66]), (37, [52, 56, 59, 61, 64]), (45, [52, 57, 61, 64, 68]), (47, [54, 59, 63, 66, 71])]

    def glass(f0, L):
        tt = np.arange(L) / sr
        return (np.sin(2 * np.pi * f0 * tt) + 0.25 * np.sin(2 * np.pi * f0 * 2 * tt)) * (1 + 0.12 * np.sin(2 * np.pi * 3.5 * tt))

    def chime(f0):
        L = int(2.0 * sr)
        tt = np.arange(L) / sr
        return (np.sin(2 * np.pi * f0 * tt) + 0.4 * np.sin(2 * np.pi * f0 * 2.76 * tt) * np.exp(-tt * 3)) * np.exp(-tt * 2.2)

    def shaker():
        L = int(0.06 * sr)
        x = np.diff(np.concatenate([[0], rng.normal(0, 1, L)]))
        return x * np.sin(np.pi * np.arange(L) / L) * 0.4

    for b in range(int(DUR / BAR) + 1):
        root, voi = CH[b % 4]
        t0 = b * BAR
        L = int((BAR + 0.9) * sr)
        tt = np.arange(L) / sr
        env = np.clip(tt / 0.8, 0, 1) * np.clip((BAR + 0.9 - tt) / 0.8, 0, 1)
        for nn in voi[1:3]:
            add(t0, 0.011 * env * glass(hz(nn + 12), L))
        add(t0, 0.15 * ks(hz(root), 2.0, sr, bright=0.35, decay=0.994, seed=b))
        arp = voi + voi[-2:0:-1]
        for j in range(8):
            add(t0 + j * BEAT / 2, 0.06 * ks(hz(arp[j % len(arp)] + 12), 1.6, sr, bright=0.7, decay=0.997, seed=b * 9 + j))
        if t0 >= 2.5:
            for k in range(8):
                add(t0 + k * BEAT / 2, (0.04 if k % 2 else 0.02) * shaker())
    for at_ in (0.3, HOOK[0], T1, T2, BODY[0], SVC[0], END[0]):
        add(at_, 0.08 * chime(hz(int(rng.choice([88, 92, 95])))))
    st = np.stack([out, np.roll(out, int(0.011 * sr))], 1)
    st *= (np.clip((DUR - t) / 1.6, 0, 1) * np.clip(t / 0.4, 0, 1))[:, None]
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
        for s in [float(x) for x in sys.argv[2:]] or [1.5, 4.5, 10.8, 13.0, 15.0, 17.5, 23.5]:
            Image.fromarray(frame_at(s, A)).save(os.path.join(OUT_DIR, "qc", f"m29-{s:05.2f}s.png"))
        return
    tmp = os.path.join(OUT_DIR, f".{NAME}.render.mp4")
    wav = os.path.join(OUT_DIR, f".{NAME}.wav")
    synth_audio(wav)
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-i", wav, "-af", "loudnorm=I=-14:TP=-1.5:LRA=9", "-ar", "48000", "-c:v", "libx264", "-preset", "slow", "-crf", "21",
           "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", tmp]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    with Pool(4, initializer=_init) as pool:
        for buf in pool.imap(_render, range(int(DUR * FPS)), chunksize=4):
            proc.stdin.write(buf)
    proc.stdin.close()
    proc.wait()
    os.remove(wav)
    os.replace(tmp, os.path.join(OUT_DIR, f"{NAME}.mp4"))
    A = build()
    Image.fromarray(frame_at(23.5, A)).save(os.path.join(OUT_DIR, f"{NAME}-story.jpg"), quality=94)
    print(NAME, DUR)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "video")
