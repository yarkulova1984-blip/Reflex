"""Every year is a new story — New Year 2027 greeting film (Zarina, RCRT), ~60 s, Zara voiceover (json2video).
12 owner-generated frames, each brought to life in code: fireworks that burst and fade over Winnipeg, river shimmer,
falling snow masked to windows, golden sand streaming in the hourglass, a flying graduation cap, gold confetti,
tea steam, rising magic particles, champagne bubbles and a clinking sparkle burst; varied camera moves and transitions.
The voice is spaced out with short pauses between the life events (cut at real silences, measured with faster-whisper)
so every story beat has time to read. Text in the lower third (right-hand night window for the book frame, upper navy
for the logos). Logos: AMT (white) directly on navy; The Pure Escape on a soft edgeless light glow (§38).
Type (new): Libre Caslon Display + Raleway + Corinthia. Music (§46, new): D-flat major, 72 BPM, orchestral: strings,
brass swells, choir pad, timpani, tubular bells, harp glissandi on cuts, cymbal swell into "Happy New Year, Winnipeg".

  python3 production/new_year_stories_film.py stills [t ...] | video
"""
import json, math, os, subprocess, sys, wave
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
PH = os.path.join(ROOT, "brand", "photos", "new-year-stories")
VO = os.path.join(ROOT, "content", "audio", "2027-new-year-stories-vo.mp3")
WORDS = os.path.join(ROOT, "content", "audio", "2027-new-year-stories-vo.words.json")
LOGO_AMT = os.path.join(ROOT, "brand", "locations", "advanced-massage-therapy-logo.png")
LOGO_PE = os.path.join(ROOT, "brand", "locations", "the-pure-escape-logo.png")
OUT_DIR = base.OUT_DIR
SEPARATE = bool(os.environ.get("SEPARATE"))   # AMT and The Pure Escape greeted in two separate scenes (owner, Dec 30)
NAME = "2027-01-every-year-is-a-new-story" + ("-separate" if SEPARATE else "")
W, H, FPS = 1080, 1920, 30
IV, NIGHT, GL = (255, 248, 236), (10, 12, 24), (226, 190, 128)
base.GOLDS["champ"] = ((255, 238, 200), (228, 188, 118), (162, 118, 54))
VO_OFF = 2.0

# ---------- voice timeline with pauses between life events ----------
WD = [tuple(w) for w in json.load(open(WORDS))]
ww = [w[2].strip().lower().strip(",.!?") for w in WD]


def idx(word, after=0.0):
    for i, (s, e, t) in enumerate(WD):
        if s >= after and ww[i] == word:
            return i
    raise KeyError(word)


PAUSE_AT = [(idx("someone", 11.5), 0.75), (idx("someone", 13.2), 0.75), (idx("someone", 14.6), 0.75),
            (idx("someone", 17.3), 0.75), (idx("and", 18.4), 0.75), (idx("i", 19.8), 0.45),
            (idx("every", 27.5), 0.5), (idx("happy", 35.0), 0.5), (idx("happy", 37.5), 0.3), (idx("new", 44.3), 0.4)]
CUTS = []
for i, p in PAUSE_AT:
    CUTS.append(((WD[i - 1][1] + WD[i][0]) / 2, p))


def vt(t_vo):
    return VO_OFF + t_vo + sum(p for c, p in CUTS if c <= t_vo)


def at(word, after=0.0):
    return vt(WD[idx(word, after)][0])


VO_END = vt(WD[-1][1])
DUR = round(VO_END + 3.6, 1)
T = {"goodbye": vt(0.0), "hello": at("hello"), "dear": at("dear"), "hny1": at("happy"), "thisyear": at("this"),
     "s1": at("someone", 9.5), "s2": at("someone", 11.5), "s3": at("someone", 13.2), "s4": at("someone", 14.6),
     "s5": at("someone", 17.3), "s6": at("and", 18.4), "remember": at("i", 19.8), "because": at("because"),
     "every": at("every", 27.5), "wish": at("wish"), "hnyw": at("happy", 35.0), "hnyto": at("happy", 37.5),
     "pure": at("pure"), "newyear": at("new", 44.3), "your": at("your", 46.0)}

# scene order / photo files / cut times (start, end) with 0.5 s overlaps
ORDER = ["02", "01", "03", "04", "05", "06", "07", "08", "09", "10", "11", "12", "01"]
CUT = [0.0, T["dear"] - 0.35, T["s1"] - 0.3, T["s2"] - 0.3, T["s3"] - 0.3, T["s4"] - 0.3, T["s5"] - 0.3, T["s6"] - 0.3,
       T["remember"] - 0.3, T["every"] - 0.35, T["wish"] + 2.0, T["hnyto"] - 0.35, T["newyear"] - 0.35, DUR]
CLIPDIR = os.path.join(PH, "clips")
CLIPS = {0: "02-hourglass", 1: "01-fireworks", 4: "05-skating", 9: "10-book", 10: "11-window", 12: "01-fireworks"}
CACHE = os.path.join("/tmp/claude-0/s/819048754333", "clipcache")
CW, CH_, CFPS = 720, 1280, 24
WIN_CUT = 53 / 24          # hard cut in the window clip: window shot -> face close-up
SC = [(max(0.0, CUT[i] - 0.25), min(DUR, CUT[i + 1] + 0.25)) for i in range(len(ORDER))]
CAM = [(1.00, 1.08, .52, .48, .40, .40), (1.10, 1.02, .55, .50, .40, .45), (1.00, 1.07, .56, .52, .40, .38),
       (1.06, 1.00, .55, .50, .35, .45), (1.00, 1.07, .50, .50, .50, .44), (1.07, 1.00, .45, .55, .45, .45),
       (1.00, 1.06, .50, .50, .38, .42), (1.06, 1.00, .50, .48, .45, .40), (1.00, 1.07, .45, .55, .40, .36),
       (1.08, 1.00, .50, .50, .40, .45), (1.00, 1.07, .40, .45, .35, .35), (1.00, 1.05, .50, .50, .55, .50),
       (1.12, 1.00, .55, .50, .40, .45)]
def logo_split():
    return (SC[11][0] + SC[11][1]) / 2


TR = ["blur", "leak", "zoom", "focus", "leak", "blur", "zoom", "focus", "leak", "blur", "zoom", "gold", "blur"]


def cas(size):
    return ImageFont.truetype(os.path.join(base.FONTS, "LibreCaslonDisplay-Regular.ttf"), size)


def ral(size, wght=700):
    f = ImageFont.truetype(os.path.join(base.FONTS, "Raleway[wght].ttf"), size)
    f.set_variation_by_axes([wght])
    return f


def cor(size):
    return ImageFont.truetype(os.path.join(base.FONTS, "Corinthia-Regular.ttf"), size)


def Tx(s, f, c, tr=0):
    return Text(s, f, c, tracking=tr, shadow=NIGHT)


def fitT(s, mk, size, maxw, c, tr=0):
    return base.fit(lambda z: Tx(s, mk(z), c, tr), size, maxw)


def load(code):
    im = Image.open(os.path.join(PH, f"{code}.png")).convert("RGB")
    k = W / im.width
    return np.asarray(im.resize((W, H), Image.LANCZOS), np.float32), k


