"""Animate the owner's "golden butterflies over hands" still (7 s, 9:16, silent).

No AI video generator: code-based motion on the real photo.
- Each butterfly is cut out with a feathered polygon; the plate behind it is inpainted (OpenCV Telea).
- Wings flap: every pixel is assigned to its wing by angle from the body, then compressed toward the body
  along that wing's axis (inverse warp), so the wings fold and open like real flutter; bodies stay sharp.
- The butterflies bob, sway and slowly lift upward; B follows A a beat later.
- Golden fairy dust rises from the cupped palm, swirls, twinkles and dissolves; trails sparkle behind wings.
- Existing bokeh and palm sparkles twinkle (bright-spot mask × per-pixel phase); slow camera push-in.
Hands and jewellery are never warped (outside every mask).

  python3 production/butterflies_alive.py [stills]
"""
import math, os, subprocess, sys
import numpy as np
import cv2
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "brand", "photos", "butterflies", "butterflies-hands.jpg")
OUT = os.path.join(ROOT, "content", "videos", "2026-12-butterflies-alive.mp4")
W, H, FPS, DUR = 1080, 1920, 30, 7.0

src = cv2.cvtColor(cv2.imread(SRC), cv2.COLOR_BGR2RGB)
K = W / src.shape[1]
big = cv2.resize(src, (W, int(round(src.shape[0] * K))), interpolation=cv2.INTER_LANCZOS4)[:H].astype(np.float32)

BUTTERFLIES = [
    {"body": (345, 545), "poly": [(78, 222), (200, 250), (300, 330), (320, 240), (398, 232), (412, 270), (400, 420), (392, 540),
                                  (345, 600), (300, 640), (220, 672), (130, 665), (92, 600), (100, 510), (150, 470), (100, 380)],
     "lift": 70, "phase": 0.0, "rate": 3.1, "sway": 14},
    {"body": (438, 688), "poly": [(415, 380), (445, 395), (480, 470), (500, 550), (560, 470), (640, 430), (700, 424), (706, 480),
                                  (672, 540), (642, 600), (666, 680), (660, 760), (600, 812), (540, 800), (470, 760), (440, 748),
                                  (405, 672), (420, 600), (410, 470)],
     "lift": 45, "phase": 1.3, "rate": 3.4, "sway": 11},
]

yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
plate_mask = np.zeros((H, W), np.uint8)
for b in BUTTERFLIES:
    pts = (np.array(b["poly"], np.float32) * K).astype(np.int32)
    m = np.zeros((H, W), np.uint8)
    cv2.fillPoly(m, [pts], 255)
    m = cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (31, 31)))   # take the full wing edges
    b["mask"] = cv2.GaussianBlur(m, (0, 0), 3.5).astype(np.float32) / 255
    b["bx"], b["by"] = b["body"][0] * K, b["body"][1] * K
    ys, xs = np.nonzero(m)
    ang = np.arctan2(ys - b["by"], xs - b["bx"])
    # two wings: split the angles into two clusters around the body
    a1, a2 = np.percentile(ang, 25), np.percentile(ang, 75)
    for _ in range(8):
        c = np.abs(np.angle(np.exp(1j * (ang - a1)))) < np.abs(np.angle(np.exp(1j * (ang - a2))))
        a1, a2 = np.angle(np.mean(np.exp(1j * ang[c]))), np.angle(np.mean(np.exp(1j * ang[~c])))
    b["axes"] = (a1, a2)
    x0, y0, x1, y1 = xs.min() - 40, ys.min() - 40, xs.max() + 40, ys.max() + 40
    b["box"] = (max(0, x0), max(0, y0), min(W, x1), min(H, y1))
    plate_mask = np.maximum(plate_mask, cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (41, 41))))
