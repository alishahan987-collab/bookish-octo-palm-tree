"""
Thumbnail for Episode 13 (Why every year goes faster). Clock-tower set: the giant clock face with motion-blurred hands,
the stickman shocked beside a '2026' plate flying off, instant photos scattering.
Topic obvious: '2026 WENT TOO FAST?'. Hook: 'BLAME YOUR BRAIN'.
python3 thumbnail_ep13.py -> episodes/ep13_time_flies/thumbnail_1920x1080.jpg (+ 1280x720)
"""
import math
import os
os.environ["ORIENT"] = "landscape"
from PIL import Image, ImageDraw  # noqa: E402

import character as C  # noqa: E402
import world as WD  # noqa: E402
import envs13  # noqa: E402,F401
import thumbnail_ep02 as T2  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "episodes", "ep13_time_flies")
K, W, H = T2.K, T2.W, T2.H
INK = (24, 24, 30)


def actor(img, pose):
    body, (ox, oy) = C.render(pose, pose["scale"] * K)
    WD.paste(img, body, pose["x"] * K + ox, pose["y"] * K + oy)


def main():
    env = WD.environment("m_tower")
    s = env.width / 2800
    # frame the clock on the right half (crop 1700 x 956 of the painted set)
    hw = 850
    cx = envs13.VX - 380
    top = 300
    box = (int((cx - hw) * s), int(top * s), int((cx + hw) * s), int((top + hw * 2 * 9 / 16) * s))
    img = env.crop(box).resize((W, H), Image.LANCZOS).convert("RGBA")
    sc = 1920 / (2 * hw)
    ccx, ccy = (envs13.VX - (cx - hw)) * sc * K, (envs13.CLK_Y - top) * sc * K
    r = envs13.CLK_R * sc * K
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    for j in range(14):                                              # motion-blurred minute hand
        a = math.radians(40 + j * 16)
        al = int(40 + 200 * (j / 13) ** 2)
        d.line([(ccx, ccy), (ccx + 0.84 * r * math.sin(a), ccy - 0.84 * r * math.cos(a))], fill=(40, 34, 30, al), width=int(12 * K))
    d.line([(ccx, ccy), (ccx + 0.55 * r * math.sin(math.radians(300)), ccy - 0.55 * r * math.cos(math.radians(300)))], fill=(40, 34, 30, 255), width=int(20 * K))
    d.ellipse([ccx - 20 * K, ccy - 20 * K, ccx + 20 * K, ccy + 20 * K], fill=(214, 164, 72, 255), outline=INK, width=4 * K)
    img = Image.alpha_composite(img, lay)
    actor(img, C.shocked(x=1700, y=1040, scale=2.5))
    T2.text_layer(img, (520, 300), "2026 WENT", 132, (255, 255, 255), font=WD.FONT_XB, anchor="mm",
                  shadow=(8, 30, 36, 255), sh=(9, 9), stroke=10, sf=INK)
    T2.text_layer(img, (520, 450), "TOO FAST?", 150, (255, 206, 90), font=WD.FONT_XB, anchor="mm",
                  shadow=(8, 30, 36, 255), sh=(9, 9), stroke=10, sf=INK)
    T2.sticker_box(img, 520, 660, "BLAME YOUR BRAIN", 76, -4)
    out = img.convert("RGB").resize((1920, 1080), Image.LANCZOS)
    os.makedirs(OUT, exist_ok=True)
    out.save(os.path.join(OUT, "thumbnail_1920x1080.jpg"), quality=93, optimize=True)
    out.resize((1280, 720), Image.LANCZOS).save(os.path.join(OUT, "thumbnail_1280x720.jpg"), quality=93, optimize=True)
    print("saved")


if __name__ == "__main__":
    main()
