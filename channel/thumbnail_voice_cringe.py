"""
Thumbnail: 'Why your voice note makes you cringe' (classy). Deep plum, cream serif, rose-gold accent.
The stickman cringes and holds the phone away; a thin rose-gold waveform leaves the phone with one 'flaw' circled.
python3 thumbnail_voice_cringe.py -> episodes/ep04_own_voice/thumbnail_cringe_1920x1080.jpg (+ 1280x720)
"""
import math
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import character as C
import world as WD
import thumbnail_ep02 as T2
from thumbnail_ep04 import text, line, SERIF, SERIF_I

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "episodes", "ep04_own_voice")
K, W, H = T2.K, T2.W, T2.H
PLUM0, PLUM1 = (22, 10, 22), (52, 22, 46)
CREAM, ROSE, MUTED = (246, 236, 226), (226, 160, 140), (176, 150, 168)


def background():
    t = np.linspace(0, 1, W)[None, :, None]
    img = Image.fromarray((np.array(PLUM1) * (1 - t) + np.array(PLUM0) * t).repeat(H, axis=0).astype(np.uint8), "RGB").convert("RGBA")
    T2.soft(img, 1400, 560, 520, 460, (90, 44, 76), 150)
    vig = Image.new("L", (W // 16, H // 16), 0)
    ImageDraw.Draw(vig).rectangle([0, 0, W // 16 - 1, H // 16 - 1], outline=160, width=5)
    vig = vig.filter(ImageFilter.GaussianBlur(9)).resize((W, H), Image.BILINEAR)
    img.paste(Image.new("RGBA", (W, H), (8, 2, 8, 255)), (0, 0), vig.point(lambda v: v // 2))
    return img


def main():
    img = background()
    p = C.P(x=1450, y=990, scale=2.7, facing=-0.3, arms=(C.ik((-20, -46), -1), (-118, -112)), prop="phone", prop_hand=1,
            eyes=0.0, mouth="grimace", mouth_k=1.0, brow_angle=-1.0, lean=6, tilt=10)
    body, (ox, oy) = C.render(p, p["scale"] * K)
    WD.paste(img, body, p["x"] * K + ox, p["y"] * K + oy)
    line(img, [(1160, 992), (1760, 992)], MUTED, 2, 110)

    j = C.joints(p)
    px, py = j["arms"][1][2] * p["scale"] + np.array([p["x"], p["y"]])
    wave = [(px - 40 - u * 620, py + 300 * u ** 1.2 + 40 * math.sin(u * 30) * (1 - 0.6 * u) * (0.6 + 0.4 * math.sin(u * 7)))
            for u in np.linspace(0, 1, 220)]
    line(img, wave, ROSE, 3.5)
    cx, cy = px - 40 - 0.55 * 620, py + 300 * 0.55 ** 1.2                                 # one 'flaw' circled, like evidence
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(L).ellipse([(cx - 62) * K, (cy - 74) * K, (cx + 62) * K, (cy + 74) * K], outline=CREAM + (230,), width=4 * K)
    img.alpha_composite(L)
    text(img, (cx - 70, cy - 100), "\"uhh...\"", WD.FONT_HAND, 40, CREAM)

    text(img, (120, 250), "Why your voice note", SERIF, 100, CREAM)
    text(img, (120, 375), "makes you cringe.", SERIF_I, 112, ROSE)
    line(img, [(124, 425), (330, 425)], ROSE, 3)
    text(img, (124, 930), "IT'S NOT YOUR VOICE. IT'S YOUR BRAIN.", WD.FONT_B, 26, MUTED, tracking=5)

    out = img.convert("RGB").resize((1920, 1080), Image.LANCZOS)
    out.save(os.path.join(OUT, "thumbnail_cringe_1920x1080.jpg"), quality=93, optimize=True)
    out.resize((1280, 720), Image.LANCZOS).save(os.path.join(OUT, "thumbnail_cringe_1280x720.jpg"), quality=93, optimize=True)
    print("saved")


if __name__ == "__main__":
    main()
