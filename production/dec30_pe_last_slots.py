"""THE PURE ESCAPE — "The last slots of 2026": Wednesday, Dec 30, 2026 (weekday verified) · 12:15 p.m. · 1:30 p.m. · 2:45 p.m.
Owner's 6 generated stills (clock · evening Winnipeg window · neck & shoulders · foot reflexology · facial massage · room
with clock), brought to life in code:
- real clock hands: the photo's hands are inpainted out and redrawn as gold hands; an added seconds hand ticks every
  second and counts down to midnight (12:00 strikes at 25.2 s in the room shot), minute hand jumps on the strike;
- falling snow masked to the windows only (behind the tree), twinkling tree lights, candle/lamp flicker, light bloom;
- a different camera move per shot, five different transitions, gold burst + sparkles at midnight.
Hands, faces and feet are never warped. Type (new): Cormorant Garamond + Montserrat + Mrs Saint Delafield, charcoal +
deep gold on warm ivory (light editorial), ivory + champagne on dark shots. Logo on the light ivory veil (§38).
Music (§46, new): C major, 60 BPM clock pulse, felt piano + cello pad, tick-tock woodblocks synced to the seconds hand,
rising swell → bell strikes + low boom at midnight, celesta sparkle after.

  python3 production/dec30_pe_last_slots.py stills [t ...] | video
"""
import math, os, subprocess, sys, wave
from multiprocessing import Pool
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFilter, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import oct16_amt_thanksgiving as base  # noqa: E402
from doctor_story_reel import put_shine  # noqa: E402
from oct16_amt_thanksgiving import Text, ease_in_out, ease_out, letters, line, prog, put, put_c, rise, sharp_in, wash, wipe  # noqa: E402

ROOT = base.ROOT
PH = os.path.join(ROOT, "brand", "photos", "pe-last-slots")
LOGO = os.path.join(ROOT, "brand", "locations", "the-pure-escape-logo.png")
OUT_DIR = base.OUT_DIR
NAME = "2026-12-30-pe-last-slots-of-2026"
W, H, FPS, DUR = 1080, 1920, 30, 33.0
CH, IV, NIGHT = (38, 30, 26), (255, 250, 242), (18, 14, 12)
LIGHT = (255, 248, 236)
base.GOLDS["deep"] = ((196, 146, 64), (134, 92, 30), (86, 54, 14))
base.GOLDS["champ"] = ((255, 238, 200), (228, 188, 118), (162, 118, 54))
GOLD_LINE, DEEP_LINE = (230, 196, 134), (168, 122, 52)
M = 25.2                                   # midnight strike
SC = [(0.0, 4.9), (4.3, 8.9), (8.3, 12.5), (11.9, 15.9), (15.3, 19.3), (18.7, DUR)]
TIMES = [("12:15", 20.2), ("1:30", 21.2), ("2:45", 22.2)]
CAM = [(1.00, 1.07, .58, .58, .33, .33), (1.07, 1.07, .45, .56, .50, .50), (1.00, 1.06, .50, .50, .45, .55),
       (1.07, 1.00, .45, .50, .45, .50), (1.00, 1.06, .55, .60, .30, .36), None]


def cg(size, wght=700):
    f = ImageFont.truetype(os.path.join(base.FONTS, "CormorantGaramond[wght].ttf"), size)
    f.set_variation_by_axes([wght])
    return f


def ms(size, wght=600):
    f = ImageFont.truetype(os.path.join(base.FONTS, "Montserrat[wght].ttf"), size)
    f.set_variation_by_axes([wght])
    return f


def sd(size):
    return ImageFont.truetype(os.path.join(base.FONTS, "MrsSaintDelafield-Regular.ttf"), size)


def Td(s, f, c, tr=0):          # dark text on light
    return Text(s, f, c, tracking=tr, shadow=LIGHT)


def Tl(s, f, c, tr=0):          # light text on dark
    return Text(s, f, c, tracking=tr, shadow=NIGHT)


def load(i):
    im = Image.open(os.path.join(PH, f"0{i}.png")).convert("RGB")
    k = W / im.width
    return np.asarray(im.resize((W, H), Image.LANCZOS), np.float32), k


def box_mask(boxes, k, feather=25):
    m = np.zeros((H, W), np.float32)
    for (x0, y0, x1, y1) in boxes:
        m[int(y0 * k):int(y1 * k), int(x0 * k):int(x1 * k)] = 1
    return cv2.GaussianBlur(m, (0, 0), feather)


