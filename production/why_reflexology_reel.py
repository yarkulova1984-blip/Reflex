"""Reel — "Ask Zarina #1: Why did I add reflexology after 10 years of Spanish massage?" (Dec 2026).

Personal Q&A rubric. Zara voice (json2video) with the owner's own story (edited for Canadian clients,
no medical claims). Footage: the owner's 13 animated clips + 4 new stills + her REAL training manual photo
and REAL Foot Reflexology certificate (The Sole Whisperer Reflexology, July 23, 2025).
Open-loop hook at the start ("the answer surprised even me"), payoff at "here's what surprised me",
comment CTA at the end (§50). Type (new): Gilda Display + Figtree + Mrs Saint Delafield.
Music (§46, new): D-flat major, 86 BPM, marimba lead, finger-snaps on 2 & 4, warm sub, vinyl crackle,
wooden knocks on reveals; ducks under the voice.

  python3 production/why_reflexology_reel.py stills [t ...] | video
"""
import json, math, os, subprocess, sys, wave
from multiprocessing import Pool
import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw, ImageFilter, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import oct16_amt_thanksgiving as base  # noqa: E402
from doctor_story_reel import put_shine, slide, drop  # noqa: E402
from oct16_amt_thanksgiving import Text, ease_in_out, ease_out, letters, line, prog, put, put_c, rise, sharp_in, wash, wipe  # noqa: E402

ROOT = base.ROOT
FONTS = base.FONTS
D = os.path.join(ROOT, "brand", "photos", "why-reflexology")
AUD = os.path.join(ROOT, "production", "why_reflexology_audio")
SCR = "/tmp/claude-0/-home-user-Reflex/f74b54ed-c929-5941-94f0-7201420216f3/scratchpad/why_frames"
OUT_DIR = base.OUT_DIR
NAME = "2026-12-ask-zarina-why-reflexology"
W, H, FPS = 1080, 1920, 30
WORDS = json.load(open(os.path.join(AUD, "words.json")))
DURATION = round(WORDS[-1]["e"] + 2.4, 1)
IVORY = (252, 248, 240)
NIGHT = (10, 9, 8)
SAGE = (176, 214, 170)
GOLD_LINE = (226, 194, 136)
base.GOLDS["champ"] = ((252, 238, 208), (226, 194, 140), (168, 130, 78))


def at(word, after=0.0):
    w0 = word.lower().strip(".,?!-")
    for w in WORDS:
        if w["s"] >= after - 0.05 and w["w"].lower().strip(".,?!-") == w0:
            return w["s"]
    raise KeyError(word)


def gd(size):
    return ImageFont.truetype(os.path.join(FONTS, "GildaDisplay-Regular.ttf"), size)


def fg(size, wght=600):
    f = ImageFont.truetype(os.path.join(FONTS, "Figtree[wght].ttf"), size)
    f.set_variation_by_axes([wght])
    return f


def ms(size):
    return ImageFont.truetype(os.path.join(FONTS, "MrsSaintDelafield-Regular.ttf"), size)


def T(txt, fnt, fill, tracking=0):
    return Text(txt, fnt, fill, tracking=tracking, shadow=NIGHT)


