"""
Thumbnail for Episode 4 (why we hate our own recorded voice). Bold and readable at a glance.
He hears his voice note and freaks out: 'THAT'S MY VOICE?!' — two waveforms show YOU HEAR (deep) vs THEY HEAR.
Electric blue background, white / yellow / black text.
python3 thumbnail_ep04.py -> episodes/ep04_own_voice/thumbnail_1920x1080.jpg (+ 1280x720)
"""
import math
import os
import numpy as np
from PIL import Image, ImageDraw

import character as C
import world as WD
import thumbnail_ep02 as T2

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "episodes", "ep04_own_voice")
K, W, H = T2.K, T2.W, T2.H
INK, WHITE, YEL, ORG, BLUE = (18, 18, 22), (255, 255, 255), (255, 214, 50), (255, 140, 40), (64, 160, 255)


def background():
    t = np.linspace(0, 1, H)[:, None, None]
    top, bot = np.array([40, 150, 255]), np.array([70, 70, 230])
    img = Image.fromarray((top * (1 - t) + bot * t).repeat(W, axis=1).astype(np.uint8), "RGB").convert("RGBA")
    rays = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(rays)
    cx, cy = 500 * K, 520 * K
    for i in range(26):
        a0, a1 = 2 * math.pi * i / 26, 2 * math.pi * (i + 0.5) / 26
        d.polygon([(cx, cy), (cx + math.cos(a0) * 4000 * K, cy + math.sin(a0) * 4000 * K),
                   (cx + math.cos(a1) * 4000 * K, cy + math.sin(a1) * 4000 * K)], fill=(255, 255, 255, 26))
    img.alpha_composite(rays)
    T2.soft(img, 500, 520, 430, 430, (200, 236, 255), 150)
    return img


def wave_card(img, x, y, w, h, label, col, thick, seed):
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(L)
    box = [(x - w / 2) * K, (y - h / 2) * K, (x + w / 2) * K, (y + h / 2) * K]
    d.rounded_rectangle([b + 10 * K for b in box], 40 * K, fill=(0, 0, 0, 70))
    d.rounded_rectangle(box, 40 * K, fill=WHITE, outline=INK, width=6 * K)
    rng = np.random.default_rng(seed)
    n = 26
    for i in range(n):
        bx = x - w / 2 + 40 + i * (w - 80) / (n - 1)
        hh = (h * 0.38) * rng.uniform(0.3, 1.0) * (0.35 + 0.65 * thick)
        bw = 7 + 9 * thick
        d.rounded_rectangle([(bx - bw / 2) * K, (y - hh) * K, (bx + bw / 2) * K, (y + hh) * K], int(bw / 2 * K), fill=col)
    img.alpha_composite(L)
    T2.sticker_box(img, x - w / 2 + 120, y - h / 2 - 8, label, 40, -4)


def main():
    img = background()
    p = C.P(x=500, y=1560, scale=5.0, arms=(C.ik((-24, -40), -1), C.ik((30, -44), 1)), prop="phone", eye_size=1.8, brow_raise=1.0,
            mouth="O", mouth_k=1.0, look=(0.1, -0.1), lean=-6)                  # hands flung up, phone in hand
    body, (ox, oy) = C.render(p, p["scale"] * K)
    WD.paste(img, body, p["x"] * K + ox, p["y"] * K + oy)
    for (dx, dy) in ((-290, -40), (330, -170), (-260, 170)):
        WD.mark(img, "!", (500 + dx) * K, (400 + dy) * K, 1.0, 0.0, size=64 * K)

    x0 = 1390
    T2.text_layer(img, (x0, 230), "THAT'S", 150, WHITE, anchor="ms", shadow=(0, 0, 0, 120), sh=(6, 8), stroke=7, sf=INK)
    T2.sticker_box(img, x0, 360, "MY VOICE?!", 120, -3)
    wave_card(img, x0 - 210, 640, 380, 170, "YOU HEAR", ORG, 1.0, 3)
    wave_card(img, x0 + 210, 640, 380, 170, "THEY HEAR", BLUE, 0.35, 7)
    T2.text_layer(img, (x0, 900), "why does it sound so wrong?", 64, YEL, font=WD.FONT_HAND, anchor="ms", shadow=(0, 0, 0, 100), sh=(3, 4), rot=-2)

    out = img.convert("RGB").resize((1920, 1080), Image.LANCZOS)
    os.makedirs(OUT, exist_ok=True)
    out.save(os.path.join(OUT, "thumbnail_1920x1080.jpg"), quality=92, optimize=True)
    out.resize((1280, 720), Image.LANCZOS).save(os.path.join(OUT, "thumbnail_1280x720.jpg"), quality=92, optimize=True)
    print("saved", OUT)


if __name__ == "__main__":
    main()
