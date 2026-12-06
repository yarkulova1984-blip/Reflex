"""RLD Reel v2 — "One tiny place almost nobody touches" (owner feedback, Dec 2026).

Changes vs v1: open-loop hook at the start + loop hook at the end (the final shot is the opening shot, so
the Reel replays seamlessly); payoff = the owner's REAL footage of her fingers working between the toes,
speed-ramped, with a freeze-frame glow at the fingertip; much more real footage; no medical disclaimer
(owner's call: gentle, natural therapy, no medical claims made); CTA = SAVE + rewatch (no "DM").
Effects: spotlight teaser, focus pulls, speed ramp, freeze + glow + ring pulses, light sweeps over the
footage, kinetic word punches, warm bokeh, film grain.
Voice: Zara (json2video), tempo 1.05 without pitch change (keeps the Reel under 60 s).
Type: Cormorant Garamond + Outfit + Great Vibes.  Music: v1's A-flat / 74 BPM bed re-voiced at 78 BPM.

  python3 production/rld_intro_v2.py stills [t ...] | video
"""
import json, math, os, subprocess, sys
from multiprocessing import Pool
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rld_intro_reel as v1  # noqa: E402
from rld_intro_reel import T, cg, out, gv, cam_grid, glow_dot, fade, low, up, NIGHT, IVORY, SAGE, GOLD_LINE, W, H, FPS, CW, CH  # noqa: E402
from oct16_amt_thanksgiving import bilinear, ease_in_out, ease_out, letters, line, prog, put, put_c, rise, sharp_in, wash, wipe  # noqa: E402
from doctor_story_reel import put_shine, slide, drop  # noqa: E402

AUD = os.path.join(v1.ROOT, "production", "rld_intro_v2_audio")
OUT_DIR = v1.OUT_DIR
NAME = "2026-12-rld-meet-zarina-v2"
TEMPO = 1.05
WORDS = [dict(w, s=w["s"] / TEMPO, e=w["e"] / TEMPO) for w in json.load(open(os.path.join(AUD, "words.json")))]
DURATION = round(WORDS[-1]["e"] + 2.6, 1)
TIP = (348, 342)        # fingertip in the toe web, src 82.0 s (720x1280)


def at(word, after=0.0):
    w0 = word.lower().strip(".,?!-")
    for w in WORDS:
        if w["s"] >= after - 0.05 and w["w"].lower().strip(".,?!-") == w0:
            return w["s"]
    raise KeyError(word)


A_ = at
t_hi = at("hi")
t_mas = at("massage", 20.0 / TEMPO)
t_refl = at("reflexology", 22.0 / TEMPO)
t_rld = at("reflexology", 25.5 / TEMPO)
t_here = at("and", 37.5 / TEMPO)
t_many = at("many")
t_perfect = at("it's", 50.5 / TEMPO)
t_save = at("save")

# (kind, key, start, end, extra) — clip: src start + speed; ramp: speed ramp list
SCENES = [
    ("clip", "tease", 0.0, t_hi - 0.1, {"src": 79.6, "speed": 0.8, "z": (1.12, 1.22), "v": 0.30}),
    ("still", "p01", t_hi - 0.3, at("foot") - 0.3, {}),
    ("still", "p08", at("foot") - 0.5, t_mas - 0.2, {}),
    ("still", "p03b", t_mas - 0.4, t_refl - 0.1, {}),
    ("still", "p04", t_refl - 0.3, t_rld - 0.15, {}),
    ("clip", "rld", t_rld - 0.35, t_here - 0.1, {"src": 24.0, "speed": 1.0, "z": (1.0, 1.10), "v": 0.45}),
    ("clip", "pay", t_here - 0.3, t_many - 0.1, {"src": 6.5, "speed": 0.8, "z": (1.10, 1.30), "v": 0.32}),
    ("clip", "feel", t_many - 0.3, t_perfect - 0.1, {"src": 55.0, "speed": 0.9, "z": (1.05, 1.14), "v": 0.40}),
    ("still", "p06", t_perfect - 0.3, at("sit", 52.0 / TEMPO) - 0.2, {}),
    ("still", "p05", at("sit", 52.0 / TEMPO) - 0.4, t_save - 0.1, {}),
    ("clip", "loop", t_save - 0.3, DURATION, {"src": 73.9, "speed": 0.8, "z": (1.30, 1.12), "v": 0.30}),
]
CAMS = dict(v1.CAMS)


