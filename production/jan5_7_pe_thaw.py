"""THE PURE ESCAPE — Available appointments, Tue Jan 5 · Wed Jan 6 · Thu Jan 7 (Ukrainian Christmas), 2027.
Weekdays verified (Jan 5 = Tuesday, Jan 6 = Wednesday, Jan 7 = Thursday). Times from the owner's note (format per §25):
Tue 11:00 a.m. · 12:45 p.m. (overwritten digits in the note, read as 12:45: confirm) · 2:00 p.m. · 3:15 p.m.;
Wed 11:00 a.m. · 2:00 p.m. · 3:15 p.m.; Thu 3:00 · 4:15 · 5:30 · 6:45 p.m.
Services (owner's list): Ultimate Escape Package (90 minutes) · Foot Reflexology · Facial & Hand Reflexology with Chanel skincare ·
Spanish Massage. Official PE logo on a soft edgeless light glow (§38). Small greeting: Merry Ukrainian Christmas (Jan 7).
Campaign "Thaw": owner's frosted scarf portrait (hook on the scarf, never on the face) -> facial, hand and foot
reflexology stills as framed insets over their own blurred copies; frost veil melting into warm light between scenes.
Type (new): Gloock + Questrial + Parisienne. Music (§46, new): G minor 3/4, 108 BPM, an original arrangement of the
public-domain Ukrainian carol "Shchedryk" (M. Leontovych, 1916): bandura-like plucked ostinato, choir pad, pizzicato bass,
low bells on reveals, crisp frost shimmer. No later copyrighted arrangement or lyrics used.

  python3 production/jan5_7_pe_thaw.py stills [t ...] | video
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
PH = os.path.join(ROOT, "brand", "photos", "pe-jan5-7")
LOGO = os.path.join(ROOT, "brand", "locations", "the-pure-escape-logo.png")
OUT_DIR = base.OUT_DIR
NAME = "2027-01-05-07-pe-thaw"
W, H, FPS = 1080, 1920, 30
DUR = 35.0
IV, NIGHT, GL = (250, 247, 240), (6, 10, 14), (226, 190, 128)
FROST = (232, 242, 252)
base.GOLDS["thaw"] = ((255, 240, 212), (228, 192, 128), (150, 108, 50))
S_HOOK = (0.0, 4.3)
S_TUE = (3.9, 12.1)
S_WED = (11.7, 18.5)
S_THU = (18.1, 26.5)
S_SVC = (26.1, 30.9)
S_END = (30.5, DUR)
T_HOOK = 0.6
DAYS = {"tue": ("TUESDAY", "January 5", [("11:00", "a.m."), ("12:45", "p.m."), ("2:00", "p.m."), ("3:15", "p.m.")], 4.3),
        "wed": ("WEDNESDAY", "January 6", [("11:00", "a.m."), ("2:00", "p.m."), ("3:15", "p.m.")], 12.1),
        "thu": ("THURSDAY", "January 7", [("3:00", "p.m."), ("4:15", "p.m."), ("5:30", "p.m."), ("6:45", "p.m.")], 18.5)}
T_SVC = 26.5
T_END = 30.9


def gl(size):
    return ImageFont.truetype(os.path.join(base.FONTS, "Gloock-Regular.ttf"), size)


def qs(size):
    return ImageFont.truetype(os.path.join(base.FONTS, "Questrial-Regular.ttf"), size)


def pa(size):
    return ImageFont.truetype(os.path.join(base.FONTS, "Parisienne-Regular.ttf"), size)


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


def star(size, col=(232, 196, 132)):
    """Small eight-point Christmas star (fine gold), drawn supersampled."""
    S = size * 6
    m = Image.new("L", (S, S), 0)
    d = ImageDraw.Draw(m)
    c = S / 2
    pts = []
    for q in range(16):
        r = S * (0.48 if q % 2 == 0 else 0.17) * (1.0 if q % 4 == 0 else 0.72 if q % 2 == 0 else 1)
        a = math.pi * q / 8 - math.pi / 2
        pts.append((c + r * math.cos(a), c + r * math.sin(a)))
    d.polygon(pts, fill=255)
    m = m.resize((size, size), Image.LANCZOS)
    im = Image.new("RGBA", (size, size), col + (0,))
    im.putalpha(m)
    return im


def build():
    rng = np.random.default_rng(57)
    A = {}
    A["grain"] = [rng.normal(0, 1.6, (H, W, 1)).astype(np.float32) for _ in range(3)]
    A["phase"] = cv2.resize(rng.uniform(0, 6.283, (H // 10, W // 10)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC)[..., None]
    fr, k = load("frost-scarf.png")
    A["frost"] = fr
    lum = fr.mean(-1)
    A["frost_tw"] = (np.clip((lum - 150) / 50, 0, 1) * np.clip((fr[..., 2] - fr[..., 0] + 15) / 25, 0, 1))[..., None]
    fa, kf = load("facial.png")
    A["facial"] = fa
    A["facial_fl"] = warm_bright(fa, [(90, 690, 290, 860), (460, 400, 600, 540), (540, 460, 600, 540)], kf)
    ha, kh = load("hand.png")
    A["hand"] = ha
    A["hand_fl"] = warm_bright(ha, [(90, 610, 260, 760), (620, 300, 750, 520), (760, 420, 810, 500)], kh)
    fo, ko = load("foot.jpg")   # 1080 x 1440
    # the AI poster top-right has garbled lettering: soften it so no misspelling is readable
    x0, y0 = int(600 * ko), 0
    reg = fo[y0:int(640 * ko), x0:]
    m = np.zeros(fo.shape[:2], np.float32)
    m[y0:int(640 * ko), x0:] = 1
    m = cv2.GaussianBlur(m, (0, 0), 25)[..., None]
    fo = fo * (1 - m) + cv2.GaussianBlur(fo, (0, 0), 9) * m
    A["foot"] = fo
    A["foot_fl"] = warm_bright(fo, [(980, 600, 1152, 820), (950, 720, 1010, 800)], ko)
    A["svc_bg"] = cv2.resize(cv2.GaussianBlur(cv2.resize(ha, (W // 10, H // 10)), (0, 0), 3), (W, H), interpolation=cv2.INTER_LINEAR)
    n = 300
    A["fl"] = {"x": rng.uniform(0, W, n), "y": rng.uniform(0, H, n), "r": rng.choice([1.0, 1.5, 2.2, 3.2, 4.4], n, p=[.3, .3, .2, .13, .07]),
               "ph": rng.uniform(0, 6.28, n), "dr": rng.uniform(10, 35, n), "a": rng.uniform(0.4, 0.9, n)}
    A["fl"]["v"] = rng.uniform(40, 100, n) * (0.5 + A["fl"]["r"] / 3.5)
    lg = Image.open(LOGO).convert("RGBA")
    lg = lg.crop(lg.getchannel("A").getbbox())
    A["logo"] = lg.resize((420, round(lg.height * 420 / lg.width)), Image.LANCZOS)
    pad = 180
    g = Image.new("L", (A["logo"].width + 2 * pad, A["logo"].height + 2 * pad), 0)
    ImageDraw.Draw(g).ellipse((pad - 50, pad - 40, g.width - pad + 50, g.height - pad + 40), fill=245)
    A["glow"] = Image.new("RGBA", g.size, (252, 246, 236, 0))
    A["glow"].putalpha(g.filter(ImageFilter.GaussianBlur(52)))
    A["star"] = star(34)
    X = {}
    X["h1"] = Tx("11 WARM OPENINGS", qs(70), IV, 8)
    X["h2"] = fitT("time to thaw out", pa, 120, 860, "thaw")
    X["h3"] = Tx("THIS WEEK AT THE PURE ESCAPE", qs(32), IV, 6)
    for key, (dn, dd, tt, _) in DAYS.items():
        X[key + "_d"] = Tx(dn, qs(44), IV, 16)
        X[key + "_n"] = Tx(dd, gl(112), "thaw")
        X[key + "_t"] = [(Tx(a, gl(96), "thaw"), Tx(b, qs(34), IV, 3)) for a, b in tt]
    X["ukr"] = Tx("Merry Christmas to all celebrating Ukrainian Christmas", qs(28), IV, 1)
    X["svc_t"] = fitT("Choose your escape", pa, 120, 860, "thaw")
    X["svc"] = [Tx("ULTIMATE ESCAPE PACKAGE", qs(44), IV, 6), Tx("90 minutes", gl(46), "thaw"),
                Tx("FOOT REFLEXOLOGY", qs(44), IV, 6), Tx("FACIAL & HAND REFLEXOLOGY", qs(44), IV, 6),
                Tx("with Chanel skincare", gl(46), "thaw"), Tx("SPANISH MASSAGE", qs(44), IV, 6)]
    X["e_rows"] = [Tx("TUE · JAN 5", qs(34), IV, 6), fitT("11:00 a.m. · 12:45 p.m. · 2:00 p.m. · 3:15 p.m.", gl, 44, 880, "thaw"),
                   Tx("WED · JAN 6", qs(34), IV, 6), fitT("11:00 a.m. · 2:00 p.m. · 3:15 p.m.", gl, 44, 880, "thaw"),
                   Tx("THU · JAN 7", qs(34), IV, 6), fitT("3:00 p.m. · 4:15 p.m. · 5:30 p.m. · 6:45 p.m.", gl, 44, 880, "thaw")]
    X["e_z"] = Tx("Zarina, RCRT", gl(66), IV)
    X["e_ad"] = Tx("The Pure Escape · 698 Corydon Ave", qs(32), IV, 3)
    X["e_cta"] = Tx("PICK YOUR DAY · DM US TO BOOK", qs(36), "thaw", 6)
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


def sc_hook(t, A):
    img = A["frost"].copy()
    tw = 0.5 + 0.5 * np.sin(t * 4.2 + A["phase"])
    img += A["frost_tw"] * (tw * 70 - 25)
    img = cam(img, t, *S_HOOK, 1.06, 1.0, .5, .5, .44, .5)
    img = snow(img, A, t, 1.2)
    f = to_img(img, A, t)
    X = A["X"]
    a = fade(t, T_HOOK - 0.3, S_HOOK[1] - 0.3, 0.4, 0.4)
    if a > 0.003:   # on the dark scarf (lower third), never on the face
        soft(f, 1270, 1600, 0.45, a)
        letters(f, X["h1"], cxp(X["h1"]), 1370, T_HOOK, t, a, step=0.035)
        p = prog(t, T_HOOK + 0.8, 1.0)
        if p > 0:
            put_shine(f, X["h2"], cxp(X["h2"]), 1490, a * ease_out(p), prog(t, T_HOOK + 1.3, 1.2))
        sharp_in(f, X["h3"], cxp(X["h3"]), 1565, prog(t, T_HOOK + 1.8, 0.6), a, blur=8)
    return f


def to_img(img, A, t):
    return Image.fromarray(np.clip(img + A["grain"][int(t * 15) % 3], 0, 255).astype(np.uint8)).convert("RGBA")


def day_block(f, A, t, key, s, e, ytop):
    """Day label + date, then the times arrive one by one into a 2-column grid (each a short gold-lit beat)."""
    X = A["X"]
    t0 = DAYS[key][3]
    a = fade(t, t0 - 0.2, e - 0.3, 0.4, 0.4)
    if a <= 0.003:
        return
    soft(f, ytop - 110, 1660, 0.55, a)
    d, n = X[key + "_d"], X[key + "_n"]
    letters(f, d, cxp(d), ytop, t0, t, a, step=0.035)
    wipe(f, n, cxp(n), ytop + 112, prog(t, t0 + 0.3, 0.9), a, soft=80)
    tt = X[key + "_t"]
    cols = [W / 2 - 230, W / 2 + 230]
    for q, (big, small) in enumerate(tt):
        tq = t0 + 1.2 + q * 1.1
        col = cols[q % 2] if len(tt) > 1 else W / 2
        row = q // 2
        if len(tt) == 3 and q == 2:
            col = W / 2
        y = ytop + 300 + row * 110
        x = col - (big.adv + 12 + small.adv) / 2
        if q % 2 == 0:
            rise(f, big, x, y, prog(t, tq, 0.6), a)
        else:
            sharp_in(f, big, x, y, prog(t, tq, 0.6), a, scale_from=1.18, blur=14)
        if t > tq + 0.4:
            put_shine(f, big, x, y, a, prog(t, tq + 0.4, 1.0))
        sharp_in(f, small, x + big.adv + 12, y, prog(t, tq + 0.25, 0.5), a, blur=6)


def inset_scene(t, A, key_img, fl, s, e, scale, top, cam_args, push_times):
    img = flick(A[key_img].copy(), A[fl], t, hash(key_img) % 7)
    h0 = img.shape[0]
    z = 1.0 + 0.010 * sum(ease_out(prog(t, tq, 0.9)) for tq in push_times)
    M = np.float32([[z, 0, -(z - 1) * W * cam_args[0]], [0, z, -(z - 1) * h0 * cam_args[1]]])
    img = cv2.warpAffine(img, M, (W, h0), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    img, _ = inset_layer(img, scale, top)
    img = snow(img, A, t + 9, 0.3)
    return to_img(img, A, t)


def times_of(key):
    t0 = DAYS[key][3]
    return [t0 + 1.2 + q * 1.1 for q in range(len(DAYS[key][2]))]


def sc_tue(t, A):
    f = inset_scene(t, A, "facial", "facial_fl", *S_TUE, 0.64, 60, (0.5, 0.4), times_of("tue"))
    day_block(f, A, t, "tue", *S_TUE, 1150)
    return f


def sc_wed(t, A):
    f = inset_scene(t, A, "hand", "hand_fl", *S_WED, 0.64, 60, (0.6, 0.6), times_of("wed"))
    day_block(f, A, t, "wed", *S_WED, 1150)
    return f


def sc_thu(t, A):
    f = inset_scene(t, A, "foot", "foot_fl", *S_THU, 0.66, 60, (0.55, 0.55), times_of("thu"))
    day_block(f, A, t, "thu", *S_THU, 1150)
    X = A["X"]
    a = fade(t, DAYS["thu"][3] + 1.0, S_THU[1] - 0.3, 0.6, 0.4)
    if a > 0.003:   # small greeting under the date, as asked
        u = X["ukr"]
        x = W / 2 - (u.adv + 44) / 2
        yb = 1335
        put(f, A["star"], x, yb - 30, a * (0.8 + 0.2 * math.sin(t * 3)))
        put(f, u.img, x + 44 - u.pad, yb - u.asc, a)
    return f


def sc_svc(t, A):
    img = A["svc_bg"] * 0.40
    img = cam(img, t, *S_SVC, 1.08, 1.0, .5, .5, .5, .5)
    img = snow(img, A, t + 30, 0.7)
    f = to_img(img, A, t)
    X = A["X"]
    a = fade(t, T_SVC - 0.2, S_SVC[1] - 0.3, 0.4, 0.4)
    if a > 0.003:
        p = prog(t, T_SVC, 0.9)
        if p > 0:
            put_shine(f, X["svc_t"], cxp(X["svc_t"]), 600, a * ease_out(p), prog(t, T_SVC + 0.5, 1.2))
        ys = [760, 820, 940, 1060, 1120, 1240]
        for q, (tx, y) in enumerate(zip(X["svc"], ys)):
            tq = T_SVC + 0.6 + q * 0.4
            if q in (1, 4):
                sharp_in(f, tx, cxp(tx), y, prog(t, tq, 0.6), a, blur=10)
            else:
                slide_in(f, tx, cxp(tx), y, prog(t, tq, 0.6), a, -60 if q % 2 == 0 else 60)
    return f


def slide_in(f, tx, x, y, p, a, dx):
    e = ease_out(p)
    if e > 0:
        put(f, tx.img, x - tx.pad + dx * (1 - e), y - tx.asc, a * e)


def sc_end(t, A):
    img = A["svc_bg"] * 0.28
    img = cam(img, t, *S_END, 1.0, 1.06, .5, .5, .5, .5)
    img = snow(img, A, t + 40, 0.5)
    f = to_img(img, A, t)
    X = A["X"]
    a = ease_out(prog(t, T_END - 0.2, 0.5))
    lg, gw = A["logo"], A["glow"]
    pl = ease_out(prog(t, T_END, 0.9))
    yl = 290
    put(f, gw, W / 2 - gw.width / 2, yl + lg.height / 2 - gw.height / 2, a * pl * 0.95)
    put(f, lg, W / 2 - lg.width / 2, yl + 14 * (1 - pl), a * pl)
    ys = [640, 700, 790, 850, 940, 1000]
    for q, (tx, y) in enumerate(zip(X["e_rows"], ys)):
        sharp_in(f, tx, cxp(tx), y, prog(t, T_END + 0.5 + q * 0.15, 0.5), a, blur=8)
    line(f, W / 2, 1060, 320 * ease_in_out(prog(t, T_END + 1.3, 0.6)), GL, a * 0.75)
    sharp_in(f, X["e_z"], cxp(X["e_z"]), 1160, prog(t, T_END + 1.4, 0.5), a, blur=8)
    sharp_in(f, X["e_ad"], cxp(X["e_ad"]), 1225, prog(t, T_END + 1.6, 0.5), a, blur=8)
    p = prog(t, T_END + 1.9, 0.7)
    if p > 0:
        put_shine(f, X["e_cta"], cxp(X["e_cta"]), 1380, a * ease_out(p), prog(t, T_END + 2.3, 1.2))
    return f


SCENES = [(S_HOOK, sc_hook), (S_TUE, sc_tue), (S_WED, sc_wed), (S_THU, sc_thu), (S_SVC, sc_svc), (S_END, sc_end)]
TRS = ["frost", "leak", "frost", "leak", "focus"]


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
        r = 14 if kind != "leak" else 8
        a = a.filter(ImageFilter.GaussianBlur(r * p))
        b = b.filter(ImageFilter.GaussianBlur(r * (1 - p)))
        f = Image.blend(a, b, p)
        kk = math.sin(math.pi * p)
        col = (232, 242, 252) if kind == "frost" else (255, 205, 150)
        f.alpha_composite(Image.new("RGBA", (W, H), col + (int((75 if kind == "frost" else 90) * kk),)))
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
    """Original arrangement of the public-domain melody "Shchedryk" (Leontovych, 1916): G minor, 3/4."""
    n = int(DUR * sr)
    t = np.arange(n) / sr
    rng = np.random.default_rng(1916)
    mus = np.zeros(n)

    def add(at_, sig, g=1.0):
        i = int(at_ * sr)
        if 0 <= i < n:
            k = min(len(sig), n - i)
            mus[i:i + k] += g * sig[:k]
    hz = lambda m: 440.0 * 2 ** ((m - 69) / 12)   # noqa: E731

    def pluck(f0, d=1.2, br=0.75, seed=0):
        return ks(f0, d, sr, bright=br, decay=0.995, seed=seed)

    def choir(f0, d):
        L = int(d * sr)
        tt = np.arange(L) / sr
        env = np.clip(tt / 0.5, 0, 1) * np.clip((d - tt) / 0.6, 0, 1)
        ph = 2 * np.pi * f0 * np.cumsum(1 + 0.004 * np.sin(2 * np.pi * 4.8 * tt)) / sr
        s = np.zeros(L)
        for k in range(1, 14):
            fk = f0 * k
            w = np.exp(-((fk - 700) / 280) ** 2) + 0.6 * np.exp(-((fk - 1150) / 300) ** 2)
            s += w * np.sin(k * ph)
        return s * env

    def bell(f0, d=3.0):
        L = int(d * sr)
        tt = np.arange(L) / sr
        return sum(a * np.sin(2 * np.pi * f0 * r * tt) * np.exp(-tt * dc) for r, a, dc in ((0.5, .6, .8), (1, 1, 1.2), (2.0, .5, 2), (2.76, .3, 3), (5.4, .12, 5)))

    BEAT = 60 / 108
    BAR = 3 * BEAT
    OST = [(0, 70, 1), (1, 69, .5), (1.5, 70, .5), (2, 67, 1)]   # B-flat A B-flat G
    HAR = [(43, [58, 62, 67]), (41, [57, 60, 65]), (39, [55, 58, 63]), (38, [54, 57, 62])]   # Gm · F · E-flat · D
    nb = int(DUR / BAR) + 1
    for b in range(nb):
        t0 = b * BAR
        root, voi = HAR[(b // 2) % 4]
        oct_ = 12 if b >= 8 and (b // 4) % 2 == 1 else 0
        for (bt, m, d) in OST:
            add(t0 + bt * BEAT, 0.07 * pluck(hz(m + oct_), 1.0, 0.8, seed=b * 7 + int(bt * 2)))
        add(t0, 0.06 * pluck(hz(root), 1.6, 0.4, seed=500 + b))
        if b % 2 == 0 and b >= 2:
            for nn in voi:
                add(t0, 0.010 * choir(hz(nn), 2 * BAR + 0.4))
        if b >= 12:   # descending upper line in long notes
            line_ = [74, 72, 70, 69, 67, 65, 67, 69]
            add(t0, 0.03 * choir(hz(line_[(b - 12) % 8]), BAR))
    for _ in range(50):   # frost shimmer
        add(rng.uniform(0, DUR - 1), 0.008 * bell(hz(rng.choice([91, 94, 98, 103])), 0.8))
    reveals = [DAYS[k][3] for k in DAYS] + [tq for k in DAYS for tq in times_of(k)] + [T_SVC, T_END]
    for tt in reveals:
        add(tt, 0.035 * bell(hz(55)))
    st = np.stack([mus, np.roll(mus, int(0.012 * sr))], 1)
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
        for s in [float(x) for x in sys.argv[2:]] or [2.5, 9.5, 17.0, 24.5, 29.0, 33.5]:
            Image.fromarray(frame_at(s, A)).save(os.path.join(OUT_DIR, "qc", f"th-{s:05.2f}s.png"))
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
    Image.fromarray(frame_at(33.6, A)).save(os.path.join(OUT_DIR, f"{NAME}-story.jpg"), quality=94)
    print(NAME)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "video")
