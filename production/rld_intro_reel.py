"""Reel — "Heavy legs by evening? Meet RLD" — Zarina, RCRT · Reflexology Lymph Drainage.

Voice (§47.8): ElevenLabs Zara via json2video, synced by faster-whisper word timestamps.
Footage: owner's REAL RLD technique video (portrait 720x1280, rotation metadata) + owner's AI stills.
Living layers: glowing lymphatic reflex points on a freeze-frame of the real foot (reflexology concept),
camera moves, warm bokeh + dust, light sweeps on gold words.
Type (new): Cormorant Garamond (display) + Outfit (sans) + Great Vibes (script). Sage · ivory · champagne.
Music (§46, new): A-flat major, 74 BPM: reed/clarinet-like lead, pizzicato-style plucked bass, soft string
pad, flowing-stream texture, kalimba plinks on reveals.
End card is location-neutral (RLD is offered at both approved locations; logo added once the owner picks).

  python3 production/rld_intro_reel.py stills [t ...] | video
"""
import json, math, os, subprocess, sys, wave
from multiprocessing import Pool
import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw, ImageFilter, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import oct16_amt_thanksgiving as base  # noqa: E402
from doctor_story_reel import put_shine, drop, slide  # noqa: E402
from oct16_amt_thanksgiving import Text, bilinear, ease_in_out, ease_out, letters, line, prog, put, put_c, rise, sharp_in, wash, wipe  # noqa: E402
from oct15_pe_thu_sat import ks  # noqa: E402

ROOT = base.ROOT
FONTS = base.FONTS
RD = os.path.join(ROOT, "brand", "photos", "rld-intro")
AUD = os.path.join(ROOT, "production", "rld_intro_audio")
FR = "/tmp/claude-0/-home-user-Reflex/f74b54ed-c929-5941-94f0-7201420216f3/scratchpad/rld_clip.rgb"
OUT_DIR = base.OUT_DIR
NAME = "2026-12-rld-meet-zarina"
W, H, FPS = 1080, 1920, 30
CW, CH = 720, 1280
WORDS = json.load(open(os.path.join(AUD, "words.json")))
DURATION = round(WORDS[-1]["e"] + 3.6, 1)
IVORY = (252, 248, 240)
NIGHT = (10, 12, 10)
SAGE = (168, 214, 180)
GOLD_LINE = (226, 194, 136)
base.GOLDS["champ"] = ((252, 238, 208), (226, 194, 140), (168, 130, 78))


def at(word, after=0.0):
    w0 = word.lower().strip(".,?!-")
    for w in WORDS:
        if w["s"] >= after - 0.05 and w["w"].lower().strip(".,?!-") == w0:
            return w["s"]
    raise KeyError(word)


def cg(size, wght=500, italic=False):
    f = ImageFont.truetype(os.path.join(FONTS, "CormorantGaramond-Italic[wght].ttf" if italic else "CormorantGaramond[wght].ttf"), size)
    f.set_variation_by_axes([wght])
    return f


def out(size, wght=500):
    f = ImageFont.truetype(os.path.join(FONTS, "Outfit[wght].ttf"), size)
    f.set_variation_by_axes([wght])
    return f


def gv(size):
    return ImageFont.truetype(os.path.join(FONTS, "GreatVibes-Regular.ttf"), size)


def T(txt, fnt, fill, tracking=0):
    return Text(txt, fnt, fill, tracking=tracking, shadow=NIGHT)