def box_mask(boxes, k, fe=20):
    m = np.zeros((H, W), np.float32)
    for (x0, y0, x1, y1) in boxes:
        m[int(y0 * k):int(y1 * k), int(x0 * k):int(x1 * k)] = 1
    return cv2.GaussianBlur(m, (0, 0), fe)


FX = {  # per scene index: twinkle boxes, flicker boxes, snow boxes ('all' = full-frame snowfall), extras
    0: dict(tw=[(560, 380, 941, 700)], fl=[(0, 540, 135, 800)], snow=[(560, 0, 941, 705)], sand=(380, 470, 700)),
    1: dict(tw=[(0, 520, 941, 1000)], fw=(240, 60, 941, 730), water=(0, 1000, 941, 1672)),
    2: dict(tw=[(760, 250, 941, 560)], snow=[(330, 0, 941, 560)]),
    3: dict(tw=[(0, 560, 300, 760)], cap=(552, 82, 722, 248)),
    4: dict(tw=[(0, 150, 941, 700)], fl=[(415, 445, 475, 525), (800, 445, 885, 560)], snow="all"),
    5: dict(tw=[(0, 0, 941, 330), (0, 400, 941, 560)], fl=[(20, 620, 125, 830), (835, 645, 941, 860)], snow="all", glint=[(493, 420)]),
    6: dict(tw=[(60, 0, 941, 420), (0, 800, 941, 985)], snow=[(0, 280, 941, 800)], confetti=True),
    7: dict(inset=0.80, fl=[(855, 555, 941, 675), (760, 265, 941, 365)], snow=[(560, 0, 941, 540)], steam=(875, 815)),
    8: dict(tw=[(625, 0, 941, 1030)], fl=[(35, 555, 145, 705), (455, 265, 545, 335)], snow=[(0, 0, 168, 612)]),
    9: dict(fl=[(0, 350, 125, 525)], snow=[(620, 0, 941, 455)], tw=[(150, 0, 800, 700)], magic=(470, 690)),
    10: dict(tw=[(110, 400, 941, 1100)], fw=(500, 0, 941, 480), water=(500, 690, 941, 870), bubbles=[(505, 448, 540, 525)]),
    11: dict(tw=[(0, 700, 941, 1672)], bubbles=[(110, 1135, 380, 1430), (440, 1160, 700, 1450)], glint=[(415, 1078)], clink=(415, 1078)),
    12: dict(tw=[(0, 520, 941, 1000)], fw=(240, 60, 941, 730), water=(0, 1000, 941, 1672)),
}


def clip_arr(name):
    os.makedirs(CACHE, exist_ok=True)
    raw = os.path.join(CACHE, name + ".rgb")
    if not os.path.exists(raw):
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(CLIPDIR, name + ".mp4"), "-vf", f"scale={CW}:{CH_}",
                        "-f", "rawvideo", "-pix_fmt", "rgb24", raw], check=True)
    a = np.memmap(raw, np.uint8, "r")
    return a.reshape(-1, CH_, CW, 3)


def clip_frame(arr, st):
    n = len(arr)
    fpos = min(max(st * CFPS, 0), n - 1.001)
    i0 = int(fpos)
    w = fpos - i0
    f = arr[i0].astype(np.float32) * (1 - w) + arr[i0 + 1].astype(np.float32) * w
    return cv2.resize(f, (W, H), interpolation=cv2.INTER_CUBIC)


def eye_track(arr):
    """Vertical position of the eyes in the close-up part of the window clip (template match on the left eye)."""
    g = [cv2.cvtColor(arr[q], cv2.COLOR_RGB2GRAY) for q in range(len(arr))]
    ref = 96   # frame 4.0 s: left eye centre ~ (250, 555)
    tpl = g[ref][505:605, 170:330]
    ys = {}
    for q in range(53, len(arr)):
        r = cv2.matchTemplate(g[q][250:900], tpl, cv2.TM_CCOEFF_NORMED)
        _, _, _, loc = cv2.minMaxLoc(r)
        ys[q] = 250 + loc[1] + 50
    qs = np.array(sorted(ys))
    v = np.array([ys[q] for q in qs], np.float32)
    v = np.convolve(np.pad(v, 4, mode="edge"), np.ones(9) / 9, mode="valid")   # smooth
    return dict(zip(qs.tolist(), v.tolist()))


