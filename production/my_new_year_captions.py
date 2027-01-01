"""Personal fun New Year clip: owner's own video (audio kept as is) + playful kinetic captions.
Captions placed off faces: upper band on the relax/salad shots, lower band over clothes/legs on dishes + selfie.
Type: Fraunces (soft, wonky) + Figtree + Allura.   python3 production/my_new_year_captions.py stills|video
"""
import os, subprocess, sys
import numpy as np
from PIL import Image, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import oct16_amt_thanksgiving as base  # noqa: E402
from doctor_story_reel import put_shine  # noqa: E402
from oct16_amt_thanksgiving import Text, ease_in_out, ease_out, prog, rise, sharp_in, wash, wipe  # noqa: E402

ROOT = base.ROOT
SRC = os.path.join(ROOT, "brand", "photos", "my-new-year", "clip.mp4")
OUT = os.path.join(base.OUT_DIR, "2027-01-my-new-year.mp4")
W, H, FPS = 1080, 1920, 30
IV, INK = (255, 250, 240), (20, 14, 10)
base.GOLDS["ny"] = ((255, 240, 205), (236, 196, 120), (168, 118, 48))


def fr(size, wght=600, soft=100, wonk=1):
    f = ImageFont.truetype(os.path.join(base.FONTS, "Fraunces[SOFT,WONK,opsz,wght].ttf"), size)
    f.set_variation_by_axes([72, wght, soft, wonk])
    return f


def fg(size, wght=600):
    f = ImageFont.truetype(os.path.join(base.FONTS, "Figtree[wght].ttf"), size)
    f.set_variation_by_axes([wght])
    return f


def al(size):
    return ImageFont.truetype(os.path.join(base.FONTS, "Allura-Regular.ttf"), size)


def T(s, f, c, tr=0):
    return Text(s, f, c, tracking=tr, shadow=INK)


def fit(s, mk, size, maxw, c, tr=0):
    return base.fit(lambda z: T(s, mk(z), c, tr), size, maxw)


# (start, end, band, [(text, style, anim, delay)])  band: "up" y~300-560 · "low" y~1250-1560
BEATS = [
    (0.2, 2.5, "up", [("my New Year's Eve", "script", "shine", 0.0), ("THE MASTER PLAN", "label", "track", 0.5)]),
    (2.5, 4.0, "up", [("Step 1:", "label", "rise", 0.0), ("feet up", "big", "pop", 0.15)]),
    (4.0, 6.0, "up", [("Step 2:", "label", "rise", 0.0), ("music on", "big", "pop", 0.15), ("(loud enough to skip the chores)", "small", "blur", 0.7)]),
    (6.0, 8.9, "low", [("Step 3:", "label", "rise", 0.0), ("my love does the dishes", "big", "wipe", 0.15), ("dress code: towel", "small", "blur", 0.9)]),
    (8.9, 12.4, "up", [("Step 4:", "label", "rise", 0.0), ("...and makes the salads", "big", "wipe", 0.15)]),
    (12.4, 15.0, "up", [("my job?", "big", "pop", 0.0), ("quality control", "script", "shine", 0.5)]),
    (15.3, 19.6, "low", [("Happy New Year!", "hero", "shine", 0.0), ("from our kitchen to yours", "small", "blur", 0.8)]),
    (19.6, 23.4, "low", [("love each other", "hero", "shine", 0.0)]),
    (23.4, 26.7, "low", [("...and take turns", "big", "rise", 0.0), ("with the dishes", "script", "shine", 0.4)]),
]
STY = {"script": (lambda z: al(z), 150, "ny", 0), "label": (lambda z: fg(z, 700), 44, IV, 10), "big": (lambda z: fr(z, 650), 104, IV, 0),
       "small": (lambda z: fg(z, 500), 40, IV, 1), "hero": (lambda z: fr(z, 700), 128, "ny", 0)}
GAP = {"script": 130, "label": 80, "big": 118, "small": 66, "hero": 140}


def build():
    out = []
    for s, e, band, items in BEATS:
        txs = []
        for txt, st, an, d in items:
            mk, size, col, tr = STY[st]
            txs.append((fit(txt, mk, size, 900, col, tr), st, an, d))
        out.append((s, e, band, txs))
    return out


def draw(f, t, B):
    for s, e, band, txs in B:
        if not (s - 0.1 <= t <= e):
            continue
        a = ease_out(prog(t, s, 0.3)) * (1 - ease_in_out(prog(t, e - 0.35, 0.35)))
        if a <= 0.003:
            continue
        hs = [GAP[st] for _, st, _, _ in txs]
        tot = sum(hs)
        if band == "up":
            y0 = 300
            wash(f, 180, 250, INK, 0.0, 0.35 * a)
            wash(f, 250, 300 + tot + 60, INK, 0.35 * a, 0.0)
        else:
            y0 = 1560 - tot
            wash(f, y0 - 120, y0, INK, 0.0, 0.4 * a)
            wash(f, y0, 1640, INK, 0.4 * a, 0.45 * a)
        y = y0
        for tx, st, an, d in txs:
            y += GAP[st]
            yb = y - (GAP[st] - {"script": 100, "label": 44, "big": 86, "small": 38, "hero": 110}[st]) / 2
            x = W / 2 - tx.adv / 2
            p = prog(t, s + d, 0.55)
            if p <= 0:
                continue
            if an == "rise":
                rise(f, tx, x, yb, p, a)
            elif an == "pop":
                sharp_in(f, tx, x, yb, p, a, scale_from=1.35, blur=10)
            elif an == "wipe":
                wipe(f, tx, x, yb, prog(t, s + d, 0.8), a, soft=70)
            elif an == "blur":
                sharp_in(f, tx, x, yb, p, a, blur=14)
            elif an == "shine":
                put_shine(f, tx, x, yb, a * ease_out(p), prog(t, s + d + 0.3, 1.2))
            elif an == "track":
                sharp_in(f, tx, x, yb, p, a, scale_from=0.9, blur=6)


def frames():
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", SRC, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    i = 0
    while True:
        b = p.stdout.read(W * H * 3)
        if len(b) < W * H * 3:
            break
        yield i / FPS, Image.frombuffer("RGB", (W, H), b).convert("RGBA")
        i += 1


def main(mode):
    B = build()
    if mode == "stills":
        want = [float(x) for x in sys.argv[2:]] or [1.6, 3.5, 5.5, 7.6, 11.0, 14.2, 17.5, 21.5, 25.5]
        os.makedirs(os.path.join(base.OUT_DIR, "qc"), exist_ok=True)
        for t, f in frames():
            for w in want:
                if abs(t - w) < 0.5 / FPS:
                    draw(f, t, B)
                    f.convert("RGB").save(os.path.join(base.OUT_DIR, "qc", f"mny-{w:05.2f}.png"))
        return
    tmp = OUT + ".tmp.mp4"
    enc = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                            "-i", SRC, "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "slow", "-crf", "19", "-pix_fmt", "yuv420p",
                            "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-shortest", "-movflags", "+faststart", tmp], stdin=subprocess.PIPE)
    for t, f in frames():
        draw(f, t, B)
        enc.stdin.write(f.convert("RGB").tobytes())
    enc.stdin.close()
    enc.wait()
    os.replace(tmp, OUT)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", OUT, "-an", "-c:v", "copy", "-movflags", "+faststart", OUT.replace(".mp4", "-silent.mp4")], check=True)
    print(OUT)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "video")
