"""
Thumbnail for Episode 3 (every lie erases a memory). Code-drawn in the channel style.
Curiosity gap: a golden memory (Mom hugging him as a kid) is CRACKING above the shocked stickman;
headline '1 LIE = 1 MEMORY' — the viewer wants to know if it shatters.
python3 thumbnail_ep03.py -> episodes/ep03_lie_memory/thumbnail_1920x1080.jpg (+ 1280x720)
"""
import math
import os
import numpy as np
from PIL import Image, ImageDraw

import character as C
import world as WD
import thumbnail_ep02 as T2
import ep03_lie_memory as E3

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "episodes", "ep03_lie_memory")
K, W, H = T2.K, T2.W, T2.H
INK, RED, ORG = (22, 22, 26), (226, 64, 56), (244, 126, 36)


def background():
    t = np.linspace(0, 1, H)[:, None, None]
    top, bot = np.array([30, 18, 60]), np.array([92, 50, 134])
    img = Image.fromarray((top * (1 - t) + bot * t).repeat(W, axis=1).astype(np.uint8), "RGB").convert("RGBA")
    T2.soft(img, 560, 360, 520, 420, (255, 200, 110), 120)
    T2.soft(img, 1450, 470, 560, 380, (150, 100, 220), 110)
    d = ImageDraw.Draw(img)
    rng = np.random.default_rng(4)
    for _ in range(90):
        x, y, r = rng.uniform(0, W), rng.uniform(0, H * 0.85), rng.choice([2, 3, 4, 7]) * K
        col = [(255, 236, 170), (210, 190, 255), (255, 255, 255)][int(rng.integers(0, 3))]
        if r > 5 * K:
            d.ellipse([x - r, y - r, x + r, y + r], outline=col, width=2 * K)
        else:
            d.ellipse([x - r, y - r, x + r, y + r], fill=col)
    fy = 1000 * K
    d.rectangle([0, fy, W, H], fill=(52, 30, 90))
    d.line([(0, fy), (W, fy)], fill=(190, 150, 255), width=3 * K)
    return img


def main():
    img = background()
    sx, sy, R = 560, 262, 196
    E3.shatter(img, sx * K, sy * K, R * K, 0.32, 0.0, gold=True, seed=4)          # a few shards already flying
    E3.sphere(img, sx * K, sy * K, R * K, 0.0, "hug", gold=True, crack=0.62, seed=8)
    T2.soft(img, 540, 1005, 260, 40, (255, 200, 110), 120)
    p = C.hands_on_head(x=540, y=1005, scale=1.85, eye_size=1.45, brow_raise=1.0, mouth="O", mouth_k=1.0, look=(0.05, -1), lean=-4)
    body, (ox, oy) = C.render(p, p["scale"] * K)
    WD.paste(img, body, p["x"] * K + ox, p["y"] * K + oy)

    x0 = 1060
    T2.text_layer(img, (x0 + 10, 210), "what if...", 84, ORG, font=WD.FONT_HAND, shadow=(0, 0, 0, 80), sh=(3, 4), rot=4)
    T2.sticker_box(img, x0 + 300, 400, "1 LIE", 190, -4)
    s2 = T2.fit("= 1 MEMORY", T2.FONT_BLACK, 800, 150)
    T2.text_layer(img, (x0 - 4, 680), "= 1 MEMORY", s2, (255, 255, 255), shadow=(0, 0, 0, 120), sh=(6, 8), stroke=5, sf=INK)
    T2.text_layer(img, (x0 + 120, 800), "gone forever?", 74, (255, 214, 120), font=WD.FONT_HAND, shadow=(0, 0, 0, 90), sh=(3, 4), rot=-3)
    T2.arrow(img, [(1080, 860), (980, 880), (860, 700), (800, 470)], col=(255, 214, 120))

    out = img.convert("RGB").resize((1920, 1080), Image.LANCZOS)
    os.makedirs(OUT, exist_ok=True)
    out.save(os.path.join(OUT, "thumbnail_1920x1080.jpg"), quality=92, optimize=True)
    out.resize((1280, 720), Image.LANCZOS).save(os.path.join(OUT, "thumbnail_1280x720.jpg"), quality=92, optimize=True)
    print("saved", OUT)


if __name__ == "__main__":
    main()
