"""Owner's own edit "Approved RLD Practitioner" (Dec 2026) + Claude's motion captions.
Keeps the owner's cut and pictures; adds an opening hook, readable captions per shot (§49 placement),
a comment CTA + loop line at the end. Audio = the owner's track, loudness-normalised (it was clipping).
Type: Fraunces (display) + Jost (sans) + Ephesis (script accent)."""
import os, subprocess, sys
from multiprocessing import Pool
import numpy as np
from PIL import Image, ImageFilter, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import oct16_amt_thanksgiving as base  # noqa: E402
from oct16_amt_thanksgiving import Text, ease_in_out, ease_out, letters, line, prog, put_c, rise, sharp_in, wash, wipe  # noqa: E402
from doctor_story_reel import put_shine  # noqa: E402

ROOT = base.ROOT
SRC = os.path.join(ROOT, "brand", "photos", "rld-approved", "owner-cut.mp4")
OUT = os.path.join(base.OUT_DIR, "2026-12-rld-approved-practitioner-captions.mp4")
W, H, FPS = 1080, 1920, 30
DUR = 44.66
IVORY = (252, 248, 240)
NIGHT = (10, 9, 9)
ROSE = (236, 178, 172)
base.GOLDS["champ"] = ((252, 238, 208), (226, 194, 140), (168, 130, 78))


def fr(size, wght=500, italic=False):
    f = ImageFont.truetype(os.path.join(base.FONTS, "Fraunces-Italic[SOFT,WONK,opsz,wght].ttf" if italic else "Fraunces[SOFT,WONK,opsz,wght].ttf"), size)
    f.set_variation_by_axes([50, 0, 72, wght + 100])
    return f


def jo(size, wght=600):
    f = ImageFont.truetype(os.path.join(base.FONTS, "Jost[wght].ttf"), size)
    f.set_variation_by_axes([wght])
    return f


def ep(size):
    return ImageFont.truetype(os.path.join(base.FONTS, "Ephesis-Regular.ttf"), size)


def T(txt, fnt, fill, tracking=0):
    return Text(txt, fnt, fill, tracking=tracking, shadow=NIGHT)


def build():
    A = {}
    A["off"] = T("IT'S OFFICIAL", jo(76, 700), IVORY, tracking=18)
    A["rld"] = T("Reflexology Lymph Drainage", fr(66, 500), IVORY)
    A["now"] = T("is now part of my practice", ep(92), "champ")
    A["feet"] = T("On your feet all day?", fr(78, 500, True), IVORY)
    A["shift"] = T("Heavy legs", fr(96, 600), IVORY)
    A["shift2"] = T("after a long shift?", ep(96), "champ")
    A["puff"] = T("TIRED, PUFFY FEET", jo(56, 700), IVORY, tracking=10)
    A["puff2"] = T("by the end of the day?", fr(66, 500, True), "champ")
    A["meet"] = T("Meet RLD", fr(110, 600), IVORY)
    A["meet2"] = T("REFLEXOLOGY LYMPH DRAINAGE", jo(34, 700), IVORY, tracking=8)
    A["sgr"] = T("slow  ·  gentle  ·  rhythmic", fr(70, 500, True), "champ")
    A["sgr2"] = T("WORKS THE LYMPHATIC REFLEXES ON THE FEET", jo(28, 600), IVORY, tracking=4)
    A["cert"] = T("Certified by Sally Kay, the creator of RLD", fr(48, 500, True), IVORY)
    A["cta"] = T("Comment “RLD”", fr(92, 600), IVORY)
    A["cta2"] = T("and I'll send you the details", ep(84), "champ")
    A["loop"] = T("WATCH AGAIN FROM THE START", jo(28, 600), IVORY, tracking=6)
    return A


def fade(t, s, e, fi=0.45, fo=0.4):
    return ease_out(prog(t, s, fi)) * (1 - ease_in_out(prog(t, e - fo, fo)))


def band(f, y0, y1, a, k=0.5):
    m = (y0 + y1) / 2
    wash(f, y0, m, NIGHT, 0.0, k * a)
    wash(f, m, y1, NIGHT, k * a, 0.0)


