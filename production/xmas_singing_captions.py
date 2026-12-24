"""Owner's own Christmas Eve video (singing along, 73 s) + fun, heartfelt English captions (Dec 2026).
The footage and its original sound stay as they are (owner's request: "only captions"). Captions sit in the
lower third, under the faces (§49); a soft dark gradient keeps them readable. Snow + sparkles, blur in/out.
Type (new): Fraunces (soft italic display) + Plus Jakarta Sans + Great Vibes.

  python3 production/xmas_singing_captions.py stills [t ...] | video
"""
import math, os, subprocess, sys
from multiprocessing import Pool
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import oct16_amt_thanksgiving as base  # noqa: E402
from doctor_story_reel import put_shine  # noqa: E402
from oct16_amt_thanksgiving import Text, ease_in_out, ease_out, letters, line, prog, put, put_c, rise, sharp_in, wash, wipe  # noqa: E402

ROOT = base.ROOT
SRC = os.path.join(ROOT, "brand", "photos", "xmas-singing", "owner-video.mp4")
OUT = os.path.join(base.OUT_DIR, "2026-12-christmas-eve-singing.mp4")
W, H, FPS = 1080, 1920, 30
DUR = 73.1
IVORY = (255, 250, 240)
NIGHT = (8, 6, 6)
GOLD_LINE = (230, 196, 134)
base.GOLDS["fest"] = ((255, 236, 196), (232, 190, 120), (170, 120, 56))


def fr(size, wght=800, italic=True):
    f = ImageFont.truetype(os.path.join(base.FONTS, "Fraunces-Italic[SOFT,WONK,opsz,wght].ttf" if italic else "Fraunces[SOFT,WONK,opsz,wght].ttf"), size)
    f.set_variation_by_axes([72, wght, 100, 1])
    return f


def pj(size, wght=700):
    f = ImageFont.truetype(os.path.join(base.FONTS, "PlusJakartaSans[wght].ttf"), size)
    f.set_variation_by_axes([wght])
    return f


def gv(size):
    return ImageFont.truetype(os.path.join(base.FONTS, "GreatVibes-Regular.ttf"), size)


def T(txt, fnt, fill, tracking=0):
    return Text(txt, fnt, fill, tracking=tracking, shadow=NIGHT)


# (start, end, big line, small line, style)
BEATS = [
    (0.4, 6.0, ("CHRISTMAS EVE", pj(70, 800), IVORY, 14), ("at our house", gv(130), "fest", 0), "letters"),
    (6.0, 12.5, ("Glasses on.", fr(104), IVORY, 0), ("Pearls on.", fr(104), "fest", 0), "punch"),
    (12.5, 19.0, ("PARTY MODE:", pj(64, 800), IVORY, 12), ("ON", fr(150, 700), "fest", 0), "punch"),
    (19.0, 26.0, ("When the Christmas song", fr(86), IVORY, 0), ("hits just right", gv(130), "fest", 0), "wipe"),
    (26.0, 33.0, ("We may not hit", fr(86), IVORY, 0), ("every note...", fr(92), "fest", 0), "rise"),
    (33.0, 40.0, ("but we sing it", fr(86), IVORY, 0), ("with all our heart", gv(130), "fest", 0), "wipe"),
    (40.0, 47.5, ("FAMILY  ·  MUSIC  ·  LAUGHTER", pj(42, 800), IVORY, 8), ("the best gifts of all", gv(120), "fest", 0), "letters"),
    (47.5, 55.0, ("Thank you for being", fr(86), IVORY, 0), ("part of our year", gv(130), "fest", 0), "wipe"),
    (55.0, 63.5, ("Wishing you love, joy", fr(80), IVORY, 0), ("and a warm, happy home", fr(80), "fest", 0), "rise"),
]
END = 63.5


def build():
    rng = np.random.default_rng(2412)
    A = {"beats": []}
    for s, e, b, sm, style in BEATS:
        A["beats"].append((s, e, T(b[0], b[1], b[2], b[3]), T(sm[0], sm[1], sm[2], sm[3]), style))
    A["merry"] = T("Merry Christmas", gv(170), "fest")
    A["hny"] = T("& HAPPY NEW YEAR", pj(52, 800), IVORY, tracking=14)
    A["love"] = T("with love, Zarina", gv(110), "fest")
    A["rcrt"] = T("ZARINA, RCRT  ·  YOUR REFLEXOLOGY THERAPIST", pj(26, 600), IVORY, tracking=4)
    A["flake"] = {}
    for k in (3, 5, 8):
        m = Image.new("L", (k * 4, k * 4), 0)
        ImageDraw.Draw(m).ellipse((k, k, 3 * k, 3 * k), fill=230)
        sp = Image.new("RGBA", m.size, (255, 255, 255, 0))
        sp.putalpha(m.filter(ImageFilter.GaussianBlur(k * 0.45)))
        A["flake"][k] = sp
    A["flakes"] = [(rng.uniform(0, W), rng.uniform(0, H), rng.uniform(40, 120), rng.uniform(0, 6.28), rng.uniform(0.25, 0.6), int(rng.choice([3, 5, 8]))) for _ in range(55)]
    star = Image.new("L", (60, 60), 0)
    d = ImageDraw.Draw(star)
    d.polygon([(30, 0), (34, 26), (60, 30), (34, 34), (30, 60), (26, 34), (0, 30), (26, 26)], fill=255)
    st = Image.new("RGBA", (60, 60), (255, 226, 160, 0))
    st.putalpha(star.filter(ImageFilter.GaussianBlur(1.2)))
    A["star"] = st
    A["stars"] = [(rng.uniform(80, W - 80), rng.uniform(1180, 1600), rng.uniform(0, 6.28), rng.uniform(0.4, 0.9)) for _ in range(10)]
    return A