def clip_frame(A, ex, t, s):
    ts = ex["src"] + (t - s) * ex["speed"]
    return A["clip"].frame(ts), ts


def scene_frame(A, i, t):
    kind, key, s, e, ex = SCENES[i]
    p = min(1.0, max(0.0, (t - s) / (e - s)))
    if kind == "clip":
        if key == "pay":
            # speed ramp: real time → slow-mo → FREEZE on the fingertip in the toe web → resume
            tf = at("between") - 0.1
            if t < tf:
                ts = ex["src"] + (t - s) * 0.85
                ts = min(ts, 82.0 - 0.0) if False else ts
            fr_t = None
            f0 = ex["src"] + (tf - s) * 0.85
            if t < tf:
                fr_t = ex["src"] + (t - s) * 0.85
            elif t < tf + 1.8:
                fr_t = None
            else:
                fr_t = 82.0 + (t - tf - 1.8) * 0.6
            if fr_t is None:
                fr = A["clip"].frame(82.0)
            else:
                fr = A["clip"].frame(fr_t if t >= tf + 1.8 else min(fr_t, f0))
            z0, z1 = ex["z"]
            z = z0 + (z1 - z0) * ease_in_out(p)
            if tf <= t < tf + 1.8:
                z = z + 0.10 * ease_in_out(prog(t, tf, 0.6))     # push in on the freeze
            elif t >= tf + 1.8:
                z = z + 0.10
            gx, gy, win = cam_grid(CW, CH, 0.48, ex["v"], z)
            A["_win_pay"] = win
            return bilinear(fr, gx, gy)
        fr, _ = clip_frame(A, ex, t, s)
        z0, z1 = ex["z"]
        gx, gy, win = cam_grid(CW, CH, 0.5, ex["v"], z0 + (z1 - z0) * ease_in_out(p))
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
        a = Image.fromarray(np.clip(scene_frame(A, i1, t), 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(12 * p))
        b = Image.fromarray(np.clip(scene_frame(A, i2, t), 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(12 * (1 - p)))
        img = np.asarray(Image.blend(a, b, ease_in_out(p)), np.float32)
    else:
        img = scene_frame(A, act[0], t)
    # teaser spotlight: everything soft except a slowly breathing circle on the fingers (curiosity)
    if t < t_hi:
        sp = 1 - ease_in_out(prog(t, at("show") - 0.4, 1.2))
        if sp > 0.01:
            soft = np.asarray(Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(22)), np.float32) * 0.55
            r = 250 + 30 * math.sin(t * 2.0)
            m = np.clip((r - np.sqrt((A["xx"] - 520) ** 2 + (A["yy"] - 640) ** 2)) / 90, 0, 1)[..., None]
            k = m + (1 - m) * (1 - sp)
            img = img * k + soft * (1 - k)
    # champagne light sweep across the real footage (every 5 s) — brightens only highlights
    if any(SCENES[i][0] == "clip" for i in act):
        ph = (t % 5.0) / 5.0
        band = np.exp(-(((A["xx"] + A["yy"] * 0.5) - (-600 + 2600 * ph)) / 200.0) ** 2)
        lum = img.mean(-1, keepdims=True)
        img = img + band[..., None] * np.clip(lum - 70, 0, 255) / 185 * np.array([70, 55, 30], np.float32)
    img = img * A["vig"] + A["grain"][int(t * 15) % 3]
    f = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).convert("RGBA")
    for (x, y, r, ph) in A["bokeh"]:
        put(f, A["bk"][r], x + 30 * math.sin(t * 0.2 + ph) - r, y + 20 * math.cos(t * 0.16 + ph) - r, 0.12 + 0.06 * math.sin(t * 0.9 + ph))
    for (x, y, spd, ph, a) in A["dust"]:
        put(f, A["mote"], (x + 16 * math.sin(t * 0.5 + ph)) % W, (y - spd * t) % H, a * (0.6 + 0.4 * math.sin(t * 1.3 + ph)))
    return f


