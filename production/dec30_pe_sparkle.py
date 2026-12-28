"""THE PURE ESCAPE — Wed Dec 30, 2026 (weekday verified) · 11:00 a.m. · 12:45 p.m. · 2:00 p.m. · 3:15 p.m.
Services (owner's list): Facial + Hand Reflexology with Chanel skincare · Foot Reflexology · Ultimate Escape Package ·
Spanish Massage. Zarina, RCRT · 698 Corydon Ave · DM to book · Happy New Year.
Footage: the owner's animated crystal-ornament clip (5 s), slowed, then a gentle hover loop; extra sparkle:
star glints that flare on the crystal highlights, twinkling lights, rising glitter. Text in the top and bottom
bands around the ornament (§49). Type (new): Cinzel + Plus Jakarta Sans + Allura. Logo on a soft glow (§38).
Music (§46, new): D major, 84 BPM, celesta + music-box duet, soft string pad, sleigh shimmer, bell accents.

  python3 production/dec30_pe_sparkle.py stills [t ...] | video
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
SRC = os.path.join(ROOT, "brand", "photos", "pe-dec30", "crystal-ornament.mp4")
LOGO = os.path.join(ROOT, "brand", "locations", "the-pure-escape-logo.png")
RAW = "/tmp/claude-0/s/819048754333/scratchpad/pe30.rgb"
OUT_DIR = base.OUT_DIR
NAME = "2026-12-30-pe-wednesday-sparkle"
W, H, FPS, DUR = 1080, 1920, 30, 29.0
IVORY, NIGHT, GOLD_LINE = (255, 250, 240), (18, 14, 12), (230, 196, 134)
base.GOLDS["magic"] = ((255, 240, 206), (234, 196, 128), (172, 126, 62))
HOOK, DAY, SVC, HNY, END = (0.3, 3.6), (3.4, 10.4), (10.2, 18.2), (18.0, 22.0), (21.8, DUR)
TT = [5.0, 5.7, 6.4, 7.1]
T1, T2 = TT[0], TT[2]
BODY = SVC


def it(size):
    f = ImageFont.truetype(os.path.join(base.FONTS, "Cinzel[wght].ttf"), size)
    f.set_variation_by_axes([600])
    return f


def fg(size, wght=600):
    f = ImageFont.truetype(os.path.join(base.FONTS, "PlusJakartaSans[wght].ttf"), size)
    f.set_variation_by_axes([wght])
    return f


def gv(size):
    return ImageFont.truetype(os.path.join(base.FONTS, "Allura-Regular.ttf"), size)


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
    A["xx3"], A["yy3"] = xx[..., None], yy[..., None]
    A["glints"] = [(rng.uniform(250, 830), rng.uniform(500, 1450), rng.uniform(0, 6.28), rng.uniform(0.35, 1.0)) for _ in range(22)]
    A["dust"] = [(rng.uniform(80, W - 80), rng.uniform(0, H), rng.uniform(30, 110), rng.uniform(0, 6.28), rng.uniform(1.5, 4.5)) for _ in range(140)]
    logo = Image.open(LOGO).convert("RGBA")
    logo = logo.crop(logo.getchannel("A").getbbox())
    A["logo"] = logo.resize((380, round(logo.height * 380 / logo.width)), Image.LANCZOS)
    pad = 180
    g = Image.new("L", (A["logo"].width + 2 * pad, A["logo"].height + 2 * pad), 0)
    ImageDraw.Draw(g).ellipse((pad - 45, pad - 35, g.width - pad + 45, g.height - pad + 35), fill=235)
    A["logo_g"] = Image.new("RGBA", g.size, (252, 246, 236, 0))
    A["logo_g"].putalpha(g.filter(ImageFilter.GaussianBlur(50)))
    A["h1"] = T("A LITTLE SPARKLE", fg(70, 800), IVORY, 14)
    A["h2"] = T("before the New Year", gv(140), "magic")
    A["day"] = T("WEDNESDAY", fg(52, 700), IVORY, 22)
    A["date"] = T("December 30", it(104), IVORY)
    A["times"] = [(T(hm, fg(120, 300), "magic"), T(ap, fg(44, 600), IVORY, 2)) for hm, ap in (("11:00", "a.m."), ("12:45", "p.m."), ("2:00", "p.m."), ("3:15", "p.m."))]
    A["offer"] = T("WHAT I OFFER", fg(52, 800), IVORY, 18)
    A["svc"] = [(T("Facial + Hand Reflexology", it(64), IVORY), T("with Chanel skincare", gv(110), "magic")),
                (T("Foot Reflexology", it(76), IVORY), T("the magic of reflexes", gv(110), "magic")),
                (T("Ultimate Escape Package", it(64), IVORY), T("Spanish Massage", it(64), IVORY))]
    A["hny"] = T("Happy New Year", gv(170), "magic")
    A["hny2"] = T("WISHING YOU A SPARKLING 2027", fg(36, 700), IVORY, 8)
    A["e1"] = T("WEDNESDAY  ·  DECEMBER 30", fg(42, 800), IVORY, 5)
    A["e2a"] = T("11:00 a.m.  ·  12:45 p.m.", fg(66, 500), "magic")
    A["e2b"] = T("2:00 p.m.  ·  3:15 p.m.", fg(66, 500), "magic")
    A["ehny"] = T("Happy New Year", gv(110), "magic")
    A["zr"] = T("Zarina, RCRT", it(74), IVORY)
    A["addr"] = T("698 Corydon Ave  ·  Winnipeg", fg(36, 600), IVORY, 3)
    A["dm"] = T("SEND US A DM TO BOOK", fg(44, 800), IVORY, 10)
    star = Image.new("L", (90, 90), 0)
    d = ImageDraw.Draw(star)
    d.polygon([(45, 0), (49, 41), (90, 45), (49, 49), (45, 90), (41, 49), (0, 45), (41, 41)], fill=255)
    st = Image.new("RGBA", (90, 90), (255, 240, 210, 0))
    st.putalpha(star.filter(ImageFilter.GaussianBlur(1.0)))
    A["star"] = st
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
    lum = img.mean(-1, keepdims=True)
    hl = np.clip((lum - 215) / 30, 0, 1)
    img = img + hl * (35 * np.sin(t * 5.0 + A["xx3"] * 0.031 + A["yy3"] * 0.017)) 
    img = img * A["vig"] + A["grain"][int(t * 15) % 3]
    f = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).convert("RGBA")
    if t > 4.5:
        k = ease_out(prog(t, 4.5, 1.5))
        for (x, y, spd, ph, r) in A["dust"]:
            yy_ = (y - spd * t) % H
            a = k * (0.25 + 0.75 * max(0.0, math.sin(t * 3 + ph)) ** 3)
            if a > 0.05:
                glow(f, x + 14 * math.sin(t * 0.8 + ph), yy_, r, a * 0.8)
    for (x, y, ph, sc) in A["glints"]:
        g = max(0.0, math.sin(t * 2.6 + ph)) ** 6
        if g > 0.05:
            im = A["star"].resize((int(90 * sc), int(90 * sc)))
            put(f, im, x - im.width / 2, y - im.height / 2, g)
    cx = W / 2
    if HOOK[0] <= t < HOOK[1] + 0.05:
        a = fade(t, *HOOK)
        soft(f, 1200, 1660, 0.55, a)
        letters(f, A["h1"], cx - A["h1"].adv / 2, 1380, HOOK[0] + 0.1, t, a, step=0.04)
        p = prog(t, HOOK[0] + 0.9, 1.0)
        if p > 0:
            put_shine(f, A["h2"], cx - A["h2"].adv / 2, 1530 + 10 * (1 - ease_out(p)), a * ease_out(p), prog(t, HOOK[0] + 1.6, 1.3))
    if DAY[0] <= t < DAY[1] + 0.05:
        a = fade(t, *DAY)
        soft(f, 200, 560, 0.55, a)
        soft(f, 1180, 1680, 0.58, a)
        letters(f, A["day"], cx - A["day"].adv / 2, 350, DAY[0] + 0.1, t, a, step=0.05)
        wipe(f, A["date"], cx - A["date"].adv / 2, 470, prog(t, DAY[0] + 0.5, 0.9), a)
        for k, (tx, sx) in enumerate(A["times"]):
            colx = cx - 250 if k % 2 == 0 else cx + 250
            y = 1360 if k < 2 else 1530
            x = colx - (tx.adv + 10 + sx.adv) / 2
            p = prog(t, TT[k], 0.8)
            if p > 0:
                sharp_in(f, tx, x, y, p, a, scale_from=1.14, blur=16)
                if t > TT[k] + 0.8:
                    put_shine(f, tx, x, y, a, prog(t, TT[k] + 0.8, 1.2))
                q = ease_out(prog(t, TT[k] + 0.4, 0.5))
                put(f, sx.img, x + tx.adv + 10 - sx.pad + 16 * (1 - q), y - sx.asc, a * q)
    if SVC[0] <= t < SVC[1] + 0.05:
        a = fade(t, *SVC)
        soft(f, 220, 480, 0.5, a)
        soft(f, 1220, 1660, 0.58, a)
        letters(f, A["offer"], cx - A["offer"].adv / 2, 370, SVC[0] + 0.1, t, a, step=0.04)
        beats = [SVC[0] + 0.3, SVC[0] + 2.8, SVC[0] + 5.3]
        for k, (l1, l2) in enumerate(A["svc"]):
            b0 = beats[k]
            b1 = beats[k + 1] if k < 2 else SVC[1] + 1
            ak = a * ease_out(prog(t, b0, 0.4)) * (1 - ease_in_out(prog(t, b1 - 0.3, 0.3)))
            if ak <= 0.003:
                continue
            sharp_in(f, l1, cx - l1.adv / 2, 1400, prog(t, b0, 0.6), ak, blur=10)
            if k == 2:
                sharp_in(f, l2, cx - l2.adv / 2, 1520, prog(t, b0 + 0.4, 0.6), ak, blur=10)
            else:
                p = prog(t, b0 + 0.5, 0.9)
                if p > 0:
                    put_shine(f, l2, cx - l2.adv / 2, 1540, ak * ease_out(p), prog(t, b0 + 1.0, 1.2))
    if HNY[0] <= t < HNY[1] + 0.05:
        a = fade(t, *HNY)
        soft(f, 180, 620, 0.5, a)
        p = prog(t, HNY[0] + 0.2, 1.0)
        if p > 0:
            put_shine(f, A["hny"], cx - A["hny"].adv / 2, 420 + 10 * (1 - ease_out(p)), a * ease_out(p), prog(t, HNY[0] + 1.0, 1.4))
        letters(f, A["hny2"], cx - A["hny2"].adv / 2, 520, HNY[0] + 1.2, t, a, step=0.02)
    if t >= END[0]:
        a = ease_out(prog(t, END[0], 0.7))
        soft(f, 120, 1780, 0.62, a)
        lg, gw = A["logo"], A["logo_g"]
        pl = ease_out(prog(t, END[0] + 0.2, 0.8))
        put(f, gw, cx - gw.width / 2, 360 + lg.height / 2 - gw.height / 2, a * pl * 0.95)
        put(f, lg, cx - lg.width / 2, 360 + 10 * (1 - pl), a * pl)
        y0 = 360 + lg.height + 110
        sharp_in(f, A["e1"], cx - A["e1"].adv / 2, y0, prog(t, END[0] + 0.6, 0.6), a, blur=8)
        sharp_in(f, A["e2a"], cx - A["e2a"].adv / 2, y0 + 100, prog(t, END[0] + 0.9, 0.6), a, blur=8)
        sharp_in(f, A["e2b"], cx - A["e2b"].adv / 2, y0 + 185, prog(t, END[0] + 1.1, 0.6), a, blur=8)
        line(f, cx, y0 + 230, 400 * ease_in_out(prog(t, END[0] + 1.3, 0.7)), GOLD_LINE, a * 0.85, thick=2)
        p = prog(t, END[0] + 1.5, 1.0)
        if p > 0:
            put_shine(f, A["ehny"], cx - A["ehny"].adv / 2, y0 + 340, a * ease_out(p), prog(t, END[0] + 2.0, 1.3))
        sharp_in(f, A["zr"], cx - A["zr"].adv / 2, y0 + 440, prog(t, END[0] + 1.9, 0.7), a, blur=8)
        p = ease_out(prog(t, END[0] + 2.3, 0.6))
        put_c(f, A["addr"], y0 + 510, a * p, dy=10 * (1 - p))
        letters(f, A["dm"], cx - A["dm"].adv / 2, y0 + 600, END[0] + 2.6, t, a, step=0.025)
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
    BEAT = 60 / 84
    BAR = 4 * BEAT
    hz = lambda m_: 440.0 * 2 ** ((m_ - 69) / 12)   # noqa: E731
    CH = [(38, [50, 54, 57, 61, 64]), (35, [50, 54, 57, 59, 62]), (43, [50, 55, 59, 62, 66]), (45, [52, 57, 61, 64, 66])]
    MEL = [78, 81, 83, 81, 78, 76, 74, 76, 78, 83, 85, 86, 85, 81, 78, 76]

    def cel(f0, d=1.4):
        L = int(d * sr)
        tt = np.arange(L) / sr
        return (np.sin(2 * np.pi * f0 * tt) + 0.4 * np.sin(2 * np.pi * f0 * 3.0 * tt) * np.exp(-tt * 8)) * np.exp(-tt * 3.4) * np.clip(tt / 0.002, 0, 1)

    def box(f0):
        L = int(1.8 * sr)
        tt = np.arange(L) / sr
        return (np.sin(2 * np.pi * f0 * tt) + 0.5 * np.sin(2 * np.pi * f0 * 4.2 * tt) * np.exp(-tt * 10)) * np.exp(-tt * 2.6)

    def strings(f0, L):
        tt = np.arange(L) / sr
        ph = 2 * np.pi * f0 * np.cumsum(1 + 0.003 * np.sin(2 * np.pi * 5 * tt)) / sr
        return sum(np.sin(k * ph) * 0.7 ** k for k in range(1, 7))

    def shimmer():
        L = int(0.12 * sr)
        tt = np.arange(L) / sr
        return sum(np.sin(2 * np.pi * f_ * tt) for f_ in (5600, 6900, 8200)) * 0.25 * np.exp(-tt * 30) + rng.normal(0, 0.15, L) * np.exp(-tt * 40)

    def bell(f0):
        L = int(2.4 * sr)
        tt = np.arange(L) / sr
        return (np.sin(2 * np.pi * f0 * tt) + 0.5 * np.sin(2 * np.pi * f0 * 2.4 * tt) * np.exp(-tt * 2) + 0.25 * np.sin(2 * np.pi * f0 * 5.95 * tt) * np.exp(-tt * 4)) * np.exp(-tt * 1.8)

    for b in range(int(DUR / BAR) + 1):
        root, voi = CH[b % 4]
        t0 = b * BAR
        L = int((BAR + 1.0) * sr)
        tt = np.arange(L) / sr
        env = np.clip(tt / 0.9, 0, 1) * np.clip((BAR + 1.0 - tt) / 0.9, 0, 1)
        for nn in voi[:3]:
            add(t0, 0.010 * env * strings(hz(nn), L))
        tb = np.arange(int(BAR * sr)) / sr
        add(t0, 0.18 * np.sin(2 * np.pi * hz(root) * tb) * np.exp(-tb * 0.6))
        for j in range(8):
            if j in (0, 2, 3, 5, 6):
                add(t0 + j * BEAT / 2, 0.06 * cel(hz(MEL[(b * 8 + j) % len(MEL)])))
        for j in (1, 3):
            add(t0 + j * BEAT + BEAT / 4, 0.04 * box(hz(voi[-1] + 12)))
        if t0 >= 1.5:
            for k in range(8):
                add(t0 + k * BEAT / 2, (0.04 if k % 2 else 0.02) * shimmer())
    for at_ in [0.3, DAY[0], SVC[0], HNY[0], END[0]] + TT:
        add(at_, 0.07 * bell(hz(int(rng.choice([86, 90, 93])))))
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
        for s in [float(x) for x in sys.argv[2:]] or [2.4, 8.6, 12.0, 14.6, 17.2, 20.2, 27.5]:
            Image.fromarray(frame_at(s, A)).save(os.path.join(OUT_DIR, "qc", f"m30-{s:05.2f}s.png"))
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
    Image.fromarray(frame_at(27.5, A)).save(os.path.join(OUT_DIR, f"{NAME}-story.jpg"), quality=94)
    print(NAME, DUR)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "video")
