"""Personal Christmas greeting for a client (Shannon), Dec 2026: Zarina's own selfie + typeset wishes,
gentle snow, twinkling stars, slow push-in. 12 s, 9:16, silent (personal message, sent privately)."""
import math, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import oct16_amt_thanksgiving as base  # noqa: E402
from doctor_story_reel import put_shine  # noqa: E402
from oct16_amt_thanksgiving import Text, ease_in_out, ease_out, letters, line, prog, put, rise, sharp_in, wash, wipe  # noqa: E402

W, H, FPS, DUR = 1080, 1920, 30, 12.0
SRC = os.path.join(base.ROOT, "brand", "photos", "xmas-shannon", "zarina-selfie.jpg")
OUT = os.path.join(base.OUT_DIR, "2026-12-merry-christmas-shannon.mp4")
IVORY, NIGHT = (255, 250, 240), (10, 6, 4)
base.GOLDS["sh"] = ((255, 238, 200), (232, 192, 124), (170, 122, 58))


def font(name, size, axes=None):
    f = ImageFont.truetype(os.path.join(base.FONTS, name), size)
    if axes:
        f.set_variation_by_axes(axes)
    return f


rng = np.random.default_rng(25)
photo = Image.open(SRC).convert("RGB")
flakes = [(rng.uniform(0, W), rng.uniform(0, H), rng.uniform(40, 120), rng.uniform(0, 6.28), rng.uniform(0.3, 0.75), int(rng.choice([3, 5, 8]))) for _ in range(70)]
fl = {}
for k in (3, 5, 8):
    m = Image.new("L", (k * 4, k * 4), 0)
    ImageDraw.Draw(m).ellipse((k, k, 3 * k, 3 * k), fill=230)
    sp = Image.new("RGBA", m.size, (255, 255, 255, 0))
    sp.putalpha(m.filter(ImageFilter.GaussianBlur(k * 0.45)))
    fl[k] = sp
T = lambda s, f, c, tr=0: Text(s, f, c, tracking=tr, shadow=NIGHT)   # noqa: E731
merry = T("Merry Christmas,", font("GreatVibes-Regular.ttf", 140), "sh")
name = T("Shannon!", font("GreatVibes-Regular.ttf", 190), "sh")
wish = T("Wishing you a joyful, cozy holiday", font("CormorantGaramond[wght].ttf", 58, [600]), IVORY)
wish2 = T("filled with love and warmth", font("CormorantGaramond[wght].ttf", 58, [600]), IVORY)
sig = T("WITH LOVE, ZARINA", font("Jost[wght].ttf", 36, [600]), IVORY, 12)


def frame(t):
    z = 1.0 + 0.07 * ease_in_out(t / DUR)
    s = max(W / photo.width, H / photo.height) * z
    cw, ch = W / s, H / s
    cx, cy = photo.width * 0.42, min(max(photo.height * 0.40, ch / 2), photo.height - ch / 2)
    cx = min(max(cx, cw / 2), photo.width - cw / 2)
    f = photo.resize((W, H), Image.BILINEAR, box=(cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2)).convert("RGBA")
    wash(f, 1150, 1340, NIGHT, 0.0, 0.66)
    wash(f, 1340, H, NIGHT, 0.66, 0.78)
    for (x, y, spd, ph, al, k) in flakes:
        put(f, fl[k], (x + 22 * math.sin(t * 0.6 + ph)) % W, (y + spd * t) % (H + 80) - 40, al)
    c = W / 2
    p = prog(t, 0.8, 1.0)
    if p > 0:
        put_shine(f, merry, c - merry.adv / 2, 1330 + 10 * (1 - ease_out(p)), ease_out(p), prog(t, 1.6, 1.3))
    p = prog(t, 1.8, 1.0)
    if p > 0:
        put_shine(f, name, c - name.adv / 2, 1480 + 10 * (1 - ease_out(p)), ease_out(p), prog(t, 2.8, 1.4))
    rise(f, wish, c - wish.adv / 2, 1580, prog(t, 4.0, 0.7))
    rise(f, wish2, c - wish2.adv / 2, 1650, prog(t, 4.6, 0.7))
    line(f, c, 1690, 360 * ease_in_out(prog(t, 5.4, 0.8)), (230, 196, 134), 0.85, thick=2)
    letters(f, sig, c - sig.adv / 2, 1760, 5.8, t, step=0.03)
    b = max(1 - ease_out(prog(t, 0, 0.9)), ease_in_out(prog(t, DUR - 1.2, 1.2)) * 0.8)
    if b > 0.01:
        f = f.filter(ImageFilter.GaussianBlur(20 * b))
    return f.convert("RGB")


if sys.argv[1:] == ["stills"]:
    frame(8.0).save(os.path.join(base.OUT_DIR, "2026-12-merry-christmas-shannon.jpg"), quality=93)
else:
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-crf", "21", "-preset", "slow", "-pix_fmt", "yuv420p", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
    for i in range(int(DUR * FPS)):
        p.stdin.write(np.asarray(frame(i / FPS)).tobytes())
    p.stdin.close(); p.wait()
    frame(8.0).save(os.path.join(base.OUT_DIR, "2026-12-merry-christmas-shannon.jpg"), quality=93)
    print(OUT)
