"""
Thumbnail for Episode 3 (every lie erases a memory) - v2: bolder and instantly readable.
Story in one glance: he says a lie ("I'M FINE!" tagged LIE) -> his memory photo (Mom's hug) shatters, stamped ERASED.
Headline: 1 LIE = 1 MEMORY GONE. High-contrast yellow / red / black / white.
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
INK, RED, WHITE = (18, 18, 22), (230, 40, 46), (255, 255, 255)


def background():
    t = np.linspace(0, 1, H)[:, None, None]
    top, bot = np.array([255, 222, 70]), np.array([255, 168, 36])
    img = Image.fromarray((top * (1 - t) + bot * t).repeat(W, axis=1).astype(np.uint8), "RGB").convert("RGBA")
    rays = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(rays)
    cx, cy = 520 * K, 560 * K
    for i in range(24):
        a0, a1 = 2 * math.pi * i / 24, 2 * math.pi * (i + 0.5) / 24
        d.polygon([(cx, cy), (cx + math.cos(a0) * 4000 * K, cy + math.sin(a0) * 4000 * K),
                   (cx + math.cos(a1) * 4000 * K, cy + math.sin(a1) * 4000 * K)], fill=(255, 255, 255, 34))
    img.alpha_composite(rays)
    T2.soft(img, 520, 560, 420, 420, (255, 246, 200), 150)
    return img


def bubble(img, x, y, text):
    f = WD.font(T2.FONT_BLACK, 88 * K)
    tw = f.getlength(text) / K
    w, h = tw + 90, 150
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(L)
    box = [(x - w / 2) * K, (y - h / 2) * K, (x + w / 2) * K, (y + h / 2) * K]
    d.rounded_rectangle([b + 12 * K for b in box], 60 * K, fill=(0, 0, 0, 70))
    tail = [((x - w / 2 + 70) * K, (y + h / 2 - 10) * K), ((x - w / 2 + 10) * K, (y + h / 2 + 70) * K), ((x - w / 2 + 140) * K, (y + h / 2 - 10) * K)]
    d.polygon(tail, fill=WHITE, outline=INK, width=8 * K)
    d.rounded_rectangle(box, 60 * K, fill=WHITE, outline=INK, width=8 * K)
    d.line([tail[0], tail[2]], fill=WHITE, width=10 * K)
    d.text((x * K, (y + 6) * K), text, font=f, fill=INK, anchor="mm")
    img.alpha_composite(L)
    T2.sticker_box(img, x + w / 2 - 20, y - h / 2 - 10, "LIE", 54, 10)


def photo(img, x, y, w, rot):
    D = int(w * 0.84 * K)
    sc = E3.mem_scene("hug", 640).resize((D, D), Image.LANCZOS)
    card = Image.new("RGBA", (int(w * K), int(w * 1.16 * K)), WHITE + (255,))
    ImageDraw.Draw(card).rectangle([0, 0, card.width - 1, card.height - 1], outline=INK, width=7 * K)
    pad = (card.width - D) // 2
    card.alpha_composite(sc, (pad, pad))
    ImageDraw.Draw(card).rectangle([pad, pad, pad + D, pad + D], outline=INK, width=4 * K)
    d = ImageDraw.Draw(card)                      # crack lines across the picture
    rng = np.random.default_rng(6)
    cx, cy = card.width * 0.62, card.height * 0.42
    for i in range(7):
        a = rng.uniform(0, 2 * math.pi)
        pts = [(cx, cy)]
        r = 0
        for _ in range(4):
            r += rng.uniform(60, 120) * K
            a += rng.uniform(-0.5, 0.5)
            pts.append((cx + math.cos(a) * r, cy + math.sin(a) * r))
        d.line(pts, fill=WHITE, width=9 * K, joint="curve")
        d.line(pts, fill=INK, width=4 * K, joint="curve")
    shadow = Image.new("RGBA", card.size, (0, 0, 0, 90))
    for im, off in ((shadow, 18), (card, 0)):
        r_ = im.rotate(rot, expand=True, resample=Image.BICUBIC)
        WD.paste(img, r_, (x + off) * K - r_.width / 2, (y + off) * K - r_.height / 2)
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0))   # shards flying off the right edge
    d = ImageDraw.Draw(L)
    for i in range(11):
        sx = x + w * 0.45 + rng.uniform(10, 260)
        sy = y + rng.uniform(-220, 200)
        s = rng.uniform(22, 52)
        a = rng.uniform(0, 6.28)
        col = [(250, 170, 170), (255, 214, 196), WHITE][i % 3]
        pts = [((sx + s * math.cos(a + q)) * K, (sy + s * 0.7 * math.sin(a + q)) * K) for q in (0, 2.2, 4.0)]
        d.polygon(pts, fill=col, outline=INK, width=4 * K)
        d.line([((sx - 70) * K, sy * K), ((sx - 25) * K, sy * K)], fill=(255, 255, 255, 200), width=5 * K)
    img.alpha_composite(L)


def stamp(img, x, y, text, size, rot):
    f = WD.font(T2.FONT_BLACK, size * K)
    tw = f.getlength(text)
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(L)
    pad = 26 * K
    box = [x * K - tw / 2 - pad, (y - size * 0.62) * K, x * K + tw / 2 + pad, (y + size * 0.62) * K]
    d.rounded_rectangle(box, 18 * K, outline=RED, width=12 * K, fill=(255, 255, 255, 60))
    d.text((x * K, (y + size * 0.05) * K), text, font=f, fill=RED, anchor="mm")
    img.alpha_composite(L.rotate(rot, center=(x * K, y * K), resample=Image.BICUBIC))


def main():
    img = background()
    p = C.P(x=470, y=1690, scale=5.6, arms=((-30, -18), C.ik((22, -30), 1)), eye_size=1.5, brow_raise=1.0, mouth="O",
            mouth_k=0.9, look=(0.9, -0.2), facing=0.25, tilt=-6)            # big, close, shocked (body runs off the bottom)
    body, (ox, oy) = C.render(p, p["scale"] * K)
    WD.paste(img, body, p["x"] * K + ox, p["y"] * K + oy)
    bubble(img, 520, 135, "I'M FINE!")
    photo(img, 980, 540, 330, -8)
    stamp(img, 985, 560, "ERASED", 74, 14)

    x0 = 1590
    T2.sticker_box(img, x0, 250, "1 LIE", 150, -3)
    s2 = T2.fit("= 1 MEMORY", T2.FONT_BLACK, 560, 140)
    T2.text_layer(img, (x0, 540), "= 1 MEMORY", s2, INK, anchor="ms", shadow=(255, 255, 255, 160), sh=(5, 6))
    T2.text_layer(img, (x0, 780), "GONE", 210, WHITE, anchor="ms", shadow=(0, 0, 0, 110), sh=(8, 10), stroke=9, sf=INK)

    out = img.convert("RGB").resize((1920, 1080), Image.LANCZOS)
    os.makedirs(OUT, exist_ok=True)
    out.save(os.path.join(OUT, "thumbnail_1920x1080.jpg"), quality=92, optimize=True)
    out.resize((1280, 720), Image.LANCZOS).save(os.path.join(OUT, "thumbnail_1280x720.jpg"), quality=92, optimize=True)
    print("saved", OUT)


if __name__ == "__main__":
    main()