def compose(f, t, A):
    cx = W / 2
    # 0–6 s · badge on black: hook above, line below the badge
    if t < 6.1:
        a = fade(t, 0.2, 6.0)
        letters(f, A["off"], cx - A["off"].adv / 2, 420, 0.3, t, a, step=0.05)
        line(f, cx, 465, 360 * ease_in_out(prog(t, 0.9, 0.8)), base.GOLDS["champ"][1], a * 0.9, thick=2)
        sharp_in(f, A["rld"], cx - A["rld"].adv / 2, 1430, prog(t, 2.2, 0.7), a, blur=10)
        p = prog(t, 3.0, 1.0)
        if p > 0:
            put_shine(f, A["now"], cx - A["now"].adv / 2, 1540, a * ease_out(p), prog(t, 3.8, 1.3))
    # 6–11 · hallway (face top, foot low) → over the thighs
    if 6.6 <= t < 11.2:
        a = fade(t, 6.6, 11.2)
        band(f, 1070, 1300, a, 0.5)
        wipe(f, A["feet"], cx - A["feet"].adv / 2, 1210, prog(t, 6.9, 0.9), a)
    # 11–17 · staff room → over the black top (face above, hands/feet below)
    if 11.4 <= t < 16.8:
        a = fade(t, 11.4, 16.8)
        band(f, 560, 960, a, 0.45)
        sharp_in(f, A["shift"], cx - A["shift"].adv / 2, 730, prog(t, 11.7, 0.7), a, scale_from=1.06, blur=10)
        wipe(f, A["shift2"], cx - A["shift2"].adv / 2, 850, prog(t, 12.4, 0.9), a)
    # 17–22 · sofa → over the blouse
    if 17.1 <= t < 21.9:
        a = fade(t, 17.1, 21.9)
        band(f, 560, 900, a, 0.62)
        letters(f, A["puff"], cx - A["puff"].adv / 2, 700, 17.3, t, a, step=0.03)
        rise(f, A["puff2"], cx - A["puff2"].adv / 2, 800, prog(t, 18.1, 0.7), a)
    # 23–29 · Zarina working → over her black top
    if 23.2 <= t < 29.2:
        a = fade(t, 23.2, 29.2)
        band(f, 420, 800, a, 0.45)
        sharp_in(f, A["meet"], cx - A["meet"].adv / 2, 600, prog(t, 23.5, 0.7), a, blur=10)
        letters(f, A["meet2"], cx - A["meet2"].adv / 2, 680, 24.2, t, a, step=0.02)
    # 29–33 · hands on feet → upper band over the candles
    if 29.4 <= t < 33.2:
        a = fade(t, 29.4, 33.2)
        band(f, 250, 560, a, 0.5)
        wipe(f, A["sgr"], cx - A["sgr"].adv / 2, 400, prog(t, 29.6, 1.0), a)
        letters(f, A["sgr2"], cx - A["sgr2"].adv / 2, 470, 30.4, t, a, step=0.012)
    # 42.4–end · comment CTA + loop line over the fading certificate
    if t >= 42.3:
        a = ease_out(prog(t, 42.3, 0.4))
        band(f, 700, 1200, a, 0.62)
        sharp_in(f, A["cta"], cx - A["cta"].adv / 2, 900, prog(t, 42.4, 0.5), a, scale_from=1.08, blur=10)
        wipe(f, A["cta2"], cx - A["cta2"].adv / 2, 1010, prog(t, 42.8, 0.7), a)
        letters(f, A["loop"], cx - A["loop"].adv / 2, 1100, 43.4, t, a, step=0.012)
    return f


_A = None


def _init():
    global _A
    _A = build()


def _job(args):
    i, buf = args
    f = Image.frombytes("RGB", (W, H), buf).convert("RGBA")
    return np.asarray(compose(f, i / FPS, _A).convert("RGB")).tobytes()


def frames():
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", SRC, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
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
        for t in [float(x) for x in sys.argv[2:]] or [4.0, 9.0, 14.0, 19.5, 26.0, 31.5, 41.0, 43.8]:
            sub = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(t), "-i", SRC, "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
            f = Image.frombytes("RGB", (W, H), sub).convert("RGBA")
            compose(f, t, A).convert("RGB").save(os.path.join(base.OUT_DIR, "qc", f"ap-{t:05.2f}s.png"))
        return
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-i", SRC, "-map", "0:v", "-map", "1:a", "-af", "loudnorm=I=-14:TP=-1.5:LRA=9", "-ar", "48000",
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
