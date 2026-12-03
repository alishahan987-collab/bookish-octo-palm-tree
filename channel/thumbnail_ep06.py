"""
Thumbnail for Episode 6 (The Spotlight Effect): the stickman frozen in a theatre spotlight, giant eyes staring at him
from the dark. Text: 'EVERYONE'S WATCHING?!' + '(they're not)'. Palette: black / red / gold / orange / cream.
python3 thumbnail_ep06.py -> episodes/ep06_spotlight/thumbnail_1920x1080.jpg (+ 1280x720)
"""
import math
import os
import numpy as np
from PIL import Image, ImageDraw

import character as C
import world as WD
import kit
import thumbnail_ep02 as T2
import ep06_spotlight as E6

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "episodes", "ep06_spotlight")
K, W, H = T2.K, T2.W, T2.H
BLACK, RED, GOLD, CREAM, ORANGE = E6.BLACK, E6.RED, E6.GOLD, E6.CREAM, E6.ORANGE


def main():
    img = Image.new("RGBA", (W, H), BLACK + (255,))
    d = ImageDraw.Draw(img)
    for k in range(6):                                                    # red curtains on both sides
        for x in (k * 70, W // K - 70 - k * 70):
            d.rectangle([x * K, 0, (x + 40) * K, H], fill=RED if k % 2 else (170, 40, 52))
    d.rectangle([0, 960 * K, W, H], fill=(90, 70, 30))
    cam = T2.TC()
    hx = 1330
    g = Image.new("RGBA", (W, H), (0, 0, 0, 0))                           # the spotlight cone
    ImageDraw.Draw(g).polygon([((hx - 90) * K, 0), ((hx + 90) * K, 0), ((hx + 330) * K, 975 * K), ((hx - 330) * K, 975 * K)],
                              fill=(255, 236, 180, 90))
    ImageDraw.Draw(g).ellipse([(hx - 330) * K, 930 * K, (hx + 330) * K, 1020 * K], fill=(255, 236, 180, 150))
    img.alpha_composite(g)
    T2.soft(img, hx, 600, 260, 360, (255, 240, 200), 120)

    p = C.P(x=hx, y=975, scale=2.9, arms=(C.ik((-12, 24), -1), C.ik((12, 24), 1)), eye_size=1.6, brow_raise=1.0, mouth="grimace",
            mouth_k=1.0, look=(-0.3, 0))
    body, (ox, oy) = C.render(p, p["scale"] * K)
    WD.paste(img, body, p["x"] * K + ox, p["y"] * K + oy)
    j = C.joints(p)
    head = j["head"] * p["scale"] + np.array([p["x"], p["y"]])
    v = kit.V(img, cam, head[0] + 95, head[1] - 30, 60, 2.6)              # sweat drop
    v.poly([(0, -22), (10, 0), (0, 10), (-10, 0)], (120, 196, 255), kit.INK, 3)
    v.done()

    for (x, y, s) in ((960, 470, 0.85), (1760, 260, 0.9), (880, 780, 0.85), (1780, 760, 0.8), (1110, 110, 0.6), (1560, 110, 0.6)):
        dx, dy = head[0] - x, head[1] - y
        n = max(1.0, math.hypot(dx, dy))
        v = kit.V(img, cam, x, y, 240, s * 1.4)
        E6.eye(v, (dx / n, dy / n), 1.0)
        v.done()

    T2.text_layer(img, (90, 250), "EVERYONE'S", 130, CREAM, anchor="ls", shadow=(0, 0, 0, 200), sh=(6, 8))
    T2.sticker_box(img, 420, 400, "WATCHING?!", 108, -4)
    T2.text_layer(img, (110, 640), "(they're not)", 84, GOLD, font=WD.FONT_HAND, anchor="ls", shadow=(0, 0, 0, 200), sh=(3, 4), rot=-3)

    out = img.convert("RGB").resize((1920, 1080), Image.LANCZOS)
    os.makedirs(OUT, exist_ok=True)
    out.save(os.path.join(OUT, "thumbnail_1920x1080.jpg"), quality=93, optimize=True)
    out.resize((1280, 720), Image.LANCZOS).save(os.path.join(OUT, "thumbnail_1280x720.jpg"), quality=93, optimize=True)
    print("saved")


if __name__ == "__main__":
    main()