def ring(f, x, y, r, a, color=SAGE, width=3):
    if a < 0.02:
        return
    S = int(2 * r + 12)
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    ImageDraw.Draw(im).ellipse((6, 6, S - 6, S - 6), outline=color + (int(255 * a),), width=width)
    f.alpha_composite(im, (int(x - S / 2), int(y - S / 2)))


def punch(f, tx, y, t0, t, a=1.0, scale=1.12):
    """Kinetic word: pops from blur with a slight overshoot, then settles."""
    p = prog(t, t0, 0.5)
    if p <= 0:
        return
    e = ease_out(p)
    sc = scale - (scale - 1) * e + 0.04 * math.sin(math.pi * min(1, p * 1.4)) * (1 - p)
    sharp_in(f, tx, W / 2 - tx.adv / 2, y, p, a, scale_from=sc, blur=10)


def build():
    A = v1.build()
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    A["xx"], A["yy"] = xx, yy
    A["one"] = T("ONE TINY PLACE", out(66, 700), IVORY, tracking=14)
    A["nob"] = T("almost nobody touches", gv(104), "champ")
    A["stay"] = T("Stay — I'll show you where", cg(76, 600, True), IVORY)
    A["hi"] = T("Hi, I'm", gv(110), "champ")
    A["zr"] = T("Zarina, RCRT", cg(124, 600), IVORY)
    A["rcrt"] = T("REGISTERED CANADIAN REFLEXOLOGY THERAPIST", out(27, 600), IVORY, tracking=4)
    A["ten"] = T("10 YEARS", out(70, 700), IVORY, tracking=16)
    A["span"] = T("of Spanish massage", cg(80, 500, True), "champ")
    A["sk"] = T("DEVELOPED BY SALLY KAY  ·  UK", out(32, 600), IVORY, tracking=6)
    A["sgr"] = [T(w, cg(104, 600, True), "champ") for w in ("slow", "gentle", "rhythmic")]
    A["lymsys"] = T("REFLEXES LINKED TO THE LYMPHATIC SYSTEM", out(28, 600), IVORY, tracking=4)
    A["here"] = T("here it is", gv(120), "champ")
    A["btw1"] = T("the soft spaces", cg(96, 600), IVORY)
    A["btw2"] = T("between your toes", cg(96, 600, True), "champ")
    A["obo"] = T("ONE BY ONE", out(54, 700), IVORY, tracking=22)
    A["feel"] = [T(w, cg(104, 600, True), "champ") for w in ("lighter", "less puffy", "deeply relaxed")]
    A["say"] = T("MANY CLIENTS SAY THEY FEEL", out(32, 600), IVORY, tracking=6)
    A["stand"] = T("on your feet all day", cg(90, 500, True), IVORY)
    A["sit"] = T("sitting for hours · travelling", cg(80, 500, True), IVORY)
    A["save"] = T("SAVE THIS", out(84, 800), IVORY, tracking=22)
    A["save2"] = T("for the next heavy-legs evening", cg(70, 500, True), "champ")
    A["again"] = T("watch again: where do my fingers go?", cg(62, 600, True), IVORY)
    A["sig"] = T("ZARINA, RCRT  ·  REFLEXOLOGY LYMPH DRAINAGE  ·  WINNIPEG", out(24, 600), IVORY, tracking=3)
    return A