def clock_prep(img, k, center, tips, mw, cap_r, marker=None):
    """Inpaint the photo's hands; keep the centre cap as a sprite."""
    cx, cy = center[0] * k, center[1] * k
    cap = img[int(cy - cap_r - 3):int(cy + cap_r + 4), int(cx - cap_r - 3):int(cx + cap_r + 4)].copy()
    m = np.zeros((H, W), np.uint8)
    for (tx, ty) in tips:
        cv2.line(m, (int(cx), int(cy)), (int(tx * k), int(ty * k)), 255, int(mw * k))
    cv2.circle(m, (int(cx), int(cy)), int(cap_r + 4), 255, -1)
    out = cv2.inpaint(np.clip(img, 0, 255).astype(np.uint8), m, 9, cv2.INPAINT_TELEA).astype(np.float32)
    if marker is not None:                           # redraw the 12 o'clock marker the hands covered
        (x, y0, y1, w) = marker
        pil = Image.fromarray(out.astype(np.uint8))
        d = ImageDraw.Draw(pil)
        d.rectangle((x * k - w / 2, y0 * k, x * k + w / 2, y1 * k), fill=(176, 128, 52))
        d.line((x * k - w / 4, y0 * k, x * k - w / 4, y1 * k), fill=(226, 186, 110), width=1)
        out = np.asarray(pil, np.float32)
    yy, xx = np.mgrid[0:cap.shape[0], 0:cap.shape[1]]
    ca = np.clip(cap_r + 1 - np.hypot(xx - cap.shape[1] / 2, yy - cap.shape[0] / 2), 0, 1)[..., None]
    return out, {"c": (cx, cy), "cap": cap, "ca": ca}


def hand_poly(cx, cy, ang, L, w, tail=0.0, taper=0.75):
    a = math.radians(ang)
    ux, uy = math.sin(a), -math.cos(a)
    px, py = math.cos(a), math.sin(a)
    bx, by = cx - ux * tail, cy - uy * tail
    tx, ty = cx + ux * L, cy + uy * L
    return [(bx - px * w / 2, by - py * w / 2), (tx - px * w * taper / 2, ty - py * w * taper / 2),
            (tx + px * w * taper / 2, ty + py * w * taper / 2), (bx + px * w / 2, by + py * w / 2)]


def draw_clock(img, ck, spec, t):
    """Gold hour/minute hands + ticking seconds hand, with soft shadows; centre cap on top."""
    cx, cy = ck["c"]
    n = math.floor(t - M)
    fr = t - M - n
    step = 1 - (1 - min(1.0, fr / 0.09)) ** 3 + 0.18 * math.sin(math.pi * min(1.0, fr / 0.18)) * (fr < 0.18)
    sec = 6 * ((n % 60) - 1 + min(step, 1.18))
    mj = 0 if t < M else min(1.0, (t - M) / 0.09)
    minute = -6 + 6 * mj + (0.8 * math.sin(math.pi * min(1, (t - M) / 0.25)) if M <= t < M + 0.25 else 0)
    hour = -0.5 + 0.5 * mj
    S = 3
    R = int(spec["sec"][0] + 40)
    x0, y0 = int(cx - R), int(cy - R)
    def L_(v):
        return (v[0] - x0) * S, (v[1] - y0) * S
    sh = Image.new("L", (2 * R * S, 2 * R * S), 0)
    lay = Image.new("RGBA", (2 * R * S, 2 * R * S), (0, 0, 0, 0))
    ds, dl = ImageDraw.Draw(sh), ImageDraw.Draw(lay)
    for ang, (Ln, wd, tail), cols in ((hour, spec["hour"], ((150, 104, 34), (206, 158, 64), (248, 216, 132))),
                                      (minute, spec["min"], ((150, 104, 34), (206, 158, 64), (248, 216, 132))),
                                      (sec, spec["sec"], ((112, 74, 26), (150, 104, 40), (196, 150, 70)))):
        off = spec["shadow"]
        ds.polygon([L_((x + off, y + off * 0.8)) for x, y in hand_poly(cx, cy, ang, Ln, wd, tail)], fill=150)
        dl.polygon([L_(p) for p in hand_poly(cx, cy, ang, Ln, wd, tail)], fill=cols[0] + (255,))
        dl.polygon([L_(p) for p in hand_poly(cx, cy, ang, Ln * 0.99, wd * 0.62, tail)], fill=cols[1] + (255,))
        dl.polygon([L_(p) for p in hand_poly(cx, cy, ang, Ln * 0.97, wd * 0.22, tail)], fill=cols[2] + (255,))
        if wd < 4.5:
            a = math.radians(ang)
            qx, qy = cx - math.sin(a) * tail * 0.8, cy + math.cos(a) * tail * 0.8
            r = wd * 2.2
            dl.ellipse((*L_((qx - r, qy - r)), *L_((qx + r, qy + r))), fill=cols[1] + (255,))
    sh = sh.resize((2 * R, 2 * R), Image.LANCZOS).filter(ImageFilter.GaussianBlur(spec["shadow"] * 0.9))
    lay = lay.resize((2 * R, 2 * R), Image.LANCZOS)
    ax0, ay0, ax1, ay1 = max(0, x0), max(0, y0), min(W, x0 + 2 * R), min(H, y0 + 2 * R)
    reg = img[ay0:ay1, ax0:ax1]
    sl = (slice(ay0 - y0, ay1 - y0), slice(ax0 - x0, ax1 - x0))
    s = (np.asarray(sh, np.float32)[..., None] / 255 * 0.42)[sl]
    reg *= 1 - s
    la = np.asarray(lay, np.float32)[sl]
    al = la[..., 3:] / 255
    reg[:] = reg * (1 - al) + la[..., :3] * al
    cap, ca = ck["cap"], ck["ca"]
    ch_, cw_ = cap.shape[:2]
    yy0, xx0 = int(cy - ch_ / 2 + 0.5), int(cx - cw_ / 2 + 0.5)
    img[yy0:yy0 + ch_, xx0:xx0 + cw_] = img[yy0:yy0 + ch_, xx0:xx0 + cw_] * (1 - ca) + cap * ca


