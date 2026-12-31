"""ADVANCED MASSAGE THERAPY — Available appointments: Mon Jan 4 (full day) · Fri Jan 8 (9:15, 10:30, 11:45 a.m., 1:00 p.m.)
+ Happy New Year. Weekdays verified (Jan 4, 2027 = Monday; Jan 8, 2027 = Friday). Times exactly as the owner wrote them
(only the format unified per §25: "1 p.m." -> "1:00 p.m."). "Full day" shown as in the Dec 28 AMT post.
Services (owner's list): Spanish Massage · Reflexology Therapy: Foot, Hand, Facial, Reflexology Lymph Drainage · Facial Massage.
Official AMT logo (white lettering + teal knot) directly on the dark scene, no plate, no glow (§38).

Campaign "Frost & Warmth": owner's frosted-eye still (hook on the burgundy hat, never on the face), foot reflexology
and facial reflexology stills (inset over their own blurred copy so text never touches faces, hands or feet).
Living: drifting snow, frost glints twinkling on lashes, candle + salt-lamp flicker, slow camera moves.
Type (new): Prata + Karla + Birthstone. Palette: burgundy, frost white, ivory, champagne gold.
Music (§46, new): B major, 80 BPM, flute-like lead over warm Rhodes chords, wooden clave pattern, winter wind,
ice-crystal tinkles; soft string swell + bell on each time reveal.

  python3 production/jan4_8_amt_frost.py stills [t ...] | video
"""
import math, os, subprocess, sys, wave
from multiprocessing import Pool
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFilter, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import oct16_amt_thanksgiving as base  # noqa: E402
from doctor_story_reel import put_shine  # noqa: E402
from oct16_amt_thanksgiving import Text, ease_in_out, ease_out, letters, line, prog, put, rise, sharp_in, wash, wipe  # noqa: E402
from oct15_pe_thu_sat import ks  # noqa: E402

ROOT = base.ROOT
PH = os.path.join(ROOT, "brand", "photos", "amt-jan4-8")
LOGO = os.path.join(ROOT, "brand", "locations", "advanced-massage-therapy-logo.png")
OUT_DIR = base.OUT_DIR
NAME = "2027-01-04-08-amt-available-appointments"
W, H, FPS = 1080, 1920, 30
DUR = 31.0
IV, NIGHT, GL = (252, 246, 236), (14, 6, 8), (226, 190, 128)
FROST = (236, 244, 255)
base.GOLDS["frost"] = ((255, 240, 210), (226, 190, 128), (150, 108, 50))

# scenes (start, end) with overlaps
S_EYE = (0.0, 6.9)
S_FOOT = (6.5, 12.9)
S_FACE = (12.5, 21.9)
S_SVC = (21.5, 26.4)
S_END = (26.0, DUR)
T_HOOK, T_HNY = 0.5, 3.6
T_MON = 7.2
T_FRI = 13.0
T_TIMES = [14.4, 16.0, 17.6, 19.2]
TIMES = [("9:15", "a.m."), ("10:30", "a.m."), ("11:45", "a.m."), ("1:00", "p.m.")]
T_SVC = 21.9
T_END = 26.4


def pr(size):
    return ImageFont.truetype(os.path.join(base.FONTS, "Prata-Regular.ttf"), size)


def ka(size, wght=700):
    f = ImageFont.truetype(os.path.join(base.FONTS, "Karla[wght].ttf"), size)
    f.set_variation_by_axes([wght])
    return f


def bs(size):
    return ImageFont.truetype(os.path.join(base.FONTS, "Birthstone-Regular.ttf"), size)


def Tx(s, f, c, tr=0):
    return Text(s, f, c, tracking=tr, shadow=NIGHT)


def fitT(s, mk, size, maxw, c, tr=0):
    return base.fit(lambda z: Tx(s, mk(z), c, tr), size, maxw)


def load(name, w=W):
    im = Image.open(os.path.join(PH, name)).convert("RGB")
    k = w / im.width
    h = round(im.height * k)
    if abs(h - H) <= 4:
        h = H
    return np.asarray(im.resize((w, h), Image.LANCZOS), np.float32), k


