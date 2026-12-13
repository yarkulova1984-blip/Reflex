"""Reel — "Ask Zarina: Meet Brian & Brown" (personal, Dec 2026).

Brian, born blind, has never seen Zarina's face; Brown, clever, looks after him; both came from Ukraine to
Winnipeg. Zara voice (json2video), owner's REAL videos/photos as the hero footage + 4 ChatGPT frames.
Open-loop hook at the start, loop line at the end — the last shot is the first shot (sleepy Brian), §50.
Type (new): Instrument Serif + Plus Jakarta Sans + Imperial Script.
Music (§46, new): G major in 3/4, 64 BPM, music-box melody + soft cello, a gentle heartbeat pulse,
soft piano notes on reveals; ducks under the voice.

  python3 production/dogs_reel.py stills [t ...] | video
"""
import json, math, os, subprocess, sys, wave
from multiprocessing import Pool
import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw, ImageFilter, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import oct16_amt_thanksgiving as base  # noqa: E402
from doctor_story_reel import put_shine, slide  # noqa: E402
from oct16_amt_thanksgiving import Text, ease_in_out, ease_out, letters, line, prog, put, put_c, rise, sharp_in, wash, wipe  # noqa: E402
from why_reflexology_reel import crop_move  # noqa: E402

ROOT = base.ROOT
FONTS = base.FONTS
D = os.path.join(ROOT, "brand", "photos", "dogs")
AUD = os.path.join(ROOT, "production", "dogs_audio")
SCR = "/tmp/claude-0/-home-user-Reflex/f74b54ed-c929-5941-94f0-7201420216f3/scratchpad/dogs_frames"
OUT_DIR = base.OUT_DIR
NAME = "2026-12-ask-zarina-brian-and-brown"
W, H, FPS = 1080, 1920, 30
WORDS = json.load(open(os.path.join(AUD, "words.json")))
DURATION = round(WORDS[-1]["e"] + 2.8, 1)
IVORY = (252, 248, 240)
NIGHT = (10, 9, 9)
GOLD_LINE = (226, 194, 136)
base.GOLDS["champ"] = ((252, 238, 208), (226, 194, 140), (168, 130, 78))


def at(word, after=0.0):
    w0 = word.lower().strip(".,?!-")
    for w in WORDS:
        if w["s"] >= after - 0.05 and w["w"].lower().strip(".,?!-") == w0:
            return w["s"]
    raise KeyError(word)


def ins(size, italic=False):
    return ImageFont.truetype(os.path.join(FONTS, "InstrumentSerif-Italic.ttf" if italic else "InstrumentSerif-Regular.ttf"), size)


def pj(size, wght=700):
    f = ImageFont.truetype(os.path.join(FONTS, "PlusJakartaSans[wght].ttf"), size)
    f.set_variation_by_axes([wght])
    return f


def imp(size):
    return ImageFont.truetype(os.path.join(FONTS, "ImperialScript-Regular.ttf"), size)


def T(txt, fnt, fill, tracking=0):
    return Text(txt, fnt, fill, tracking=tracking, shadow=NIGHT)