def fade(t, s, e, fi=0.45, fo=0.4):
    return ease_out(prog(t, s, fi)) * (1 - ease_in_out(prog(t, e - fo, fo)))


def band(f, a):
    wash(f, 1100, 1320, NIGHT, 0.0, 0.68 * a)
    wash(f, 1320, H, NIGHT, 0.68 * a, 0.75 * a)


def compose(f, t, A):
    cx = W / 2
    for (x, y, spd, ph, al, k) in A["flakes"]:
        put(f, A["flake"][k], (x + 22 * math.sin(t * 0.6 + ph)) % W, (y + spd * t) % (H + 80) - 40, al)
    for s, e, big, small, style in A["beats"]:
        if s <= t < e + 0.05:
            a = fade(t, s, e)
            band(f, a)
            if style == "letters" and big.xs:
                letters(f, big, cx - big.adv / 2, 1380, s + 0.1, t, a, step=0.03)
            elif style == "punch":
                sharp_in(f, big, cx - big.adv / 2, 1380, prog(t, s + 0.1, 0.45), a, scale_from=1.15, blur=10)
            elif style == "rise":
                rise(f, big, cx - big.adv / 2, 1380, prog(t, s + 0.1, 0.6), a)
            else:
                sharp_in(f, big, cx - big.adv / 2, 1380, prog(t, s + 0.1, 0.6), a, blur=10)
            p = prog(t, s + 0.9, 0.9)
            if p > 0:
                if small.xs:
                    letters(f, small, cx - small.adv / 2, 1520, s + 0.9, t, a, step=0.03)
                elif style == "punch":
                    sharp_in(f, small, cx - small.adv / 2, 1530, p, a, scale_from=1.2, blur=10)
                    if t > s + 1.8:
                        put_shine(f, small, cx - small.adv / 2, 1530, a, prog(t, s + 1.8, 1.2))
                else:
                    put_shine(f, small, cx - small.adv / 2, 1520 + 10 * (1 - ease_out(p)), a * ease_out(p), prog(t, s + 1.5, 1.3))
            for (x, y, ph, sc) in A["stars"][:5]:
                tw = max(0.0, math.sin(t * 2.4 + ph)) ** 4
                if tw > 0.05:
                    im = A["star"].resize((int(60 * sc), int(60 * sc)))
                    put(f, im, x - im.width / 2, y - im.height / 2, a * tw * 0.8)
    if t >= END:
        a = ease_out(prog(t, END, 0.6))
        band(f, a)
        wash(f, 1000, 1120, NIGHT, 0.0, 0.3 * a)
        p = prog(t, END + 0.1, 1.0)
        if p > 0:
            put_shine(f, A["merry"], cx - A["merry"].adv / 2, 1300 + 10 * (1 - ease_out(p)), a * ease_out(p), prog(t, END + 0.9, 1.4))
        letters(f, A["hny"], cx - A["hny"].adv / 2, 1400, END + 1.0, t, a, step=0.04)
        line(f, cx, 1432, 380 * ease_in_out(prog(t, END + 1.8, 0.8)), GOLD_LINE, a * 0.85, thick=2)
        wipe(f, A["love"], cx - A["love"].adv / 2, 1530, prog(t, END + 2.2, 1.0), a)
        letters(f, A["rcrt"], cx - A["rcrt"].adv / 2, 1590, END + 3.0, t, a, step=0.012)
        for (x, y, ph, sc) in A["stars"]:
            tw = max(0.0, math.sin(t * 2.4 + ph)) ** 4
            if tw > 0.05:
                im = A["star"].resize((int(60 * sc), int(60 * sc)))
                put(f, im, x - im.width / 2, y - im.height / 2 - 150, a * tw * 0.8)
    bi = 1 - ease_out(prog(t, 0.0, 0.9))
    bo = ease_in_out(prog(t, DUR - 1.4, 1.4))
    b = max(bi, bo)
    if b > 0.01:
        f = f.filter(ImageFilter.GaussianBlur(22 * b))
        if bo > 0.01:
            f.alpha_composite(Image.new("RGBA", (W, H), (246, 236, 220, int(70 * bo))))
    return f


_A = None


def _init():
    global _A
    _A = build()


def _job(args):
    i, buf = args
    f = Image.frombytes("RGB", (W, H), buf).convert("RGBA")
    return np.asarray(compose(f, i / FPS, _A).convert("RGB")).tobytes()


VF = f"fps={FPS},scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}"


def frames():
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", SRC, "-vf", VF, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    i = 0
    while True:
        b = p.stdout.read(W * H * 3)
        if len(b) < W * H * 3:
            break
        yield i, b
        i += 1


def main(mode):
    if mode == "stills":
        A = build()
        os.makedirs(os.path.join(base.OUT_DIR, "qc"), exist_ok=True)
        for t in [float(x) for x in sys.argv[2:]] or [3.5, 9.0, 15.0, 22.0, 30.0, 36.0, 43.0, 51.0, 59.0, 69.0]:
            raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(t), "-i", SRC, "-frames:v", "1", "-vf", VF, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
            f = Image.frombytes("RGB", (W, H), raw[:W * H * 3]).convert("RGBA")
            compose(f, t, A).convert("RGB").save(os.path.join(base.OUT_DIR, "qc", f"sg-{t:05.2f}s.png"))
        return
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-i", SRC, "-map", "0:v", "-map", "1:a", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "48000",
           "-c:v", "libx264", "-preset", "slow", "-crf", "21", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
           "-shortest", "-movflags", "+faststart", OUT]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    with Pool(4, initializer=_init) as pool:
        for b in pool.imap(_job, frames(), chunksize=4):
            proc.stdin.write(b)
    proc.stdin.close()
    proc.wait()
    print(OUT)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "video")