def build():
    rng = np.random.default_rng(3012)
    A = {"sc": []}
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    phase = cv2.resize(rng.uniform(0, 6.283, (H // 14, W // 14)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC)
    A["phase"] = phase[..., None]
    A["grain"] = [rng.normal(0, 1.6, (H, W, 1)).astype(np.float32) for _ in range(3)]
    tw_boxes = {1: [(0, 480, 240, 1672)], 2: [(0, 480, 420, 1672), (245, 600, 941, 1330)], 3: [(140, 0, 720, 420)],
                4: [(740, 120, 941, 720)], 5: [(780, 470, 941, 1250)], 6: [(0, 300, 245, 1500)]}
    fl_boxes = {1: [(0, 940, 40, 1110)], 2: [(0, 180, 80, 430), (270, 460, 320, 610)], 3: [(0, 400, 95, 570), (850, 250, 941, 400)],
                4: [(0, 300, 115, 530), (885, 660, 941, 750)], 5: [(0, 740, 125, 905), (565, 610, 665, 710)], 6: [(805, 1020, 885, 1115)]}
    snow_boxes = {1: [(0, 0, 238, 735)], 2: [(248, 0, 941, 1330)], 6: [(88, 0, 336, 1042)]}
    for i in (1, 2, 4, 3, 5, 6):            # scene order: clock · window · neck · feet · face · room
        img, k = load(i)
        ck = None
        if i == 1:
            img, ck = clock_prep(img, k, (548, 508), [(500, 180), (528, 263)], 17, 22)
            ck["spec"] = {"hour": (248 * k, 11 * k, 0), "min": (330 * k, 10 * k, 0), "sec": (362 * k, 3.2 * k, 62 * k), "shadow": 7}
        if i == 6:
            img, ck = clock_prep(img, k, (715, 320), [(713, 168), (720, 172)], 11, 10, marker=(714, 174, 212, 4.6))
            ck["spec"] = {"hour": (108 * k, 5.2 * k, 0), "min": (146 * k, 4.6 * k, 0), "sec": (152 * k, 1.6 * k, 26 * k), "shadow": 3}
        lum = img.mean(-1)
        warm = np.clip((img[..., 0] - img[..., 2] - 10) / 40, 0, 1)
        bright = np.clip((lum - 185) / 55, 0, 1)
        tw = (bright * warm * box_mask(tw_boxes[i], k))[..., None]
        fl = (bright * box_mask(fl_boxes[i], k, 15))[..., None]
        bloom = cv2.GaussianBlur(img * tw, (0, 0), 14)
        sn = None
        if i in snow_boxes:
            blue = np.clip((img[..., 2] - img[..., 0] + 5) / 30, 0, 1)
            sn = (box_mask(snow_boxes[i], k, 6) * blue)[..., None]
        flakes = None
        if sn is not None:
            n = 420 if i == 2 else 220
            flakes = {"x": rng.uniform(0, W, n), "y": rng.uniform(0, H, n), "v": rng.uniform(60, 190, n), "r": rng.choice([0.9, 1.3, 1.9, 2.8], n, p=[.35, .3, .22, .13]),
                      "ph": rng.uniform(0, 6.28, n), "dr": rng.uniform(8, 30, n), "a": rng.uniform(0.45, 0.95, n)}
            flakes["v"] *= 0.45 + flakes["r"] / 3.0
        A["sc"].append({"img": img, "k": k, "ck": ck, "tw": tw, "fl": fl, "bloom": bloom, "sn": sn, "flakes": flakes})
    A["sparks"] = [(rng.uniform(0, 6.283), rng.uniform(160, 620), rng.uniform(1.5, 4.0), rng.uniform(0, 0.5)) for _ in range(120)]
    logo = Image.open(LOGO).convert("RGBA")
    logo = logo.crop(logo.getchannel("A").getbbox())
    A["logo"] = logo.resize((440, round(logo.height * 440 / logo.width)), Image.LANCZOS)
    # typography
    A["h1"] = Td("THE LAST SLOTS", ms(62, 800), CH, 10)
    A["h2"] = Td("of 2026", sd(200), "deep")
    A["d1"] = Tl("ONLY WEDNESDAY", ms(50, 700), IV, 14)
    A["d2"] = Tl("December 30", cg(112, 700), IV)
    A["n1"] = Tl("Neck & shoulder", cg(70, 700), IV)
    A["n2"] = Tl("massage", sd(150), "champ")
    A["f1"] = Td("Foot reflexology", cg(82, 700), CH)
    A["f2"] = Td("the magic of reflexes", sd(112), "deep")
    A["c1"] = Td("Facial massage", cg(78, 700), CH)
    A["c2"] = Td("glow into 2027", sd(112), "deep")
    A["lab"] = Td("3 LAST SLOTS", ms(44, 800), CH, 12)
    A["tm"] = [Td(hm, ms(132, 300), CH) for hm, _ in TIMES]
    A["pm"] = Td("p.m.", ms(46, 700), "deep", 2)
    A["bye"] = Td("Goodbye 2026", sd(150), "deep")
    A["hello"] = Td("HELLO", ms(108, 800), CH, 22)
    A["y27"] = Td("2027", cg(230, 700), "deep")
    A["e1"] = Td("WEDNESDAY  ·  DECEMBER 30", ms(42, 800), CH, 5)
    A["e2"] = base.fit(lambda z: Td("12:15 p.m.  ·  1:30 p.m.  ·  2:45 p.m.", ms(z, 600), CH), 50, 840)
    A["e3"] = Td("Hello 2027", sd(124), "deep")
    A["zr"] = Td("Zarina, RCRT", cg(80, 700), CH)
    A["addr"] = Td("The Pure Escape  ·  698 Corydon Ave", ms(34, 600), CH, 2)
    A["dm"] = Td("SEND US A DM TO BOOK", ms(46, 800), CH, 10)
    return A


def fade(t, s, e, fi=0.5, fo=0.45):
    return ease_out(prog(t, s, fi)) * (1 - ease_in_out(prog(t, e - fo, fo)))


def cam(i, t):
    s, e = SC[i]
    if CAM[i] is not None:
        z0, z1, x0, x1, y0, y1 = CAM[i]
        p = ease_in_out(prog(t, s, e - s))
        return z0 + (z1 - z0) * p, x0 + (x1 - x0) * p, y0 + (y1 - y0) * p
    p = ease_in_out(prog(t, s, M - s))
    z = 1.10 - 0.06 * p
    for _, tt in TIMES:
        z += 0.014 * ease_out(prog(t, tt, 0.9))
    q = ease_in_out(prog(t, M, 2.6))
    z = z + (1.0 - z) * q
    return z, 0.62 + (0.5 - 0.62) * q, 0.36 + (0.5 - 0.36) * q


def soft_veil(f, y0, y1, k, a, col=IV):
    q = (y1 - y0) * 0.3
    wash(f, y0, y0 + q, col, 0.0, k * a)
    wash(f, y0 + q, y1 - q, col, k * a, k * a)
    wash(f, y1 - q, y1, col, k * a, 0.0)


def glow(f, x, y, r, a, col=(255, 226, 160)):
    R = int(r * 4) + 1
    im = Image.new("L", (2 * R, 2 * R), 0)
    ImageDraw.Draw(im).ellipse((R - r, R - r, R + r, R + r), fill=255)
    im = im.filter(ImageFilter.GaussianBlur(max(0.6, r * 0.9)))
    rgba = Image.new("RGBA", im.size, col + (0,))
    rgba.putalpha(im.point(lambda v: int(v * min(1.0, a))))
    f.alpha_composite(rgba, (int(x - R), int(y - R)))


def scene(i, t, A):
    S = A["sc"][i]
    img = S["img"].copy()
    if S["ck"] is not None:
        draw_clock(img, S["ck"], S["ck"]["spec"], t)
    tw = 0.5 + 0.5 * np.sin(t * 3.4 + A["phase"])
    img += S["tw"] * (tw * 80 - 22) * np.array([1.0, 0.86, 0.62], np.float32)
    br = 0.75 + 0.25 * math.sin(t * 1.4 + i)
    if i == 5:
        br += 1.6 * math.exp(-max(0.0, t - M) * 1.4) * (t >= M)
    img += S["bloom"] * 0.55 * br
    flick = 1 + 0.10 * math.sin(t * 13.1 + i) * math.sin(t * 7.3) + 0.05 * math.sin(t * 23.7)
    img += S["fl"] * img * (flick - 1) * 1.6
    if S["flakes"] is not None:
        fk = S["flakes"]
        can = np.zeros((H // 2, W // 2), np.float32)
        ys = (fk["y"] + fk["v"] * t) % H
        xs = fk["x"] + fk["dr"] * np.sin(t * 0.9 + fk["ph"])
        for x, y, r, a in zip(xs, ys, fk["r"], fk["a"]):
            cv2.circle(can, (int(x * 2), int(y * 2)), max(1, int(r * 2)), float(a), -1, cv2.LINE_AA, 2)
        can = cv2.GaussianBlur(can, (0, 0), 0.9)
        can = cv2.resize(can, (W, H), interpolation=cv2.INTER_LINEAR)[..., None]
        img = img * (1 - can * S["sn"] * 0.85) + can * S["sn"] * 0.85 * np.array([236, 242, 255], np.float32)
    z, cxf, cyf = cam(i, t)
    cw, ch = W / z, H / z
    x0 = min(max(cxf * W - cw / 2, 0), W - cw)
    y0 = min(max(cyf * H - ch / 2, 0), H - ch)
    Mx = np.float32([[z, 0, -x0 * z], [0, z, -y0 * z]])
    img = cv2.warpAffine(img, Mx, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    img = img + A["grain"][int(t * 15) % 3]
    f = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).convert("RGBA")
    s, e = SC[i]
    if i == 0:
        a = fade(t, 0.5, e - 0.2)
        cx = 610
        letters(f, A["h1"], cx - A["h1"].adv / 2, 1330, 0.6, t, a, step=0.045)
        p = prog(t, 1.5, 1.1)
        if p > 0:
            put_shine(f, A["h2"], cx - A["h2"].adv / 2 + 30, 1500 + 12 * (1 - ease_out(p)), a * ease_out(p), prog(t, 2.2, 1.4))
    elif i == 1:
        a = fade(t, s + 0.4, e - 0.2)
        cx = 680
        letters(f, A["d1"], cx - A["d1"].adv / 2, 340, s + 0.5, t, a, step=0.04)
        p = ease_out(prog(t, s + 1.0, 0.9))
        put(f, A["d2"].img, cx - A["d2"].adv / 2 - A["d2"].pad + 90 * (1 - p), 480 - A["d2"].asc, a * p)
        line(f, cx, 530, 360 * ease_in_out(prog(t, s + 1.6, 0.8)), GOLD_LINE, a * 0.85, thick=2)
    elif i == 2:
        a = fade(t, s + 0.4, e - 0.2)
        cx = 400
        sharp_in(f, A["n1"], cx - A["n1"].adv / 2, 835, prog(t, s + 0.6, 0.7), a, blur=12)
        p = prog(t, s + 1.2, 1.0)
        if p > 0:
            put_shine(f, A["n2"], cx - A["n2"].adv / 2, 955 + 10 * (1 - ease_out(p)), a * ease_out(p), prog(t, s + 1.8, 1.3))
    elif i == 3:
        a = fade(t, s + 0.4, e - 0.2)
        soft_veil(f, 1200, 1560, 0.72, a)
        wipe(f, A["f1"], 470 - A["f1"].adv / 2, 1350, prog(t, s + 0.6, 0.9), a)
        p = prog(t, s + 1.3, 1.0)
        if p > 0:
            put_shine(f, A["f2"], 470 - A["f2"].adv / 2, 1470 + 10 * (1 - ease_out(p)), a * ease_out(p), prog(t, s + 1.9, 1.3))
    elif i == 4:
        a = fade(t, s + 0.4, e - 0.2)
        soft_veil(f, 220, 470, 0.45, a)
        p = ease_out(prog(t, s + 0.6, 0.8))
        put(f, A["c1"].img, 620 - A["c1"].adv / 2 - A["c1"].pad, 320 - A["c1"].asc - 40 * (1 - p), a * p)
        wipe(f, A["c2"], 660 - A["c2"].adv / 2, 425, prog(t, s + 1.3, 1.0), a)
    else:
        cx = 715
        a = fade(t, s + 0.6, M - 0.6)
        letters(f, A["lab"], cx - A["lab"].adv / 2, 700, s + 0.7, t, a, step=0.04)
        line(f, cx, 735, 300 * ease_in_out(prog(t, s + 1.1, 0.7)), DEEP_LINE, a * 0.9, thick=2)
        for k, (hm, tt) in enumerate(TIMES):
            tx, sx = A["tm"][k], A["pm"]
            y = 875 + 165 * k
            x = cx - (tx.adv + 14 + sx.adv) / 2
            p = prog(t, tt, 0.8)
            if p > 0:
                sharp_in(f, tx, x, y, p, a, scale_from=1.16, blur=18)
                if t > tt + 0.7:
                    put_shine(f, tx, x, y, a, prog(t, tt + 0.7, 1.1))
                q = ease_out(prog(t, tt + 0.4, 0.5))
                put(f, sx.img, x + tx.adv + 14 - sx.pad + 18 * (1 - q), y - sx.asc, a * q)
        ab = fade(t, M - 1.2, M + 0.35, 0.5, 0.3)
        if ab > 0.003:
            wipe(f, A["bye"], cx - A["bye"].adv / 2, 1000, prog(t, M - 1.2, 0.9), ab)
        # midnight burst
        if M - 0.05 <= t < M + 2.5:
            u = t - M
            z_, cxf_, cyf_ = cam(5, t)
            cw_, ch_ = W / z_, H / z_
            ox = min(max(cxf_ * W - cw_ / 2, 0), W - cw_)
            oy = min(max(cyf_ * H - ch_ / 2, 0), H - ch_)
            gx, gy = (S["ck"]["c"][0] - ox) * z_, (S["ck"]["c"][1] - oy) * z_
            k_ = math.exp(-max(0.0, u) * 1.8)
            glow(f, gx, gy, 120 + 260 * min(1.0, max(0.0, u) * 3), 0.55 * k_, (255, 232, 180))
            for (ang, dist, r, dl) in A["sparks"]:
                v = u - dl * 0.4
                if v <= 0:
                    continue
                d = dist * ease_out(min(1.0, v / 1.4))
                al = (1 - min(1.0, v / 2.0)) * (0.6 + 0.4 * math.sin(v * 14 + ang * 5))
                if al > 0.04:
                    glow(f, gx + math.cos(ang) * d, gy + math.sin(ang) * d + 40 * v * v, r, al)
        ah = fade(t, M + 0.15, 28.2, 0.5, 0.45)
        if ah > 0.003:
            letters(f, A["hello"], cx - A["hello"].adv / 2, 930, M + 0.2, t, ah, step=0.06)
            p = prog(t, M + 0.7, 1.0)
            if p > 0:
                put_shine(f, A["y27"], cx - A["y27"].adv / 2, 1160 + 14 * (1 - ease_out(p)), ah * ease_out(p), prog(t, M + 1.3, 1.4))
        if t >= 27.9:
            e0 = 27.9
            a = ease_out(prog(t, e0, 0.8))
            soft_veil(f, 140, 1760, 0.8, a)
            lg = A["logo"]
            pl = ease_out(prog(t, e0 + 0.2, 0.8))
            put(f, lg, W / 2 - lg.width / 2, 300 + 10 * (1 - pl), a * pl)
            y0 = 300 + lg.height + 120
            sharp_in(f, A["e1"], W / 2 - A["e1"].adv / 2, y0, prog(t, e0 + 0.6, 0.6), a, blur=8)
            sharp_in(f, A["e2"], W / 2 - A["e2"].adv / 2, y0 + 95, prog(t, e0 + 0.9, 0.6), a, blur=8)
            line(f, W / 2, y0 + 140, 420 * ease_in_out(prog(t, e0 + 1.2, 0.7)), DEEP_LINE, a * 0.9, thick=2)
            p = prog(t, e0 + 1.4, 1.0)
            if p > 0:
                put_shine(f, A["e3"], W / 2 - A["e3"].adv / 2, y0 + 270, a * ease_out(p), prog(t, e0 + 1.9, 1.3))
            sharp_in(f, A["zr"], W / 2 - A["zr"].adv / 2, y0 + 380, prog(t, e0 + 1.8, 0.7), a, blur=8)
            pp = ease_out(prog(t, e0 + 2.2, 0.6))
            put_c(f, A["addr"], y0 + 450, a * pp, dy=10 * (1 - pp))
            letters(f, A["dm"], W / 2 - A["dm"].adv / 2, y0 + 560, e0 + 2.5, t, a, step=0.025)
            line(f, W / 2, y0 + 590, 380 * ease_in_out(prog(t, e0 + 3.0, 0.7)), DEEP_LINE, a * 0.9, thick=2)
    return f


TR = ["blur", "leak", "zoom", "focus", "gold"]


def frame_at(t, A):
    act = [i for i, (s, e) in enumerate(SC) if s <= t < e]
    if len(act) == 1:
        f = scene(act[0], t, A)
    else:
        i, j = act[0], act[1]
        s = SC[j][0]
        p = ease_in_out(prog(t, s, SC[i][1] - s))
        a, b = scene(i, t, A), scene(j, t, A)
        kind = TR[i]
        if kind == "blur":
            a = a.filter(ImageFilter.GaussianBlur(18 * p))
            b = b.filter(ImageFilter.GaussianBlur(18 * (1 - p)))
        elif kind == "zoom":
            za = 1 + 0.08 * p
            a = a.resize((int(W * za), int(H * za)), Image.BILINEAR).crop((int((W * za - W) / 2), int((H * za - H) / 2), int((W * za - W) / 2) + W, int((H * za - H) / 2) + H))
            zb = 0.96 + 0.04 * p
            bb = b.resize((int(W / zb), int(H / zb)), Image.BILINEAR)
            b = bb.crop((int((bb.width - W) / 2), int((bb.height - H) / 2), int((bb.width - W) / 2) + W, int((bb.height - H) / 2) + H))
        elif kind == "focus":
            a = a.filter(ImageFilter.GaussianBlur(14 * p))
            b = b.filter(ImageFilter.GaussianBlur(14 * (1 - p)))
        f = Image.blend(a, b, p)
        if kind in ("leak", "gold"):
            k = math.sin(math.pi * p)
            col = (255, 196, 120) if kind == "leak" else (255, 226, 170)
            lay = Image.new("RGBA", (W, H), col + (0,))
            g = np.linspace(1, 0.2, W, dtype=np.float32)[None, :] if kind == "leak" else np.ones((1, W), np.float32)
            al = np.repeat(g, H, 0) * (110 if kind == "leak" else 120) * k
            lay.putalpha(Image.fromarray(al.astype(np.uint8)))
            f.alpha_composite(lay)
    bi = 1 - ease_out(prog(t, 0.0, 1.0))
    bo = ease_in_out(prog(t, DUR - 1.3, 1.3))
    b = max(bi, bo)
    if b > 0.01:
        f = f.filter(ImageFilter.GaussianBlur(22 * b))
        if bo > 0.01:
            f.alpha_composite(Image.new("RGBA", (W, H), (248, 238, 222, int(80 * bo))))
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
    rng = np.random.default_rng(60)
    out = np.zeros(n)

    def add(at_, sig, g=1.0):
        i = int(at_ * sr)
        if i >= n or i + len(sig) <= 0:
            return
        if i < 0:
            sig, i = sig[-i:], 0
        k = min(len(sig), n - i)
        out[i:i + k] += g * sig[:k]
    hz = lambda m_: 440.0 * 2 ** ((m_ - 69) / 12)   # noqa: E731

    def piano(f0, d=3.0):
        L = int(d * sr)
        tt = np.arange(L) / sr
        s = sum(np.sin(2 * np.pi * f0 * k * tt * (1 + 0.0004 * k * k)) * np.exp(-tt * (1.2 + 0.9 * k)) / k ** 1.3 for k in range(1, 7))
        return s * np.clip(tt / 0.006, 0, 1) * 0.7

    def cello(f0, L):
        tt = np.arange(L) / sr
        ph = 2 * np.pi * f0 * np.cumsum(1 + 0.004 * np.sin(2 * np.pi * 5.2 * tt)) / sr
        return sum(np.sin(k * ph) * 0.62 ** k for k in range(1, 8))

    def tick(f0, g):
        L = int(0.05 * sr)
        tt = np.arange(L) / sr
        return g * (np.sin(2 * np.pi * f0 * tt) * np.exp(-tt * 140) + rng.normal(0, 0.25, L) * np.exp(-tt * 400))

    def bell(f0):
        L = int(4.0 * sr)
        tt = np.arange(L) / sr
        return (np.sin(2 * np.pi * f0 * tt) + 0.6 * np.sin(2 * np.pi * f0 * 2.0 * tt) * np.exp(-tt * 1.2) + 0.4 * np.sin(2 * np.pi * f0 * 2.76 * tt) * np.exp(-tt * 2)
                + 0.25 * np.sin(2 * np.pi * f0 * 5.4 * tt) * np.exp(-tt * 3.5)) * np.exp(-tt * 0.9)

    def cel(f0):
        L = int(1.4 * sr)
        tt = np.arange(L) / sr
        return (np.sin(2 * np.pi * f0 * tt) + 0.4 * np.sin(2 * np.pi * f0 * 3 * tt) * np.exp(-tt * 8)) * np.exp(-tt * 3.2)

    beat0 = M % 1.0                      # beats aligned to the seconds-hand ticks
    CH_ = [(48, [60, 64, 67, 71]), (45, [57, 60, 64, 67]), (41, [57, 60, 65, 69]), (43, [55, 59, 62, 67])]
    MEL = [76, 74, 72, 74, 76, 79, 77, 76, 72, 74, 76, 74, 71, 72, 74, 79]
    nb = int(DUR / 4) + 2
    for b in range(nb):
        t0 = beat0 + 4 * b - 4
        root, voi = CH_[b % 4]
        L = int(5.0 * sr)
        tt = np.arange(L) / sr
        env = np.clip(tt / 1.0, 0, 1) * np.clip((5.0 - tt) / 1.0, 0, 1)
        add(t0, 0.014 * env * cello(hz(root), L))
        add(t0, 0.010 * env * cello(hz(voi[1]), L))
        for nn in voi[:3]:
            add(t0, 0.035 * piano(hz(nn), 3.5))
        for j in range(4):
            if (b * 4 + j) % 4 != 3:
                add(t0 + j + (0.5 if j == 2 else 0), 0.06 * piano(hz(MEL[(b * 4 + j) % len(MEL)]), 2.4))
    for k in range(int(DUR) + 2):
        at_ = beat0 + k - 1
        g = 0.09 if at_ < M + 0.1 else 0.035
        add(at_, tick(2400 if k % 2 else 1750, g))
    L = int(3.2 * sr)
    tt = np.arange(L) / sr
    sw = rng.normal(0, 1, L) * (tt / 3.2) ** 2.4
    X = np.fft.rfft(sw)
    fr = np.fft.rfftfreq(L, 1 / sr)
    X *= np.exp(-((fr - 3500) / 3000) ** 2)
    add(M - 3.2, 0.10 * np.fft.irfft(X, L))
    Lb = int(2.5 * sr)
    tb = np.arange(Lb) / sr
    add(M, 0.45 * np.sin(2 * np.pi * np.cumsum(44 + 50 * np.exp(-tb * 8)) / sr) * np.exp(-tb * 1.6))
    for q, f0 in enumerate((hz(72), hz(67), hz(72))):
        add(M + 0.95 * q, 0.14 * bell(f0))
    for q in range(10):
        add(M + 0.3 + 0.11 * q, 0.04 * cel(hz([84, 88, 91, 96, 91, 88, 96, 100, 96, 91][q])))
    for tt_ in [hh for _, hh in TIMES] + [0.6, SC[1][0] + 1.0, 27.9]:
        add(tt_, 0.05 * cel(hz(int(rng.choice([84, 88, 91])))))
    st = np.stack([out, np.roll(out, int(0.012 * sr))], 1)
    st *= (np.clip((DUR - t) / 1.8, 0, 1) * np.clip(t / 0.3, 0, 1))[:, None]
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
        for s in [float(x) for x in sys.argv[2:]] or [3.4, 7.4, 11.0, 14.6, 18.2, 23.2, 25.5, 27.0, 31.0]:
            Image.fromarray(frame_at(s, A)).save(os.path.join(OUT_DIR, "qc", f"ls-{s:05.2f}s.png"))
        return
    tmp = os.path.join(OUT_DIR, f".{NAME}.render.mp4")
    wav = os.path.join(OUT_DIR, f".{NAME}.wav")
    synth_audio(wav)
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-i", wav, "-af", "loudnorm=I=-14:TP=-1.5:LRA=9", "-ar", "48000", "-c:v", "libx264", "-preset", "slow", "-crf", "21",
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
    Image.fromarray(frame_at(31.0, A)).save(os.path.join(OUT_DIR, f"{NAME}-story.jpg"), quality=94)
    print(NAME, DUR)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "video")