# (key, kind, source, start, move, src_offset)
CUTS = [
    ("open", "clip", "real-video-4.mp4", 0.0, (0.5, 0.45, 1.08, 0.5, 0.45, 1.00), 0.0),
    ("bed", "img", "real-brian-bed.jpg", at("this") - 0.25, (0.5, 0.30, 1.00, 0.5, 0.33, 1.08), 0),
    ("suit", "clip", "real-video-2.mp4", at("he", 5.9) - 0.1, (0.5, 0.50, 1.00, 0.5, 0.50, 1.04), 1.0),
    ("kiss", "img", "ai-kiss.png", at("especially") - 0.3, (0.55, 0.35, 1.00, 0.6, 0.38, 1.08), 0),
    ("brown", "img", "real-brown-standing.jpg", at("and", 10.5) - 0.1, (0.5, 0.35, 1.06, 0.5, 0.35, 1.00), 0),
    ("speak", "img", "ai-speak.png", at("i", 13.5) - 0.3, (0.62, 0.45, 1.00, 0.66, 0.45, 1.00), 0),
    ("santa", "clip", "real-video-5.mp4", at("but", 16.5) - 0.2, (0.5, 0.5, 1.00, 0.5, 0.5, 1.04), 0.0),
    ("snow", "img", "ai-snow-walk.png", at("on", 20.0) - 0.2, (0.55, 0.55, 1.00, 0.55, 0.55, 1.08), 0),
    ("grass", "clip", "real-video.mp4", at("always", 22.8) - 0.3, (0.5, 0.45, 1.06, 0.5, 0.45, 1.00), 2.0),
    ("airport", "img", "ai-airport.png", at("i", 24.8) - 0.2, (0.42, 0.50, 1.00, 0.52, 0.50, 1.00), 0),
    ("stroller", "img", "real-stroller-autumn.jpg", at("home", 27.5) - 0.1, (0.42, 0.40, 1.04, 0.42, 0.42, 1.10), 0),
    ("hand", "img", "real-brian-hand.jpg", at("love", 30.5) - 0.2, (0.5, 0.40, 1.00, 0.5, 0.42, 1.08), 0),
    ("together", "img", "real-bed-together.jpg", at("watch") - 0.2, (0.5, 0.55, 1.10, 0.5, 0.55, 1.02), 0),
    ("close", "clip", "real-video-4.mp4", at("and", 37.6) - 0.1, (0.5, 0.45, 1.00, 0.5, 0.45, 1.08), 0.0),
]
STARTS = [c[3] for c in CUTS]
ENDS = STARTS[1:] + [DURATION]
XF = 0.28


class Clip:
    def __init__(self, fn):
        src = os.path.join(D, fn)
        os.makedirs(SCR, exist_ok=True)
        p = os.path.join(SCR, fn + ".rgb")
        info = os.path.join(SCR, fn + ".size")
        if not os.path.exists(p):
            # decode with auto-rotation, normalised to a 720-wide portrait plate
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-vf", "scale=720:-2", "-r", "24", "-f", "rawvideo", "-pix_fmt", "rgb24", p + ".part"], check=True)
            os.replace(p + ".part", p)
            sz = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height:stream_side_data=rotation",
                                 "-of", "json", src], capture_output=True, text=True).stdout
            j = json.loads(sz)["streams"][0]
            w, h = j["width"], j["height"]
            rot = abs(int(next((s.get("rotation", 0) for s in j.get("side_data_list", [])), 0)))
            if rot in (90, 270):
                w, h = h, w
            open(info, "w").write(f"720 {int(round(h * 720 / w / 2) * 2)}")
        w, h = [int(x) for x in open(info).read().split()]
        n = os.path.getsize(p) // (w * h * 3)
        self.f = np.memmap(p, dtype=np.uint8, mode="r", shape=(n, h, w, 3))
        self.n = n

    def frame(self, t):
        x = max(0.0, min(t * 24.0, self.n - 1.001))
        i = int(x)
        a = x - i
        return Image.fromarray((self.f[i].astype(np.float32) * (1 - a) + self.f[i + 1].astype(np.float32) * a).astype(np.uint8))


def frame_img(A, i, t):
    key, kind, src, s, mv, off = CUTS[i]
    p = min(1.0, max(0.0, (t - s + XF) / (ENDS[i] - s + 2 * XF)))
    if kind == "img":
        return crop_move(A["img"][key], mv, p)
    return crop_move(A["clip"][src].frame(off + (t - s) * 0.85), mv, p)