def warm_bright(img, boxes, k, fe=10):
    lum = img.mean(-1)
    m = np.zeros(img.shape[:2], np.float32)
    for (x0, y0, x1, y1) in boxes:
        m[int(y0 * k):int(y1 * k), int(x0 * k):int(x1 * k)] = 1
    m = cv2.GaussianBlur(m, (0, 0), fe)
    return (m * np.clip((lum - 170) / 50, 0, 1) * np.clip((img[..., 0] - img[..., 2] - 20) / 40, 0, 1))[..., None]


def inset_layer(img, scale, top):
    """Photo scaled into the upper part of the frame over a darkened blurred copy of itself (feathered edges)."""
    h0, w0 = img.shape[:2]
    bg = cv2.resize(img, (W, int(h0 * W / w0)))
    bg = cv2.resize(bg, (W, H)) if bg.shape[0] < H else bg[:H]
    bg = cv2.GaussianBlur(cv2.resize(bg, (W // 6, H // 6)), (0, 0), 5)
    bg = cv2.resize(bg, (W, H), interpolation=cv2.INTER_LINEAR) * 0.38
    fw, fh = int(W * scale), int(h0 * W * scale / w0)
    fg = cv2.resize(img, (fw, fh), interpolation=cv2.INTER_AREA)
    m = np.ones((fh, fw), np.float32)
    fe = 36
    m = cv2.GaussianBlur(cv2.copyMakeBorder(m[fe:-fe, fe:-fe], fe, fe, fe, fe, cv2.BORDER_CONSTANT, value=0), (0, 0), 16)[..., None]
    x0 = (W - fw) // 2
    reg = bg[top:top + fh, x0:x0 + fw]
    bg[top:top + fh, x0:x0 + fw] = reg * (1 - m[:reg.shape[0]]) + fg[:reg.shape[0]] * m[:reg.shape[0]]
    return bg, (x0, top, fw / w0)


def build():
    rng = np.random.default_rng(48)
    A = {}
    A["grain"] = [rng.normal(0, 1.6, (H, W, 1)).astype(np.float32) for _ in range(3)]
    A["phase"] = cv2.resize(rng.uniform(0, 6.283, (H // 10, W // 10)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC)[..., None]
    eye, k = load("frost-eye.png")
    A["eye"] = eye
    lum = eye.mean(-1)
    A["eye_tw"] = (np.clip((lum - 200) / 40, 0, 1) * np.clip((eye[..., 2] - eye[..., 0] + 25) / 30, 0, 1))[..., None]
    foot, kf = load("foot.png")
    A["foot"] = foot
    A["foot_fl"] = warm_bright(foot, [(0, 620, 120, 720), (740, 570, 810, 670), (780, 250, 900, 420), (895, 60, 941, 160), (895, 350, 941, 430)], kf)
    face, kc = load("facial.png")
    A["face"] = face
    A["face_fl"] = warm_bright(face, [(1040, 250, 1199, 360), (990, 590, 1060, 660), (1130, 900, 1199, 990), (980, 300, 1060, 360), (0, 640, 140, 760)], kc)
    A["svc_bg"] = cv2.resize(cv2.GaussianBlur(cv2.resize(eye, (W // 10, H // 10)), (0, 0), 3), (W, H), interpolation=cv2.INTER_LINEAR)
    n = 300
    A["fl"] = {"x": rng.uniform(0, W, n), "y": rng.uniform(0, H, n), "r": rng.choice([1.0, 1.5, 2.2, 3.2, 4.4], n, p=[.3, .3, .2, .13, .07]),
               "ph": rng.uniform(0, 6.28, n), "dr": rng.uniform(10, 35, n), "a": rng.uniform(0.4, 0.9, n)}
    A["fl"]["v"] = rng.uniform(40, 100, n) * (0.5 + A["fl"]["r"] / 3.5)
    lg = Image.open(LOGO).convert("RGBA")
    lg = lg.crop(lg.getchannel("A").getbbox())
    A["logo"] = lg.resize((440, round(lg.height * 440 / lg.width)), Image.LANCZOS)
    X = {}
    X["h1"] = Tx("COLD OUTSIDE?", ka(74, 800), IV, 8)
    X["h2"] = fitT("warm hands inside", bs, 150, 860, "frost")
    X["hny1"] = fitT("Happy New Year", bs, 170, 860, "frost")
    X["hny2"] = fitT("A FRESH START FOR 2027", lambda z: ka(z, 700), 34, 820, IV, 6)
    X["mon_d"] = Tx("MONDAY", ka(46, 800), IV, 16)
    X["mon_n"] = Tx("January 4", pr(110), "frost")
    X["mon_f"] = Tx("FULL DAY", ka(60, 800), "frost", 14)
    X["mon_s"] = fitT("open all day — ask for your time", bs, 78, 860, IV)
    X["fri_d"] = Tx("FRIDAY · JANUARY 8", ka(44, 800), IV, 10)
    X["times"] = [(Tx(a, pr(170), "frost"), Tx(b, ka(48, 700), IV, 4)) for a, b in TIMES]
    X["svc_t"] = fitT("What I offer", bs, 150, 860, "frost")
    X["svc"] = [Tx("SPANISH MASSAGE", ka(48, 800), IV, 8), Tx("REFLEXOLOGY THERAPY", ka(48, 800), IV, 8),
                fitT("Foot · Hand · Facial", pr, 54, 860, "frost"), fitT("Reflexology Lymph Drainage", pr, 54, 860, "frost"),
                Tx("FACIAL MASSAGE", ka(48, 800), IV, 8)]
    X["e_hny"] = fitT("Happy New Year", bs, 120, 860, "frost")
    X["e_mon"] = Tx("MON · JAN 4 · FULL DAY", ka(40, 800), IV, 6)
    X["e_fri"] = Tx("FRI · JAN 8", ka(40, 800), IV, 6)
    X["e_t1"] = Tx("9:15 · 10:30 · 11:45 a.m.", pr(56), "frost")
    X["e_t2"] = Tx("1:00 p.m.", pr(56), "frost")
    X["e_z"] = Tx("Zarina, RCRT", pr(64), IV)
    X["e_ad"] = fitT("Advanced Massage Therapy · 2020 Corydon Ave", lambda z: ka(z, 600), 30, 860, IV, 2)
    X["e_cta"] = Tx("DM US TO BOOK YOUR FIRST VISIT OF 2027", ka(32, 800), "frost", 5)
    A["X"] = X
    return A


def cam(img, t, s0, e0, z0, z1, cx0, cx1, cy0, cy1):
    p = ease_in_out(prog(t, s0, e0 - s0))
    z = z0 + (z1 - z0) * p
    cw, ch = W / z, H / z
    ox = min(max((cx0 + (cx1 - cx0) * p) * W - cw / 2, 0), W - cw)
    oy = min(max((cy0 + (cy1 - cy0) * p) * H - ch / 2, 0), H - ch)
    M = np.float32([[z, 0, -ox * z], [0, z, -oy * z]])
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


def snow(img, A, t, amt=1.0, mask=None):
    fk = A["fl"]
    can = np.zeros((H // 2, W // 2), np.float32)
    ys = (fk["y"] + fk["v"] * t) % H
    xs = fk["x"] + fk["dr"] * np.sin(t * 0.8 + fk["ph"])
    for x, y, r, a in zip(xs, ys, fk["r"], fk["a"]):
        cv2.circle(can, (int(x) // 2, int(y) // 2), max(1, int(r / 2 + 0.5)), float(a), -1, cv2.LINE_AA)
    can = cv2.resize(cv2.GaussianBlur(can, (0, 0), 0.9), (W, H), interpolation=cv2.INTER_LINEAR)[..., None] * 0.8 * amt
    if mask is not None:
        can = can * mask
    return img * (1 - can) + can * np.array(FROST, np.float32)


def flick(img, m, t, seed):
    fl = 1 + 0.10 * math.sin(t * 12.7 + seed) * math.sin(t * 7.3) + 0.05 * math.sin(t * 21.1 + seed)
    return img + m * img * (fl - 1) * 1.8 + cv2.GaussianBlur(img * m, (0, 0), 14) * (0.35 + 0.1 * math.sin(t * 2.1))


def soft(f, y0, y1, k, a, col=NIGHT):
    q = (y1 - y0) * 0.3
    wash(f, y0, y0 + q, col, 0.0, k * a)
    wash(f, y0 + q, y1 - q, col, k * a, k * a)
    wash(f, y1 - q, y1, col, k * a, 0.0)


def fade(t, s, e, fi=0.5, fo=0.45):
    return ease_out(prog(t, s, fi)) * (1 - ease_in_out(prog(t, e - fo, fo)))


def cxp(tx):
    return W / 2 - tx.adv / 2


def sc_eye(t, A):
    img = A["eye"].copy()
    tw = 0.5 + 0.5 * np.sin(t * 4.0 + A["phase"])
    img += A["eye_tw"] * (tw * 90 - 30)
    img = cam(img, t, *S_EYE, 1.00, 1.10, .50, .50, .45, .50)
    img = snow(img, A, t)
    f = Image.fromarray(np.clip(img + A["grain"][int(t * 15) % 3], 0, 255).astype(np.uint8)).convert("RGBA")
    X = A["X"]
    a = fade(t, T_HOOK - 0.3, T_HNY - 0.1, 0.4, 0.4)
    if a > 0.003:   # on the burgundy hat (upper band), never on the eye
        soft(f, 250, 600, 0.35, a, (40, 4, 10))
        sharp_in(f, X["h1"], cxp(X["h1"]), 390, prog(t, T_HOOK - 0.2, 0.6), a, scale_from=1.12, blur=14)
        p = prog(t, T_HOOK + 0.5, 1.0)
        if p > 0:
            put_shine(f, X["h2"], cxp(X["h2"]), 530, a * ease_out(p), prog(t, T_HOOK + 1.0, 1.2))
    a = fade(t, T_HNY - 0.1, S_EYE[1] - 0.3, 0.4, 0.4)
    if a > 0.003:
        soft(f, 250, 600, 0.35, a, (40, 4, 10))
        wipe(f, X["hny1"], cxp(X["hny1"]), 440, prog(t, T_HNY, 1.0), a, soft=90)
        letters(f, X["hny2"], cxp(X["hny2"]), 540, T_HNY + 0.8, t, a, step=0.02)
    return f


def sc_foot(t, A):
    img = flick(A["foot"].copy(), A["foot_fl"], t, 1)
    img = cam(img, t, *S_FOOT, 1.0, 1.05, .5, .5, .5, .48)
    img, _ = inset_layer(img, 0.78, 0)
    img = snow(img, A, t + 10, 0.35)
    f = Image.fromarray(np.clip(img + A["grain"][int(t * 15) % 3], 0, 255).astype(np.uint8)).convert("RGBA")
    X = A["X"]
    a = fade(t, T_MON - 0.2, S_FOOT[1] - 0.3, 0.4, 0.4)
    if a > 0.003:
        soft(f, 1220, 1620, 0.45, a)
        letters(f, X["mon_d"], cxp(X["mon_d"]), 1290, T_MON, t, a, step=0.04)
        sharp_in(f, X["mon_n"], cxp(X["mon_n"]), 1405, prog(t, T_MON + 0.3, 0.7), a, blur=12)
        line(f, W / 2, 1432, 460 * ease_in_out(prog(t, T_MON + 0.8, 0.7)), GL, a * 0.8)
        p = prog(t, T_MON + 1.0, 0.8)
        if p > 0:
            put_shine(f, X["mon_f"], cxp(X["mon_f"]), 1500, a * ease_out(p), prog(t, T_MON + 1.5, 1.2))
        if t > T_MON + 2.2:
            sharp_in(f, X["mon_s"], cxp(X["mon_s"]), 1570, prog(t, T_MON + 2.2, 0.7), a * 0.95, blur=8)
    return f


def sc_face(t, A):
    img = flick(A["face"].copy(), A["face_fl"], t, 2)   # 1080 x 1182
    # push gently toward the photo as each time appears
    z = 1.0 + 0.012 * sum(ease_out(prog(t, tt, 0.9)) for tt in T_TIMES)
    h0 = img.shape[0]
    M = np.float32([[z, 0, -(z - 1) * W / 2], [0, z, -(z - 1) * h0 * 0.4]])
    img = cv2.warpAffine(img, M, (W, h0), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    img, _ = inset_layer(img, 1.0, 70)
    img = snow(img, A, t + 20, 0.3)
    f = Image.fromarray(np.clip(img + A["grain"][int(t * 15) % 3], 0, 255).astype(np.uint8)).convert("RGBA")
    X = A["X"]
    a = fade(t, T_FRI - 0.2, S_FACE[1] - 0.3, 0.4, 0.4)
    if a > 0.003:
        soft(f, 1240, 1640, 0.45, a)
        letters(f, X["fri_d"], cxp(X["fri_d"]), 1330, T_FRI, t, a, step=0.03)
        line(f, W / 2, 1352, 420 * ease_in_out(prog(t, T_FRI + 0.6, 0.6)), GL, a * 0.8)
        for q, tt in enumerate(T_TIMES):
            end = T_TIMES[q + 1] - 0.05 if q < 3 else S_FACE[1] - 0.3
            b = fade(t, tt - 0.1, end, 0.35, 0.3)
            if b <= 0.003:
                continue
            big, small = X["times"][q]
            gap = 22
            x = W / 2 - (big.adv + gap + small.adv) / 2
            style = q % 3
            if style == 0:
                sharp_in(f, big, x, 1530, prog(t, tt, 0.6), a * b, scale_from=1.15, blur=16)
            elif style == 1:
                rise(f, big, x, 1530, prog(t, tt, 0.6), a * b)
            else:
                wipe(f, big, x, 1530, prog(t, tt, 0.7), a * b, soft=60)
            if t > tt + 0.5:
                put_shine(f, big, x, 1530, a * b, prog(t, tt + 0.5, 1.0))
            sharp_in(f, small, x + big.adv + gap, 1530, prog(t, tt + 0.3, 0.5), a * b, blur=6)
    return f


def sc_svc(t, A):
    img = A["svc_bg"] * 0.42
    img = cam(img, t, *S_SVC, 1.08, 1.0, .5, .5, .5, .5)
    img = snow(img, A, t + 30, 0.8)
    f = Image.fromarray(np.clip(img + A["grain"][int(t * 15) % 3], 0, 255).astype(np.uint8)).convert("RGBA")
    X = A["X"]
    a = fade(t, T_SVC - 0.2, S_SVC[1] - 0.3, 0.4, 0.4)
    if a > 0.003:
        p = prog(t, T_SVC, 0.9)
        if p > 0:
            put_shine(f, X["svc_t"], cxp(X["svc_t"]), 640, a * ease_out(p), prog(t, T_SVC + 0.5, 1.2))
        ys = [820, 950, 1030, 1110, 1240]
        for q, (tx, y) in enumerate(zip(X["svc"], ys)):
            tq = T_SVC + 0.7 + q * 0.45
            if q in (2, 3):
                sharp_in(f, tx, cxp(tx), y, prog(t, tq, 0.6), a, blur=10)
            else:
                letters(f, tx, cxp(tx), y, tq, t, a, step=0.02)
        line(f, W / 2, 870, 160 * ease_in_out(prog(t, T_SVC + 1.0, 0.5)), GL, a * 0.7)
        line(f, W / 2, 1160, 160 * ease_in_out(prog(t, T_SVC + 2.4, 0.5)), GL, a * 0.7)
    return f


def sc_end(t, A):
    img = A["svc_bg"] * 0.30
    img = cam(img, t, *S_END, 1.0, 1.06, .5, .5, .5, .5)
    img = snow(img, A, t + 40, 0.6)
    f = Image.fromarray(np.clip(img + A["grain"][int(t * 15) % 3], 0, 255).astype(np.uint8)).convert("RGBA")
    X = A["X"]
    a = ease_out(prog(t, T_END - 0.2, 0.5))
    lg = A["logo"]
    pl = ease_out(prog(t, T_END, 0.8))
    put(f, lg, W / 2 - lg.width / 2, 300 + 14 * (1 - pl), a * pl)
    p = prog(t, T_END + 0.4, 0.9)
    if p > 0:
        put_shine(f, X["e_hny"], cxp(X["e_hny"]), 680, a * ease_out(p), prog(t, T_END + 0.9, 1.3))
    rows = [("e_mon", 820), ("e_fri", 930), ("e_t1", 1010), ("e_t2", 1085), ("e_z", 1225), ("e_ad", 1290)]
    for q, (key, y) in enumerate(rows):
        sharp_in(f, X[key], cxp(X[key]), y, prog(t, T_END + 0.7 + q * 0.18, 0.5), a, blur=8)
    line(f, W / 2, 860, 300 * ease_in_out(prog(t, T_END + 1.0, 0.6)), GL, a * 0.7)
    line(f, W / 2, 1140, 300 * ease_in_out(prog(t, T_END + 1.6, 0.6)), GL, a * 0.7)
    p = prog(t, T_END + 1.8, 0.7)
    if p > 0:
        put_shine(f, X["e_cta"], cxp(X["e_cta"]), 1420, a * ease_out(p), prog(t, T_END + 2.2, 1.2))
    return f


SCENES = [(S_EYE, sc_eye), (S_FOOT, sc_foot), (S_FACE, sc_face), (S_SVC, sc_svc), (S_END, sc_end)]
TRS = ["frost", "leak", "focus", "frost"]


def frame_at(t, A):
    act = [i for i, ((s, e), _) in enumerate(SCENES) if s <= t < e] or [len(SCENES) - 1]
    if len(act) == 1:
        f = SCENES[act[0]][1](t, A)
    else:
        i, j = act[:2]
        s, e = SCENES[j][0][0], SCENES[i][0][1]
        p = ease_in_out(prog(t, s, e - s))
        a, b = SCENES[i][1](t, A), SCENES[j][1](t, A)
        kind = TRS[i]
        r = 16 if kind != "leak" else 8
        a = a.filter(ImageFilter.GaussianBlur(r * p))
        b = b.filter(ImageFilter.GaussianBlur(r * (1 - p)))
        f = Image.blend(a, b, p)
        kk = math.sin(math.pi * p)
        col = (236, 244, 255) if kind == "frost" else (255, 200, 140)
        f.alpha_composite(Image.new("RGBA", (W, H), col + (int((70 if kind == "frost" else 90) * kk),)))
    bi = 1 - ease_out(prog(t, 0.0, 1.0))
    bo = ease_in_out(prog(t, DUR - 1.5, 1.5))
    b = max(bi, bo)
    if b > 0.01:
        f = f.filter(ImageFilter.GaussianBlur(22 * b))
        if bo > 0.01:
            f.alpha_composite(Image.new("RGBA", (W, H), (255, 240, 220, int(60 * bo))))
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
    rng = np.random.default_rng(80)
    mus = np.zeros(n)

    def add(at_, sig, g=1.0):
        i = int(at_ * sr)
        if 0 <= i < n:
            k = min(len(sig), n - i)
            mus[i:i + k] += g * sig[:k]
    hz = lambda m: 440.0 * 2 ** ((m - 69) / 12)   # noqa: E731

    def rhodes(f0, d):
        L = int(d * sr)
        tt = np.arange(L) / sr
        mod = np.sin(2 * np.pi * f0 * tt) * 1.2 * np.exp(-tt * 3)
        return (np.sin(2 * np.pi * f0 * tt + mod) * np.exp(-tt * 1.1) + 0.2 * np.sin(4 * np.pi * f0 * tt) * np.exp(-tt * 4)) * np.clip(tt / 0.004, 0, 1)

    def flute(f0, d):
        L = int(d * sr)
        tt = np.arange(L) / sr
        env = np.clip(tt / 0.08, 0, 1) * np.clip((d - tt) / 0.15, 0, 1)
        vib = 1 + 0.004 * np.sin(2 * np.pi * 5.2 * tt) * np.clip(tt / 0.3, 0, 1)
        ph = 2 * np.pi * f0 * np.cumsum(vib) / sr
        breath = np.convolve(rng.normal(0, 1, L), np.ones(8) / 8, "same") * 0.04
        return (np.sin(ph) + 0.12 * np.sin(2 * ph) + breath) * env

    def clave(g=1.0):
        L = int(0.12 * sr)
        tt = np.arange(L) / sr
        return g * (np.sin(2 * np.pi * 2500 * tt) * 0.6 + np.sin(2 * np.pi * 1700 * tt) * 0.4) * np.exp(-tt * 55)

    def bell(f0, d=3.0):
        L = int(d * sr)
        tt = np.arange(L) / sr
        return sum(a * np.sin(2 * np.pi * f0 * r * tt) * np.exp(-tt * dc) for r, a, dc in ((1, 1, 1.3), (2.76, .4, 2.6), (5.4, .2, 4), (8.9, .1, 6)))

    def swell(f0, d=1.6):
        L = int(d * sr)
        tt = np.arange(L) / sr
        env = np.sin(np.pi * tt / d) ** 2
        return sum(np.sin(2 * np.pi * f0 * k * (1 + dt) * tt) / k for k in (1, 2, 3) for dt in (-.003, .003)) * env

    BEAT = 60 / 80
    BAR = 4 * BEAT
    # B major: Bmaj7 · G#m7 · Emaj9 · F#sus4–F#
    CH = [(47, [59, 63, 66, 70]), (44, [56, 59, 63, 66]), (40, [56, 59, 63, 66]), (42, [61, 66, 68, 73])]
    MEL = [[(0, 78, 1.5), (1.5, 75, .5), (2, 73, 1), (3, 71, 1)], [(0, 75, 2), (2, 73, 1), (3, 68, 1)],
           [(0, 71, 1.5), (1.5, 73, .5), (2, 75, 2)], [(0, 73, 3), (3, 78, 1)]]
    nb = int(DUR / BAR) + 1
    for b in range(nb):
        root, voi = CH[b % 4]
        t0 = b * BAR
        add(t0, 0.05 * rhodes(hz(root), BAR + 0.5))
        for q, nn in enumerate(voi):
            add(t0 + 0.01 * q, 0.03 * rhodes(hz(nn), BAR))
            add(t0 + 2 * BEAT + 0.01 * q, 0.018 * rhodes(hz(nn), 2 * BEAT))
        if b >= 1:
            for (bt, m, d) in MEL[b % 4]:
                add(t0 + bt * BEAT, 0.05 * flute(hz(m), d * BEAT))
        for bt in (0, 1.5, 3, 5, 6):   # 3-2 clave over two bars of 4/4 (spread across one bar at 8ths)
            add(t0 + bt * BEAT / 2 * (8 / 8), clave(0.05 if bt else 0.07))
    # winter wind
    wind = np.convolve(rng.normal(0, 1, n), np.ones(400) / 400, "same")
    mus += wind * (0.35 + 0.25 * np.sin(2 * np.pi * 0.07 * t)) * 2.0
    # ice-crystal tinkles
    for _ in range(40):
        add(rng.uniform(0, DUR - 1), 0.012 * bell(hz(rng.choice([90, 94, 97, 99, 102])), 1.0))
    # reveals: string swell + bell
    for tt in [T_MON + 1.0, T_FRI] + T_TIMES + [T_END]:
        add(tt - 0.6, 0.03 * swell(hz(59), 1.4))
        add(tt, 0.05 * bell(hz(83)))
    add(T_HNY, 0.05 * bell(hz(78)))
    add(T_HNY + 0.25, 0.04 * bell(hz(83)))
    st = np.stack([mus, np.roll(mus, int(0.011 * sr))], 1)
    st *= (np.clip((DUR - t) / 2.0, 0, 1) * np.clip(t / 0.3, 0, 1))[:, None]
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
        for s in [float(x) for x in sys.argv[2:]] or [2.0, 5.2, 10.0, 14.0, 15.0, 20.0, 24.5, 29.0]:
            Image.fromarray(frame_at(s, A)).save(os.path.join(OUT_DIR, "qc", f"am-{s:05.2f}s.png"))
        return
    tmp = os.path.join(OUT_DIR, f".{NAME}.render.mp4")
    wav = os.path.join(OUT_DIR, f".{NAME}.wav")
    synth_audio(wav)
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-i", wav, "-af", "loudnorm=I=-14:TP=-1.5:LRA=9", "-ar", "48000", "-c:v", "libx264", "-preset", "slow", "-crf", "20",
           "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", tmp]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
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
    A = build()
    Image.fromarray(frame_at(29.0, A)).save(os.path.join(OUT_DIR, f"{NAME}-story.jpg"), quality=94)
    print(NAME)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "video")
