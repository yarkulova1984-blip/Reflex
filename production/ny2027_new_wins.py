"""v2 (owner: "distorted, floating"): AI table clip, bubbles and bokeh removed; real photos only, gentle camera.
Personal New Year post "New ideas, new wins" (Zarina, RCRT): owner's table clip + 3 photos with her dog.
Text: A new year begins · new ideas · new wins · Happy 2027! · Zarina, RCRT. Text kept off faces (lower band).
Type: DM Serif Display + Tenor Sans + Allison. Living layers: rising champagne bubbles, gold bokeh, slow camera.
Music (new, §46): C-sharp minor -> E major, 124 BPM, marimba + celesta, finger snaps + shaker,
champagne fizz, cork pop and glass clinks on reveals.     python3 production/ny2027_new_wins.py stills|video
"""
import math, os, subprocess, sys, wave
from multiprocessing import Pool
import numpy as np
import cv2
from PIL import Image, ImageFilter, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import oct16_amt_thanksgiving as base  # noqa: E402
from doctor_story_reel import put_shine  # noqa: E402
from oct16_amt_thanksgiving import Text, ease_in_out, ease_out, letters, line, prog, rise, sharp_in, wash, wipe  # noqa: E402
from oct15_pe_thu_sat import ks  # noqa: E402

ROOT = base.ROOT
D = os.path.join(ROOT, "brand", "photos", "ny-2027-table")
OUT_DIR = base.OUT_DIR
NAME = "2027-01-01-new-ideas-new-wins"
W, H, FPS = 1080, 1920, 30
DUR = 26.0
IV, INK, GL = (255, 250, 242), (14, 12, 10), (230, 196, 128)
base.GOLDS["fizz"] = ((255, 242, 210), (236, 198, 124), (164, 116, 46))
CACHE = "/tmp/claude-0/s/819048754333/nyclip"
# scenes: (start, end, kind, source, src_t0)
# v2: only the owner's real photos (the AI-animated table clip warped the glasses -> removed); detail shots are crops
SC = [(0.0, 5.4, "photo", "smile.jpg", 0), (5.1, 10.8, "photo", "kiss1.jpg", 0), (10.5, 16.2, "photo", "kiss2.jpg", 0),
      (15.9, 21.0, "photo", "kiss1.jpg", 0), (20.7, DUR, "photo", "smile.jpg", 0)]
CAM = {0: (1.75, 1.80, .74, .74, .53, .53), 1: (1.0, 1.03, .5, .5, .5, .5), 2: (1.03, 1.0, .5, .5, .5, .5),
       3: (1.70, 1.75, .27, .27, .57, .57), 4: (1.0, 1.03, .5, .5, .5, .5)}


def dms(z):
    return ImageFont.truetype(os.path.join(base.FONTS, "DMSerifDisplay-Regular.ttf"), z)


def dmi(z):
    return ImageFont.truetype(os.path.join(base.FONTS, "DMSerifDisplay-Italic.ttf"), z)


def ten(z):
    return ImageFont.truetype(os.path.join(base.FONTS, "TenorSans-Regular.ttf"), z)


def als(z):
    return ImageFont.truetype(os.path.join(base.FONTS, "Allison-Regular.ttf"), z)


def Tx(s, f, c, tr=0):
    return Text(s, f, c, tracking=tr, shadow=INK)


def cache_clip():
    os.makedirs(CACHE, exist_ok=True)
    p = os.path.join(CACHE, "clip.rgb")
    if not os.path.exists(p):
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(D, "table.mp4"), "-vf", "scale=1080:608", "-r", "30",
                        "-f", "rawvideo", "-pix_fmt", "rgb24", p], check=True)
    n = os.path.getsize(p) // (1080 * 608 * 3)
    return np.memmap(p, np.uint8, "r", shape=(n, 608, 1080, 3))