def background(A, t):
    act = [i for i in range(len(CUTS)) if STARTS[i] - XF <= t < ENDS[i] + XF]
    if len(act) >= 2:
        i1, i2 = act[0], act[1]
        p = (t - (STARTS[i2] - XF)) / (2 * XF)
        a = frame_img(A, i1, t).filter(ImageFilter.GaussianBlur(9 * p))
        b = frame_img(A, i2, t).filter(ImageFilter.GaussianBlur(9 * (1 - p)))
        img = Image.blend(a, b, ease_in_out(p))
    else:
        img = frame_img(A, act[0], t)
    a = np.asarray(img, np.float32)
    a = (a - 128) * 1.02 + 128
    a *= np.array([1.03, 1.0, 0.97], np.float32)                 # one warm grade over real + AI frames
    arr = a * A["vig"] + A["grain"][int(t * 15) % 3]
    f = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).convert("RGBA")
    snow = 1.0 if any(CUTS[i][0] in ("snow",) for i in act) else 0.0
    if snow:
        for (x, y, spd, ph, al, k) in A["flakes"]:
            put(f, A["flake"][k], (x + 22 * math.sin(t * 0.7 + ph)) % W, (y + spd * t) % (H + 80) - 40, al)
    for c0 in (at("love", 7.0), at("felt")):
        lp = prog(t, c0 - 0.4, 2.2)
        if 0 < lp < 1:
            put(f, A["leak"], -420 + 950 * lp, 300, 0.30 * math.sin(math.pi * lp))
    return f


def build():
    A = {"img": {}, "clip": {}}
    for key, kind, src, *_ in CUTS:
        if kind == "img":
            A["img"][key] = Image.open(os.path.join(D, src)).convert("RGB")
        elif src not in A["clip"]:
            A["clip"][src] = Clip(src)
    rng = np.random.default_rng(64)
    A["grain"] = [rng.normal(0, 2.2, (H, W, 1)).astype(np.float32) for _ in range(3)]
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    A["vig"] = (1 - 0.22 * np.clip(((xx - W / 2) / W) ** 2 * 2.4 + ((yy - H / 2) / H) ** 2 * 2.0, 0, 1))[..., None]
    A["flake"] = {}
    for k in (3, 5, 8):
        m = Image.new("L", (k * 4, k * 4), 0)
        ImageDraw.Draw(m).ellipse((k, k, 3 * k, 3 * k), fill=230)
        sp = Image.new("RGBA", m.size, (255, 255, 255, 0))
        sp.putalpha(m.filter(ImageFilter.GaussianBlur(k * 0.45)))
        A["flake"][k] = sp
    A["flakes"] = [(rng.uniform(0, W), rng.uniform(0, H), rng.uniform(50, 150), rng.uniform(0, 6.28), rng.uniform(0.3, 0.75), int(rng.choice([3, 5, 8]))) for _ in range(80)]
    m = Image.new("L", (900, 1300), 0)
    ImageDraw.Draw(m).ellipse((100, 100, 800, 1200), fill=200)
    A["leak"] = Image.new("RGBA", m.size, (255, 200, 140, 0))
    A["leak"].putalpha(m.filter(ImageFilter.GaussianBlur(160)))

    A["h1"] = T("He has never", ins(110), IVORY)
    A["h2"] = T("seen my face", ins(128, True), "champ")
    A["h3"] = T("BUT HE ALWAYS KNOWS WHEN I'M HOME", pj(28), IVORY, tracking=5)
    A["brian"] = T("This is Brian", imp(150), "champ")
    A["blind"] = T("BORN BLIND", pj(48, 800), IVORY, tracking=18)
    A["feels"] = T("he only feels", ins(96), IVORY)
    A["love"] = T("my love", imp(170), "champ")
    A["nose"] = T("a kiss on his", ins(80), IVORY)
    A["nose2"] = T("little black nose", ins(96, True), "champ")
    A["brownT"] = T("And this is Brown", imp(140), "champ")
    A["smart"] = T("VERY SMART", pj(52, 800), IVORY, tracking=18)
    A["speak"] = T("“Speak!”", ins(150, True), "champ")
    A["answers"] = T("AND SHE ANSWERS", pj(36), IVORY, tracking=10)
    A["job"] = T("her most important job", ins(74), IVORY)
    A["after"] = T("looking after Brian", imp(132), "champ")
    A["scent"] = T("he follows her by scent", ins(78, True), IVORY)
    A["step"] = T("ONE STEP BEHIND", pj(46, 800), IVORY, tracking=16)
    A["ukr"] = T("from Ukraine", ins(110, True), "champ")
    A["wpg"] = T("TO WINNIPEG", pj(52, 800), IVORY, tracking=20)
    A["home1"] = T("home is wherever", ins(86), IVORY)
    A["home2"] = T("we're together", imp(150), "champ")
    A["l1"] = T("Love doesn't need to be seen", ins(70), IVORY)
    A["l2"] = T("it only needs to be felt", imp(118), "champ")
    A["again"] = T("watch again", imp(150), "champ")
    A["again2"] = T("NOTICE HOW CLOSELY HE FOLLOWS HER", pj(28), IVORY, tracking=5)
    A["fam"] = T("Tell me about your furry family", ins(66, True), IVORY)
    A["cm"] = T("IN THE COMMENTS", pj(34), "champ", tracking=12)
    return A


