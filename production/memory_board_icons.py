"""Draw small gold-ink story icons on the blank cards of Zarina's memory-board frame (New Year 2027 film, frame 09).
Icons (no words, §22): baby footprints · graduation cap · heart · engagement ring · wedding rings · open book.
Multiplied onto the paper so the photo's light and texture stay; supersampled for clean fine lines."""
import math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "brand/photos/new-year-stories/09.png")
OUT = os.path.join(ROOT, "brand/photos/new-year-stories/09-icons.png")
SS = 8
INK = (150, 104, 40)


def canvas(sz):
    im = Image.new("L", (sz * SS, sz * SS), 0)
    return im, ImageDraw.Draw(im), sz * SS


def heart(sz):
    im, d, S = canvas(sz)
    pts = []
    for i in range(200):
        t = 2 * math.pi * i / 200
        x = 16 * math.sin(t) ** 3
        y = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
        pts.append((S / 2 + x * S / 38, S / 2 - y * S / 38 - S * 0.03))
    d.line(pts + [pts[0]], fill=255, width=int(S * 0.06), joint="curve")
    return im


def ring(sz):
    im, d, S = canvas(sz)
    w = int(S * 0.06)
    r = S * 0.27
    cx, cy = S / 2, S * 0.62
    d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=255, width=w)
    g = S * 0.12
    top = cy - r - g * 1.15
    d.polygon([(cx - g, top), (cx + g, top), (cx + g * 1.35, top + g * 0.45), (cx, cy - r + w * 0.3), (cx - g * 1.35, top + g * 0.45)], outline=255, width=w)
    d.line((cx - g * 1.35, top + g * 0.45, cx + g * 1.35, top + g * 0.45), fill=255, width=max(1, w // 2))
    for a in (-35, 0, 35):  # sparkle rays
        x0, y0 = cx + math.sin(math.radians(a)) * g * 2.0, top - g * 0.3 - math.cos(math.radians(a)) * g * 0.2
        x1, y1 = cx + math.sin(math.radians(a)) * g * 2.9, top - g * 0.3 - math.cos(math.radians(a)) * g * 1.1
        d.line((x0, y0, x1, y1), fill=255, width=max(1, w // 2))
    return im


def rings(sz):
    im, d, S = canvas(sz)
    w = int(S * 0.09)
    r = S * 0.22
    for cx in (S * 0.38, S * 0.62):
        d.ellipse((cx - r, S / 2 - r, cx + r, S / 2 + r), outline=255, width=w)
    return im


def cap(sz):
    im, d, S = canvas(sz)
    w = int(S * 0.055)
    cx, cy = S / 2, S * 0.40
    a, b = S * 0.42, S * 0.17
    d.polygon([(cx - a, cy), (cx, cy - b), (cx + a, cy), (cx, cy + b)], outline=255, width=w)
    d.arc((cx - S * 0.25, cy - S * 0.05, cx + S * 0.25, cy + S * 0.38), 0, 180, fill=255, width=w)
    d.line((cx - S * 0.25, cy + S * 0.06, cx - S * 0.25, cy + S * 0.18), fill=255, width=w)
    d.line((cx + S * 0.25, cy + S * 0.06, cx + S * 0.25, cy + S * 0.18), fill=255, width=w)
    d.line((cx, cy, cx + a * 0.75, cy + S * 0.05), fill=255, width=max(1, w * 2 // 3))
    tx = cx + a * 0.75
    d.line((tx, cy + S * 0.05, tx, cy + S * 0.30), fill=255, width=max(1, w * 2 // 3))
    d.polygon([(tx - S * 0.04, cy + S * 0.30), (tx + S * 0.04, cy + S * 0.30), (tx + S * 0.06, cy + S * 0.42), (tx - S * 0.06, cy + S * 0.42)], fill=255)
    return im


def feet(sz):
    """Two baby footprints: rounded ball + smaller heel joined by a narrow arch, five toes hugging the ball, big toe inside."""
    im, d, S = canvas(sz)
    for sx, sy, m in ((S * 0.31, S * 0.46, 1), (S * 0.69, S * 0.56, -1)):   # m: 1 = left foot (big toe on the right)
        bw, bh = S * 0.115, S * 0.13
        d.ellipse((sx - bw, sy - bh, sx + bw, sy + bh), fill=255)                       # ball
        hx, hy = sx - m * S * 0.02, sy + S * 0.23
        d.ellipse((hx - S * 0.075, hy - S * 0.08, hx + S * 0.075, hy + S * 0.08), fill=255)  # heel
        d.polygon([(sx - bw * 0.85, sy + bh * 0.3), (sx + bw * 0.85, sy + bh * 0.3),
                   (hx + S * 0.07, hy - S * 0.02), (hx - S * 0.07, hy - S * 0.02)], fill=255)  # arch
        toes = [(0.085, -0.175, 0.045), (0.025, -0.205, 0.034), (-0.030, -0.200, 0.029), (-0.075, -0.180, 0.025), (-0.110, -0.145, 0.021)]
        for dx, dy, r in toes:
            x = sx + m * dx * S
            d.ellipse((x - r * S, sy + dy * S - r * S, x + r * S, sy + dy * S + r * S), fill=255)
    return im


def book(sz):
    im, d, S = canvas(sz)
    w = int(S * 0.06)
    cx, top, bot = S / 2, S * 0.30, S * 0.72
    for s in (-1, 1):
        pts = [(cx, top + S * 0.04)] + [(cx + s * S * 0.42 * u, top + S * 0.04 - S * 0.07 * math.sin(math.pi * u)) for u in np.linspace(0, 1, 30)][1:]
        pts += [(cx + s * S * 0.42, bot)] + [(cx + s * S * 0.42 * (1 - u), bot - S * 0.06 * math.sin(math.pi * u) + S * 0.04 * u) for u in np.linspace(0, 1, 30)][1:]
        d.line(pts, fill=255, width=w, joint="curve")
    d.line((cx, top + S * 0.04, cx, bot + S * 0.04), fill=255, width=w)
    return im


# card: (icon, centre x, centre y, size px, rotation deg) in the original 941 x 1672 frame
CARDS = [(ring, 838, 236, 78, -2), (heart, 849, 430, 58, -3), (book, 739, 292, 40, 0),
         (cap, 900, 724, 60, 0), (feet, 810, 794, 50, -2), (rings, 739, 655, 24, 0)]


def main():
    im = Image.open(SRC).convert("RGB")
    k = im.width / 941
    arr = np.asarray(im, np.float32)
    ink = np.zeros(arr.shape[:2], np.float32)
    for fn, x, y, sz, rot in CARDS:
        s = int(sz * k)
        m = fn(s).rotate(rot, resample=Image.BICUBIC).resize((s, s), Image.LANCZOS).filter(ImageFilter.GaussianBlur(0.35))
        x0, y0 = int(x * k - s / 2), int(y * k - s / 2)
        ink[y0:y0 + s, x0:x0 + s] = np.maximum(ink[y0:y0 + s, x0:x0 + s], np.asarray(m, np.float32) / 255)
    # keep ink only on bright paper (never on fingers or pins)
    lum = arr.mean(-1)
    paper = np.clip((lum - 128) / 15, 0, 1) * np.clip((arr[..., 1] / (arr[..., 0] + 1) - 0.72) / 0.04, 0, 1)
    # the bottom card sits in the arm's warm shadow: there, keep ink wherever it is lighter than the cork around it
    y0, y1, x0, x1 = [int(v * k) for v in (752, 836, 778, 841)]
    paper[y0:y1, x0:x1] = np.clip((lum[y0:y1, x0:x1] - 100) / 15, 0, 1)
    y0, y1, x0, x1 = [int(v * k) for v in (635, 676, 719, 750)]
    paper[y0:y1, x0:x1] = np.clip((lum[y0:y1, x0:x1] - 110) / 15, 0, 1) * np.clip((arr[y0:y1, x0:x1, 1] / (arr[y0:y1, x0:x1, 0] + 1) - 0.70) / 0.03, 0, 1)
    a = (ink * paper * 0.92)[..., None]
    col = np.array(INK, np.float32)
    out = arr * (1 - a) + (arr * col / 255) * a
    # faint gold sheen on the strokes
    out += a * 18 * np.array([1.0, 0.8, 0.4], np.float32)
    Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(OUT)
    print(OUT)


if __name__ == "__main__":
    main()
