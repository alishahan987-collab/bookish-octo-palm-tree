"""
Hook thumbnail v3 for Episode 5: books pushed aside (dusty, 'STUDY'), the stickman happily scrolling on a couch,
surrounded by fast food and drinks. Bright yellow-orange; '5 MIN' crossed -> '3 HOURS?!'.
python3 thumbnail_ep05_couch.py -> episodes/ep05_scrolling/thumbnail_couch_1920x1080.jpg (+ 1280x720)
"""
import math
import os
import numpy as np
from PIL import Image, ImageDraw

import character as C
import world as WD
import thumbnail_ep02 as T2
import ep02_procrastination as E2

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "episodes", "ep05_scrolling")
K, W, H = T2.K, T2.W, T2.H
INK, WHITE, RED, YEL = (16, 16, 20), (255, 255, 255), (230, 40, 50), (255, 214, 40)
FLOOR = 1010


def P(*pts):
    return [(x * K, y * K) for x, y in pts]


def draw_scene(d):
    lw = 7 * K
    # couch
    d.rounded_rectangle(P((930, 560), (1700, 820)), 50 * K, fill=(70, 120, 200), outline=INK, width=lw)        # back
    d.rounded_rectangle(P((900, 760), (1730, 900)), 36 * K, fill=(60, 106, 186), outline=INK, width=lw)        # seat
    for x in (880, 1680):
        d.rounded_rectangle(P((x, 680), (x + 90, 900)), 40 * K, fill=(56, 98, 176), outline=INK, width=lw)     # arms
    for x in (950, 1650):
        d.rectangle(P((x, 900), (x + 30, FLOOR)), fill=INK)
    d.rounded_rectangle(P((1450, 690), (1640, 780)), 30 * K, fill=(250, 200, 80), outline=INK, width=6 * K)    # cushion
    # books pushed aside: dusty stack with a sad 'STUDY' tag
    for i, (col, w, dx) in enumerate((((70, 120, 200), 240, 0), ((220, 80, 70), 220, 14), ((80, 170, 110), 230, -8), ((240, 190, 70), 200, 6))):
        y = FLOOR - 60 - i * 58
        d.rounded_rectangle(P((180 + dx, y), (180 + dx + w, y + 56)), 8 * K, fill=col, outline=INK, width=6 * K)
        d.line(P((200 + dx, y + 18), (180 + dx + w - 30, y + 18)), fill=(255, 255, 255, 160), width=4 * K)
    for (x, y) in ((210, 760), (300, 748), (380, 770), (250, 790)):                                        # dust
        d.ellipse(P((x - 6, y - 6), (x + 6, y + 6)), fill=(150, 130, 100, 150))
    d.line(P((180, 790), (150, 720), (230, 770)), fill=(120, 110, 100), width=3 * K)                         # cobweb
    d.line(P((150, 720), (200, 790)), fill=(120, 110, 100), width=3 * K)
    # fast food + drinks around him
    d.polygon(P((1720, 700), (1860, 660), (1800, 800)), fill=(250, 196, 90), outline=INK)                      # pizza on the arm
    d.line(P((1720, 700), (1860, 660)), fill=(200, 120, 60), width=16 * K)
    for (x, y) in ((1790, 700), (1815, 740), (1770, 735)):
        d.ellipse(P((x - 12, y - 12), (x + 12, y + 12)), fill=(214, 60, 50))
    d.polygon(P((820, FLOOR), (760, 860), (880, 860)), fill=(230, 50, 60), outline=INK)                         # soda cup
    d.polygon(P((775, 860), (865, 860), (845, FLOOR), (795, FLOOR)), fill=(230, 50, 60), outline=INK)
    d.rectangle(P((760, 845), (880, 868)), fill=WHITE, outline=INK, width=5 * K)
    d.line(P((835, 845), (860, 770)), fill=(255, 255, 255), width=10 * K)
    d.line(P((835, 845), (860, 770)), fill=INK, width=2 * K)
    d.polygon(P((610, FLOOR), (590, 870), (720, 870), (700, FLOOR)), fill=(240, 60, 60), outline=INK)            # popcorn bucket
    for x in (610, 640, 670, 700):
        d.rectangle(P((x - 4, 872), (x + 8, FLOOR - 2)), fill=WHITE)
    for k in range(9):
        x, y = 600 + (k * 37) % 120, 850 - (k % 3) * 22
        d.ellipse(P((x - 18, y - 16), (x + 18, y + 16)), fill=(255, 246, 210), outline=INK, width=3 * K)
    d.rounded_rectangle(P((1760, 860), (1880, 1010)), 14 * K, fill=(255, 196, 40), outline=INK, width=6 * K)  # chips bag
    d.text(((1820) * K, 935 * K), "CHIPS", font=WD.font(WD.FONT_XB, 30 * K), fill=RED, anchor="mm")
    for (x, y) in ((1700, 1000), (1900, 990)):
        d.ellipse(P((x - 14, y - 8), (x + 14, y + 8)), fill=(240, 190, 60), outline=INK, width=3 * K)


def main():
    t = np.linspace(0, 1, H)[:, None, None]
    img = Image.fromarray((np.array([255, 214, 40]) * (1 - t) + np.array([255, 150, 20]) * t).repeat(W, axis=1).astype(np.uint8), "RGB").convert("RGBA")
    T2.soft(img, 1300, 520, 520, 420, (255, 246, 200), 180)
    d = ImageDraw.Draw(img)
    d.rectangle(P((0, FLOOR), (1920, 1080)), fill=(214, 120, 30))
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw_scene(ImageDraw.Draw(L))
    img.alpha_composite(L)

    # him: lounging on the couch, smiling at his phone
    p = E2.sit_phone(x=1230, y=FLOOR, scale=3.0, eyes=1.0, happy_eyes=1.0, mouth="smile", mouth_k=1.0, lean=-20, tilt=-6)
    body, (ox, oy) = C.render(p, p["scale"] * K)
    WD.paste(img, body, p["x"] * K + ox, p["y"] * K + oy)

    T2.text_layer(img, (90, 210), "5 MIN", 140, INK, anchor="ls", shadow=(255, 255, 255, 200), sh=(6, 8))
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(L)
    d.line(P((70, 182), (530, 118)), fill=RED, width=20 * K)
    d.line(P((570, 150), (620, 250), (590, 330)), fill=RED, width=18 * K, joint="curve")
    d.polygon(P((555, 305), (625, 310), (582, 370)), fill=RED)
    img.alpha_composite(L)
    T2.sticker_box(img, 330, 440, "3 HOURS?!", 104, -5)
    T2.sticker_box(img, 300, 620, "STUDY", 40, 8)

    out = img.convert("RGB").resize((1920, 1080), Image.LANCZOS)
    out.save(os.path.join(OUT, "thumbnail_couch_1920x1080.jpg"), quality=93, optimize=True)
    out.resize((1280, 720), Image.LANCZOS).save(os.path.join(OUT, "thumbnail_couch_1280x720.jpg"), quality=93, optimize=True)
    print("saved")


if __name__ == "__main__":
    main()