# shots: (key, kind, source, start-word-time, move (u0,v0,z0,u1,v1,z1))
CUTS = [
    ("c01", "clip", "clips/c01.mp4", 0.0, (0.5, 0.40, 1.00, 0.5, 0.40, 1.08)),
    ("c05", "clip", "clips/c05.mp4", at("stay") - 0.9, (0.5, 0.50, 1.04, 0.5, 0.50, 1.00)),
    ("c13", "clip", "clips/c13.mp4", at("i", 7.0) - 0.1, (0.30, 0.50, 1.00, 0.34, 0.50, 1.04)),
    ("manual", "img", "manual-nervous-system.jpg", at("heard") - 0.3, (0.25, 0.55, 1.00, 0.30, 0.50, 1.10)),
    ("s1", "img", "s1-studying-home.png", at("long", 12.0) - 0.3, (0.5, 0.42, 1.00, 0.5, 0.45, 1.06)),
    ("s2", "img", "s2-classroom.png", at("decided") - 0.2, (0.5, 0.45, 1.06, 0.5, 0.45, 1.00)),
    ("s4", "img", "s4-framed.png", at("become") - 0.25, (0.5, 0.40, 1.00, 0.5, 0.40, 1.06)),
    ("cert", "cert", "certificate-foot-reflexology.webp", at("certified") + 0.6, None),
    ("c03", "clip", "clips/c03.mp4", at("relax") - 0.4, (0.5, 0.50, 1.00, 0.5, 0.52, 1.06)),
    ("c04", "clip", "clips/c04.mp4", at("and", 23.5) - 0.2, (0.5, 0.50, 1.06, 0.5, 0.50, 1.00)),
    ("c08", "clip", "clips/c08.mp4", at("reflexology", 26.0) - 0.2, (0.5, 0.45, 1.00, 0.5, 0.48, 1.06)),
    ("c11", "clip", "clips/c11.mp4", at("gentle") - 0.2, (0.5, 0.50, 1.00, 0.5, 0.50, 1.04)),
    ("c06", "clip", "clips/c06.mp4", at("designed") - 0.25, (0.5, 0.50, 1.00, 0.5, 0.50, 1.05)),
    ("c02", "clip", "clips/c02.mp4", at("many") - 0.2, (0.5, 0.45, 1.06, 0.5, 0.45, 1.00)),
    ("c12", "clip", "clips/c12.mp4", at("now") - 0.2, (0.62, 0.50, 1.00, 0.60, 0.50, 1.04)),
    ("c07", "clip", "clips/c07.mp4", at("what", 44.5) - 0.2, (0.40, 0.50, 1.00, 0.45, 0.50, 1.00)),
]
STARTS = [c[3] for c in CUTS]
ENDS = STARTS[1:] + [DURATION]
XF = 0.25


def KT(key):
    return STARTS[[c[0] for c in CUTS].index(key)]


class Clip:
    def __init__(self, fn):
        src = os.path.join(D, fn)
        w, h = [int(x) for x in subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
                                                "-of", "csv=p=0", src], capture_output=True, text=True).stdout.strip().split(",")]
        os.makedirs(SCR, exist_ok=True)
        p = os.path.join(SCR, os.path.basename(fn) + ".rgb")
        if not os.path.exists(p):
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-f", "rawvideo", "-pix_fmt", "rgb24", p + ".part"], check=True)
            os.replace(p + ".part", p)
        n = os.path.getsize(p) // (w * h * 3)
        self.f = np.memmap(p, dtype=np.uint8, mode="r", shape=(n, h, w, 3))
        self.n = n

    def frame(self, t):
        L = (self.n - 1) / 24.0
        x = (t * 0.9) % (2 * L)
        x = x if x <= L else 2 * L - x
        k = x * 24.0
        i = min(int(k), self.n - 2)
        a = k - i
        return Image.fromarray((self.f[i].astype(np.float32) * (1 - a) + self.f[i + 1].astype(np.float32) * a).astype(np.uint8))


def crop_move(im, mv, p):
    u0, v0, z0, u1, v1, z1 = mv
    e = ease_in_out(p)
    u, v, z = u0 + (u1 - u0) * e, v0 + (v1 - v0) * e, z0 + (z1 - z0) * e
    s = max(W / im.width, H / im.height) * z
    cw, ch = W / s, H / s
    cx = min(max(u * im.width, cw / 2), im.width - cw / 2)
    cy = min(max(v * im.height, ch / 2), im.height - ch / 2)
    return im.resize((W, H), Image.BILINEAR, box=(cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2))


