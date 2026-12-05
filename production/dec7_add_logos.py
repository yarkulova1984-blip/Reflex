"""Place the OFFICIAL location logo on the owner's three schedule graphics (week of Dec 7, 2026).
AMT logo (white lettering + teal knot) sits directly on the dark scene; The Pure Escape logo (black line art)
gets a soft, edgeless light glow behind it — no plate or box (§38). Logos are never redrawn or recoloured."""
import os
import sys
from PIL import Image, ImageDraw, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UP = "/root/.claude/uploads/f74b54ed-c929-5941-94f0-7201420216f3"
OUT = os.path.join(ROOT, "content", "posts", "2026-12-week2")
LOGOS = {"amt": "advanced-massage-therapy-logo.png", "pe": "the-pure-escape-logo.png"}
# (source, logo, column centre x, top y, logo width, output name)
JOBS = [("a3ccfa3e-image.jpg", "amt", 320, 1632, 270, "2026-12-07-amt-mon-fri-schedule.jpg"),
        ("d0520d8e-image.jpg", "pe", 370, 1528, 300, "2026-12-12-pe-saturday-available.jpg"),
        ("1f70778a-image.jpg", "pe", 350, 1560, 300, "2026-12-08-pe-tue-wed-thu-schedule.jpg")]


def logo(key, w):
    lg = Image.open(os.path.join(ROOT, "brand", "locations", LOGOS[key])).convert("RGBA")
    lg = lg.crop(lg.getchannel("A").getbbox())          # trim transparent margin only
    return lg.resize((w, round(lg.height * w / lg.width)), Image.LANCZOS)


def glow(lg):
    pad = 170
    g = Image.new("L", (lg.width + 2 * pad, lg.height + 2 * pad), 0)
    ImageDraw.Draw(g).ellipse((pad - 45, pad - 35, g.width - pad + 45, g.height - pad + 35), fill=232)
    im = Image.new("RGBA", g.size, (252, 246, 236, 0))
    im.putalpha(g.filter(ImageFilter.GaussianBlur(52)))
    return im


os.makedirs(OUT, exist_ok=True)
for src, key, cx, top, w, name in JOBS:
    f = Image.open(os.path.join(UP, src)).convert("RGBA")
    lg = logo(key, w)
    if key == "pe":
        g = glow(lg)
        f.alpha_composite(g, (int(cx - g.width / 2), int(top + lg.height / 2 - g.height / 2)))
    f.alpha_composite(lg, (int(cx - lg.width / 2), int(top)))
    f.convert("RGB").save(os.path.join(OUT, name), quality=95)
    print(name, top, top + lg.height)
