"""
Thumbnail for Episode 10 (Why social media life looks so perfect). Split: FILTER ON vs FILTER OFF.
Topic obvious: 'PERFECT LIFE?'. Hook: 'IT'S A LIE' + the same stickman glossy-happy on a bike vs soaked in the rain.
python3 thumbnail_ep10.py -> episodes/ep10_perfect_life/thumbnail_1920x1080.jpg (+ 1280x720)
"""
import os
import numpy as np
from PIL import Image, ImageDraw

import character as C
import world as WD
import kit
import thumbnail_ep02 as T2
import ep10_perfect_life as E10

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "episodes", "ep10_perfect_life")
K, W, H = T2.K, T2.W, T2.H


def grad(d, x0, x1, y0, y1, c0, c1):
    for y in range(y0, y1, 4):
        u = (y - y0) / (y1 - y0)
        d.rectangle([x0 * K, y * K, x1 * K, (y + 4) * K], fill=tuple(int(a + (b - a) * u) for a, b in zip(c0, c1)))


def actor(img, pose):
    body, (ox, oy) = C.render(pose, pose["scale"] * K)
    WD.paste(img, body, pose["x"] * K + ox, pose["y"] * K + oy)


def main():
    img = Image.new("RGBA", (W, H), (0, 0, 0, 255))
    d = ImageDraw.Draw(img)
    grad(d, 0, 960, 0, 1080, (255, 110, 170), (255, 205, 120))                     # filter ON: glossy sunset
    d.ellipse([330 * K, 520 * K, 630 * K, 820 * K], fill=(255, 236, 160))
    d.polygon([(0, 760 * K), (200 * K, 600 * K), (420 * K, 720 * K), (640 * K, 560 * K), (960 * K, 740 * K), (960 * K, 1080 * K), (0, 1080 * K)], fill=(170, 70, 140))
    d.rectangle([0, 900 * K, 960 * K, H], fill=(110, 70, 130))
    grad(d, 960, 1920, 0, 1080, (120, 126, 134), (160, 164, 168))                  # filter OFF: grey rain
    d.polygon([(960 * K, 760 * K), (1200 * K, 620 * K), (1420 * K, 730 * K), (1660 * K, 600 * K), (1920 * K, 720 * K), (1920 * K, 1080 * K), (960 * K, 1080 * K)], fill=(100, 104, 110))
    d.rectangle([960 * K, 900 * K, W, H], fill=(70, 72, 76))
    rng = np.random.default_rng(3)
    for _ in range(260):
        x, y = rng.uniform(960, 1920), rng.uniform(0, 1080)
        d.line([(x * K, y * K), ((x - 8) * K, (y + 40) * K)], fill=(210, 214, 220), width=2 * K)
    d.rectangle([956 * K, 0, 964 * K, H], fill=(255, 255, 255))
    cam = T2.TC()

    # left: happy on the bike inside a 'post'
    r = E10.Rider([(0, C.stand(x=480, y=900, scale=2.6, mouth="smile", mouth_k=1.0, happy_eyes=1.0), "io")], "bike", 0, 1, 480, 520)
    pl = r.pose(0.3)
    actor(img, pl)
    v = kit.V(img, cam, pl["x"], 900, 400, 2.6)
    E10.draw_bike(v, 30)
    v.done()
    v = kit.V(img, cam, 480, 650, 700, 0.6)
    E10.post_frame(v, 5.0, "@perfect_life", 98200)
    v.done()
    # right: same guy, soaked, flat tyre, walking the bike
    pr = C.sad(x=1460, y=900, scale=2.25, facing=-0.3, brow_tilt=1.0)
    actor(img, pr)
    v = kit.V(img, cam, 1610, 900, 400, 2.25)
    E10.draw_bike(v, 0, accent=(150, 150, 156))
    v.done()

    T2.text_layer(img, (960, 140), "PERFECT LIFE?", 140, (255, 255, 255), font=WD.FONT_XB if hasattr(WD, "FONT_XB") else T2.FONT_BLACK,
                  anchor="mm", shadow=(30, 20, 40, 255), sh=(9, 9), stroke=8, sf=(30, 20, 40))
    T2.sticker_box(img, 1460, 1000, "IT'S A LIE", 90, -3)
    for x, txt, col in ((240, "FILTER ON", (255, 90, 150)), (1700, "FILTER OFF", (60, 60, 66))):
        v = kit.V(img, cam, x, 330, 300, 1.0)
        v.rr(-150, -40, 150, 40, 20, (255, 255, 255) if col[0] > 200 else col, kit.INK, 5)
        v.text(0, 2, txt, 34, col if col[0] > 200 else (255, 255, 255), WD.FONT_XB)
        v.done()

    out = img.convert("RGB").resize((1920, 1080), Image.LANCZOS)
    os.makedirs(OUT, exist_ok=True)
    out.save(os.path.join(OUT, "thumbnail_1920x1080.jpg"), quality=93, optimize=True)
    out.resize((1280, 720), Image.LANCZOS).save(os.path.join(OUT, "thumbnail_1280x720.jpg"), quality=93, optimize=True)
    print("saved")


if __name__ == "__main__":
    main()
