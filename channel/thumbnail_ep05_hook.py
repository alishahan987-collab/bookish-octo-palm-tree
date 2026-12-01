"""
Hook thumbnail for Episode 5 (why you can't stop scrolling) — built for clicks.
Huge close-up: the stickman hypnotized (spiral eyes), face lit by a glowing phone. Text: '5 MIN' crossed out -> '3 HOURS?!'.
python3 thumbnail_ep05_hook.py -> episodes/ep05_scrolling/thumbnail_hook_1920x1080.jpg (+ 1280x720)
"""
import math
import os
import numpy as np
from PIL import Image, ImageDraw

import character as C
import world as WD
import thumbnail_ep02 as T2

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "episodes", "ep05_scrolling")
K, W, H = T2.K, T2.W, T2.H
INK, WHITE, RED, YEL, SCREEN = (16, 16, 20), (255, 255, 255), (235, 40, 50), (255, 214, 40), (140, 200, 255)


def spiral(d, cx, cy, r, w, col):
    pts = []
    for k in range(140):
        a = k / 140 * 3.2 * 2 * math.pi
        rr = r * k / 140
        pts.append(((cx + rr * math.cos(a)) * K, (cy + rr * math.sin(a)) * K))
    d.line(pts, fill=col, width=int(w * K), joint="curve")


def main():
    img = Image.new("RGBA", (W, H), (10, 12, 24, 255))
    T2.soft(img, 900, 520, 700, 560, (40, 70, 150), 200)                 # phone glow fills the room
    T2.soft(img, 1340, 420, 360, 360, (120, 170, 255), 170)              # light on his face

    # the hypnotized stickman, huge and close
    p = C.P(x=1360, y=1680, scale=6.2, arms=((-118, -92), (22, 12)), mouth="O", mouth_k=0.55, brow_raise=0.9, look=(-0.2, 0), tilt=-4)
    body, (ox, oy) = C.render(p, p["scale"] * K)
    WD.paste(img, body, p["x"] * K + ox, p["y"] * K + oy)
    j = C.joints(p)
    hc = j["head"] * p["scale"] + np.array([p["x"], p["y"]])
    R = C.HEAD_R * p["scale"]
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(L)
    for s in (-1, 1):
        ex, ey = hc[0] + s * 0.33 * R - 0.02 * R, hc[1] + 0.02 * R
        r = 0.27 * R
        d.ellipse([(ex - r) * K, (ey - r) * K, (ex + r) * K, (ey + r) * K], fill=WHITE, outline=INK, width=int(6 * K))
        spiral(d, ex, ey, r * 0.92, 7, INK)
    img.alpha_composite(L)

    # glowing phone in his hand
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(L)
    x0, y0, x1, y1 = 700, 250, 1010, 870
    d.rounded_rectangle([(x0 + 14) * K, (y0 + 18) * K, (x1 + 14) * K, (y1 + 18) * K], 50 * K, fill=(0, 0, 0, 120))
    d.rounded_rectangle([x0 * K, y0 * K, x1 * K, y1 * K], 50 * K, fill=(26, 28, 36), outline=INK, width=8 * K)
    d.rounded_rectangle([(x0 + 18) * K, (y0 + 22) * K, (x1 - 18) * K, (y1 - 22) * K], 36 * K, fill=(232, 242, 255))
    y = y0 + 50
    k = 0
    while True:
        h = 120 + 30 * (k % 2)
        if y + h > y1 - 36:
            break
        d.rounded_rectangle([(x0 + 38) * K, y * K, (x1 - 38) * K, (y + h) * K], 18 * K, fill=WHITE)
        d.ellipse([(x0 + 54) * K, (y + 16) * K, (x0 + 88) * K, (y + 50) * K], fill=[RED, (90, 140, 240), YEL][k % 3])
        d.rounded_rectangle([(x0 + 104) * K, (y + 24) * K, (x0 + 220) * K, (y + 38) * K], 7 * K, fill=(210, 216, 230))
        d.rounded_rectangle([(x0 + 54) * K, (y + 62) * K, (x1 - 54) * K, (y + h - 18) * K], 12 * K, fill=(214, 226, 246))
        y += h + 16
        k += 1
    for i in range(3):                                                   # swipe-up chevrons
        cy = 760 - i * 42
        d.line([((x0 + x1) / 2 - 40) * K, (cy + 22) * K, ((x0 + x1) / 2) * K, cy * K, ((x0 + x1) / 2 + 40) * K, (cy + 22) * K],
               fill=(90, 140, 240, 230 - 60 * i), width=10 * K, joint="curve")
    img.alpha_composite(L)
    # his hand gripping the phone
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(L).ellipse([(1000 - 40) * K, (640 - 40) * K, (1000 + 40) * K, (640 + 40) * K], fill=INK)
    img.alpha_composite(L)

    # text: 5 MIN (crossed out) -> 3 HOURS?!
    T2.text_layer(img, (90, 250), "5 MIN", 150, WHITE, anchor="ls", shadow=(0, 0, 0, 160), sh=(6, 8))
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(L).line([(70 * K, 220 * K), (560 * K, 150 * K)], fill=RED, width=22 * K)
    img.alpha_composite(L)
    T2.sticker_box(img, 345, 470, "3 HOURS?!", 104, -5)
    T2.text_layer(img, (100, 720), "why you can't stop", 66, YEL, font=WD.FONT_HAND, anchor="ls", shadow=(0, 0, 0, 160), sh=(3, 4), rot=-3)

    out = img.convert("RGB").resize((1920, 1080), Image.LANCZOS)
    out.save(os.path.join(OUT, "thumbnail_hook_1920x1080.jpg"), quality=93, optimize=True)
    out.resize((1280, 720), Image.LANCZOS).save(os.path.join(OUT, "thumbnail_hook_1280x720.jpg"), quality=93, optimize=True)
    print("saved")


if __name__ == "__main__":
    main()