def build():
    rng = np.random.default_rng(2027)
    A = {"sc": []}
    A["clips"] = {n: clip_arr(n) for n in set(CLIPS.values())}
    A["eyes"] = eye_track(A["clips"]["11-window"])
    phase = cv2.resize(rng.uniform(0, 6.283, (H // 14, W // 14)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC)
    A["phase"] = phase[..., None]
    A["phase2"] = cv2.resize(rng.uniform(0, 6.283, (H // 90, W // 90)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC)[..., None]
    A["grain"] = [rng.normal(0, 1.5, (H, W, 1)).astype(np.float32) for _ in range(3)]
    cache = {}
    for si, code in enumerate(ORDER):
        if code in cache and si == 12:
            S = dict(cache[code])
            S["fx"] = FX[si]
            A["sc"].append(S)
            continue
        img, k = load(code)
        fx = FX[si]
        lum = img.mean(-1)
        warm = np.clip((img[..., 0] - img[..., 2] - 8) / 40, 0, 1)
        bright = np.clip((lum - 175) / 60, 0, 1)
        S = {"k": k, "fx": fx}
        if "cap" in fx:
            x0, y0, x1, y1 = [int(v * k) for v in fx["cap"]]
            reg = img[y0:y1, x0:x1]
            rl = reg.mean(-1)
            blk = (reg.max(-1) < 62) & ((reg[..., 2] - reg[..., 0]) < 22)
            tas = ((reg[..., 0] - reg[..., 2]) > 55) & (rl > 90)
            m = (blk | tas).astype(np.uint8)
            m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
            nlab, lab, stats, _ = cv2.connectedComponentsWithStats(m)
            keep = [q for q in range(1, nlab) if stats[q, cv2.CC_STAT_AREA] > 150]
            m = np.isin(lab, keep).astype(np.uint8) * 255
            m = cv2.dilate(m, np.ones((3, 3), np.uint8))
            full = np.zeros((H, W), np.uint8)
            full[y0:y1, x0:x1] = m
            sprite = np.concatenate([reg, cv2.GaussianBlur(m, (0, 0), 1.2)[..., None].astype(np.float32)], -1)
            img = cv2.inpaint(np.clip(img, 0, 255).astype(np.uint8), cv2.dilate(full, np.ones((7, 7), np.uint8)), 7, cv2.INPAINT_TELEA).astype(np.float32)
            S["cap"] = (sprite, x0, y0)
        S["img"] = img
        S["tw"] = (bright * warm * box_mask(fx.get("tw", []), k))[..., None] if fx.get("tw") else None
        S["fl"] = (bright * box_mask(fx.get("fl", []), k, 12))[..., None] if fx.get("fl") else None
        bl = (S["tw"] if S["tw"] is not None else 0) + (S["fl"] if S["fl"] is not None else 0)
        S["bloom"] = cv2.GaussianBlur(img * bl, (0, 0), 16) if not isinstance(bl, int) else None
        if "fw" in fx:
            S["fwm"] = (np.clip((lum - 150) / 70, 0, 1) * box_mask([fx["fw"]], k, 10))[..., None]
            x0, y0, x1, y1 = [v * k for v in fx["fw"]]
            S["bursts"] = [(rng.uniform(0, 30), rng.uniform(x0 + 60, x1 - 60), rng.uniform(y0 + 60, y1 - 120), rng.uniform(150, 260),
                            [(rng.uniform(0, 6.283), rng.uniform(0.6, 1.0)) for _ in range(70)]) for _ in range(16)]
        if "water" in fx:
            S["wm"] = box_mask([fx["water"]], k, 8)
        sn = fx.get("snow")
        if sn:
            if sn == "all":
                S["sn"] = np.ones((H, W, 1), np.float32) * 0.85
            else:
                blue = np.clip((img[..., 2] - img[..., 0] + 8) / 30, 0, 1)
                S["sn"] = (box_mask(sn, k, 6) * blue)[..., None]
            n = 360 if sn == "all" else 220
            S["flakes"] = {"x": rng.uniform(0, W, n), "y": rng.uniform(0, H, n), "r": rng.choice([0.9, 1.3, 1.9, 2.8, 3.8], n, p=[.3, .3, .2, .13, .07]),
                           "ph": rng.uniform(0, 6.28, n), "dr": rng.uniform(8, 30, n), "a": rng.uniform(0.45, 0.95, n)}
            S["flakes"]["v"] = rng.uniform(50, 120, n) * (0.5 + S["flakes"]["r"] / 3.0)
        cache[code] = S
        A["sc"].append(S)
    A["confetti"] = [(rng.uniform(0, W), rng.uniform(-H, H), rng.uniform(60, 140), rng.uniform(0, 6.28), rng.uniform(2.0, 4.5)) for _ in range(260)]
    A["magic"] = [(rng.uniform(0, 4.0), rng.uniform(-90, 90), rng.uniform(140, 320), rng.uniform(0, 6.28), rng.uniform(1.2, 3.6)) for _ in range(380)]
    A["sand"] = [(rng.uniform(0, 1.0), rng.uniform(-3, 3)) for _ in range(160)]
    A["bub"] = [(rng.uniform(0, 1), rng.uniform(0, 1), rng.uniform(0.6, 1.6), rng.uniform(0.4, 1.0)) for _ in range(140)]
    A["clinkp"] = [(rng.uniform(0, 6.283), rng.uniform(60, 330), rng.uniform(1.4, 3.6), rng.uniform(0, 0.2)) for _ in range(120)]
    st = Image.new("L", (90, 90), 0)
    ImageDraw.Draw(st).polygon([(45, 0), (49, 41), (90, 45), (49, 49), (45, 90), (41, 49), (0, 45), (41, 41)], fill=255)
    A["star"] = Image.new("RGBA", (90, 90), (255, 244, 220, 0))
    A["star"].putalpha(st.filter(ImageFilter.GaussianBlur(1.0)))
    la = Image.open(LOGO_AMT).convert("RGBA")
    la = la.crop(la.getchannel("A").getbbox())
    A["lamt"] = la.resize((400, round(la.height * 400 / la.width)), Image.LANCZOS)
    lp = Image.open(LOGO_PE).convert("RGBA")
    lp = lp.crop(lp.getchannel("A").getbbox())
    A["lpe"] = lp.resize((380, round(lp.height * 380 / lp.width)), Image.LANCZOS)
    pad = 170
    g = Image.new("L", (A["lpe"].width + 2 * pad, A["lpe"].height + 2 * pad), 0)
    ImageDraw.Draw(g).ellipse((pad - 40, pad - 30, g.width - pad + 40, g.height - pad + 30), fill=240)
    A["lpe_g"] = Image.new("RGBA", g.size, (252, 246, 236, 0))
    A["lpe_g"].putalpha(g.filter(ImageFilter.GaussianBlur(48)))
    # typography
    A["txt"] = {
        "good": Tx("GOODBYE", ral(64, 800), IV, 20), "y26": Tx("2026", cas(220), "champ"),
        "hello": Tx("HELLO", ral(64, 800), IV, 20), "y27": Tx("2027", cas(220), "champ"),
        "dear1": fitT("Dear friends & clients,", cas, 72, 860, IV), "dear2": fitT("my beloved Winnipeg", cor, 150, 860, "champ"),
        "hny": fitT("HAPPY NEW YEAR!", ral, 84, 860, "champ", 10),
        "ty1": fitT("This year we celebrated", cas, 66, 860, IV), "ty2": fitT("victories big & small", cor, 140, 860, "champ"),
        "some": Tx("SOMEONE", ral(46, 800), IV, 18), "andsome": Tx("AND SOMEONE", ral(40, 800), IV, 14),
        "e1": fitT("became a grandparent", cor, 150, 860, "champ"), "e2": fitT("earned a diploma", cor, 150, 860, "champ"),
        "e3": fitT("found their love", cor, 150, 860, "champ"), "e4": fitT("said \u201cyes\u201d", cor, 160, 860, "champ"),
        "e5": fitT("got married", cor, 160, 860, "champ"), "e6": fitT("wrote a book", cor, 160, 860, "champ"),
        "rem1": fitT("I remember every step", cas, 66, 860, IV), "rem2": fitT("and celebrate it with you", cor, 130, 860, "champ"),
        "sup1": fitT("Supporting each other", cas, 66, 860, IV), "sup2": fitT("truly matters", cor, 150, 860, "champ"),
        "ev1": Tx("EVERY YEAR IS", ral(50, 800), IV, 16), "ev2": fitT("a new story", cor, 190, 860, "champ"),
        "wi1": fitT("Many beautiful stories", cas, 66, 860, IV), "wi2": fitT("& heartfelt moments", cor, 140, 860, "champ"),
        "hw1": fitT("Happy New Year,", cor, 170, 860, "champ"), "hw2": Tx("WINNIPEG!", ral(86, 800), IV, 16),
        "to": Tx("HAPPY NEW YEAR TO", ral(38, 800), IV, 12),
        "carla": Tx("Carla Foley", cas(64), "champ"), "ros": Tx("Rosario Cesario", cas(64), "champ"),
        "ny1": Tx("New year,", cor(170), "champ"), "ny2": fitT("NEW ACHIEVEMENTS", ral, 62, 860, IV, 10),
        "your": Tx("YOUR REFLEXOLOGIST", ral(40, 800), IV, 12), "zr": Tx("Zarina, RCRT", cas(110), "champ"),
    }
    return A


def fade(t, s, e, fi=0.5, fo=0.45):
    return ease_out(prog(t, s, fi)) * (1 - ease_in_out(prog(t, e - fo, fo)))


def soft(f, y0, y1, k, a, col=NIGHT):
    q = (y1 - y0) * 0.3
    wash(f, y0, y0 + q, col, 0.0, k * a)
    wash(f, y0 + q, y1 - q, col, k * a, k * a)
    wash(f, y1 - q, y1, col, k * a, 0.0)


def splat(img, pts, col, core=1.0, halo=0.6, hs=4.0):
    if not pts:
        return img
    can = np.zeros((H // 2, W // 2), np.float32)
    for x, y, r, a in pts:
        if 0 <= x < W and 0 <= y < H and a > 0.02:
            cv2.circle(can, (int(x * 2) // 2, int(y * 2) // 2), max(1, int(r / 2 + 0.5)), float(a), -1, cv2.LINE_AA)
    c1 = cv2.GaussianBlur(can, (0, 0), 0.7)
    c2 = cv2.GaussianBlur(can, (0, 0), hs)
    lay = cv2.resize(c1 * core + c2 * halo * 6, (W, H), interpolation=cv2.INTER_LINEAR)[..., None]
    return img + lay * np.array(col, np.float32)


def clip_scene(i, t, A):
    s0, e0 = SC[i]
    arr = A["clips"][CLIPS[i]]
    L = len(arr) / CFPS
    if i == 10:
        split = T["hnyw"] - 0.45
        if split - 0.25 < t < split + 0.25:
            u = (t - (split - 0.25)) / 0.5
            a_ = clip_frame(arr, (min(t, split) - s0) / (split - s0) * (WIN_CUT - 0.06))
            b_ = eye_band(A, arr, WIN_CUT + 0.04 + max(0.0, t - split) / (e0 - split) * (L - WIN_CUT - 0.1), t, split)
            r = 14 * math.sin(math.pi * u)
            if r > 0.5:
                a_ = cv2.GaussianBlur(a_, (0, 0), r)
                b_ = cv2.GaussianBlur(b_, (0, 0), r)
            return a_ * (1 - u) + b_ * u
        if t < split:   # window shot, gently slowed to fill the time before the close-up
            st = (t - s0) / (split - s0) * (WIN_CUT - 0.06)
            return clip_frame(arr, st)
        st = WIN_CUT + 0.04 + (t - split) / (e0 - split) * (L - WIN_CUT - 0.1)
        return eye_band(A, arr, st, t, split)
    if i == 4:   # skating: real speed from 1.0 s
        return clip_frame(arr, 1.0 + (t - s0))
    return clip_frame(arr, (t - s0) / (e0 - s0) * (L - 0.05))


def eye_band(A, arr, st, t, split):
    """Close-up cropped to a cinematic band of the eyes only (brows to upper nose; mouth never in frame)."""
    q = min(max(int(st * CFPS), 53), len(arr) - 1)
    ey = A["eyes"].get(q, 555)
    src = clip_frame(arr, st)   # 1080 x 1920
    sk = W / CW
    top = int((ey - 205) * sk)
    bh = int(400 * sk)
    top = min(max(top, 0), H - bh)
    band = src[top:top + bh]
    bg = cv2.GaussianBlur(cv2.resize(clip_frame(arr, WIN_CUT - 0.1), (W // 8, H // 8)), (0, 0), 6)
    bg = cv2.resize(bg, (W, H), interpolation=cv2.INTER_LINEAR) * 0.45
    y0 = 500
    m = np.ones((bh, 1, 1), np.float32)
    fe = 70
    m[:fe, 0, 0] = np.linspace(0, 1, fe)
    m[-fe:, 0, 0] = np.linspace(1, 0, fe)
    bg[y0:y0 + bh] = bg[y0:y0 + bh] * (1 - m) + band * m
    p = ease_out(prog(t, split, 0.6))
    for yy in (y0 + 30, y0 + bh - 32):
        L_ = int(620 * p)
        if L_ > 2:
            bg[yy:yy + 2, (W - L_) // 2:(W + L_) // 2] = bg[yy:yy + 2, (W - L_) // 2:(W + L_) // 2] * 0.3 + np.array(GL, np.float32) * 0.7
    return bg


def scene(i, t, A):
    S = A["sc"][i]
    fx = S["fx"]
    k = S["k"]
    s0, e0 = SC[i]
    lt = t - s0
    if i in CLIPS:
        img = clip_scene(i, t, A)
        fx = {}
        S = {"tw": None, "fl": None, "bloom": None, "k": S["k"]}
    else:
        img = S["img"].copy()
    if S["tw"] is not None:
        tw = 0.5 + 0.5 * np.sin(t * 3.2 + A["phase"])
        img += S["tw"] * (tw * 80 - 22) * np.array([1.0, 0.86, 0.62], np.float32)
    if S["fl"] is not None:
        fl = 1 + 0.10 * math.sin(t * 12.9 + i) * math.sin(t * 7.1) + 0.05 * math.sin(t * 22.1)
        img += S["fl"] * img * (fl - 1) * 1.6
    if S.get("bloom") is not None:
        img += S["bloom"] * 0.5 * (0.8 + 0.2 * math.sin(t * 1.3 + i))
    if "water" in fx:
        yy = np.arange(H, dtype=np.float32)[:, None]
        xx = np.arange(W, dtype=np.float32)[None, :]
        dx = 3.0 * np.sin(yy * 0.09 + t * 2.4) * S["wm"]
        dy = 1.5 * np.sin(xx * 0.02 + yy * 0.05 + t * 1.7) * S["wm"]
        img = cv2.remap(img, (xx + dx).astype(np.float32), (yy + dy + 0 * xx).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    if "fw" in fx:
        pulse = 0.55 + 0.45 * np.sin(t * 1.6 + A["phase2"] * 2)
        img += S["fwm"] * img * (pulse - 0.6) * 0.9
        pts = []
        flash = []
        for (t0, bx, by, rad, rays) in S["bursts"]:
            u = (t - t0) % 3.2
            if u > 2.2:
                continue
            ex = ease_out(min(1.0, u / 0.9))
            a = (1 - u / 2.2) ** 1.4
            if u < 0.25:
                flash.append((bx, by, 18, 1 - u / 0.25))
            for (ang, sp) in rays:
                for tr in (0.0, 0.08, 0.16):
                    d = rad * sp * ease_out(min(1.0, max(0.0, u - tr) / 0.9))
                    pts.append((bx + math.cos(ang) * d, by + math.sin(ang) * d + 60 * u * u, 2.2 - tr * 6, a * (1 - tr * 3.5) * (0.65 + 0.35 * math.sin(u * 30 + ang))))
        img = splat(img, pts, (255, 214, 140), core=0.8, halo=0.25)
        img = splat(img, flash, (255, 236, 200), core=1.0, halo=0.9, hs=10)
    if "sand" in fx:
        x0, ya, yb = fx["sand"][0] * k, fx["sand"][1] * k, fx["sand"][2] * k
        pts = []
        for (ph, jx) in A["sand"]:
            u = (lt * 0.9 + ph) % 1.0
            pts.append((x0 + jx * 0.6, ya + (yb - ya) * u, 1.4, 0.55 + 0.45 * math.sin(lt * 20 + ph * 30)))
        img = splat(img, pts, (255, 222, 150), core=0.9, halo=0.25)
    if "flakes" in S and i not in CLIPS:
        fk = S["flakes"]
        can = np.zeros((H // 2, W // 2), np.float32)
        ys = (fk["y"] + fk["v"] * t) % H
        xs = fk["x"] + fk["dr"] * np.sin(t * 0.9 + fk["ph"])
        for x, y, r, a in zip(xs, ys, fk["r"], fk["a"]):
            cv2.circle(can, (int(x * 2) // 2, int(y * 2) // 2), max(1, int(r / 2 + 0.5)), float(a), -1, cv2.LINE_AA)
        can = cv2.resize(cv2.GaussianBlur(can, (0, 0), 0.8), (W, H), interpolation=cv2.INTER_LINEAR)[..., None]
        img = img * (1 - can * S["sn"] * 0.8) + can * S["sn"] * 0.8 * np.array([236, 242, 255], np.float32)
    if fx.get("confetti"):
        pts = []
        for (x, y, v, ph, r) in A["confetti"]:
            yy_ = (y + v * lt) % (H + 200) - 100
            spin = abs(math.sin(lt * 4 + ph))
            pts.append((x + 25 * math.sin(lt * 1.1 + ph), yy_, r * (0.4 + 0.6 * spin), 0.35 + 0.55 * spin))
        img = splat(img, pts, (255, 206, 120), core=0.9, halo=0.15)
    if "magic" in fx:
        cx, cy = fx["magic"][0] * k, fx["magic"][1] * k
        pts = []
        for (t0, dx, h, ph, r) in A["magic"]:
            u = (lt + t0) % 4.0
            p = u / 4.0
            x = cx + dx * (0.3 + p) + 40 * math.sin(u * 1.5 + ph)
            y = cy - h * u
            pts.append((x, y, r, (1 - p) * (0.5 + 0.5 * math.sin(u * 9 + ph))))
        img = splat(img, pts, (255, 220, 150), core=0.9, halo=0.4)
    if "bubbles" in fx:
        pts = []
        for (x0, y0, x1, y1) in fx["bubbles"]:
            for (bx, ph, r, a) in A["bub"]:
                u = (lt * 0.35 + ph) % 1.0
                pts.append(((x0 + (x1 - x0) * bx) * k + 2 * math.sin(lt * 5 + ph * 9), (y1 - (y1 - y0) * u) * k, r * (1 if (x1 - x0) > 100 else 0.7), a * 0.8))
        img = splat(img, pts, (255, 236, 190), core=0.9, halo=0.15)
    if "steam" in fx:
        sx, sy = fx["steam"][0] * k, fx["steam"][1] * k
        pts = [(sx + 18 * math.sin(lt * 1.3 + q) + 6 * q, sy - (lt * 40 + q * 45) % 230, 9 + q * 0.6, 0.12 * (1 - ((lt * 40 + q * 45) % 230) / 230)) for q in range(9)]
        img = splat(img, pts, (255, 250, 240), core=0.0, halo=0.6, hs=12)
    if "cap" in S:
        spr, cx0, cy0 = S["cap"]
        p = ease_in_out(prog(lt, 0.0, e0 - s0))
        ang = -6 + 14 * p + 4 * math.sin(lt * 2.2)
        dy = 40 - 90 * p + 10 * math.sin(lt * 3.1)
        M = cv2.getRotationMatrix2D((spr.shape[1] / 2, spr.shape[0] / 2), ang, 1.0)
        rs = cv2.warpAffine(spr, M, (spr.shape[1], spr.shape[0]), flags=cv2.INTER_LINEAR, borderValue=(0, 0, 0, 0))
        yy0 = int(cy0 + dy)
        if yy0 > -spr.shape[0]:
            ys0, ys1 = max(0, yy0), min(H, yy0 + spr.shape[0])
            part = rs[ys0 - yy0:ys1 - yy0]
            a_ = part[..., 3:] / 255
            reg = img[ys0:ys1, cx0:cx0 + spr.shape[1]]
            reg[:] = reg * (1 - a_) + part[..., :3] * a_
    z0, z1, x0f, x1f, y0f, y1f = CAM[i]
    if SEPARATE and i == 11:
        LS = logo_split()
        if t >= LS:
            img = np.ascontiguousarray(img[:, ::-1])
            z0, z1, x0f, x1f, y0f, y1f = 1.10, 1.03, .5, .5, .56, .5
            s0 = LS
        else:
            z0, z1, x0f, x1f, y0f, y1f = 1.0, 1.06, .5, .5, .5, .52
            e0 = LS
    if i in CLIPS:
        z0, z1 = 1.0, 1.04
    p = ease_in_out(prog(t, s0, e0 - s0))
    z = z0 + (z1 - z0) * p
    cw, ch = W / z, H / z
    ox = min(max((x0f + (x1f - x0f) * p) * W - cw / 2, 0), W - cw)
    oy = min(max((y0f + (y1f - y0f) * p) * H - ch / 2, 0), H - ch)
    Mx = np.float32([[z, 0, -ox * z], [0, z, -oy * z]])
    img = cv2.warpAffine(img, Mx, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    if fx.get("inset"):
        sc_ = fx["inset"]
        bg = cv2.GaussianBlur(cv2.resize(img, (W // 4, H // 4)), (0, 0), 8)
        bg = cv2.resize(bg, (W, H), interpolation=cv2.INTER_LINEAR) * 0.42
        fw_, fh_ = int(W * sc_), int(H * sc_)
        fg = cv2.resize(img, (fw_, fh_), interpolation=cv2.INTER_AREA)
        m = np.ones((fh_, fw_), np.float32)
        m = cv2.GaussianBlur(cv2.copyMakeBorder(m[40:-40, 40:-40], 40, 40, 40, 40, cv2.BORDER_CONSTANT, value=0), (0, 0), 18)[..., None]
        x0_ = (W - fw_) // 2
        bg[0:fh_, x0_:x0_ + fw_] = bg[0:fh_, x0_:x0_ + fw_] * (1 - m) + fg * m
        img = bg
    img = img + A["grain"][int(t * 15) % 3]
    f = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).convert("RGBA")

    def to_out(px, py):
        return (px * k - ox) * z, (py * k - oy) * z
    for (gx, gy) in fx.get("glint", []):
        g = max(0.0, math.sin(t * 2.4 + gx)) ** 6
        if g > 0.05:
            X, Y = to_out(gx, gy)
            put(f, A["star"], X - 45, Y - 45, g)
    if "clink" in fx:
        u = t - (s0 + 0.9)
        if 0 < u < 2.2:
            X, Y = to_out(*fx["clink"])
            pts = []
            for (ang, dist, r, dl) in A["clinkp"]:
                v = u - dl
                if v > 0:
                    d = dist * ease_out(min(1.0, v / 1.2))
                    pts.append((X + math.cos(ang) * d, Y + math.sin(ang) * d - 30 * v + 50 * v * v, r, (1 - min(1.0, v / 1.9))))
            arr = np.asarray(f.convert("RGB"), np.float32)
            arr = splat(arr, pts, (255, 226, 160), core=0.9, halo=0.4)
            f = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).convert("RGBA")
    texts(i, t, f, A)
    return f


def two(f, A, a1, a2, k1, k2, t, t1, y1=1330, y2=1470, cx=W / 2, band=True, style=0):
    TX = A["txt"]
    a = 1.0
    if band:
        soft(f, y1 - 170, y2 + 110, 0.5, a1)
    top, bot = TX[k1], TX[k2]
    if style == 0:
        letters(f, top, cx - top.adv / 2, y1, t1, t, a1, step=0.04)
    elif style == 1:
        sharp_in(f, top, cx - top.adv / 2, y1, prog(t, t1, 0.6), a1, blur=12)
    else:
        rise(f, top, cx - top.adv / 2, y1, prog(t, t1, 0.6), a1)
    p = prog(t, t1 + 0.35, 0.9)
    if p > 0:
        put_shine(f, bot, cx - bot.adv / 2, y2 + 10 * (1 - ease_out(p)), a2 * ease_out(p), prog(t, t1 + 0.9, 1.3))


def texts(i, t, f, A):
    TX = A["txt"]
    s0, e0 = SC[i]
    cx = W / 2
    if i == 0:
        a = fade(t, T["goodbye"] - 0.2, T["hello"] - 0.1, 0.4, 0.35)
        if a > 0.003:
            two(f, A, a, a, "good", "y26", t, T["goodbye"] - 0.15, 1300, 1520)
        a = fade(t, T["hello"] - 0.1, e0 - 0.3, 0.4, 0.35)
        if a > 0.003:
            two(f, A, a, a, "hello", "y27", t, T["hello"] - 0.05, 1300, 1520, style=1)
    elif i == 1:
        a = fade(t, T["dear"] - 0.2, T["hny1"] - 0.15, 0.4, 0.35)
        if a > 0.003:
            two(f, A, a, a, "dear1", "dear2", t, T["dear"] - 0.1, 1300, 1450, style=1)
        a = fade(t, T["hny1"] - 0.15, T["thisyear"] - 0.15, 0.3, 0.35)
        if a > 0.003:
            soft(f, 1200, 1520, 0.5, a)
            sharp_in(f, TX["hny"], cx - TX["hny"].adv / 2, 1380, prog(t, T["hny1"] - 0.1, 0.5), a, scale_from=1.15, blur=16)
            if t > T["hny1"] + 0.4:
                put_shine(f, TX["hny"], cx - TX["hny"].adv / 2, 1380, a, prog(t, T["hny1"] + 0.4, 1.0))
        a = fade(t, T["thisyear"] - 0.15, e0 - 0.3, 0.4, 0.35)
        if a > 0.003:
            two(f, A, a, a, "ty1", "ty2", t, T["thisyear"] - 0.1, 1300, 1450, style=2)
    elif 2 <= i <= 6:
        key = ["e1", "e2", "e3", "e4", "e5"][i - 2]
        t1 = [T["s1"], T["s2"], T["s3"], T["s4"], T["s5"]][i - 2]
        a = fade(t, t1 - 0.2, e0 - 0.3, 0.35, 0.35)
        two(f, A, a, a, "some", key, t, t1 - 0.1, 1310, 1470, style=[0, 1, 2, 0, 1][i - 2])
    elif i == 7:
        a = fade(t, T["s6"] - 0.2, e0 - 0.3, 0.35, 0.35)
        two(f, A, a, a, "andsome", "e6", t, T["s6"] - 0.1, 1690 - 330, 1500, band=False, style=2)
    elif i == 8:
        a = fade(t, T["remember"] - 0.2, T["because"] - 0.1, 0.4, 0.35)
        if a > 0.003:
            two(f, A, a, a, "rem1", "rem2", t, T["remember"] - 0.1, 1330, 1470, style=1)
        a = fade(t, T["because"] - 0.1, e0 - 0.3, 0.4, 0.35)
        if a > 0.003:
            two(f, A, a, a, "sup1", "sup2", t, T["because"], 1330, 1480, style=2)
    elif i == 9:
        a = fade(t, T["every"] - 0.2, T["wish"] - 0.4, 0.4, 0.35)
        if a > 0.003:
            two(f, A, a, a, "ev1", "ev2", t, T["every"] - 0.1, 1290, 1480)
        a = fade(t, T["wish"] - 0.4, e0 - 0.3, 0.4, 0.35)
        if a > 0.003:
            two(f, A, a, a, "wi1", "wi2", t, T["wish"] - 0.3, 1330, 1470, style=1)
    elif i == 10:
        a = fade(t, T["hnyw"] - 0.2, e0 - 0.3, 0.4, 0.35)
        if a <= 0.003:
            return
        soft(f, 1180, 1580, 0.45, a)
        p = prog(t, T["hnyw"] - 0.1, 0.9)
        if p > 0:
            put_shine(f, TX["hw1"], cx - TX["hw1"].adv / 2, 1340 + 10 * (1 - ease_out(p)), a * ease_out(p), prog(t, T["hnyw"] + 0.6, 1.2))
        sharp_in(f, TX["hw2"], cx - TX["hw2"].adv / 2, 1490, prog(t, T["hnyw"] + 0.5, 0.6), a, scale_from=1.15, blur=14)
    elif i == 11 and SEPARATE:
        LS = logo_split()
        for (t0, t1, lg, glow, name) in ((s0 + 0.3, LS - 0.05, A["lamt"], None, "carla"), (LS + 0.15, e0 - 0.05, A["lpe"], A["lpe_g"], "ros")):
            a = fade(t, t0, t1, 0.4, 0.4)
            if a <= 0.003:
                continue
            letters(f, TX["to"], cx - TX["to"].adv / 2, 360, t0 + 0.05, t, a, step=0.03)
            line(f, cx, 390, 340 * ease_in_out(prog(t, t0 + 0.4, 0.7)), GL, a * 0.85, thick=2)
            pa = ease_out(prog(t, t0 + 0.5, 0.8))
            yl = 470
            if glow is not None:
                put(f, glow, cx - glow.width / 2, yl + lg.height / 2 - glow.height / 2, a * pa * 0.95)
            put(f, lg, cx - lg.width / 2, yl + 12 * (1 - pa), a * pa)
            nm = TX[name]
            sharp_in(f, nm, cx - nm.adv / 2, yl + lg.height + 95, prog(t, t0 + 1.1, 0.6), a, blur=10)
            if t > t0 + 1.7:
                put_shine(f, nm, cx - nm.adv / 2, yl + lg.height + 95, a, prog(t, t0 + 1.7, 1.2))
    elif i == 11:
        a = fade(t, T["hnyto"] - 0.2, e0 - 0.3, 0.4, 0.4)
        letters(f, TX["to"], cx - TX["to"].adv / 2, 330, T["hnyto"] - 0.1, t, a, step=0.03)
        line(f, cx, 360, 340 * ease_in_out(prog(t, T["hnyto"] + 0.3, 0.7)), GL, a * 0.85, thick=2)
        pa = ease_out(prog(t, T["hnyto"] + 0.4, 0.8))
        lg = A["lamt"]
        put(f, lg, cx - lg.width / 2, 410 + 12 * (1 - pa), a * pa)
        sharp_in(f, TX["carla"], cx - TX["carla"].adv / 2, 410 + lg.height + 70, prog(t, at("carla") - 0.1, 0.6), a, blur=10)
        pp = ease_out(prog(t, T["pure"] - 0.4, 0.8))
        lp, gw = A["lpe"], A["lpe_g"]
        yp = 410 + lg.height + 150
        put(f, gw, cx - gw.width / 2, yp + lp.height / 2 - gw.height / 2, a * pp * 0.95)
        put(f, lp, cx - lp.width / 2, yp + 12 * (1 - pp), a * pp)
        sharp_in(f, TX["ros"], cx - TX["ros"].adv / 2, yp + lp.height + 75, prog(t, at("rosario") - 0.1, 0.6), a, blur=10)
    elif i == 12:
        a = fade(t, T["newyear"] - 0.2, T["your"] - 0.15, 0.4, 0.35)
        if a > 0.003:
            soft(f, 1170, 1560, 0.5, a)
            p = prog(t, T["newyear"] - 0.1, 0.9)
            if p > 0:
                put_shine(f, TX["ny1"], cx - TX["ny1"].adv / 2, 1330, a * ease_out(p), prog(t, T["newyear"] + 0.5, 1.2))
            letters(f, TX["ny2"], cx - TX["ny2"].adv / 2, 1470, T["newyear"] + 0.6, t, a, step=0.035)
        a = fade(t, T["your"] - 0.15, DUR + 1, 0.5, 0.3)
        if a > 0.003:
            soft(f, 1170, 1580, 0.55, a)
            letters(f, TX["your"], cx - TX["your"].adv / 2, 1300, T["your"] - 0.1, t, a, step=0.03)
            line(f, cx, 1335, 360 * ease_in_out(prog(t, T["your"] + 0.4, 0.7)), GL, a * 0.85, thick=2)
            p = prog(t, T["your"] + 0.5, 1.0)
            if p > 0:
                put_shine(f, TX["zr"], cx - TX["zr"].adv / 2, 1470 + 10 * (1 - ease_out(p)), a * ease_out(p), prog(t, T["your"] + 1.2, 1.4))


def frame_at(t, A):
    act = [i for i, (s, e) in enumerate(SC) if s <= t < e]
    if not act:
        act = [len(SC) - 1]
    if len(act) == 1:
        f = scene(act[0], t, A)
    else:
        i, j = act[0], act[1]
        s = SC[j][0]
        p = ease_in_out(prog(t, s, SC[i][1] - s))
        a, b = scene(i, t, A), scene(j, t, A)
        kind = TR[i]
        if kind in ("blur", "focus"):
            r = 16 if kind == "blur" else 12
            a = a.filter(ImageFilter.GaussianBlur(r * p))
            b = b.filter(ImageFilter.GaussianBlur(r * (1 - p)))
        elif kind == "zoom":
            za = 1 + 0.08 * p
            aa = a.resize((int(W * za), int(H * za)), Image.BILINEAR)
            a = aa.crop((int((aa.width - W) / 2), int((aa.height - H) / 2), int((aa.width - W) / 2) + W, int((aa.height - H) / 2) + H))
            zb = 0.96 + 0.04 * p
            bb = b.resize((int(W / zb), int(H / zb)), Image.BILINEAR)
            b = bb.crop((int((bb.width - W) / 2), int((bb.height - H) / 2), int((bb.width - W) / 2) + W, int((bb.height - H) / 2) + H))
        f = Image.blend(a, b, p)
        if kind in ("leak", "gold"):
            kk = math.sin(math.pi * p)
            col = (255, 196, 120) if kind == "leak" else (255, 226, 170)
            lay = Image.new("RGBA", (W, H), col + (0,))
            g = np.linspace(1, 0.2, W, dtype=np.float32)[None, :] if kind == "leak" else np.ones((1, W), np.float32)
            lay.putalpha(Image.fromarray((np.repeat(g, H, 0) * 105 * kk).astype(np.uint8)))
            f.alpha_composite(lay)
    if SEPARATE:
        LS = logo_split()
        if abs(t - LS) < 0.4:
            r = 18 * (1 - abs(t - LS) / 0.4)
            f = f.filter(ImageFilter.GaussianBlur(r))
            f.alpha_composite(Image.new("RGBA", (W, H), (255, 228, 180, int(35 * (1 - abs(t - LS) / 0.4)))))
    bi = 1 - ease_out(prog(t, 0.0, 1.0))
    bo = ease_in_out(prog(t, DUR - 1.4, 1.4))
    b = max(bi, bo)
    if b > 0.01:
        f = f.filter(ImageFilter.GaussianBlur(22 * b))
        if bo > 0.01:
            f.alpha_composite(Image.new("RGBA", (W, H), (255, 240, 214, int(70 * bo))))
    return np.asarray(f.convert("RGB"))


_A = None


def _init():
    global _A
    _A = build()


def _render(i):
    return frame_at(i / FPS, _A).tobytes()


# ---------------- audio ----------------
def voice_track(sr):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", VO, "-af", "aresample=48000:resampler=soxr", "-f", "f32le", "-ac", "1", "-"], capture_output=True, check=True).stdout
    v = np.frombuffer(raw, np.float32).astype(np.float64)
    out = np.zeros(int(DUR * sr))
    bounds = [0.0] + [c for c, _ in CUTS] + [len(v) / sr]
    for q in range(len(bounds) - 1):
        a_, b_ = int(bounds[q] * sr), int(bounds[q + 1] * sr)
        seg = v[a_:b_].copy()
        fd = min(int(0.01 * sr), len(seg) // 2)
        seg[:fd] *= np.linspace(0, 1, fd)
        seg[-fd:] *= np.linspace(1, 0, fd)
        st_ = int(vt(bounds[q]) * sr)
        k = min(len(seg), len(out) - st_)
        out[st_:st_ + k] += seg[:k]
    return out


def synth_audio(path, sr=48000):
    n = int(DUR * sr)
    t = np.arange(n) / sr
    rng = np.random.default_rng(72)
    mus = np.zeros(n)

    def add(at_, sig, g=1.0):
        i = int(at_ * sr)
        if i >= n or i < 0:
            return
        k = min(len(sig), n - i)
        mus[i:i + k] += g * sig[:k]
    hz = lambda m_: 440.0 * 2 ** ((m_ - 69) / 12)   # noqa: E731

    def strings(f0, L, bright=7.0):
        tt = np.arange(L) / sr
        s_ = np.zeros(L)
        for dt in (-0.004, 0.0, 0.005):
            ph = 2 * np.pi * f0 * (1 + dt) * np.cumsum(1 + 0.003 * np.sin(2 * np.pi * 5.3 * tt + dt * 900)) / sr
            s_ += sum(np.sin(k_ * ph) * np.exp(-k_ / bright) / k_ for k_ in range(1, 12))
        return s_ / 3

    def brass(f0, L):
        tt = np.arange(L) / sr
        env = np.clip(tt / 0.35, 0, 1)
        ph = 2 * np.pi * f0 * tt
        return sum(np.sin(k_ * ph) * np.exp(-k_ / (2.5 + 4 * env)) / k_ ** 0.8 for k_ in range(1, 10)) * env

    def choir(f0, L):
        tt = np.arange(L) / sr
        ph = 2 * np.pi * f0 * np.cumsum(1 + 0.004 * np.sin(2 * np.pi * 4.6 * tt)) / sr
        s_ = np.zeros(L)
        for k_ in range(1, 16):
            fk = f0 * k_
            w_ = np.exp(-((fk - 650) / 260) ** 2) + 0.6 * np.exp(-((fk - 1100) / 300) ** 2) + 0.25 * np.exp(-((fk - 2600) / 500) ** 2)
            s_ += w_ * np.sin(k_ * ph)
        return s_

    def timp(f0, g=1.0):
        L = int(1.6 * sr)
        tt = np.arange(L) / sr
        return g * (np.sin(2 * np.pi * np.cumsum(f0 * (1 + 0.15 * np.exp(-tt * 20))) / sr) * np.exp(-tt * 2.6) + rng.normal(0, 0.3, L) * np.exp(-tt * 40))

    def bell(f0, d=4.0):
        L = int(d * sr)
        tt = np.arange(L) / sr
        parts = [(0.5, 0.5, 0.6), (1.0, 1.0, 1.0), (1.19, 0.4, 1.5), (1.5, 0.3, 1.9), (2.0, 0.45, 2.3), (2.52, 0.2, 3.0), (3.0, 0.15, 3.6)]
        return sum(a * np.sin(2 * np.pi * f0 * r * tt + r) * np.exp(-tt * dcy) for r, a, dcy in parts) * np.clip(tt / 0.002, 0, 1)

    def swell(L):
        tt = np.arange(L) / sr
        X = np.fft.rfft(rng.normal(0, 1, L) * (tt / (L / sr)) ** 2.5)
        X *= np.exp(-((np.fft.rfftfreq(L, 1 / sr) - 6000) / 5000) ** 2)
        return np.fft.irfft(X, L)

    BPM = 72
    BEAT = 60 / BPM
    BAR = 4 * BEAT
    # D-flat major: Db · Ab/C · Bbm · Gb · Db/F · Gb · Absus · Ab
    CH = [(49, [61, 65, 68]), (48, [60, 63, 68]), (46, [58, 61, 65]), (42, [58, 61, 66]),
          (41, [61, 65, 68]), (42, [58, 61, 66]), (44, [61, 63, 68]), (44, [60, 63, 68])]
    nb = int(DUR / BAR) + 1
    climax = T["hnyw"]
    for b in range(nb):
        root, voi = CH[b % 8]
        t0 = b * BAR
        L = int((BAR + 0.6) * sr)
        tt = np.arange(L) / sr
        env = np.clip(tt / 0.6, 0, 1) * np.clip((BAR + 0.6 - tt) / 0.6, 0, 1)
        inten = 0.55 + 0.45 * min(1.0, t0 / climax) + (0.35 if t0 >= climax - 0.5 else 0)
        add(t0, 0.020 * inten * env * strings(hz(root - 12), L, 5))
        add(t0, 0.016 * inten * env * strings(hz(root), L, 6))
        for nn in voi:
            add(t0, 0.010 * inten * env * strings(hz(nn), L, 8))
        if t0 > 9:
            add(t0, 0.006 * inten * env * choir(hz(voi[1] - 12 if voi[1] > 64 else voi[1]), L))
        if t0 > 20 or t0 < 6:
            add(t0, 0.010 * inten * env * brass(hz(voi[0] - 12), L))
            add(t0, 0.008 * inten * env * brass(hz(voi[2] - 12), L))
        add(t0, 0.12 * inten * timp(hz(root)))
        if t0 >= climax - 0.5:
            add(t0 + 2 * BEAT, 0.08 * timp(hz(root + 7)))
    # tubular bells: intro + climax + final
    for at_, m in ((0.15, 73), (0.9, 68), (1.6, 65), (T["hello"], 73), (climax, 73), (climax + 0.6, 80), (T["your"], 73), (T["your"] + 0.8, 68)):
        add(at_, 0.06 * bell(hz(m)))
    # harp glissando on each cut
    for c in CUT[1:-1]:
        for q, m in enumerate([61, 65, 68, 73, 77, 80, 85, 89]):
            add(c - 0.35 + 0.045 * q, 0.035 * ks(hz(m), 1.4, sr, bright=0.7, decay=0.996, seed=q))
    # cymbal swell + timpani roll into the climax
    add(climax - 2.6, 0.10 * swell(int(2.6 * sr)))
    for q in range(26):
        add(climax - 2.0 + q * 0.077, 0.02 * (q / 26) * timp(hz(37)))
    add(climax, 0.25 * timp(hz(37)))
    add(T["your"] - 1.6, 0.06 * swell(int(1.6 * sr)))
    # duck music under the voice
    voice = voice_track(sr)
    act = np.zeros(n)
    for (s, e, _) in WD:
        a_, b_ = int((vt(s) - 0.12) * sr), int((vt(e) + 0.25) * sr)
        act[max(0, a_):min(n, b_)] = 1
    ker = np.ones(int(0.25 * sr)) / int(0.25 * sr)
    act = np.convolve(act, ker, mode="same")
    duck = 1 - 0.62 * np.clip(act, 0, 1)
    if os.environ.get("NOVOICE"):
        voice *= 0
        duck = np.ones(n)
    mus = mus / (np.max(np.abs(mus)) + 1e-9) * 0.55 * duck * (0.0 if os.environ.get("NOMUSIC") else 1.0)
    voice = voice / (np.max(np.abs(voice)) + 1e-9) * 0.85 if voice.any() else voice
    mix = mus + voice
    st = np.stack([mus * 0.9 + np.roll(mus, int(0.012 * sr)) * 0.1 + voice, np.roll(mus, int(0.01 * sr)) + voice], 1)
    st *= (np.clip((DUR - t) / 1.8, 0, 1) * np.clip(t / 0.2, 0, 1))[:, None]
    st = st / np.max(np.abs(st)) * 10 ** (-1.5 / 20)
    with wave.open(path, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes((st * 32767).astype(np.int16).tobytes())
    _ = mix


def main(mode):
    os.makedirs(os.path.join(OUT_DIR, "qc"), exist_ok=True)
    if mode in ("nomusic", "musiconly"):
        os.environ["NOMUSIC" if mode == "nomusic" else "NOVOICE"] = "1"
        suffix = "voice-only" if mode == "nomusic" else "music-only"
        wav = os.path.join(OUT_DIR, f".{NAME}-{suffix}.wav")
        synth_audio(wav)
        src = os.path.join(OUT_DIR, f"{NAME}.mp4")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", src, "-i", wav, "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                        "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "48000", "-c:a", "aac", "-b:a", "192k", "-shortest",
                        "-movflags", "+faststart", os.path.join(OUT_DIR, f"{NAME}-{suffix}.mp4")], check=True)
        os.remove(wav)
        return
    if mode == "stills":
        A = build()
        ts = [float(x) for x in sys.argv[2:]] or [ (SC[i][0] + SC[i][1]) / 2 + 0.4 for i in range(len(SC))]
        for s in ts:
            Image.fromarray(frame_at(s, A)).save(os.path.join(OUT_DIR, "qc", f"st-{s:05.2f}s.png"))
        print("DUR", DUR, "cuts", [round(c, 2) for c in CUT])
        return
    tmp = os.path.join(OUT_DIR, f".{NAME}.render.mp4")
    wav = os.path.join(OUT_DIR, f".{NAME}.wav")
    synth_audio(wav)
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-i", wav, "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "48000", "-c:v", "libx264", "-preset", "slow", "-crf", "21",
           "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", tmp]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    with Pool(4, initializer=_init) as pool:
        for buf in pool.imap(_render, range(int(DUR * FPS)), chunksize=4):
            proc.stdin.write(buf)
    proc.stdin.close()
    proc.wait()
    os.remove(wav)
    os.replace(tmp, os.path.join(OUT_DIR, f"{NAME}.mp4"))
    A = build()
    Image.fromarray(frame_at(DUR - 2.0, A)).save(os.path.join(OUT_DIR, f"{NAME}-cover.jpg"), quality=94)
    print(NAME, DUR)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "video")