def frame_at(t, A):
    f = background(A, t)
    cx = W / 2
    # 1 · open-loop hook on the real footage (spotlit fingers)
    if t < t_hi:
        a = fade(t, 0.0, t_hi - 0.1, 0.35, 0.4)
        low(f, a, 1150, 0.62)
        letters(f, A["one"], cx - A["one"].adv / 2, 1360, 0.15, t, a * (1 - ease_in_out(prog(t, at("stay") - 0.3, 0.3))), step=0.035)
        wipe(f, A["nob"], cx - A["nob"].adv / 2, 1490, prog(t, at("almost") - 0.25, 0.9), a * (1 - ease_in_out(prog(t, at("stay") - 0.3, 0.3))))
        sharp_in(f, A["stay"], cx - A["stay"].adv / 2, 1440, prog(t, at("stay") - 0.1, 0.6), a, blur=10)
        q = prog(t, at("show"), 1.0)
        if 0 < q < 1:
            ring(f, 520, 640, 60 + 220 * ease_out(q), (1 - q) * 0.8)
    # 2 · intro
    s, e = SCENES[1][2], SCENES[1][3]
    if s <= t < e + 0.05:
        a = fade(t, s, e)
        low(f, a, 1150)
        sw = at("10") - 0.35
        a1 = a * (1 - ease_in_out(prog(t, sw - 0.3, 0.3)))
        wipe(f, A["hi"], cx - A["hi"].adv / 2, 1340, prog(t, t_hi, 0.8), a1)
        sharp_in(f, A["zr"], cx - A["zr"].adv / 2, 1460, prog(t, at("i'm") - 0.1, 0.7), a1, blur=10)
        letters(f, A["rcrt"], cx - A["rcrt"].adv / 2, 1530, at("registered") - 0.1, t, a1, step=0.012)
        letters(f, A["ten"], cx - A["ten"].adv / 2, 1420, sw + 0.15, t, a, step=0.04)
        p = prog(t, at("spanish") - 0.1, 0.8)
        if p > 0:
            put_shine(f, A["span"], cx - A["span"].adv / 2, 1520, a * ease_out(p), prog(t, at("spanish") + 0.5, 1.2))
    # 3 · modalities over the chest (face above, feet below)
    s, e = SCENES[2][2], SCENES[2][3]
    if s <= t < e + 0.05:
        a = fade(t, s, e)
        wash(f, 660, 800, NIGHT, 0.0, 0.42 * a)
        wash(f, 800, 1000, NIGHT, 0.42 * a, 0.0)
        keys = [("foot", 0), ("hand", 0), ("facial", 0), ("lymph", 19.0 / TEMPO)]
        for k, (w, af) in enumerate(keys):
            t0 = at(w, af) - 0.15
            o = 1 - ease_in_out(prog(t, at(keys[k + 1][0], keys[k + 1][1]) - 0.25, 0.2)) if k < 3 else 1.0
            punch(f, A["mods"][k], 900, t0, t, a * o)
    # 4 · massage
    s, e = SCENES[3][2], SCENES[3][3]
    if s <= t < e + 0.05:
        a = fade(t, s, e, 0.3, 0.3)
        up(f, a, 560)
        slide(f, A["mas"], cx - A["mas"].adv / 2, 350, prog(t, t_mas - 0.15, 0.5), a, dx=-80)
        wipe(f, A["mus"], cx - A["mus"].adv / 2, 450, prog(t, at("relaxes") - 0.1, 0.7), a)
    # 5 · reflexology calm
    s, e = SCENES[4][2], SCENES[4][3]
    if s <= t < e + 0.05:
        a = fade(t, s, e, 0.3, 0.3)
        up(f, a, 520)
        slide(f, A["rf"], cx - A["rf"].adv / 2, 310, prog(t, t_refl - 0.15, 0.5), a, dx=80)
        wipe(f, A["ns"], cx - A["ns"].adv / 2, 395, prog(t, at("calm") - 0.3, 0.9), a)
    # 6 · RLD on the real footage
    s, e = SCENES[5][2], SCENES[5][3]
    if s <= t < e + 0.05:
        a = fade(t, s, e)
        low(f, a, 1120, 0.62)
        sw = at("it's", 32.0 / TEMPO) - 0.3
        a1 = a * (1 - ease_in_out(prog(t, sw - 0.3, 0.3)))
        sharp_in(f, A["rld1"], cx - A["rld1"].adv / 2, 1300, prog(t, t_rld - 0.1, 0.7), a1, blur=10)
        p = prog(t, at("lymph", 26.5 / TEMPO) - 0.1, 0.8)
        if p > 0:
            put_shine(f, A["rld2"], cx - A["rld2"].adv / 2, 1420 + 10 * (1 - ease_out(p)), a1 * ease_out(p), prog(t, at("lymph", 26.5 / TEMPO) + 0.5, 1.3))
        letters(f, A["sk"], cx - A["sk"].adv / 2, 1520, at("developed") - 0.05, t, a1, step=0.015)
        ws = [("slow", 0), ("gentle", 0), ("rhythmic", 0)]
        for k, (w, _) in enumerate(ws):
            t0 = at(w) - 0.15
            o = 1 - ease_in_out(prog(t, at(ws[k + 1][0]) - 0.2, 0.2)) if k < 2 else 1 - ease_in_out(prog(t, at("works") - 0.2, 0.3))
            punch(f, A["sgr"][k], 1400, t0, t, a * o)
        letters(f, A["lymsys"], cx - A["lymsys"].adv / 2, 1460, at("works") - 0.1, t, a, step=0.012)
    # 7 · PAYOFF: fingers between the toes — freeze + glow at the fingertip
    s, e = SCENES[6][2], SCENES[6][3]
    if s <= t < e + 0.05:
        a = fade(t, s, e)
        tf = at("between") - 0.1
        if tf <= t < tf + 2.4:
            x0, y0, sc = A.get("_win_pay", (0, 0, 1))
            px, py = (TIP[0] - x0) / sc, (TIP[1] - y0) / sc
            g = ease_out(prog(t, tf, 0.4)) * (1 - ease_in_out(prog(t, tf + 1.9, 0.5)))
            d = A["dot"].resize((int(A["dot"].width * 1.3), int(A["dot"].height * 1.3)), Image.LANCZOS)
            put(f, d, px - d.width / 2, py - d.height / 2, g)
            for k in range(3):
                q = prog(t, tf + 0.15 + 0.45 * k, 1.1)
                if 0 < q < 1:
                    ring(f, px, py, 18 + 90 * ease_out(q), (1 - q) * 0.9 * g)
        low(f, a, 1100, 0.62)
        sharp_in(f, A["here"], cx - A["here"].adv / 2, 1290, prog(t, t_here - 0.1, 0.6), a * (1 - ease_in_out(prog(t, at("the", 39.5 / TEMPO) - 0.2, 0.3))), blur=10)
        sharp_in(f, A["btw1"], cx - A["btw1"].adv / 2, 1300, prog(t, at("soft") - 0.15, 0.6), a, blur=10)
        p = prog(t, at("between") - 0.1, 0.7)
        if p > 0:
            put_shine(f, A["btw2"], cx - A["btw2"].adv / 2, 1410 + 10 * (1 - ease_out(p)), a * ease_out(p), prog(t, at("between") + 0.4, 1.3))
        letters(f, A["obo"], cx - A["obo"].adv / 2, 1520, at("one", 44.0 / TEMPO) - 0.1, t, a, step=0.06)
    # 8 · feelings
    s, e = SCENES[7][2], SCENES[7][3]
    if s <= t < e + 0.05:
        a = fade(t, s, e)
        low(f, a, 1150, 0.62)
        letters(f, A["say"], cx - A["say"].adv / 2, 1380, t_many - 0.05, t, a, step=0.015)
        ws = [("lighter", 0), ("less", 0), ("deeply", 0)]
        for k, (w, _) in enumerate(ws):
            t0 = at(w) - 0.15
            o = 1 - ease_in_out(prog(t, at(ws[k + 1][0]) - 0.25, 0.2)) if k < 2 else 1.0
            punch(f, A["feel"][k], 1510, t0, t, a * o)
    # 9 · who it suits
    s, e = SCENES[8][2], SCENES[8][3]
    if s <= t < e + 0.05:
        a = fade(t, s, e, 0.3, 0.3)
        low(f, a, 1250)
        wipe(f, A["stand"], cx - A["stand"].adv / 2, 1480, prog(t, at("feet", 51.5 / TEMPO) - 0.4, 0.7), a)
    s, e = SCENES[9][2], SCENES[9][3]
    if s <= t < e + 0.05:
        a = fade(t, s, e, 0.3, 0.3)
        up(f, a, 560)
        wipe(f, A["sit"], cx - A["sit"].adv / 2, 340, prog(t, s + 0.1, 0.7), a)
    # 10 · CTA + loop hook on the opening footage (the Reel restarts on the same shot)
    s = SCENES[10][2]
    if t >= s:
        a = ease_out(prog(t, s, 0.5))
        low(f, a, 1100, 0.64)
        punch(f, A["save"], 1330, t_save - 0.1, t, a, scale=1.18)
        wipe(f, A["save2"], cx - A["save2"].adv / 2, 1430, prog(t, at("next") - 0.2, 0.8), a * (1 - ease_in_out(prog(t, at("watch") - 0.3, 0.3))))
        sharp_in(f, A["again"], cx - A["again"].adv / 2, 1430, prog(t, at("watch") - 0.1, 0.6), a, blur=10)
        line(f, cx, 1470, 420 * ease_in_out(prog(t, at("watch"), 0.8)), GOLD_LINE, a * 0.85, thick=2)
        p = ease_out(prog(t, at("fingers") - 0.2, 0.6))
        put_c(f, A["sig"], 1545, a * p, dy=8 * (1 - p))
        q = prog(t, at("fingers"), 1.2)
        if 0 < q < 1:
            ring(f, 520, 640, 60 + 220 * ease_out(q), (1 - q) * 0.8)
    # soft blur opening (the end stays sharp-ish so the loop into the hook feels seamless)
    bi = 1 - ease_out(prog(t, 0.0, 0.8))
    bo = ease_in_out(prog(t, DURATION - 0.9, 0.9)) * 0.7
    b = max(bi, bo)
    if b > 0.01:
        f = f.filter(ImageFilter.GaussianBlur(20 * b))
    return np.asarray(f.convert("RGB"))