def fade(t, s, e, fi=0.4, fo=0.35):
    return ease_out(prog(t, s, fi)) * (1 - ease_in_out(prog(t, e - fo, fo)))


def low(f, a, y0=1150, k=0.62):
    wash(f, y0, y0 + (H - y0) * 0.4, NIGHT, 0.0, k * a)
    wash(f, y0 + (H - y0) * 0.4, H, NIGHT, k * a, (k + 0.06) * a)


def up(f, a, y1=600, k=0.5):
    wash(f, 0, y1, NIGHT, k * a, 0.0)


def span(key):
    i = [c[0] for c in CUTS].index(key)
    return STARTS[i], ENDS[i]


def frame_at(t, A):
    f = background(A, t)
    cx = W / 2
    s, e = span("open")
    if t < e + 0.05:
        a = fade(t, 0.15, e)
        low(f, a, 1100)
        sharp_in(f, A["h1"], cx - A["h1"].adv / 2, 1330, prog(t, 0.2, 0.7), a, blur=10)
        p = prog(t, at("seen") - 0.1, 0.8)
        if p > 0:
            put_shine(f, A["h2"], cx - A["h2"].adv / 2, 1460 + 10 * (1 - ease_out(p)), a * ease_out(p), prog(t, at("seen") + 0.5, 1.2))
        letters(f, A["h3"], cx - A["h3"].adv / 2, 1545, at("but") - 0.05, t, a, step=0.012)
    s, e = span("bed")
    if s <= t < e + 0.05:
        a = fade(t, s, e)
        low(f, a, 1150)
        wipe(f, A["brian"], cx - A["brian"].adv / 2, 1420, prog(t, s + 0.1, 0.8), a)
        letters(f, A["blind"], cx - A["blind"].adv / 2, 1530, at("blind") - 0.15, t, a, step=0.05)
    s, e = span("suit")
    if s <= t < e + 0.05:
        a = fade(t, s, e)
        low(f, a, 1150)
        sharp_in(f, A["feels"], cx - A["feels"].adv / 2, 1400, prog(t, at("only") - 0.2, 0.6), a, blur=10)
        p = prog(t, at("love", 7.0) - 0.2, 0.9)
        if p > 0:
            put_shine(f, A["love"], cx - A["love"].adv / 2, 1545 + 10 * (1 - ease_out(p)), a * ease_out(p), prog(t, at("love", 7.0) + 0.4, 1.3))
    s, e = span("kiss")
    if s <= t < e + 0.05:
        a = fade(t, s, e)
        low(f, a, 1250)
        rise(f, A["nose"], cx - A["nose"].adv / 2, 1440, prog(t, at("kiss") - 0.2, 0.6), a)
        wipe(f, A["nose2"], cx - A["nose2"].adv / 2, 1545, prog(t, at("little") - 0.2, 0.8), a)
    s, e = span("brown")
    if s <= t < e + 0.05:
        a = fade(t, s, e)
        low(f, a, 1250)
        wipe(f, A["brownT"], cx - A["brownT"].adv / 2, 1440, prog(t, at("this", 10.8) - 0.1, 0.8), a)
        letters(f, A["smart"], cx - A["smart"].adv / 2, 1545, at("smart") - 0.2, t, a, step=0.05)
    s, e = span("speak")
    if s <= t < e + 0.05:
        a = fade(t, s, e)
        up(f, a, 560)
        p = prog(t, at("speak") - 0.1, 0.45)
        if p > 0:
            sharp_in(f, A["speak"], cx - A["speak"].adv / 2, 380, p, a, scale_from=1.2, blur=10)
        letters(f, A["answers"], cx - A["answers"].adv / 2, 470, at("answers") - 0.2, t, a, step=0.025)
    s, e = span("santa")
    if s <= t < e + 0.05:
        a = fade(t, s, e)
        low(f, a, 1150)
        rise(f, A["job"], cx - A["job"].adv / 2, 1410, prog(t, at("most") - 0.2, 0.6), a)
        wipe(f, A["after"], cx - A["after"].adv / 2, 1545, prog(t, at("looking") - 0.2, 0.9), a)
    s, e = span("snow")
    s2, e2 = span("grass")
    if s <= t < e2 + 0.05:
        a = fade(t, s, e2)
        up(f, a, 560)
        wipe(f, A["scent"], cx - A["scent"].adv / 2, 360, prog(t, at("follows", 21.0) - 0.2, 0.9), a)
        letters(f, A["step"], cx - A["step"].adv / 2, 460, at("one", 23.0) - 0.1, t, a, step=0.04)
    s, e = span("airport")
    if s <= t < e + 0.05:
        a = fade(t, s, e)
        wash(f, 820, 960, NIGHT, 0.0, 0.5 * a)
        wash(f, 960, 1160, NIGHT, 0.5 * a, 0.0)
        sharp_in(f, A["ukr"], cx - A["ukr"].adv / 2, 1010, prog(t, at("ukraine") - 0.25, 0.6), a, blur=10)
        letters(f, A["wpg"], cx - A["wpg"].adv / 2, 1110, at("winnipeg") - 0.3, t, a, step=0.04)
    s, e = span("stroller")
    if s <= t < e + 0.05:
        a = fade(t, s, e)
        low(f, a, 1250)
        rise(f, A["home1"], cx - A["home1"].adv / 2, 1430, prog(t, s + 0.2, 0.6), a)
        p = prog(t, at("together", 29.0) - 0.3, 0.9)
        if p > 0:
            put_shine(f, A["home2"], cx - A["home2"].adv / 2, 1545 + 10 * (1 - ease_out(p)), a * ease_out(p), prog(t, at("together", 29.0) + 0.3, 1.3))
    s, e = span("hand")
    if s <= t < e + 0.05:
        a = fade(t, s, e)
        up(f, a, 560)
        sharp_in(f, A["l1"], cx - A["l1"].adv / 2, 330, prog(t, s + 0.2, 0.7), a, blur=10)
        p = prog(t, at("felt") - 0.5, 0.9)
        if p > 0:
            put_shine(f, A["l2"], cx - A["l2"].adv / 2, 470 + 10 * (1 - ease_out(p)), a * ease_out(p), prog(t, at("felt"), 1.3))
    s, e = span("together")
    if s <= t < e + 0.05:
        a = fade(t, s, e)
        up(f, a, 560)
        wipe(f, A["again"], cx - A["again"].adv / 2, 380, prog(t, at("watch") - 0.1, 0.8), a)
        letters(f, A["again2"], cx - A["again2"].adv / 2, 470, at("notice") - 0.1, t, a, step=0.012)
    s = span("close")[0]
    if t >= s:
        a = ease_out(prog(t, s, 0.5))
        low(f, a, 1150, 0.66)
        sharp_in(f, A["fam"], cx - A["fam"].adv / 2, 1430, prog(t, at("tell") - 0.2, 0.7), a, blur=10)
        letters(f, A["cm"], cx - A["cm"].adv / 2, 1520, at("comments") - 0.4, t, a, step=0.03)
        line(f, cx, 1550, 320 * ease_in_out(prog(t, at("comments"), 0.7)), GOLD_LINE, a * 0.85, thick=2)
    bi = 1 - ease_out(prog(t, 0.0, 0.9))
    bo = ease_in_out(prog(t, DURATION - 1.0, 1.0)) * 0.8
    b = max(bi, bo)
    if b > 0.01:
        f = f.filter(ImageFilter.GaussianBlur(22 * b))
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
    rng = np.random.default_rng(1964)
    tmp = os.path.join(OUT_DIR, ".dogs_voice48.wav")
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
    BEAT = 60 / 64
    BAR = 3 * BEAT                                                    # waltz 3/4
    hz = lambda m_: 440.0 * 2 ** ((m_ - 69) / 12)   # noqa: E731
    # G major: G · Em7 · Cmaj7 · D(sus)
    CH = [(43, [55, 59, 62, 66]), (40, [55, 59, 62, 64]), (48, [52, 55, 59, 64]), (50, [54, 57, 62, 64])]
    MEL = [79, 83, 81, 79, 76, 78, 79, 74, 76, 79, 78, 76]

    def musicbox(f0):
        L = int(2.2 * sr)
        tt = np.arange(L) / sr
        return (np.sin(2 * np.pi * f0 * tt) + 0.5 * np.sin(2 * np.pi * f0 * 4.2 * tt) * np.exp(-tt * 9)) * np.exp(-tt * 2.6) * np.clip(tt / 0.002, 0, 1)

    def cello(f0, L):
        tt = np.arange(L) / sr
        vib = 1 + 0.004 * np.sin(2 * np.pi * 5.2 * tt)
        ph = 2 * np.pi * f0 * np.cumsum(vib) / sr
        return sum(np.sin(k * ph) * (0.72 ** k) for k in range(1, 8))

    def heart():
        L = int(0.5 * sr)
        tt = np.arange(L) / sr
        b = lambda d: np.sin(2 * np.pi * 52 * (tt - d)) * np.exp(-np.clip(tt - d, 0, None) * 18) * (tt >= d)   # noqa: E731
        return b(0.0) + 0.6 * b(0.18)

    def piano(f0):
        L = int(2.5 * sr)
        tt = np.arange(L) / sr
        return sum(np.sin(2 * np.pi * f0 * k * tt) * np.exp(-tt * (1.0 + k)) / k ** 1.4 for k in range(1, 6)) * np.clip(tt / 0.01, 0, 1)

    nb = int(DURATION / BAR) + 1
    for b in range(nb):
        root, voi = CH[(b // 2) % 4]
        t0 = b * BAR
        L = int((BAR + 1.0) * sr)
        tt = np.arange(L) / sr
        env = np.clip(tt / 0.9, 0, 1) * np.clip((BAR + 1.0 - tt) / 0.9, 0, 1)
        add(t0, 0.06 * env * cello(hz(root + 12), L))
        for nn in voi[1:3]:
            add(t0, 0.012 * env * cello(hz(nn), L))
        for j in range(3):
            add(t0 + j * BEAT, 0.07 * musicbox(hz(MEL[(b * 3 + j) % len(MEL)])))
        if 1.0 < t0 < DURATION - 3:
            add(t0, 0.25 * heart())
    for at_ in [c[3] for c in CUTS][1:]:
        add(at_ - 0.05, 0.05 * piano(hz(int(rng.choice([67, 71, 74])))))
    music = mus / (np.abs(mus).max() + 1e-9)
    env = np.convolve(np.abs(voice), np.ones(int(0.25 * sr)) / int(0.25 * sr), mode="same")
    env = np.clip(env / (env.max() + 1e-9) * 3, 0, 1)
    gain = 0.30 - 0.17 * env
    st = np.stack([voice + music * gain, voice + np.roll(music, int(0.012 * sr)) * gain], 1)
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
        ts = [float(x) for x in sys.argv[2:]] or [min(e - 0.4, s + 1.4) for s, e in zip(STARTS, ENDS)]
        for s in ts:
            Image.fromarray(frame_at(s, A)).save(os.path.join(OUT_DIR, "qc", f"dg-{s:05.2f}s.png"))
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
    Image.fromarray(frame_at(2.0, A)).save(os.path.join(OUT_DIR, f"{NAME}-cover.jpg"), quality=92)
    print(NAME, DURATION)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "video")