def cert_plate(im):
    bg = crop_move(im, (0.5, 0.5, 1.0, 0.5, 0.5, 1.0), 0).resize((W // 8, H // 8)).filter(ImageFilter.GaussianBlur(4)).resize((W, H))
    bg = Image.fromarray((np.asarray(bg, np.float32) * 0.42 + np.array([18, 22, 16], np.float32)).clip(0, 255).astype(np.uint8))
    return bg


def frame_img(A, i, t):
    key, kind, src, s, mv = CUTS[i]
    e = ENDS[i]
    p = min(1.0, max(0.0, (t - s + XF) / (e - s + 2 * XF)))
    if kind == "img":
        return crop_move(A["img"][key], mv, p)
    if kind == "cert":
        f = A["cert_bg"].copy()
        c = A["cert"]
        sc = 0.94 + 0.06 * ease_in_out(p)
        cc = c.resize((int(c.width * sc), int(c.height * sc)), Image.LANCZOS)
        f.paste(cc, ((W - cc.width) // 2, int(760 - cc.height / 2)))
        return f
    return crop_move(A["clip"][key].frame(t - s), mv, p)


def background(A, t):
    act = [i for i in range(len(CUTS)) if STARTS[i] - XF <= t < ENDS[i] + XF]
    if len(act) >= 2:
        i1, i2 = act[0], act[1]
        p = (t - (STARTS[i2] - XF)) / (2 * XF)
        a = frame_img(A, i1, t).filter(ImageFilter.GaussianBlur(8 * p))
        b = frame_img(A, i2, t).filter(ImageFilter.GaussianBlur(8 * (1 - p)))
        img = Image.blend(a, b, ease_in_out(p))
    else:
        img = frame_img(A, act[0], t)
    arr = np.asarray(img, np.float32) * A["vig"] + A["grain"][int(t * 15) % 3]
    f = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).convert("RGBA")
    for (x, y, r, ph) in A["bokeh"]:
        put(f, A["bk"][r], x + 30 * math.sin(t * 0.2 + ph) - r, y + 20 * math.cos(t * 0.16 + ph) - r, 0.11 + 0.06 * math.sin(t * 0.9 + ph))
    return f


def build():
    A = {"img": {}, "clip": {}}
    for key, kind, src, *_ in CUTS:
        if kind == "img":
            A["img"][key] = Image.open(os.path.join(D, src)).convert("RGB")
        elif kind == "clip":
            A["clip"][key] = Clip(src)
        else:
            im = Image.open(os.path.join(D, src)).convert("RGB")
            im = im.crop((0, 40, im.width, im.height - 50))            # trim the phone-screenshot bars
            k = 960 / im.width
            A["cert"] = im.resize((960, int(im.height * k)), Image.LANCZOS)
            A["cert_bg"] = cert_plate(A["img"].get("s4") or Image.open(os.path.join(D, "s4-framed.png")).convert("RGB"))
    rng = np.random.default_rng(86)
    A["grain"] = [rng.normal(0, 2.0, (H, W, 1)).astype(np.float32) for _ in range(3)]
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    A["vig"] = (1 - 0.22 * np.clip(((xx - W / 2) / W) ** 2 * 2.4 + ((yy - H / 2) / H) ** 2 * 2.0, 0, 1))[..., None]
    A["bk"] = {}
    for r in (45, 80):
        m = Image.new("L", (2 * r, 2 * r), 0)
        ImageDraw.Draw(m).ellipse((r * 0.2, r * 0.2, r * 1.8, r * 1.8), fill=150)
        im = Image.new("RGBA", (2 * r, 2 * r), (255, 214, 160, 0))
        im.putalpha(m.filter(ImageFilter.GaussianBlur(r * 0.28)))
        A["bk"][r] = im
    A["bokeh"] = [(rng.uniform(0, W), rng.uniform(0, H), int(rng.choice([45, 80])), rng.uniform(0, 6.28)) for _ in range(5)]

    A["ask"] = T("ASK ZARINA  ·  #1", fg(32, 700), IVORY, tracking=10)
    A["why"] = T("Why reflexology", gd(104), IVORY)
    A["after"] = T("after 10 years of massage?", ms(104), "champ")
    A["ten"] = T("10 YEARS", fg(76, 800), IVORY, tracking=18)
    A["span"] = T("of Spanish massage", gd(70), "champ")
    A["stay"] = T("the answer surprised even me", fg(34, 500), IVORY, tracking=2)
    A["new"] = T("something new", ms(140), "champ")
    A["never"] = T("I had never done before", gd(62), IVORY)
    A["trained"] = T("so I trained", ms(140), "champ")
    A["cert1"] = T("CERTIFIED", fg(66, 800), IVORY, tracking=20)
    A["cert2"] = T("Foot Reflexology  ·  2025", gd(62), "champ")
    A["goal"] = [T(w, gd(100), IVORY) for w in ("relax", "unwind", "feel good")]
    A["goal0"] = T("MY GOAL: HELP CLIENTS", fg(32, 700), IVORY, tracking=8)
    A["surp"] = T("what surprised me", ms(132), "champ")
    A["diff1"] = T("A COMPLETELY", fg(58, 800), IVORY, tracking=12)
    A["diff2"] = T("different way", gd(104), "champ")
    A["parts"] = [T(w, fg(66, 800), IVORY, tracking=16) for w in ("FEET", "HANDS", "FACE")]
    A["gentle"] = T("gentle, focused pressure", gd(64), "champ")
    A["calm1"] = T("designed to calm", gd(80), IVORY)
    A["calm2"] = T("the nervous system", ms(116), "champ")
    A["quote"] = T("“the most relaxed I've felt", gd(64), IVORY)
    A["quote2"] = T("in a long time”", gd(64), IVORY)
    A["quote3"] = T("— WHAT MANY CLIENTS TELL ME", fg(28, 600), IVORY, tracking=6)
    A["mm"] = T("MASSAGE  →  muscles", gd(72), IVORY)
    A["rc"] = T("REFLEXOLOGY  →  calm", gd(72), "champ")
    A["next"] = T("What should I tell you next?", gd(70), IVORY)
    A["cmt"] = T("Ask me in the comments", ms(118), "champ")
    A["sig"] = T("ZARINA, RCRT  ·  WINNIPEG", fg(28, 600), IVORY, tracking=6)
    return A


def fade(t, s, e, fi=0.4, fo=0.35):
    return ease_out(prog(t, s, fi)) * (1 - ease_in_out(prog(t, e - fo, fo)))


def low(f, a, y0=1150, k=0.62):
    wash(f, y0, y0 + (H - y0) * 0.4, NIGHT, 0.0, k * a)
    wash(f, y0 + (H - y0) * 0.4, H, NIGHT, k * a, (k + 0.06) * a)


def up(f, a, y1=600, k=0.5):
    wash(f, 0, y1, NIGHT, k * a, 0.0)


def punch(f, tx, y, t0, t, a=1.0, scale=1.12):
    p = prog(t, t0, 0.45)
    if p > 0:
        sharp_in(f, tx, W / 2 - tx.adv / 2, y, p, a, scale_from=scale, blur=10)


def span(key):
    i = [c[0] for c in CUTS].index(key)
    return STARTS[i], ENDS[i]


def frame_at(t, A):
    f = background(A, t)
    cx = W / 2
    s, e = span("c01")
    if t < e + 0.05:
        a = fade(t, 0.15, e)
        low(f, a, 1100)
        letters(f, A["ask"], cx - A["ask"].adv / 2, 1300, 0.2, t, a, step=0.025)
        sharp_in(f, A["why"], cx - A["why"].adv / 2, 1420, prog(t, 0.3, 0.6), a, scale_from=1.06, blur=10)
        wipe(f, A["after"], cx - A["after"].adv / 2, 1540, prog(t, at("after") - 0.2, 0.9), a)
    s, e = span("c05")
    if s <= t < e + 0.05:
        a = fade(t, s, e)
        low(f, a, 1150)
        letters(f, A["ten"], cx - A["ten"].adv / 2, 1390, s + 0.05, t, a, step=0.04)
        rise(f, A["span"], cx - A["span"].adv / 2, 1480, prog(t, s + 0.4, 0.6), a)
        p = ease_out(prog(t, at("answer") - 0.2, 0.5))
        put_c(f, A["stay"], 1560, a * p, dy=10 * (1 - p))
    s, e = span("c13")
    if s <= t < e + 0.05:
        a = fade(t, s, e)
        low(f, a, 1150)
        p = prog(t, at("new") - 0.25, 0.9)
        if p > 0:
            put_shine(f, A["new"], cx - A["new"].adv / 2, 1430 + 10 * (1 - ease_out(p)), a * ease_out(p), prog(t, at("new") + 0.3, 1.2))
        rise(f, A["never"], cx - A["never"].adv / 2, 1530, prog(t, at("never") - 0.2, 0.6), a)
    s, e = span("s1")
    s0 = span("manual")[0]
    if s0 <= t < span("s2")[1] + 0.05:
        a = fade(t, s0, span("s2")[1])
        low(f, a, 1250)
        wipe(f, A["trained"], cx - A["trained"].adv / 2, 1470, prog(t, at("so", 13.0) - 0.15, 0.9), a)
    s, e = span("cert")
    s4 = span("s4")[0]
    if s4 <= t < e + 0.05:
        a = fade(t, s4, e)
        letters(f, A["cert1"], cx - A["cert1"].adv / 2, 1330 if t < s else 1380, s4 + 0.05, t, a, step=0.04)
        if t >= s - 0.1:
            rise(f, A["cert2"], cx - A["cert2"].adv / 2, 1470, prog(t, s, 0.6), a)
        else:
            low(f, a, 1150)
    s, e = span("c03")
    if s <= t < e + 0.05:
        a = fade(t, s, e)
        low(f, a, 1150)
        letters(f, A["goal0"], cx - A["goal0"].adv / 2, 1370, s + 0.05, t, a, step=0.015)
        ws = [("relax", 18.0), ("unwind", 0), ("feel", 21.5)]
        for k, (w, af) in enumerate(ws):
            t0 = at(w, af) - 0.15
            o = 1 - ease_in_out(prog(t, at(ws[k + 1][0], ws[k + 1][1]) - 0.25, 0.2)) if k < 2 else 1.0
            punch(f, A["goal"][k], 1500, t0, t, a * o)
    s, e = span("c04")
    if s <= t < e + 0.05:
        a = fade(t, s, e)
        up(f, a, 600)
        p = prog(t, at("surprised", 24.0) - 0.3, 0.9)
        if p > 0:
            put_shine(f, A["surp"], cx - A["surp"].adv / 2, 400 + 10 * (1 - ease_out(p)), a * ease_out(p), prog(t, at("surprised", 24.0) + 0.3, 1.2))
    s, e = span("c08")
    if s <= t < e + 0.05:
        a = fade(t, s, e)
        low(f, a, 1150)
        slide(f, A["diff1"], cx - A["diff1"].adv / 2, 1400, prog(t, at("completely") - 0.15, 0.5), a, dx=-80)
        wipe(f, A["diff2"], cx - A["diff2"].adv / 2, 1520, prog(t, at("different") - 0.2, 0.8), a)
    s, e = span("c11")
    if s <= t < e + 0.05:
        a = fade(t, s, e)
        up(f, a, 600)
        wipe(f, A["gentle"], cx - A["gentle"].adv / 2, 340, prog(t, at("gentle") - 0.1, 0.8), a)
        ws = ["feet", "hands", "face"]
        for k, w in enumerate(ws):
            t0 = at(w, 30.0) - 0.15
            o = 1 - ease_in_out(prog(t, at(ws[k + 1], 30.0) - 0.15, 0.15)) if k < 2 else 1.0
            punch(f, A["parts"][k], 460, t0, t, a * o)
    s, e = span("c06")
    if s <= t < e + 0.05:
        a = fade(t, s, e)
        up(f, a, 600)
        sharp_in(f, A["calm1"], cx - A["calm1"].adv / 2, 340, prog(t, s + 0.1, 0.6), a, blur=10)
        p = prog(t, at("nervous") - 0.3, 0.8)
        if p > 0:
            put_shine(f, A["calm2"], cx - A["calm2"].adv / 2, 470 + 10 * (1 - ease_out(p)), a * ease_out(p), prog(t, at("nervous") + 0.3, 1.2))
    s, e = span("c02")
    if s <= t < e + 0.05:
        a = fade(t, s, e)
        low(f, a, 1150)
        wipe(f, A["quote"], cx - A["quote"].adv / 2, 1380, prog(t, at("most") - 0.3, 0.8), a)
        wipe(f, A["quote2"], cx - A["quote2"].adv / 2, 1470, prog(t, at("long") - 0.3, 0.7), a)
        letters(f, A["quote3"], cx - A["quote3"].adv / 2, 1550, at("long") + 0.2, t, a, step=0.012)
    s, e = span("c12")
    if s <= t < e + 0.05:
        a = fade(t, s, e)
        low(f, a, 1150)
        slide(f, A["mm"], cx - A["mm"].adv / 2, 1420, prog(t, at("massage", 41.0) - 0.15, 0.5), a, dx=-90)
        slide(f, A["rc"], cx - A["rc"].adv / 2, 1530, prog(t, at("reflexology", 42.8) - 0.15, 0.5), a, dx=90)
    s = span("c07")[0]
    if t >= s:
        a = ease_out(prog(t, s, 0.4))
        low(f, a, 1100, 0.66)
        sharp_in(f, A["next"], cx - A["next"].adv / 2, 1360, prog(t, s + 0.1, 0.6), a, blur=10)
        p = prog(t, at("ask", 46.0) - 0.15, 0.9)
        if p > 0:
            put_shine(f, A["cmt"], cx - A["cmt"].adv / 2, 1480 + 10 * (1 - ease_out(p)), a * ease_out(p), prog(t, at("ask", 46.0) + 0.5, 1.2))
        line(f, cx, 1515, 360 * ease_in_out(prog(t, at("comments") - 0.2, 0.7)), GOLD_LINE, a * 0.85, thick=2)
        p = ease_out(prog(t, at("comments") + 0.2, 0.6))
        put_c(f, A["sig"], 1570, a * p, dy=8 * (1 - p))
    bi = 1 - ease_out(prog(t, 0.0, 0.9))
    bo = ease_in_out(prog(t, DURATION - 1.3, 1.3))
    b = max(bi, bo)
    if b > 0.01:
        f = f.filter(ImageFilter.GaussianBlur(24 * b))
        if bo > 0.01:
            f.alpha_composite(Image.new("RGBA", (W, H), (244, 236, 224, int(70 * bo))))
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
    rng = np.random.default_rng(1986)
    tmp = os.path.join(OUT_DIR, ".why_voice48.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(AUD, "zara-voiceover.mp3"), "-ac", "1", "-ar", str(sr), tmp], check=True)
    v, vsr = sf.read(tmp)
    os.remove(tmp)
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
    BPM = 86
    BEAT = 60 / BPM
    BAR = 4 * BEAT
    hz = lambda m_: 440.0 * 2 ** ((m_ - 69) / 12)   # noqa: E731
    # D-flat major: D♭maj9 · B♭m7 · G♭maj7 · A♭sus
    CH = [(37, [61, 65, 68, 72, 75]), (34, [61, 65, 68, 70, 73]), (42, [61, 65, 66, 70, 73]), (44, [61, 63, 68, 70, 75])]
    MEL = [77, 80, 82, 80, 77, 75, 73, 75, 77, 80, 85, 82, 80, 77, 75, 73]

    def marimba(f0, dur=1.0):
        L = int(dur * sr)
        tt = np.arange(L) / sr
        return (np.sin(2 * np.pi * f0 * tt) + 0.3 * np.sin(2 * np.pi * f0 * 3.9 * tt) * np.exp(-tt * 25)
                + 0.1 * np.sin(2 * np.pi * f0 * 10 * tt) * np.exp(-tt * 60)) * np.exp(-tt * 5.5) * np.clip(tt / 0.002, 0, 1)

    def pad(f0, L):
        tt = np.arange(L) / sr
        return sum(np.sin(2 * np.pi * f0 * k * (1 + 0.002 * (k % 2)) * tt + k) / k ** 1.5 for k in range(1, 6))

    def snap():
        L = int(0.12 * sr)
        x = rng.normal(0, 1, L)
        X = np.fft.rfft(x)
        fr = np.fft.rfftfreq(L, 1 / sr)
        X *= np.exp(-((fr - 2600) / 900) ** 2)
        y = np.fft.irfft(X, L)
        return y / (np.abs(y).max() + 1e-9) * np.exp(-np.arange(L) / sr * 55)

    def knock(f0=440):
        L = int(0.3 * sr)
        tt = np.arange(L) / sr
        return np.sin(2 * np.pi * f0 * tt) * np.exp(-tt * 30) + 0.5 * np.sin(2 * np.pi * f0 * 2.4 * tt) * np.exp(-tt * 50)

    nb = int(DURATION / BAR) + 1
    for b in range(nb):
        root, voi = CH[b % 4]
        t0 = b * BAR
        L = int((BAR + 1.0) * sr)
        tt = np.arange(L) / sr
        env = np.clip(tt / 0.8, 0, 1) * np.clip((BAR + 1.0 - tt) / 0.9, 0, 1)
        for nn in voi[:3]:
            add(t0, 0.014 * env * pad(hz(nn), L))
        tb = np.arange(int(BAR * sr)) / sr
        add(t0, 0.22 * np.sin(2 * np.pi * hz(root) * tb) * np.exp(-tb * 0.7))
        for j in range(8):
            if j in (0, 2, 3, 5, 6):
                add(t0 + j * BEAT / 2, 0.08 * marimba(hz(MEL[(b * 8 + j) % len(MEL)])))
        if t0 >= 1.5:
            for j in (1, 3):
                add(t0 + j * BEAT, 0.06 * snap())
    crackle = np.zeros(n)
    idx = rng.integers(0, n, int(DURATION * 30))
    crackle[idx] = rng.normal(0, 0.35, len(idx))
    crackle = np.convolve(crackle, np.exp(-np.arange(60) / 8), mode="same") * 0.02
    for k0 in [c[3] for c in CUTS][1:]:
        add(k0, 0.05 * knock(380 + 60 * rng.integers(0, 4)))
    music = mus / (np.abs(mus).max() + 1e-9)
    env = np.convolve(np.abs(voice), np.ones(int(0.25 * sr)) / int(0.25 * sr), mode="same")
    env = np.clip(env / (env.max() + 1e-9) * 3, 0, 1)
    gain = 0.30 - 0.17 * env
    st = np.stack([voice + music * gain + crackle, voice + np.roll(music, int(0.011 * sr)) * gain + np.roll(crackle, 977)], 1)
    st *= (np.clip((DURATION - t) / 1.4, 0, 1) * np.clip(t / 0.05, 0, 1))[:, None]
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
        ts = [float(x) for x in sys.argv[2:]] or [s + 1.2 for s in STARTS]
        for s in ts:
            Image.fromarray(frame_at(s, A)).save(os.path.join(OUT_DIR, "qc", f"wr-{s:05.2f}s.png"))
        return
    tmp = os.path.join(OUT_DIR, f".{NAME}.render.mp4")
    wav = os.path.join(OUT_DIR, f".{NAME}.wav")
    synth_audio(wav)
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-i", wav, "-af", "loudnorm=I=-14:TP=-1.5:LRA=9", "-ar", "48000", "-c:v", "libx264", "-preset", "slow", "-crf", "22",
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
    Image.fromarray(frame_at(1.8, A)).save(os.path.join(OUT_DIR, f"{NAME}-cover.jpg"), quality=92)
    print(NAME, DURATION)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "video")