small = cv2.resize(big.astype(np.uint8), (W // 2, H // 2))
sm = cv2.resize(plate_mask, (W // 2, H // 2))
plate = cv2.inpaint(small, sm, 25, cv2.INPAINT_TELEA)
plate = cv2.GaussianBlur(cv2.resize(plate, (W, H)).astype(np.float32), (0, 0), 14)
pm = cv2.GaussianBlur(plate_mask, (0, 0), 6).astype(np.float32)[..., None] / 255
plate = big * (1 - pm) + plate * pm

# soft "wing-ness" matte: how much each pixel differs from the clean plate (background → transparent)
diff = np.abs(big - plate).max(-1)
matte = cv2.GaussianBlur(np.clip((diff - 6) / 28, 0, 1), (0, 0), 1.6)
for b_ in BUTTERFLIES:
    b_["mask"] = b_["mask"] * np.maximum(matte, cv2.GaussianBlur(b_["mask"], (0, 0), 1) * 0) 
lum = big.mean(-1)
sparkle = np.clip((lum - 200) / 45, 0, 1) * (1 - np.clip(pm[..., 0] * 2, 0, 1))
rng = np.random.default_rng(1229)
phase = cv2.resize(rng.uniform(0, 6.283, (H // 12, W // 12)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC)

# fairy-dust particles: from the palm (rising) and behind the wings (trails)
N = 520
P = {"x0": rng.uniform(300, 560, N) * K, "y0": rng.uniform(800, 930, N) * K, "t0": rng.uniform(-2.0, DUR, N),
     "life": rng.uniform(1.8, 3.6, N), "vy": rng.uniform(90, 230, N), "sw": rng.uniform(10, 45, N),
     "ph": rng.uniform(0, 6.28, N), "r": rng.choice([1.6, 2.2, 3.0, 4.2], N, p=[0.35, 0.35, 0.2, 0.1]), "who": rng.integers(0, 3, N)}


def glow_dot(img, x, y, r, a):
    R = int(r * 5)
    x0, y0 = int(x) - R, int(y) - R
    if x0 < 0 or y0 < 0 or x0 + 2 * R >= W or y0 + 2 * R >= H:
        return
    g = np.exp(-((np.arange(2 * R)[None, :] - R) ** 2 + (np.arange(2 * R)[:, None] - R) ** 2) / (2 * (r * 1.4) ** 2)).astype(np.float32)
    core = np.exp(-((np.arange(2 * R)[None, :] - R) ** 2 + (np.arange(2 * R)[:, None] - R) ** 2) / (2 * (r * 0.45) ** 2)).astype(np.float32)
    col = np.array([255, 214, 140], np.float32)
    img[y0:y0 + 2 * R, x0:x0 + 2 * R] += a * (g[..., None] * col * 0.55 + core[..., None] * 255 * 0.9)


def butterfly_layer(b, t):
    """Flapped + moved butterfly as (rgb, alpha) on the full frame."""
    f = 0.62 + 0.38 * (0.5 + 0.5 * math.cos(2 * math.pi * b["rate"] * t / 2 + b["phase"])) ** 1.4   # wing opening
    lift = b["lift"] * K * (0.5 - 0.5 * math.cos(math.pi * min(1, t / DUR)))
    dx = b["sway"] * math.sin(t * 1.3 + b["phase"])
    dy = -lift + 8 * math.sin(t * 2.0 + b["phase"])
    x0, y0, x1, y1 = b["box"]
    y0m = max(0, int(y0 - lift - 30))
    X, Y = xx[y0m:y1, x0:x1], yy[y0m:y1, x0:x1]
    bx, by = b["bx"] + dx, b["by"] + dy
    vx, vy = X - bx, Y - by
    ang = np.arctan2(vy, vx)
    a1, a2 = b["axes"]
    d1 = np.abs(np.angle(np.exp(1j * (ang - a1))))
    d2 = np.abs(np.angle(np.exp(1j * (ang - a2))))
    th = np.where(d1 < d2, a1, a2)
    c, s = np.cos(th), np.sin(th)
    along = vx * c + vy * s
    perp = -vx * s + vy * c
    near = np.clip(np.hypot(vx, vy) / (40 * K), 0, 1)          # keep the body itself unwarped
    ff = 1 + (f - 1) * near
    along = along / ff
    sx = b["bx"] + along * c - perp * s
    sy = b["by"] + along * s + perp * c
    rgb = cv2.remap(big, sx.astype(np.float32), sy.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    al = cv2.remap(b["mask"], sx.astype(np.float32), sy.astype(np.float32), cv2.INTER_LINEAR, borderValue=0)
    shade = 0.92 + 0.08 * f                                      # folding wings catch a little less light
    return (y0m, y1, x0, x1), rgb * shade, al, (bx, by, f)


def frame(t):
    img = plate.copy()
    tw = 0.5 + 0.5 * np.sin(t * 4.2 + phase)
    img += sparkle[..., None] * (tw[..., None] * 70 - 15) * np.array([1.0, 0.85, 0.6], np.float32)
    info = []
    for b in BUTTERFLIES:
        (y0, y1, x0, x1), rgb, al, meta = butterfly_layer(b, t)
        reg = img[y0:y1, x0:x1]
        img[y0:y1, x0:x1] = reg * (1 - al[..., None]) + rgb * al[..., None]
        info.append(meta)
    # fairy dust
    for i in range(N):
        age = t - P["t0"][i]
        if not (0 <= age <= P["life"][i]):
            continue
        u = age / P["life"][i]
        who = P["who"][i]
        if who == 2:                                   # rising from the palm
            x = P["x0"][i] + P["sw"][i] * math.sin(age * 2.1 + P["ph"][i])
            y = P["y0"][i] - P["vy"][i] * age - 25 * age * age
        else:                                          # trail behind a butterfly, drifting down
            bx, by, f = info[who]
            x = bx + (P["x0"][i] - 430 * K) * 0.6 + P["sw"][i] * math.sin(age * 1.7 + P["ph"][i])
            y = by + 40 * K + P["vy"][i] * 0.35 * age
        a = math.sin(math.pi * u) * (0.55 + 0.45 * math.sin(age * 9 + P["ph"][i]))
        if a > 0.04:
            glow_dot(img, x, y, P["r"][i] * 1.3, a)
    # gentle camera push-in
    z = 1.0 + 0.05 * (0.5 - 0.5 * math.cos(math.pi * t / DUR))
    M = cv2.getRotationMatrix2D((W / 2, H * 0.52), 0, z)
    img = cv2.warpAffine(np.clip(img, 0, 255), M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    return np.clip(img, 0, 255).astype(np.uint8)


if __name__ == "__main__":
    if sys.argv[1:] == ["stills"]:
        S = "/tmp/claude-0/s/819048754333/scratchpad"
        ims = [Image.fromarray(frame(t)).resize((270, 480)) for t in (0.0, 0.25, 0.5, 3.5, 6.9)]
        c = Image.new("RGB", (270 * len(ims), 480))
        for k, im in enumerate(ims):
            c.paste(im, (k * 270, 0))
        c.save(os.path.join(S, "bf_qc.jpg"))
        Image.fromarray(frame(0.25)).save(os.path.join(S, "bf_full.png"))
    else:
        p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                              "-c:v", "libx264", "-preset", "slow", "-crf", "18", "-pix_fmt", "yuv420p", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
        for i in range(int(DUR * FPS)):
            p.stdin.write(frame(i / FPS).tobytes())
        p.stdin.close()
        p.wait()
        print(OUT)