# scenes: (kind, key, start, end, extra)
SCENES = [
    ("still", "p07", 0.0, 3.30, {}),
    ("still", "p01", 3.10, 8.10, {}),
    ("still", "p01b", 7.90, 11.10, {}),
    ("still", "p08", 10.90, 17.45, {}),
    ("still", "p03b", 17.25, 21.95, {}),
    ("still", "p04", 21.75, 27.10, {}),
    ("clip", "rld", 26.90, 36.40, {"src": 2.0, "speed": 1.0}),
    ("freeze", "rld", 36.20, 40.50, {"src": 45.0}),
    ("clip", "rld2", 40.30, 45.10, {"src": 56.0, "speed": 1.0}),
    ("still", "p06", 44.90, 47.75, {}),
    ("still", "p05", 47.55, 50.75, {}),
    ("still", "p11", 50.55, DURATION, {}),
]
CAMS = {"p07": ("p07.png", 0.50, 0.42, 1.00, 1.07), "p01": ("p01.png", 0.45, 0.30, 1.08, 1.00),
        "p01b": ("p01.png", 0.45, 0.25, 1.15, 1.22), "p03b": ("p03.png", 0.60, 1.00, 1.30, 1.36), "p04": ("p04.png", 0.62, 0.64, 1.34, 1.44),
        "p03": ("p03.png", 0.55, 0.55, 1.04, 1.12), "p08": ("p08.png", 0.50, 0.66, 1.05, 1.00),
        "p06": ("p06.png", 0.50, 0.45, 1.00, 1.08), "p05": ("p05.png", 0.45, 0.66, 1.00, 1.05),
        "p11": ("p11.png", 0.45, 0.40, 1.00, 1.06)}
LYMPH = [(345, 445), (262, 400), (222, 440), (196, 488)]     # toe-web reflexes on the 45 s frame (720x1280)


def build_still(key):
    fn = CAMS[key][0]
    im = Image.open(os.path.join(RD, "stills", fn)).convert("RGB")
    k = max(W / im.width, H / im.height) * 1.1
    big = im.resize((int(im.width * k), int(im.height * k)), Image.LANCZOS)
    return {"arr": np.asarray(big, np.float32), "w": big.width, "h": big.height}


def cam_grid(w, h, u, v, z):
    s = max(W / w, H / h)
    cw, ch = W / s / z, H / s / z
    cx = min(max(u * w, cw / 2), w - cw / 2)
    cy = min(max(v * h, ch / 2), h - ch / 2)
    gx = cx - cw / 2 + np.linspace(0, cw, W, dtype=np.float32)[None, :].repeat(H, 0)
    gy = cy - ch / 2 + np.linspace(0, ch, H, dtype=np.float32)[:, None].repeat(W, 1)
    return gx, gy, (cx - cw / 2, cy - ch / 2, cw / W)


class Clip:
    def __init__(self):
        if not os.path.exists(FR):
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(RD, "clips", "rld-technique.mp4"),
                            "-f", "rawvideo", "-pix_fmt", "rgb24", FR + ".part"], check=True)
            os.replace(FR + ".part", FR)
        n = os.path.getsize(FR) // (CW * CH * 3)
        self.f = np.memmap(FR, dtype=np.uint8, mode="r", shape=(n, CH, CW, 3))
        self.n = n

    def frame(self, ts):
        x = max(0.0, min(ts * 24.0, self.n - 1.001))
        i = int(x)
        a = x - i
        fr = self.f[i].astype(np.float32)
        if a > 0.02:
            fr = fr * (1 - a) + self.f[i + 1].astype(np.float32) * a
        # gentle lift: the technique footage is darker than the stills
        return np.clip((fr - 8) * 1.18 + 6, 0, 255)


def scene_frame(A, i, t):
    kind, key, s, e, ex = SCENES[i]
    p = min(1.0, max(0.0, (t - s) / (e - s)))
    if kind in ("clip", "freeze"):
        ts = ex["src"] + ((t - s) * ex["speed"] if kind == "clip" else 0.0)
        fr = A["clip"].frame(ts)
        z = 1.0 + 0.06 * ease_in_out(p) if kind == "clip" else 1.04 + 0.08 * ease_in_out(p)
        gx, gy, win = cam_grid(CW, CH, 0.5, 0.42 if kind == "freeze" else 0.5, z)
        A["_win"] = win
        return bilinear(fr, gx, gy)
    S = A["S"][key]
    _, u, v, z0, z1 = CAMS[key]
    gx, gy, _ = cam_grid(S["w"], S["h"], u, v, z0 + (z1 - z0) * ease_in_out(p))
    return bilinear(S["arr"], gx, gy)