def build():
    rng = np.random.default_rng(2027)
    A = {"ph": {}}
    for s in ("kiss1.jpg", "kiss2.jpg", "smile.jpg"):
        A["ph"][s] = np.asarray(Image.open(os.path.join(D, s)).convert("RGB").resize((W, H), Image.LANCZOS), np.float32)
    A["grain"] = [rng.normal(0, 1.5, (H, W, 1)).astype(np.float32) for _ in range(3)]
    n = 70
    A["bub"] = {"x": rng.uniform(40, W - 40, n), "y": rng.uniform(0, H, n), "r": rng.uniform(3, 11, n), "v": rng.uniform(60, 160, n),
                "ph": rng.uniform(0, 6.28, n), "a": rng.uniform(0.25, 0.6, n)}
    m = 26
    A["bok"] = {"x": rng.uniform(0, W, m), "y": rng.uniform(0, H, m), "r": rng.uniform(14, 40, m), "ph": rng.uniform(0, 6.28, m)}
    X = {}
    X["h1"] = Tx("2027", dms(300), "fizz")
    X["h2"] = Tx("A NEW YEAR BEGINS", ten(50), IV, 12)
    X["i1"] = Tx("here's to", als(130), "fizz")
    X["i2"] = Tx("new ideas", dms(150), IV)
    X["w1"] = Tx("and", als(130), "fizz")
    X["w2"] = Tx("new wins", dms(150), IV)
    X["hp"] = Tx("Happy", als(170), "fizz")
    X["hy"] = Tx("2027!", dms(220), "fizz")
    X["e1"] = Tx("Happy 2027!", dmi(120), "fizz")
    X["e2"] = Tx("new ideas · new wins", ten(44), IV, 6)
    X["e3"] = Tx("Zarina, RCRT", dms(84), IV)
    A["X"] = X
    return A


def cam(img, t, s, e, z0, z1, cx0, cx1, cy0, cy1):
    p = ease_in_out(prog(t, s, e - s))
    z = z0 + (z1 - z0) * p
    cw, ch = W / z, H / z
    ox = min(max((cx0 + (cx1 - cx0) * p) * W - cw / 2, 0), W - cw)
    oy = min(max((cy0 + (cy1 - cy0) * p) * H - ch / 2, 0), H - ch)
    return cv2.warpAffine(img, np.float32([[z, 0, -ox * z], [0, z, -oy * z]]), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)