_A = None


def _init():
    global _A
    _A = build()


def _render(i):
    return frame_at(i / FPS, _A).tobytes()


def synth_audio(path):
    # reuse v1's music engine with this timeline + the tempo-adjusted Zara voice
    tmp = os.path.join(OUT_DIR, ".rld2_voice.mp3")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(AUD, "zara-voiceover.mp3"), "-af", f"atempo={TEMPO}",
                    "-ar", "48000", "-ac", "1", tmp], check=True)
    old = (v1.AUD, v1.WORDS, v1.DURATION)
    v1.AUD, v1.DURATION = OUT_DIR, DURATION
    os.replace(tmp, os.path.join(OUT_DIR, "zara-voiceover.mp3"))
    v1.WORDS = [dict(w) for w in WORDS]
    remap = {"10": "ten", "reflexes": "reflexes", "lighter,": "lighter", "send": "save"}
    orig_at = v1.at

    def at2(word, after=0.0):
        try:
            return at(word.replace(",", ""), after)
        except KeyError:
            return at(remap.get(word, "save"), 0)
    v1.at = at2
    try:
        v1.synth_audio(path)
    finally:
        v1.at = orig_at
        v1.AUD, v1.WORDS, v1.DURATION = old
        os.remove(os.path.join(OUT_DIR, "zara-voiceover.mp3"))


def main(mode):
    os.makedirs(os.path.join(OUT_DIR, "qc"), exist_ok=True)
    if mode == "stills":
        A = build()
        ts = [float(x) for x in sys.argv[2:]] or [1.6, 4.2, 9.0, 14.0, 18.0, 21.5, 27.0, 32.0, 37.5, 39.3, 42.0, 46.5, 50.0, 51.6, 55.0, 57.5]
        for s in ts:
            Image.fromarray(frame_at(s, A)).save(os.path.join(OUT_DIR, "qc", f"r2-{s:05.2f}s.png"))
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
    Image.fromarray(frame_at(1.6, A)).save(os.path.join(OUT_DIR, f"{NAME}-cover.jpg"), quality=92)
    print(NAME, DURATION)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "video")