def background(A, t):
    act = [i for i, sc in enumerate(SCENES) if sc[2] - 1e-3 <= t <= sc[3] + 1e-3]
    if len(act) >= 2:
        i1, i2 = act[-2], act[-1]
        p = (t - SCENES[i2][2]) / max(1e-3, SCENES[i1][3] - SCENES[i2][2])
        a = Image.fromarray(np.clip(scene_frame(A, i1, t), 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(10 * p))
        b = Image.fromarray(np.clip(scene_frame(A, i2, t), 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(10 * (1 - p)))
        img = np.asarray(Image.blend(a, b, ease_in_out(p)), np.float32)
    else:
        img = scene_frame(A, act[0], t)
    img = img * A["vig"] + A["grain"][int(t * 15) % 3]
    f = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).convert("RGBA")
    for (x, y, r, ph) in A["bokeh"]:
        put(f, A["bk"][r], x + 30 * math.sin(t * 0.2 + ph) - r, y + 20 * math.cos(t * 0.16 + ph) - r, 0.13 + 0.07 * math.sin(t * 0.9 + ph))
    for (x, y, spd, ph, a) in A["dust"]:
        put(f, A["mote"], (x + 16 * math.sin(t * 0.5 + ph)) % W, (y - spd * t) % H, a * (0.6 + 0.4 * math.sin(t * 1.3 + ph)))
    return f


def glow_dot(r, color):
    S = int(r * 6)
    m = Image.new("L", (S, S), 0)
    ImageDraw.Draw(m).ellipse((S / 2 - r * 1.6, S / 2 - r * 1.6, S / 2 + r * 1.6, S / 2 + r * 1.6), fill=170)
    im = Image.new("RGBA", (S, S), color + (0,))
    im.putalpha(m.filter(ImageFilter.GaussianBlur(r * 0.9)))
    ImageDraw.Draw(im).ellipse((S / 2 - r * 0.5, S / 2 - r * 0.5, S / 2 + r * 0.5, S / 2 + r * 0.5), fill=(255, 255, 255, 240))
    return im


def point(f, A, x, y, t, t0):
    if t < t0:
        return
    p = ease_out(prog(t, t0, 0.45))
    s = p * (0.84 + 0.16 * math.sin((t - t0) * 3.1))
    d = A["dot"]
    im = d.resize((max(1, int(d.width * s)), max(1, int(d.height * s))), Image.LANCZOS)
    put(f, im, x - im.width / 2, y - im.height / 2, p)
    for k in range(3):
        rp = prog(t, t0 + 0.5 * k, 1.2)
        if 0 < rp < 1:
            S = int(2 * (14 + 56 * ease_out(rp)) + 12)
            ring = Image.new("RGBA", (S, S), (0, 0, 0, 0))
            ImageDraw.Draw(ring).ellipse((6, 6, S - 6, S - 6), outline=SAGE + (int(220 * (1 - rp)),), width=3)
            f.alpha_composite(ring, (int(x - S / 2), int(y - S / 2)))


def build():
    A = {"clip": Clip(), "S": {k: build_still(k) for k in CAMS}}
    rng = np.random.default_rng(74)
    A["grain"] = [rng.normal(0, 2.0, (H, W, 1)).astype(np.float32) for _ in range(3)]
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    A["vig"] = (1 - 0.24 * np.clip(((xx - W / 2) / W) ** 2 * 2.4 + ((yy - H / 2) / H) ** 2 * 2.0, 0, 1))[..., None]
    A["bk"] = {}
    for r in (45, 80):
        m = Image.new("L", (2 * r, 2 * r), 0)
        ImageDraw.Draw(m).ellipse((r * 0.2, r * 0.2, r * 1.8, r * 1.8), fill=150)
        im = Image.new("RGBA", (2 * r, 2 * r), (255, 214, 160, 0))
        im.putalpha(m.filter(ImageFilter.GaussianBlur(r * 0.28)))
        A["bk"][r] = im
    A["bokeh"] = [(rng.uniform(0, W), rng.uniform(0, H), int(rng.choice([45, 80])), rng.uniform(0, 6.28)) for _ in range(6)]
    m = Image.new("L", (14, 14), 0)
    ImageDraw.Draw(m).ellipse((4, 4, 10, 10), fill=220)
    A["mote"] = Image.new("RGBA", (14, 14), (255, 232, 196, 0))
    A["mote"].putalpha(m.filter(ImageFilter.GaussianBlur(1.6)))
    A["dust"] = [(rng.uniform(0, W), rng.uniform(0, H), rng.uniform(8, 24), rng.uniform(0, 6.28), rng.uniform(0.2, 0.55)) for _ in range(34)]
    A["dot"] = glow_dot(13, SAGE)

    A["heavy"] = T("Heavy legs", cg(130, 600), IVORY)
    A["eve"] = T("by evening?", gv(120), "champ")
    A["hi"] = T("Hi, I'm", gv(110), "champ")
    A["zr"] = T("Zarina, RCRT", cg(124, 600), IVORY)
    A["rcrt"] = T("REGISTERED CANADIAN REFLEXOLOGY THERAPIST", out(27, 600), IVORY, tracking=4)
    A["ten"] = T("10 YEARS", out(70, 700), IVORY, tracking=16)
    A["span"] = T("of Spanish massage", cg(80, 500, True), "champ")
    A["refl"] = T("Reflexology", cg(104, 600), IVORY)
    A["mods"] = [T(w, out(52, 700), "champ", tracking=10) for w in ("FOOT", "HAND", "FACIAL", "RLD")]
    A["mas"] = T("MASSAGE", out(64, 700), IVORY, tracking=16)
    A["mus"] = T("relaxes the muscles", cg(84, 500, True), "champ")
    A["rf"] = T("REFLEXOLOGY", out(64, 700), IVORY, tracking=16)
    A["ns"] = T("designed to calm the nervous system", cg(62, 500, True), "champ")
    A["rld1"] = T("Reflexology", cg(110, 600), IVORY)
    A["rld2"] = T("Lymph Drainage", cg(110, 600, True), "champ")
    A["rld3"] = T("RLD", out(54, 700), IVORY, tracking=24)
    A["sk"] = T("DEVELOPED BY SALLY KAY  ·  UK", out(34, 600), IVORY, tracking=6)
    A["lym"] = T("lymphatic reflexes", gv(104), "champ")
    A["concept"] = T("IN REFLEXOLOGY MAPS", out(30, 600), IVORY, tracking=8)
    A["feel"] = [T(w, cg(96, 600, True), "champ") for w in ("lighter", "less puffy", "deeply relaxed")]
    A["say"] = T("MANY CLIENTS SAY THEY FEEL", out(32, 600), IVORY, tracking=6)
    A["stand"] = T("on your feet all day", cg(90, 500, True), IVORY)
    A["sit"] = T("sitting or travelling", cg(90, 500, True), IVORY)
    A["doc"] = T("Medical condition? Check with your doctor first.", out(34, 500), IVORY, tracking=1)
    A["e_rld"] = T("Reflexology Lymph Drainage", cg(78, 600), IVORY)
    A["e_zr"] = T("with Zarina, RCRT", gv(104), "champ")
    A["e_dm"] = T("SEND ME A DM", out(48, 700), IVORY, tracking=16)
    A["e_wpg"] = T("WINNIPEG", out(32, 600), IVORY, tracking=14)
    return A


def fade(t, s, e, fi=0.45, fo=0.4):
    return ease_out(prog(t, s, fi)) * (1 - ease_in_out(prog(t, e - fo, fo)))


def low(f, a, y0=1150, k=0.6):
    wash(f, y0, y0 + (H - y0) * 0.4, NIGHT, 0.0, k * a)
    wash(f, y0 + (H - y0) * 0.4, H, NIGHT, k * a, (k + 0.08) * a)


def up(f, a, y1=640, k=0.5):
    wash(f, 0, y1, NIGHT, k * a, 0.0)


def frame_at(t, A):
    f = background(A, t)
    cx = W / 2
    # 1 hook — face in the upper third, feet low: text in the lower band over the sofa
    if t < 3.35:
        a = fade(t, 0, 3.3, 0.5, 0.35)
        low(f, a, 1100)
        sharp_in(f, A["heavy"], cx - A["heavy"].adv / 2, 1380, prog(t, 0.25, 0.7), a, scale_from=1.05, blur=10)
        wipe(f, A["eve"], cx - A["eve"].adv / 2, 1510, prog(t, at("by") - 0.3, 0.9), a)
    # 2 hi, I'm Zarina
    if 3.1 <= t < 8.15:
        a = fade(t, 3.1, 8.1)
        low(f, a, 1150)
        wipe(f, A["hi"], cx - A["hi"].adv / 2, 1340, prog(t, at("hi,") - 0.1 if False else 3.3, 0.8), a)
        sharp_in(f, A["zr"], cx - A["zr"].adv / 2, 1460, prog(t, at("i'm") - 0.1, 0.7), a, blur=10)
        letters(f, A["rcrt"], cx - A["rcrt"].adv / 2, 1530, at("registered") - 0.1, t, a, step=0.012)
    # 3 ten years Spanish massage
    if 7.9 <= t < 11.15:
        a = fade(t, 7.9, 11.1)
        low(f, a, 1150)
        letters(f, A["ten"], cx - A["ten"].adv / 2, 1420, at("10") - 0.25, t, a, step=0.04)
        p = prog(t, at("spanish") - 0.1, 0.8)
        if p > 0:
            put_shine(f, A["span"], cx - A["span"].adv / 2, 1520, a * ease_out(p), prog(t, at("spanish") + 0.5, 1.2))
    # 4 reflexology + modalities, one at a time
    if 10.9 <= t < 17.5:
        a = fade(t, 10.9, 17.45)
        wash(f, 660, 800, NIGHT, 0.0, 0.42 * a)
        wash(f, 800, 1000, NIGHT, 0.42 * a, 0.0)
        sharp_in(f, A["refl"], cx - A["refl"].adv / 2, 840, prog(t, at("reflexology", 11.0) - 0.1, 0.7), a, blur=10)
        keys = [("foot", 13.0), ("hand", 13.4), ("facial", 14.0), ("lymph", 15.5)]
        for k, (w, af) in enumerate(keys):
            t0 = at(w, af) - 0.15
            o = 1 - ease_in_out(prog(t, at(keys[k + 1][0], keys[k + 1][1]) - 0.25, 0.2)) if k < 3 else 1.0
            tx = A["mods"][k]
            sharp_in(f, tx, cx - tx.adv / 2, 940, prog(t, t0, 0.4), a * o, scale_from=1.1, blur=8)
    # 5 massage — face & hands mid; text in lower band over the towel
    if 17.25 <= t < 22.0:
        a = fade(t, 17.25, 21.95)
        up(f, a, 560)
        slide(f, A["mas"], cx - A["mas"].adv / 2, 350, prog(t, at("massage", 19.0) - 0.15, 0.6), a, dx=-80)
        wipe(f, A["mus"], cx - A["mus"].adv / 2, 450, prog(t, at("relaxes") - 0.1, 0.9), a)
    # 6 reflexology — face top, feet lower-middle: text in upper band above the head
    if 21.75 <= t < 27.15:
        a = fade(t, 21.75, 27.1)
        up(f, a, 520)
        slide(f, A["rf"], cx - A["rf"].adv / 2, 310, prog(t, at("reflexology", 21.0) - 0.15, 0.6), a, dx=80)
        wipe(f, A["ns"], cx - A["ns"].adv / 2, 395, prog(t, at("calm") - 0.3, 1.0), a)
    # 7 RLD title on the real footage — text low, the foot stays clear
    if 26.9 <= t < 36.45:
        a = fade(t, 26.9, 36.4)
        low(f, a, 1150, 0.62)
        sw = at("it's", 31.0) - 0.2
        a1 = a * (1 - ease_in_out(prog(t, sw + 1.8, 0.35)))
        sharp_in(f, A["rld1"], cx - A["rld1"].adv / 2, 1330, prog(t, at("reflexology", 28.0) - 0.1, 0.7), a1, blur=10)
        p = prog(t, at("lymph", 29.0) - 0.1, 0.8)
        if p > 0:
            put_shine(f, A["rld2"], cx - A["rld2"].adv / 2, 1450 + 10 * (1 - ease_out(p)), a1 * ease_out(p), prog(t, at("lymph", 29.0) + 0.5, 1.3))
        letters(f, A["rld3"], cx - A["rld3"].adv / 2, 1540, at("rld.") - 0.1, t, a1, step=0.08)
        a2 = a * ease_out(prog(t, sw + 2.0, 0.4))
        letters(f, A["sk"], cx - A["sk"].adv / 2, 1470, at("developed") - 0.05, t, a2, step=0.015)
    # 8 freeze frame: glowing lymphatic reflex points between the toes (reflexology concept)
    if 36.2 <= t < 40.55:
        a = fade(t, 36.2, 40.5)
        x0, y0, sc = A.get("_win", (0, 0, 1))
        tp = at("reflexes") - 0.2
        for j, (px, py) in enumerate(LYMPH):
            point(f, A, (px - x0) / sc, (py - y0) / sc, t, tp + 0.35 * j)
        low(f, a, 1200, 0.6)
        wipe(f, A["lym"], cx - A["lym"].adv / 2, 1440, prog(t, at("lymphatic") - 0.3, 0.9), a)
        letters(f, A["concept"], cx - A["concept"].adv / 2, 1530, at("lymphatic") + 0.2, t, a, step=0.02)
    # 9 how clients feel — one word at a time
    if 40.3 <= t < 45.15:
        a = fade(t, 40.3, 45.1)
        low(f, a, 1150, 0.62)
        letters(f, A["say"], cx - A["say"].adv / 2, 1380, at("many") - 0.05, t, a, step=0.015)
        ws = [("lighter,", 41.5), ("less", 42.5), ("deeply", 43.3)]
        for k, (w, af) in enumerate(ws):
            t0 = at(w, af) - 0.15
            o = 1 - ease_in_out(prog(t, at(ws[k + 1][0], ws[k + 1][1]) - 0.25, 0.2)) if k < 2 else 1.0
            tx = A["feel"][k]
            sharp_in(f, tx, cx - tx.adv / 2, 1510, prog(t, t0, 0.45), a * o, scale_from=1.08, blur=9)
    # 10 who it suits
    if 44.9 <= t < 47.8:
        a = fade(t, 44.9, 47.75)
        low(f, a, 1250)
        wipe(f, A["stand"], cx - A["stand"].adv / 2, 1480, prog(t, at("stand") - 0.3, 0.9), a)
    if 47.55 <= t < 50.8:
        a = fade(t, 47.55, 50.75)
        up(f, a, 560)
        wipe(f, A["sit"], cx - A["sit"].adv / 2, 340, prog(t, 47.7, 0.9), a)
    # 11 medical note
    if 50.55 <= t < 53.75:
        a = fade(t, 50.55, 53.7)
        low(f, a, 1300, 0.62)
        p = ease_out(prog(t, at("if", 50.5) - 0.1, 0.5))
        put_c(f, A["doc"], 1500, a * p, dy=10 * (1 - p))
    # 12 end card
    if t >= 53.5:
        a = ease_out(prog(t, 53.5, 0.7))
        fr = ease_in_out(prog(t, 53.6, 1.0))
        if fr > 0.01:
            lowp = f.crop((0, 1000, W, H)).filter(ImageFilter.GaussianBlur(18 * fr))
            ramp = np.clip(np.arange(H - 1000, dtype=np.float32) / 200.0, 0, 1)[:, None].repeat(W, 1)
            f.paste(lowp, (0, 1000), Image.fromarray((ramp * 255).astype(np.uint8), "L"))
        wash(f, 1000, 1200, NIGHT, 0.0, 0.72 * a)
        wash(f, 1200, H, NIGHT, 0.72 * a, 0.8 * a)
        sharp_in(f, A["e_rld"], cx - A["e_rld"].adv / 2, 1260, prog(t, 53.7, 0.7), 1.0, blur=10)
        p = prog(t, 54.1, 0.9)
        if p > 0:
            put_shine(f, A["e_zr"], cx - A["e_zr"].adv / 2, 1370 + 10 * (1 - ease_out(p)), ease_out(p), prog(t, 54.6, 1.3))
        line(f, cx, 1415, 380 * ease_in_out(prog(t, 54.5, 0.7)), GOLD_LINE, 0.85, thick=2)
        letters(f, A["e_dm"], cx - A["e_dm"].adv / 2, 1495, at("send") - 0.1, t, step=0.04)
        p = ease_out(prog(t, 55.2, 0.6))
        put_c(f, A["e_wpg"], 1565, p, dy=10 * (1 - p))
    bi = 1 - ease_out(prog(t, 0.0, 1.0))
    bo = ease_in_out(prog(t, DURATION - 1.5, 1.5))
    b = max(bi, bo)
    if b > 0.01:
        f = f.filter(ImageFilter.GaussianBlur(24 * b))
        if bo > 0.01:
            f.alpha_composite(Image.new("RGBA", (W, H), (244, 236, 224, int(80 * bo))))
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
    rng = np.random.default_rng(1974)
    tmp = os.path.join(OUT_DIR, ".rldi_voice48.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(AUD, "zara-voiceover.mp3"), "-ac", "1", "-ar", str(sr), tmp], check=True)
    v, vsr = sf.read(tmp)
    os.remove(tmp)
    assert vsr == sr
    voice = np.zeros(n)
    m = min(len(v), n)
    voice[:m] = v[:m]
    voice = voice / (np.abs(voice).max() + 1e-9) * 0.95
    mus = np.zeros(n)

    def add(at_, sig):
        i = int(at_ * sr)
        if i >= n:
            return
        if i < 0:
            sig, i = sig[-i:], 0
        k = min(len(sig), n - i)
        mus[i:i + k] += sig[:k]

    BPM = 74
    BEAT = 60 / BPM
    BAR = 4 * BEAT
    hz = lambda m_: 440.0 * 2 ** ((m_ - 69) / 12)   # noqa: E731
    # A-flat major: A♭maj9 · Fm7 · D♭maj7 · E♭sus
    CH = [(44, [60, 63, 67, 70]), (41, [60, 63, 65, 68]), (49, [60, 61, 65, 68]), (39, [58, 63, 65, 70])]
    MEL = [75, 77, 79, 75, 72, 75, 77, None, 80, 79, 77, 75, 77, 72, 75, None]

    def reed(f0, dur):
        L = int(dur * sr)
        tt = np.arange(L) / sr
        vib = 1 + 0.004 * np.sin(2 * np.pi * 5.0 * tt) * np.clip(tt / 0.4, 0, 1)
        ph = 2 * np.pi * f0 * np.cumsum(vib) / sr
        sig = sum(np.sin(k * ph) / k for k in (1, 3, 5, 7)) * 0.8 + 0.08 * np.sin(2 * ph)
        env = np.clip(tt / 0.08, 0, 1) * np.clip((dur - tt) / 0.25, 0, 1)
        return sig * env

    def pad(f0, L):
        tt = np.arange(L) / sr
        return sum(np.sin(2 * np.pi * f0 * k * (1 + 0.002 * (k % 2)) * tt + k) / k ** 1.5 for k in range(1, 7))

    def kalimba(f0):
        L = int(1.6 * sr)
        tt = np.arange(L) / sr
        return (np.sin(2 * np.pi * f0 * tt) + 0.35 * np.sin(2 * np.pi * f0 * 5.4 * tt) * np.exp(-tt * 18)) * np.exp(-tt * 3.5) * np.clip(tt / 0.002, 0, 1)

    nb = int(DURATION / BAR) + 1
    for b in range(nb):
        root, voi = CH[b % 4]
        t0 = b * BAR
        L = int((BAR + 1.2) * sr)
        tt = np.arange(L) / sr
        env = np.clip(tt / 1.1, 0, 1) * np.clip((BAR + 1.2 - tt) / 1.0, 0, 1)
        for nn in voi[:3]:
            add(t0 - 0.2, 0.015 * env * pad(hz(nn), L))
        for j in (0, 2, 2.5):
            add(t0 + j * BEAT, 0.16 * ks(hz(root + (7 if j == 2.5 else 0)), 1.2, sr, bright=0.3, decay=0.992, seed=b * 3 + int(j * 2)))
        for j in range(4):
            nn = MEL[(b * 4 + j) % len(MEL)]
            if nn is not None and b % 2 == 1:
                add(t0 + j * BEAT, 0.045 * reed(hz(nn), BEAT * 0.95))
    stream = rng.normal(0, 1, n)
    X = np.fft.rfft(stream)
    fr = np.fft.rfftfreq(n, 1 / sr)
    X *= np.exp(-((fr - 2200) / 1400) ** 2)
    stream = np.fft.irfft(X, n)
    stream = stream / (np.abs(stream).max() + 1e-9) * (0.6 + 0.4 * np.sin(2 * np.pi * t / 3.3) * np.sin(2 * np.pi * t / 1.7)) * 0.06
    for at_ in [0.25, 3.3, at("10") - 0.25, at("reflexology", 11.0) - 0.1, at("massage", 19.0) - 0.15, at("reflexology", 21.0) - 0.15,
                at("reflexology", 28.0) - 0.1, at("reflexes") - 0.2, at("lighter,") - 0.15, at("send") - 0.1]:
        add(at_, 0.10 * kalimba(hz(87)) + 0.06 * kalimba(hz(94)))
    music = mus / (np.abs(mus).max() + 1e-9)
    env = np.convolve(np.abs(voice), np.ones(int(0.25 * sr)) / int(0.25 * sr), mode="same")
    env = np.clip(env / (env.max() + 1e-9) * 3, 0, 1)
    gain = 0.30 - 0.17 * env
    st = np.stack([voice + music * gain + stream, voice + np.roll(music, int(0.011 * sr)) * gain + np.roll(stream, 1777)], 1)
    st *= (np.clip((DURATION - t) / 1.5, 0, 1) * np.clip(t / 0.05, 0, 1))[:, None]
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
        ts = [float(x) for x in sys.argv[2:]] or [2.4, 6.8, 10.4, 15.0, 20.8, 25.5, 31.0, 34.6, 38.5, 43.0, 46.6, 49.5, 52.5, 57.0]
        for s in ts:
            Image.fromarray(frame_at(s, A)).save(os.path.join(OUT_DIR, "qc", f"ri-{s:05.2f}s.png"))
        return
    tmp = os.path.join(OUT_DIR, f".{NAME}.render.mp4")
    wav = os.path.join(OUT_DIR, f".{NAME}.wav")
    synth_audio(wav)
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-i", wav, "-af", "loudnorm=I=-14:TP=-1.5:LRA=9", "-ar", "48000", "-c:v", "libx264", "-preset", "slow", "-crf", "23",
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
    A = build()
    Image.fromarray(frame_at(2.4, A)).save(os.path.join(OUT_DIR, f"{NAME}-cover.jpg"), quality=92)
    print(NAME, DURATION)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "video")