def clip_frame(A, t, s, t0):
    c = A["clip"]
    i = min(int((t - s + t0) * FPS), len(c) - 1)
    fg = c[i].astype(np.float32)
    bg = cv2.resize(cv2.GaussianBlur(cv2.resize(fg, (108, 61)), (0, 0), 2), (int(H * 1080 / 608) + 2, H))
    x0 = (bg.shape[1] - W) // 2
    bg = bg[:, x0:x0 + W] * 0.42
    z = 1.0 + 0.05 * prog(t, s, 6)
    fw, fh = int(W * z), int(608 * z)
    f2 = cv2.resize(fg, (fw, fh))[: 608, (fw - W) // 2:(fw - W) // 2 + W]
    y0 = 360
    m = np.ones((608, W, 1), np.float32)
    fe = 50
    m[:fe] *= np.linspace(0, 1, fe)[:, None, None]
    m[-fe:] *= np.linspace(1, 0, fe)[:, None, None]
    bg[y0:y0 + 608] = bg[y0:y0 + 608] * (1 - m) + f2 * m
    return bg


def living(img, A, t):
    b = A["bub"]
    can = np.zeros((H // 2, W // 2), np.float32)
    ys = (b["y"] - b["v"] * t) % H
    xs = b["x"] + 8 * np.sin(t * 2 + b["ph"])
    for x, y, r, a in zip(xs, ys, b["r"], b["a"]):
        cv2.circle(can, (int(x) // 2, int(y) // 2), max(1, int(r / 2)), float(a), 1, cv2.LINE_AA)
        cv2.circle(can, (int(x - r * 0.3) // 2, int(y - r * 0.3) // 2), 1, float(a), -1, cv2.LINE_AA)
    bk = A["bok"]
    bo = np.zeros((H // 4, W // 4), np.float32)
    for x, y, r, ph in zip(bk["x"], (bk["y"] - 20 * t) % H, bk["r"], bk["ph"]):
        cv2.circle(bo, (int(x) // 4, int(y) // 4), int(r / 4), 0.10 + 0.08 * math.sin(t * 1.6 + ph), -1, cv2.LINE_AA)
    bo = cv2.resize(cv2.GaussianBlur(bo, (0, 0), 2.5), (W, H))[..., None]
    can = cv2.resize(cv2.GaussianBlur(can, (0, 0), 0.6), (W, H))[..., None]
    img = img + bo * np.array([255, 214, 140], np.float32)
    return img * (1 - can * 0.8) + can * 0.8 * 250


def base_img(i, t, A):
    s, e, kind, src, t0 = SC[i]
    if kind == "clip":
        img = clip_frame(A, t, s, t0)
    else:
        img = cam(A["ph"][src], t, s, e, *CAM[i])
    return Image.fromarray(np.clip(img + A["grain"][int(t * 15) % 3], 0, 255).astype(np.uint8)).convert("RGBA")


def cx(tx):
    return W / 2 - tx.adv / 2


def band(f, y0, y1, a, k=0.5):
    q = (y1 - y0) * 0.35
    wash(f, y0, y0 + q, INK, 0, k * a)
    wash(f, y0 + q, y1, INK, k * a, k * a * 0.9)


def text(i, f, t, A):
    X = A["X"]
    s, e = SC[i][:2]
    a = ease_out(prog(t, s + 0.2, 0.4)) * (1 - ease_in_out(prog(t, e - 0.6, 0.4))) if i < 4 else ease_out(prog(t, s + 0.2, 0.4))
    if a <= 0.003:
        return
    if i == 0:
        band(f, 1080, 1620, a, 0.55)
        sharp_in(f, X["h1"], cx(X["h1"]), 1370, prog(t, 0.6, 0.9), a, scale_from=1.25, blur=20)
        if t > 1.5:
            put_shine(f, X["h1"], cx(X["h1"]), 1370, a, prog(t, 1.5, 1.3))
        letters(f, X["h2"], cx(X["h2"]), 1480, 1.8, t, a, step=0.04)
    elif i in (1, 2):
        k1, k2 = ("i1", "i2") if i == 1 else ("w1", "w2")
        band(f, 1180, 1640, a, 0.5)
        rise(f, X[k1], cx(X[k1]), 1360, prog(t, s + 0.5, 0.7), a)
        (wipe(f, X[k2], cx(X[k2]), 1510, prog(t, s + 0.9, 0.9), a, soft=90) if i == 1 else
         sharp_in(f, X[k2], cx(X[k2]), 1510, prog(t, s + 0.9, 0.7), a, scale_from=1.2, blur=16))
        line(f, W / 2, 1550, 300 * ease_in_out(prog(t, s + 1.5, 0.7)), GL, a * 0.8)
    elif i == 3:
        band(f, 1100, 1620, a, 0.55)
        p = prog(t, s + 0.4, 0.9)
        if p > 0:
            put_shine(f, X["hp"], cx(X["hp"]) - 20, 1290, a * ease_out(p), prog(t, s + 0.8, 1.2))
        sharp_in(f, X["hy"], cx(X["hy"]), 1500, prog(t, s + 0.9, 0.8), a, scale_from=0.8, blur=18)
        if t > s + 1.8:
            put_shine(f, X["hy"], cx(X["hy"]), 1500, a, prog(t, s + 1.8, 1.3))
    else:
        band(f, 1120, 1640, a, 0.65)
        p = prog(t, s + 0.5, 0.9)
        if p > 0:
            put_shine(f, X["e1"], cx(X["e1"]), 1290, a * ease_out(p), prog(t, s + 1.0, 1.3))
        letters(f, X["e2"], cx(X["e2"]), 1380, s + 1.2, t, a, step=0.03)
        line(f, W / 2, 1430, 260 * ease_in_out(prog(t, s + 1.8, 0.6)), GL, a * 0.8)
        sharp_in(f, X["e3"], cx(X["e3"]), 1530, prog(t, s + 2.0, 0.7), a, blur=10)


def scene(i, t, A):
    f = base_img(i, t, A)
    text(i, f, t, A)
    return f


def frame_at(t, A):
    act = [i for i, sc in enumerate(SC) if sc[0] <= t < sc[1]] or [len(SC) - 1]
    if len(act) == 1:
        f = scene(act[0], t, A)
    else:
        i, j = act[:2]
        s, e = SC[j][0], SC[i][1]
        p = ease_in_out(prog(t, s, e - s))
        a = scene(i, t, A).filter(ImageFilter.GaussianBlur(3 * p))
        b = scene(j, t, A).filter(ImageFilter.GaussianBlur(3 * (1 - p)))
        f = Image.blend(a, b, p)
        f.alpha_composite(Image.new("RGBA", (W, H), (255, 226, 170, int(40 * math.sin(math.pi * p)))))
    bi = 1 - ease_out(prog(t, 0, 1.0))
    bo = ease_in_out(prog(t, DUR - 1.5, 1.5))
    b = max(bi, bo)
    if b > 0.01:
        f = f.filter(ImageFilter.GaussianBlur(22 * b))
        if bo > 0.01:
            f.alpha_composite(Image.new("RGBA", (W, H), (255, 242, 222, int(60 * bo))))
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
    rng = np.random.default_rng(124)
    mus = np.zeros(n)

    def add(at_, sig, g=1.0):
        i = int(at_ * sr)
        if 0 <= i < n:
            k = min(len(sig), n - i)
            mus[i:i + k] += g * sig[:k]
    hz = lambda m: 440.0 * 2 ** ((m - 69) / 12)   # noqa: E731

    def marimba(f0, d=0.9):
        L = int(d * sr)
        tt = np.arange(L) / sr
        return (np.sin(2 * np.pi * f0 * tt) * np.exp(-tt * 6) + 0.35 * np.sin(2 * np.pi * f0 * 4 * tt) * np.exp(-tt * 25)) * np.clip(tt / 0.002, 0, 1)

    def celesta(f0, d=1.5):
        L = int(d * sr)
        tt = np.arange(L) / sr
        return sum(a * np.sin(2 * np.pi * f0 * r * tt) * np.exp(-tt * dc) for r, a, dc in ((1, 1, 3), (2, .4, 5), (3, .15, 8)))

    def noise(L, lo, hi):
        X = np.fft.rfft(rng.normal(0, 1, L))
        fr = np.fft.rfftfreq(L, 1 / sr)
        X *= (fr > lo) & (fr < hi)
        return np.fft.irfft(X, L)

    def snap(g):
        L = int(0.08 * sr)
        tt = np.arange(L) / sr
        return g * noise(L, 1500, 6000) * np.exp(-tt * 70)

    def shaker(g):
        L = int(0.07 * sr)
        tt = np.arange(L) / sr
        return g * noise(L, 5000, 12000) * np.sin(np.pi * tt / 0.07)

    def pop(g):
        L = int(0.25 * sr)
        tt = np.arange(L) / sr
        return g * (np.sin(2 * np.pi * (500 * np.exp(-tt * 18)) * tt) * np.exp(-tt * 25) + 0.5 * noise(L, 200, 3000) * np.exp(-tt * 40))

    def clink(g):
        return g * (celesta(hz(100), 1.2) + 0.6 * celesta(hz(103.3), 1.2))

    BEAT = 60 / 124
    BAR = 4 * BEAT
    CH = [(37, [61, 64, 68, 71]), (33, [61, 64, 69, 73]), (40, [64, 68, 71, 75]), (35, [63, 66, 71, 75])]   # C#m9 · A · E · B
    for b in range(int(DUR / BAR) + 1):
        root, voi = CH[b % 4]
        t0 = b * BAR
        add(t0, 0.09 * ks(hz(root), 1.2, sr, bright=0.4, decay=0.996, seed=b))
        add(t0 + 2.5 * BEAT, 0.06 * ks(hz(root + 7), 0.8, sr, bright=0.4, decay=0.996, seed=b + 90))
        for q in range(8):   # marimba arpeggio in 8ths
            nn = voi[[0, 1, 2, 3, 2, 1, 2, 3][q]] + (12 if q in (3, 7) else 0)
            add(t0 + q * BEAT / 2, 0.05 * marimba(hz(nn)))
        if b >= 1:
            add(t0 + BEAT, snap(0.10))
            add(t0 + 3 * BEAT, snap(0.10))
            for q in range(8):
                add(t0 + q * BEAT / 2 + 0.01, shaker(0.025 if q % 2 else 0.04))
        if b >= 2 and b % 2 == 0:
            for k, nn in enumerate([76, 78, 80, 83]):
                add(t0 + k * BEAT * 0.5 + 2 * BEAT, 0.03 * celesta(hz(nn)))
    L = n
    fizz = noise(L, 3000, 14000) * (rng.random(L) < 0.004) * 0.25
    fizz = np.convolve(fizz, np.exp(-np.arange(200) / 30), "same")
    mus += 0.15 * fizz
    add(0.5, pop(0.25))
    for tt in [1.5, 5.7, 11.5, 16.4, 17.0, 21.3]:
        add(tt, clink(0.04))
    st = np.stack([mus, np.roll(mus, int(0.011 * sr))], 1)
    st *= (np.clip((DUR - t) / 2.0, 0, 1) * np.clip(t / 0.1, 0, 1))[:, None]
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
        for s in [float(x) for x in sys.argv[2:]] or [3.0, 5.4, 8.5, 14.0, 18.5, 24.0]:
            Image.fromarray(frame_at(s, A)).save(os.path.join(OUT_DIR, "qc", f"nw-{s:05.2f}s.png"))
        return
    tmp = os.path.join(OUT_DIR, f".{NAME}.render.mp4")
    wav = os.path.join(OUT_DIR, f".{NAME}.wav")
    synth_audio(wav)
    proc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                             "-i", wav, "-af", "loudnorm=I=-14:TP=-1.5:LRA=9", "-ar", "48000", "-c:v", "libx264", "-preset", "slow", "-crf", "20",
                             "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", tmp], stdin=subprocess.PIPE)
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
    print(out)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "video")
