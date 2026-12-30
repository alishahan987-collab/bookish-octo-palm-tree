"""
Episode 6 - The Spotlight Effect  (3:00, 16:9 primary; creator's timed script, 43 scenes)
New look: comic-poster palette (cream / black / orange / gold / red) — classroom, desert town, supermarket,
theatre stage, lab, mirror room. Narrator Fenrir (faster). One music cue per act.
"""
import math
import numpy as np
from PIL import Image, ImageDraw
import character as C
import world as WD
import props as PR
import sound as SND
import envs6  # noqa: F401
import kit
from kit import V, VS, pop, lab, labh, hud, head_xy, shake_cam, hand_screen, hero_track, npc, hud_scale
import ep02_procrastination as E2
import ep04_own_voice as E4
import ep05_scrolling as E5
from engine import Beat, N

TITLE = "The Spotlight Effect"
HOOKS = ["Ever walked into a room and suddenly felt like everyone's watching you?",
         "Most of them probably haven't even noticed you.",
         "Your embarrassing moment might be unforgettable to you... but almost invisible to everyone else."]
HOOK_CHOICE = "1 — the creator's opening: a universal feeling, then the reveal that nobody was looking."
SOURCES = [
    "Gilovich, Medvec & Savitsky (2000), 'The spotlight effect in social judgment: an egocentric bias in estimates of the salience of one's own actions and appearance', Journal of Personality and Social Psychology 78(2), 211–222 (embarrassing T-shirt: wearers estimated ~50% would notice; about 23% did)",
    "Gilovich, Kruger & Medvec (2002), 'The spotlight effect revisited: overestimating the manifest variability of our actions and appearance', Journal of Experimental Social Psychology 38, 93–99",
    "Gilovich & Savitsky (1999), 'The spotlight effect and the illusion of transparency', Current Directions in Psychological Science 8(6), 165–168",
]
YT_TITLE = "The Spotlight Effect: Why You Think Everyone Is Watching You"
YT_DESCRIPTION = """Ever walked into a room and felt like everyone was watching you?

That's the Spotlight Effect: we overestimate how much other people notice our appearance, mistakes and awkward moments.

In a famous Cornell experiment (Gilovich, Medvec & Savitsky, 2000), students wearing an embarrassing T-shirt guessed that about half the room would notice it. In reality, only about a quarter did.

Why? You experience your whole life from your own perspective — while everyone else is busy worrying about THEIR appearance, THEIR mistakes and THEIR problems.

What's your most embarrassing moment? Tell me in the comments.

Sources: Gilovich, Medvec & Savitsky (2000); Gilovich, Kruger & Medvec (2002); Gilovich & Savitsky (1999)."""
HASHTAGS = ["#psychology", "#spotlighteffect", "#confidence", "#socialanxiety", "#brain", "#animation", "#stickman", "#explained"]

LEAD, GAP, TARGET = 0.08, 0.16, 180.0
FADE_IN, FADE_OUT = 0.05, 0.7
LUFS = -14.0
SND.VOICES["N"] = ("am_fenrir", 1.15)
SND.MUSIC_GAIN = 0.16
SND.PREROLL = 0.06
MUSIC_DROPS = []

HX, HY, HS = 540, 1300, 2.0
CREAM, BLACK, ORANGE, GOLD, RED = envs6.CREAM, envs6.BLACK, envs6.ORANGE, envs6.GOLD, envs6.RED
INK, WHITE = kit.INK, kit.WHITE
BEATS = []
R = E5.R
ST = C.stand


def mk(fn, x=HX, s=HS, **kw):
    return fn(x=x, y=HY, scale=s, **kw)


# ----------------------------------------------------------------------------- new props
def eye(v, look=(0.0, 0.0), blink=1.0):
    pts = []
    for k in range(41):
        a = math.pi * k / 40
        pts.append((-110 + 220 * k / 40, -58 * math.sin(a) * blink))
    for k in range(41):
        a = math.pi * k / 40
        pts.append((110 - 220 * k / 40, 58 * math.sin(a) * blink))
    v.poly(pts, WHITE, INK, 8)
    if blink > 0.3:
        lx, ly = look
        v.ell(lx * 34, ly * 16, 40 * blink, 40 * blink, ORANGE, INK, 5)
        v.ell(lx * 38, ly * 18, 20 * blink, 20 * blink, INK, None)
        v.ell(lx * 38 - 10, ly * 18 - 10, 6, 6, WHITE, None)


def spotlight(f, cam, x, strength, rad=180):
    """Theatre spotlight: darken the frame except a cone from above onto world x."""
    if strength <= 0.01:
        return
    X, Yf = cam.S(x, HY)
    r = rad * cam.z
    top = -40
    layer = Image.new("RGBA", f.size, (12, 10, 14, int(170 * strength)))
    m = Image.new("L", f.size, 255)
    d = ImageDraw.Draw(m)
    d.polygon([(X - r * 0.35, top), (X + r * 0.35, top), (X + r * 1.15, Yf), (X - r * 1.15, Yf)], fill=40)
    d.ellipse([X - r * 1.15, Yf - r * 0.32, X + r * 1.15, Yf + r * 0.32], fill=0)
    layer.putalpha(m.point(lambda v: int(v * 170 * strength / 255)))
    f.alpha_composite(layer)
    g = Image.new("RGBA", f.size, (0, 0, 0, 0))
    ImageDraw.Draw(g).polygon([(X - r * 0.35, top), (X + r * 0.35, top), (X + r * 1.15, Yf), (X - r * 1.15, Yf)],
                              fill=(255, 236, 180, int(40 * strength)))
    f.alpha_composite(g)


def torso_shape(track, t, cam, shirt=False, stain=False, at=0.0):
    p = track.pose(t)
    j = C.joints(p)
    X, Y = cam.S(p["x"], p["y"])
    k = p["scale"] * cam.z
    sh, hp = j["shoulder"], j["hip"]
    v = VS(None, X, Y, 1, 1.0)
    return p, j, X, Y, k, sh, hp


def wear_shirt(f, track, t, cam):
    p = track.pose(t)
    j = C.joints(p)
    X, Y = cam.S(p["x"], p["y"])
    k = p["scale"] * cam.z
    sh, hp = j["shoulder"], j["hip"]
    v = VS(f, X, Y, 260, k)
    v.poly([(sh[0] - 22, sh[1] - 2), (sh[0] + 22, sh[1] - 2), (hp[0] + 20, hp[1] + 6), (hp[0] - 20, hp[1] + 6)], GOLD, INK, 2.5)
    cx, cy = (sh[0] + hp[0]) / 2, (sh[1] + hp[1]) / 2
    v.ell(cx, cy - 4, 11, 11, (255, 214, 190), INK, 1.5)                    # a cheesy 'singer' face print
    v.ell(cx, cy - 14, 13, 6, (120, 70, 30), None)
    v.line([(cx - 4, cy), (cx + 4, cy)], INK, 1.2)
    for s in (-1, 1):
        v.ell(cx + s * 16, cy + 10, 2.5, 2.5, RED, None)
    v.done()


def stain(f, track, t, cam, u=1.0):
    p = track.pose(t)
    j = C.joints(p)
    X, Y = cam.S(p["x"], p["y"])
    k = p["scale"] * cam.z
    c = j["neck"] * 0.55 + j["hip"] * 0.45
    v = VS(f, X, Y, 200, k)
    pts = [(c[0] + 5 + 6 * u * math.cos(a) * (1 + 0.3 * math.sin(3 * a)), c[1] + 6 * u * math.sin(a)) for a in np.linspace(0, 6.28, 20)]
    v.poly(pts, (150, 70, 40), INK, 0.8)
    v.done()


def sweat(f, track, t, cam, n=2):
    (hx, hy), _ = head_xy(track, t, cam)
    v = VS(f, hx, hy, 160, cam.z)
    for i in range(n):
        ph = (t * 1.4 + i * 0.5) % 1
        x, y = (70 if i % 2 == 0 else -72), -30 + ph * 50
        v.poly([(x, y - 22), (x + 10, y), (x, y + 10), (x - 10, y)], (120, 196, 255), INK, 3)
    v.done()


def mini(v, kind, x, y, s=1.0):
    if kind == "burger":
        v.ell(x, y - 14 * s, 34 * s, 18 * s, GOLD, INK, 3)
        v.rr(x - 34 * s, y - 6 * s, x + 34 * s, y + 6 * s, 4, (110, 60, 30), INK, 3)
        v.rr(x - 32 * s, y + 6 * s, x + 32 * s, y + 18 * s, 6, GOLD, INK, 3)
    elif kind == "paper":
        v.rr(x - 26 * s, y - 32 * s, x + 26 * s, y + 32 * s, 3, WHITE, INK, 3)
        for k in range(3):
            v.line([(x - 16 * s, y - 14 * s + k * 14 * s), (x + 16 * s, y - 14 * s + k * 14 * s)], (190, 190, 200), 3)
    elif kind == "chat":
        v.rr(x - 36 * s, y - 24 * s, x + 36 * s, y + 20 * s, 12, WHITE, INK, 3)
        for k in (-1, 0, 1):
            v.ell(x + k * 16 * s, y - 2 * s, 4 * s, 4 * s, INK, None)
    elif kind == "shirt":
        v.poly([(x - 34 * s, y - 20 * s), (x - 14 * s, y - 30 * s), (x + 14 * s, y - 30 * s), (x + 34 * s, y - 20 * s), (x + 24 * s, y - 6 * s),
                (x + 18 * s, y - 10 * s), (x + 18 * s, y + 30 * s), (x - 18 * s, y + 30 * s), (x - 18 * s, y - 10 * s), (x - 24 * s, y - 6 * s)],
               ORANGE, INK, 3)
    elif kind == "slide":
        v.rr(x - 40 * s, y - 28 * s, x + 40 * s, y + 24 * s, 4, WHITE, INK, 3)
        v.rr(x - 26 * s, y - 2 * s, x - 14 * s, y + 14 * s, 2, ORANGE, None)
        v.rr(x - 8 * s, y - 14 * s, x + 4 * s, y + 14 * s, 2, GOLD, None)
        v.rr(x + 10 * s, y - 8 * s, x + 22 * s, y + 14 * s, 2, RED, None)
    elif kind == "comb":
        v.rr(x - 36 * s, y - 8 * s, x + 36 * s, y + 4 * s, 3, INK, None)
        for k in range(9):
            v.line([(x - 32 * s + k * 8 * s, y + 4 * s), (x - 32 * s + k * 8 * s, y + 20 * s)], INK, 3)
    elif kind == "phone":
        v.rr(x - 18 * s, y - 32 * s, x + 18 * s, y + 32 * s, 6, (36, 38, 46), INK, 3)
        v.rr(x - 13 * s, y - 25 * s, x + 13 * s, y + 25 * s, 4, (140, 200, 255), None)


def think_bubble(f, cam, track, t, at, kind, side=1):
    if t < at:
        return
    u = pop(t, at, 0.3)
    (hx, hy), _ = head_xy(track, t, cam)
    v = VS(f, hx + side * 40 * cam.z, hy - 140 * cam.z, 160, cam.z * u)
    v.ell(-side * 30, 66, 8, 8, WHITE, INK, 3)
    v.ell(-side * 14, 46, 12, 12, WHITE, INK, 3)
    v.ell(0, 0, 70, 50, WHITE, INK, 4)
    mini(v, kind, 0, 0, 0.9)
    v.done()


def pct_bars(v, tl, actual_at=None):
    v.rr(-220, -10, 220, 230, 10, CREAM, INK, 6)
    h1 = 200 * 0.5 * WD.clip01(tl / 0.8)
    v.rr(-170, 210 - h1 * 2, -50, 210, 6, RED, INK, 4)
    v.text(-110, 230 + 34, "THEY GUESSED", 22, INK)
    v.text(-110, 190 - h1 * 2, f"{int(50 * WD.clip01(tl / 0.8))}%", 40, WHITE if h1 > 40 else INK)
    if actual_at is not None and tl > actual_at:
        u = WD.clip01((tl - actual_at) / 0.8)
        h2 = 200 * 0.23 * u
        v.rr(50, 210 - h2 * 2, 170, 210, 6, GOLD, INK, 4)
        v.text(110, 190 - h2 * 2, f"~{int(23 * u)}%", 40, INK)
        v.text(110, 230 + 34, "ACTUALLY", 22, INK)


def switch(v, on):
    v.rr(-50, -80, 50, 80, 12, CREAM, INK, 6)
    v.rr(-18, -50, 18, 50, 8, (220, 214, 200), INK, 4)
    y = -24 if on else 24
    v.rr(-16, y - 20, 16, y + 20, 6, GOLD if on else BLACK, INK, 3)
    v.text(0, -110, "ON" if on else "OFF", 30, INK)


def logo(v, tl):
    v.ell(0, 0, 120, 120, CREAM, INK, 10)
    v.ell(0, 0, 100, 100, ORANGE, None)
    v.ell(0, -10, 50, 50, WHITE, INK, 8)
    for s in (-1, 1):
        v.ell(s * 16, -12, 6, 8, INK, None)
    v.line([(4, -60), (8, -80), (22, -84), (24, -72), (14, -70)], INK, 7)
    v.rr(-30, 36, 30, 52, 4, (244, 126, 36), INK, 4)


def icon(f, cam, it, t, T, S):
    k = it["k"]
    at = R(T, it.get("at", 0.0))
    until = R(T, it.get("until"))
    if t < at or (until is not None and t > until + 0.25):
        return
    tl = t - at
    u = pop(t, at, 0.3)
    alpha = 1.0 if until is None else WD.clip01((until + 0.25 - t) / 0.25)
    x, y, s = it.get("x", 540), it.get("y", 600), it.get("s", 1.0)
    if k == "eye":
        y += 10 * math.sin(t * 2 + x)
        hx, hy = (head_xy(S["hero"], t, cam)[1] if S.get("hero") else (540, 800))
        dx, dy = hx - x, hy - y
        n = max(1.0, math.hypot(dx, dy))
        blink = 1.0 if (t * 0.7 + x * 0.01) % 3 > 0.12 else 0.2
        v = V(f, cam, x, y, 260, 1.7 * s * u, alpha=alpha)
        eye(v, (dx / n, dy / n), blink)
        v.done()
    elif k == "spot":
        spotlight(f, cam, it.get("tx", S["hero"].pose(t)["x"] if S.get("hero") else 540), it.get("str", 0.9) * alpha * min(1, tl / 0.3),
                  it.get("rad", 180) * (1 - it.get("shrink", 0) * WD.clip01(tl / 2.5)))
    elif k == "stain":
        stain(f, S["hero"], t, cam, u)
    elif k == "shirt":
        wear_shirt(f, S["hero"], t, cam)
    elif k == "sweat":
        sweat(f, S["hero"], t, cam)
    elif k == "think":
        think_bubble(f, cam, S[it.get("who", "hero")] if it.get("who", "hero") == "hero" else S["extras"][it["who"]], t, at, it["kind"], it.get("side", 1))
    elif k == "pct":
        v = V(f, cam, x, y, 320, s * u)
        pct_bars(v, tl, R(T, it.get("actual")) - at if it.get("actual") is not None else None)
        v.done()
    elif k == "switch":
        v = V(f, cam, x, y, 140, s * u)
        switch(v, t < R(T, it.get("off", 99)))
        v.done()
    elif k == "logo":
        v = V(f, cam, x, y, 150, s * u)
        logo(v, tl)
        v.done()
    elif k == "bubble":
        X, Y = cam.S(x, y)
        WD.draw_label(f, it["text"], X, Y, t, at, until=until, style=it.get("style", "light"), size=int(it.get("size", 34) * cam.z / 1.1))
    elif k == "podium":
        v = V(f, cam, x, y, 200, s)
        v.poly([(-90, -150), (90, -150), (70, 140), (-70, 140)], (120, 70, 40), INK, 6)
        v.rr(-110, -170, 110, -140, 6, (150, 90, 50), INK, 5)
        v.done()
    elif k == "screen":
        v = V(f, cam, x, y, 320, s * u)
        v.rr(-260, -160, 260, 160, 10, WHITE, INK, 8)
        v.text(0, -90, it.get("title", "STATISTICS"), 44, INK)
        mini(v, "slide", 0, 40, 2.0)
        v.done()
    else:
        E5.icon(f, cam, it, t, T, S)


# ----------------------------------------------------------------------------- shot builder
def crowd(spec):
    """spec: list of (x, costume, pose_fn, kw)."""
    def make(T):
        out = []
        for i, (x, cos, fn, kw) in enumerate(spec):
            kw = dict(kw)
            keys = []
            if "keys" in kw:
                for (w, fn2, kw2) in kw.pop("keys"):
                    keys.append((R(T, w), mk(fn2, x=x, costume=cos, **{**kw, **kw2}), "io"))
            else:
                keys = [(0, mk(fn, x=x, costume=cos, **kw), "io"), (T.dur, mk(fn, x=x, costume=cos, **{**kw, "tilt": kw.get("tilt", 0) + 5}), "io")]
            walks = []
            out.append(npc(keys, walks, seed=10 + i))
        return out
    return make


def shot(end, env, music, text, hero=(), icons=(), labels=(), sfx=(), cam=None, extras=None, walks=(), shake=None, say=None,
         flash=False, drop=False, notes="", speed=None, under_icons=()):
    n = len(BEATS) + 1

    def build(T):
        keys = [(R(T, w), mk(fn, **kw), "io") for (w, fn, kw) in hero]
        cams = [(R(T, w), *c) for (w, *c) in (cam or [(0, 540, 900, 1.08), ("end", 540, 900, 1.16)])]
        if shake:
            cams = shake_cam(cams, R(T, shake[0]), R(T, shake[1]), amp=shake[2] if len(shake) > 2 else 7, seed=n)
        if drop:
            MUSIC_DROPS.append((T.b.start - 0.05, T.b.start + 0.6))
        d = dict(cam=cams, sfx=[(R(T, w), nm, g) for (w, nm, g) in sfx])
        if keys:
            d["hero"] = hero_track(keys, walks=[(R(T, a), R(T, b), x0, x1) for (a, b, x0, x1) in walks])
        if extras:
            d["extras"] = extras(T)
        return d

    def under(f, cam, t, T, S):
        for it in under_icons:
            icon(f, cam, it, t, T, S)

    def over(f, cam, t, T, S):
        if flash:
            PR.flash(f, 0.7 * (1 - WD.clip01(t / 0.18)))
        for it in icons:
            icon(f, cam, it, t, T, S)
        for lb in labels:
            txt, x, y, at = lb[:4]
            labh(f, cam, txt, x, y, t, R(T, at), lb[4] if len(lb) > 4 else "dark", lb[5] if len(lb) > 5 else 56, rot=lb[6] if len(lb) > 6 else 0)

    BEATS.append(Beat(f"s{n:02d}", music, env, [N(text, say=say, speed=speed)], build, under=under, over=over, music=music,
                      until=end, pad=0.08, notes=dict(action=notes)))


def class_crowd(look_at_hero=True, mood=None):
    lk = (-1, 0) if look_at_hero else (0, 0.9)
    base = dict(happy_eyes=0.0)
    spec = [(160, "friend", C.stand, dict(facing=0.5, look=(1, 0) if look_at_hero else (0, 0.9), **base)),
            (330, "mom", C.stand, dict(facing=0.4, look=(1, 0) if look_at_hero else (0.6, 0.5), **base)),
            (760, "pal", C.stand, dict(facing=-0.4, look=lk, **base)),
            (930, "dad", C.stand, dict(facing=-0.5, look=lk, **base))]
    return spec


# ============================================================================= ACT 1 — THE HOOK (classroom, noirjazz)
A1 = "noirjazz"
shot(3, "sp_classroom", A1, "Ever walked into a room and suddenly felt like *everyone's* watching you?",
     hero=[(0, ST, dict(x=540, look=(0, 0))), ("everyone's", ST, dict(x=540, eye_size=1.4, brow_raise=1.0, look=(0, 0)))],
     walks=[(0, ("walked", 0.5), 420, 540)],
     extras=crowd([(160, "friend", C.stand, dict(keys=[(0, C.stand, dict(facing=0.5, look=(0, 0.9))), ("everyone's", C.stand, dict(facing=0.5, look=(1, 0)))])),
                   (330, "mom", C.stand, dict(keys=[(0, C.stand, dict(facing=0.4, look=(0, 0.9))), (("everyone's", 0.1), C.stand, dict(facing=0.4, look=(1, 0)))])),
                   (760, "pal", C.stand, dict(keys=[(0, C.stand, dict(facing=-0.4, look=(0, 0.9))), (("everyone's", 0.05), C.stand, dict(facing=-0.4, look=(-1, 0)))])),
                   (930, "dad", C.stand, dict(keys=[(0, C.stand, dict(facing=-0.5, look=(0, 0.9))), (("everyone's", 0.15), C.stand, dict(facing=-0.5, look=(-1, 0)))]))]),
     sfx=[(0.0, "step", 0.6), ("everyone's", "scratch", 0.7), ("watching", "bass_drop", 0.5)],
     cam=[(0, 540, 940, 1.02), ("everyone's", 540, 940, 1.02), ("end", 540, 830, 1.6)], notes="He walks in; every head snaps toward him; fast zoom to his face", speed=1.27)
shot(6, "sp_classroom", A1, "Suddenly, you become aware of *EVERYTHING*.", say="Suddenly, you become aware of everything.",
     hero=[(0, ST, dict(eye_size=1.4, brow_raise=1.0)), ("everything", C.hands_on_head, dict(eye_size=1.5))],
     icons=[dict(k="sweat", at=0.2)], labels=[("EVERYTHING", 540, 280, "everything", "red", 70, -4)],
     sfx=[("everything", "heartbeat", 0.8)], cam=[(0, 540, 840, 1.6), ("end", 540, 830, 1.75)], notes="Close-up: nervous, sweating")
shot(9, "sp_classroom", A1, "Your *clothes*. Your *hair*. That tiny *stain* on your shirt.",
     hero=[(0, ST, dict(look=(0, 1), lean=6)), ("hair", ST, dict(look=(0, -1), arms=(C.ik((-24, -60), -1), (22, 12)))),
           ("stain", ST, dict(look=(0, 1), lean=10, eye_size=1.4, brow_raise=0.9))],
     icons=[dict(k="stain", at="stain"), dict(k="magnifier", x=560, y=1080, s=0.9, at=("stain", 0.15))],
     sfx=[("clothes", "pop", 0.4), ("hair", "pop", 0.4), ("stain", "impact", 0.5)], cam=[(0, 540, 900, 1.35), ("stain", 540, 1000, 1.8), ("end", 540, 1000, 1.85)],
     notes="He checks his clothes, his hair... and spots a tiny stain")
shot(12, "sp_classroom", A1, "And somehow, you're convinced *everyone* noticed.",
     hero=[(0, C.cringe, dict())],
     icons=[dict(k="eye", x=x, y=y, s=0.55, at=0.15 + 0.12 * i) for i, (x, y) in enumerate(((180, 420), (900, 380), (300, 700), (800, 680), (540, 300), (120, 900), (960, 900)))],
     sfx=[(0.15 + 0.12 * i, "pop", 0.35) for i in range(7)] + [("noticed", "heartbeat", 0.7)], shake=("noticed", "end", 5),
     notes="Giant imaginary eyes pop up all around him, staring")
shot(15, "sp_classroom", A1, "You start *imagining* what they're thinking about you.",
     hero=[(0, C.cringe, dict(x=540))],
     extras=crowd([(180, "friend", C.stand, dict(facing=0.5, look=(1, 0), mouth="smile", mouth_k=1.0, chatter=1.0)),
                   (330, "mom", C.stand, dict(facing=0.4, look=(1, 0), happy_eyes=1.0, mouth="smile", mouth_k=1.0)),
                   (760, "pal", C.stand, dict(facing=-0.4, look=(-1, 0), happy_eyes=1.0, mouth="smile", mouth_k=1.0)),
                   (930, "dad", C.stand, dict(facing=-0.5, look=(-1, 0), chatter=1.0))]),
     icons=[dict(k="bubble", text="psst...", x=200, y=780, at=0.3), dict(k="bubble", text="HAHA", x=780, y=740, at=0.7, style="red"),
            dict(k="bubble", text="did you see?", x=330, y=700, at=1.1)],
     sfx=[(0.3, "crowd", 0.5), (0.7, "pop", 0.4)], notes="In his head: whispers and laughs (tinted imagination)")
shot(19, "sp_classroom", A1, "But here's the *interesting* part.",
     hero=[(0, C.cringe, dict()), ("interesting", ST, dict(brow_raise=0.8, eye_size=1.2))],
     extras=crowd([(160, "friend", C.stand, dict(facing=0.5, look=(1, 0))), (930, "dad", C.stand, dict(facing=-0.5, look=(-1, 0)))]),
     sfx=[(0.0, "rec_off", 0.8), ("interesting", "whoosh", 0.4)], flash=True, drop=True,
     notes="FREEZE — the imaginary eyes vanish")
shot(25, "sp_classroom", A1, "Most of them probably haven't even *noticed* you.",
     hero=[(0, ST, dict(look=(-0.6, 0))), ("noticed", ST, dict(look=(0.6, 0), brow_tilt=1.0, tilt=8))],
     extras=crowd([(160, "friend", E2.sit_phone, dict(eyes=0.7)), (330, "mom", C.phone_record, dict(look=(0.6, 0.3))),
                   (760, "pal", C.think, dict(look=(0, 1))), (930, "dad", C.present, dict(chatter=1.0, facing=-0.5))]),
     labels=[("THE SPOTLIGHT EFFECT", 540, 240, "noticed", "yellow", 66)],
     sfx=[("noticed", "chime", 0.6), ("noticed", "impact", 0.4)], cam=[(0, 540, 880, 1.3), ("end", 540, 940, 1.0)],
     notes="Zoom out: everyone's busy with phones, books and chats. Title: THE SPOTLIGHT EFFECT")

# ============================================================================= ACT 2 — WHAT IS IT? (stage/desert/market, funk)
A2 = "funk"
shot(28, "sp_stage", A2, "Psychologists call this the *Spotlight Effect*.",
     hero=[(0, ST, dict(look=(0, -1), eye_size=1.3)), ("spotlight", C.shocked, dict())],
     icons=[dict(k="spot", at=0.1, str=1.0)], labels=[("SPOTLIGHT EFFECT", 540, 250, "spotlight", "yellow", 64)],
     sfx=[(0.1, "on_air", 0.9), ("spotlight", "stamp", 0.6)], notes="CLUNK — a giant theatre spotlight hits him")
shot(32, "sp_market", A2, "It's when you *overestimate* how much other people notice you.",
     hero=[(0, ST, dict(look=(1, 0), facing=0.6)), ("end", ST, dict(look=(1, 0), facing=0.6))], walks=[(0, "end", 180, 760)],
     icons=[dict(k="spot", at=0.0, str=0.8)], labels=[("OVERESTIMATE", 540, 250, "overestimate", "red", 60, -3)],
     extras=crowd([(900, "pal", C.think, dict(look=(0, 1), facing=-0.4)), (120, "mom", C.stand, dict(look=(-1, 0), facing=-0.5))]),
     sfx=[("overestimate", "pop", 0.5)], cam=[(0, 360, 900, 1.08), ("end", 700, 900, 1.08)],
     notes="The spotlight follows him through the supermarket")
shot(36, "sp_desert", A2, "You feel like every little *mistake*, every awkward *movement*...",
     hero=[(0, ST, dict(look=(1, 0), facing=0.6, eye_size=1.3))], walks=[(0, "end", 200, 620)],
     icons=[dict(k="spot", at=0.0, str=0.6)] + [dict(k="eye", x=x, y=y, s=0.45, at=0.2 + 0.15 * i) for i, (x, y) in enumerate(((150, 600), (450, 450), (780, 560), (960, 760)))],
     extras=crowd([(850, "friend", C.stand, dict(facing=-0.5, look=(-1, 0))), (980, "dad", C.stand, dict(facing=-0.5, look=(-1, 0)))]),
     sfx=[("mistake", "buzz", 0.4), ("movement", "buzz", 0.4)], cam=[(0, 380, 900, 1.1), ("end", 620, 900, 1.12)],
     notes="Desert town street: in his imagination, everyone stares")
shot(40, "sp_desert", A2, "...and everything unusual about your appearance is *obvious* to everyone.",
     hero=[(0, C.P, dict(lean=26, arms=((-150, -120), (120, 150)), legs=((-40, -10), (30, 60)), eye_size=1.5, mouth="O", mouth_k=1.0)),
           (1.1, ST, dict(arms=(C.ik((-24, -60), -1), (22, 12)), look=(0, -1))), (2.2, ST, dict(look=(0, 1), lean=6, arms=(C.ik((-12, 26), -1), C.ik((12, 26), 1))))],
     labels=[("OBVIOUS?", 540, 250, "obvious", "red", 64)], sfx=[(0.1, "whoosh", 0.5), (0.4, "impact", 0.5), (1.1, "pop", 0.4), (2.2, "pop", 0.4)],
     cam=[(0, 540, 920, 1.2), (1.1, 520, 860, 1.4), (2.2, 560, 960, 1.3), ("end", 540, 920, 1.2)], notes="Quick cuts: trips, fixes his hair, adjusts his clothes")
shot(45, "sp_desert", A2, "But the reality is usually very *different*.",
     hero=[(0, C.cringe, dict(x=280))],
     extras=crowd([(800, None, C.stand, dict(look=(0, -0.2), mouth="smile", mouth_k=0.5)), (650, "pal", C.phone_record, dict(look=(0.6, 0.3))),
                   (960, "mom", C.think, dict(look=(0, 1)))]),
     icons=[dict(k="eye", x=x, y=y, s=0.4, at=0.05) for (x, y) in ((140, 560), (300, 450), (430, 640))],
     labels=[("IMAGINATION", 280, 300, 0.1, "red", 44), ("REALITY", 800, 300, 0.4, "green", 44)],
     sfx=[(0.1, "whoosh", 0.4), ("different", "ding", 0.6)], notes="Split screen: imagination (eyes everywhere) vs reality (nobody cares)")
BEATS[-1].divider = True
shot(50, "sp_market", A2, "People are too busy thinking about *themselves*.",
     hero=[(0, ST, dict(x=540, look=(-1, 0)))],
     extras=crowd([(160, "friend", C.phone_record, dict(look=(0.6, 0.3))), (330, "mom", C.think, dict(look=(0, -1))),
                   (760, "pal", C.cross_arms, dict(look=(0, 1))), (930, "dad", C.phone_ear, dict())]),
     icons=[dict(k="think", who=1, kind="paper", at=0.3), dict(k="think", who=2, kind="burger", at=0.6), dict(k="think", who=0, kind="chat", at=0.9)],
     sfx=[(0.3, "pop", 0.4), (0.6, "pop", 0.4), (0.9, "pop", 0.4)], notes="Shoppers busy in their own heads")
shot(55, "sp_stage", A2, "You're not the centre of their attention. You're just the centre of your *own*.",
     say="You're not the center of their attention. You're just the center of your own.",
     hero=[(0, ST, dict(look=(0, -1))), ("own", C.point_self, dict(brow_raise=0.6))],
     icons=[dict(k="spot", at=0.0, str=1.0, shrink=0.85, until=("end", -0.3))],
     sfx=[(0.5, "deflate", 0.5), ("own", "ding", 0.5)], notes="The spotlight shrinks... and disappears")

# ============================================================================= ACT 3 — THE EXPERIMENT (lab/classroom, discovery)
A3 = "discovery"
shot(59, "sp_lab", A3, "And scientists actually *tested* this.",
     hero=[(0, ST, dict(look=(0, -0.5))), ("tested", C.point_right, dict(arms=((-22, -12), (150, 160))))],
     labels=[("REAL EXPERIMENT", 540, 250, "tested", "dark", 56)], sfx=[(0.0, "whoosh_up", 0.5), ("tested", "stamp", 0.5)],
     cam=[(0, 540, 820, 1.2), ("end", 540, 880, 1.06)], notes="A university lab")
shot(63, "sp_lab", A3, "In a famous experiment, researchers asked students to wear an *embarrassing* shirt.",
     hero=[(0, ST, dict(look=(1, 0))), ("embarrassing", C.cringe, dict())],
     extras=crowd([(860, "dad", C.present, dict(facing=-0.5, chatter=1.0))]),
     icons=[dict(k="shirt", at="embarrassing")], labels=[("CORNELL, 2000", 540, 240, 0.2, "light", 44)],
     sfx=[("embarrassing", "wahwah", 0.3)], notes="A researcher hands him a cheesy face-print T-shirt; he puts it on")
shot(67, "sp_classroom", A3, "Then they entered a room full of *people*.",
     hero=[(0, C.cringe, dict(x=120, facing=0.6)), ("end", C.cringe, dict(x=480, facing=0.6))], walks=[(0, "end", 120, 480)],
     extras=crowd(class_crowd(False)), icons=[dict(k="shirt", at=0.0), dict(k="sweat", at=0.3)],
     sfx=[(0.0, "step", 0.5)], notes="He walks in wearing it, uncomfortable")
shot(72, "sp_classroom", A3, "The students wearing these shirts believed that nearly *half* the people would notice them.",
     hero=[(0, C.cringe, dict(x=480))], extras=crowd(class_crowd(False)),
     icons=[dict(k="shirt", at=0.0)] + [dict(k="eye", x=x, y=y, s=0.45, at=0.3 + 0.12 * i) for i, (x, y) in enumerate(((200, 500), (380, 380), (620, 360), (860, 480)))],
     labels=[("\"HALF OF THEM WILL NOTICE\"", 540, 240, "half", "red", 46)], sfx=[("half", "impact", 0.5)],
     notes="In his head, everyone stares at the shirt")
shot(77, "sp_lab", A3, "They seriously *overestimated* how much attention they were getting.",
     hero=[(0, C.think, dict(x=260, look=(1, -0.4)))], icons=[dict(k="shirt", at=0.0), dict(k="pct", x=760, y=760, s=1.45, at=0.1)],
     sfx=[(0.1, "riser", 0.4), ("overestimated", "stamp", 0.5)], notes="Graphic: THEY GUESSED 50%")
shot(82, "sp_classroom", A3, "But far *fewer* people actually noticed.",
     hero=[(0, ST, dict(x=480, brow_tilt=1.0, look=(0.5, 0)))],
     extras=crowd([(160, "friend", E2.sit_phone, dict(eyes=0.7)), (330, "mom", C.phone_record, dict()), (760, "pal", C.think, dict(look=(0, 1))),
                   (930, "dad", C.stand, dict(look=(-1, 0), facing=-0.5))]),
     icons=[dict(k="shirt", at=0.0), dict(k="mark", kind="check", x=930, y=760, at="noticed", size=36)],
     sfx=[("fewer", "ding", 0.5)], notes="Reality: most are distracted; only a few notice")
shot(86, "sp_lab", A3, "Their embarrassment made them believe they were much more *noticeable* than they really were.",
     hero=[(0, C.think, dict(x=260, look=(1, -0.4))), ("noticeable", C.confused, dict(x=260))],
     icons=[dict(k="shirt", at=0.0), dict(k="pct", x=760, y=760, s=1.45, at=-5.0, actual=0.2)],
     sfx=[(0.2, "deflate", 0.6), ("noticeable", "pop", 0.4)], notes="ACTUALLY: about 23% — the estimate shrinks")
shot(90, "sp_cream", A3, "Your brain *exaggerates* your importance in other people's attention.",
     hero=[(0, ST, dict(look=(0, 0), eye_size=1.5, brow_raise=1.0, mouth="O", mouth_k=0.7))],
     labels=[("EXAGGERATED", 540, 260, "exaggerates", "orange", 60, -3)], sfx=[("exaggerates", "bass_drop", 0.5)],
     cam=[(0, 540, 860, 1.4), ("end", 540, 840, 1.55)], notes="He looks straight at us, surprised")

# ============================================================================= ACT 4 — WHY? (room, curious)
A4 = "curious"
shot(94, "sp_room", A4, "But *why* does your brain do this?",
     hero=[(0, C.think, dict(look=(0, -1)))], icons=[dict(k="brain", x=540, y=560, s=1.2, at=0.2, mood="neutral")],
     sfx=[(0.2, "magic", 0.4)], cam=[(0, 540, 820, 1.5), ("end", 540, 880, 1.1)], notes="A cartoon brain pops out of his head")
shot(98, "sp_room", A4, "Because you experience your entire life from your own *perspective*.",
     hero=[(0, ST, dict(look=(0, 0)))], icons=[dict(k="magnifier", x=520, y=880, s=1.4, at=0.2)],
     labels=[("YOUR POV", 540, 250, "perspective", "dark", 56)], sfx=[(0.2, "whoosh", 0.4)], cam=[(0, 540, 900, 1.08), ("end", 540, 860, 1.4)],
     notes="A magnifying glass zooms into him")
shot(102, "sp_room", A4, "You constantly notice your *appearance*, your *mistakes* and your *behavior*.",
     hero=[(0, ST, dict(x=380, facing=0.5, look=(1, 0))), ("mistakes", ST, dict(x=380, facing=0.5, arms=(C.ik((-24, -60), -1), (22, 12)))),
           ("behavior", C.cringe, dict(x=380))], icons=[dict(k="think", kind="comb", at="appearance")],
     sfx=[("appearance", "pop", 0.4), ("mistakes", "pop", 0.4), ("behavior", "pop", 0.4)], notes="Mirror check: hair, clothes, face")
BEATS[-1].mirror = 760
shot(106, "sp_room", A4, "But here's what you *forget*.",
     hero=[(0, ST, dict(x=200, look=(1, 0), facing=0.5))],
     extras=crowd([(560, "pal", C.stand, dict(facing=0.5, look=(1, 0), arms=(C.ik((-24, -60), -1), (22, 12)), brow_angle=-0.6))]),
     sfx=[("forget", "ding", 0.5)], notes="Another stickman at the mirror, worrying about his hair")
BEATS[-1].mirror = 860
shot(111, "sp_cream", A4, "Everyone else is doing *exactly* the same thing.",
     extras=crowd([(250, "pal", C.cringe, dict()), (540, "mom", C.think, dict(look=(0, -1))), (830, "friend", C.hands_on_head, dict())]),
     icons=[dict(k="sweat", at=0.0)] if False else [], labels=[("EVERYONE", 540, 250, "exactly", "orange", 60)],
     sfx=[(0.2, "pop", 0.4), (0.4, "pop", 0.4), (0.6, "pop", 0.4)], notes="Three different stickmen, each worrying")
shot(115, "sp_cream", A4, "They're worrying about *THEIR* appearance, *THEIR* mistakes and *THEIR* problems.",
     say="They're worrying about their appearance, their mistakes and their problems.",
     extras=crowd([(250, "pal", C.cringe, dict()), (540, "mom", C.think, dict(look=(0, -1))), (830, "friend", C.hands_on_head, dict())]),
     icons=[dict(k="think", who=1, kind="slide", at=0.1), dict(k="think", who=0, kind="shirt", at=("mistakes", -0.2)),
            dict(k="think", who=2, kind="chat", at=("problems", -0.2))],
     sfx=[(0.1, "pop", 0.4), (("mistakes", -0.2), "pop", 0.4), (("problems", -0.2), "pop", 0.4)],
     notes="Presentation worry, clothes worry, awkward-chat worry")
shot(120, "sp_cream", A4, "Everyone is busy living inside their own little *world*.",
     hero=[(0, ST, dict(x=540, look=(-0.6, 0)))],
     extras=crowd([(200, "pal", C.think, dict()), (360, "mom", C.phone_record, dict()), (720, "friend", C.think, dict(look=(0, -1))), (880, "dad", C.cringe, dict())]),
     icons=[dict(k="think", who=i, kind=kd, at=0.1 + 0.15 * i) for i, kd in enumerate(("paper", "phone", "burger", "slide"))],
     sfx=[(0.1 + 0.15 * i, "pop", 0.35) for i in range(4)], cam=[(0, 540, 900, 1.12), ("end", 540, 920, 1.0)],
     notes="Everyone has their own thought bubble")
shot(125, "sp_stage", A4, "And you're probably not taking up nearly as much space in their minds as you *imagine*.",
     hero=[(0, ST, dict(look=(-0.6, 0))), ("imagine", ST, dict(look=(0.6, 0), mouth="smile", mouth_k=0.6))],
     icons=[dict(k="spot", at=0.0, str=0.9, until=("imagine", -0.1))], sfx=[("imagine", "deflate", 0.5), ("imagine", "chime", 0.4)],
     notes="He looks around; the imaginary spotlight switches off")

# ============================================================================= ACT 5 — REAL-LIFE EXAMPLES (desert street + classroom, quirky)
A5 = "quirky"
shot(129, "sp_desert", A5, "Think about the last time you *tripped* in public.",
     hero=[(0, ST, dict(look=(1, 0), facing=0.6)), ("tripped", C.P, dict(lean=30, arms=((-150, -120), (120, 150)), legs=((-40, -10), (30, 60)), eye_size=1.6, mouth="O", mouth_k=1.0))],
     walks=[(0, ("tripped", -0.1), 200, 520)], sfx=[(0.0, "step", 0.5), ("tripped", "impact", 0.6), ("tripped", "whoosh", 0.4)],
     shake=("tripped", ("tripped", 0.4), 7), notes="He trips on the street")
shot(133, "sp_desert", A5, "You probably thought *everyone* saw it.",
     hero=[(0, C.cringe, dict(x=520, look=(-1, 0))), (1.2, C.cringe, dict(x=520, look=(1, 0)))],
     extras=crowd([(160, "friend", C.stand, dict(facing=0.5)), (880, "pal", C.stand, dict(facing=-0.5))]),
     icons=[dict(k="sweat", at=0.0)], sfx=[(0.2, "heartbeat", 0.7)], notes="He looks around, expecting laughter")
shot(137, "sp_desert", A5, "But most people probably *forgot* about it seconds later.",
     hero=[(0, ST, dict(x=520, brow_tilt=1.0))],
     extras=crowd([(160, "friend", C.phone_record, dict()), (330, "mom", C.present, dict(chatter=1.0)), (760, "pal", C.phone_ear, dict()),
                   (930, "dad", C.think, dict(look=(0, 1)))]),
     labels=[("FORGOTTEN IN SECONDS", 540, 250, "forgot", "green", 50)], sfx=[("forgot", "ding", 0.5)], cam=[(0, 540, 920, 1.12), ("end", 540, 940, 1.0)],
     notes="Everyone keeps walking, on phones, chatting")
shot(141, "sp_classroom", A5, "Or when you *mispronounced* something during a presentation.",
     hero=[(0, C.present, dict(x=360, facing=0.4, chatter=1.0)), ("mispronounced", C.cringe, dict(x=360))],
     under_icons=[dict(k="screen", x=760, y=600, s=1.0, at=0.0, title="STATISTICS")],
     icons=[dict(k="podium", x=420, y=1150, s=1.0, at=0.0), dict(k="bubble", text="\"STA-TIS-TICK-ICKS\"", x=420, y=600, at="mispronounced", style="red")],
     sfx=[("mispronounced", "wahwah", 0.35)], notes="Class presentation: he fumbles a word")
shot(145, "sp_classroom", A5, "You think everyone will remember it *forever*.",
     hero=[(0, C.cringe, dict(x=360))], under_icons=[dict(k="screen", x=760, y=600, s=1.0, at=0.0)],
     icons=[dict(k="podium", x=420, y=1150, s=1.0, at=0.0), dict(k="bubble", text="HAHAHA", x=780, y=900, at=0.2, style="red"),
            dict(k="bubble", text="LOL", x=200, y=820, at=0.5, style="red")] + [dict(k="eye", x=x, y=y, s=0.4, at=0.3 + 0.1 * i) for i, (x, y) in enumerate(((160, 450), (900, 420), (540, 330)))],
     labels=[("FOREVER?", 540, 240, "forever", "red", 60)], sfx=[(0.2, "crowd", 0.6)], shake=(0.2, "end", 4),
     notes="He imagines the whole room laughing")
shot(150, "sp_classroom", A5, "But most of them are probably thinking about something completely *different*.",
     extras=crowd([(200, "friend", C.think, dict(look=(0, -1))), (440, "mom", C.phone_record, dict()), (660, "pal", C.think, dict()), (880, "dad", C.stand, dict(eyes=0.3))]),
     icons=[dict(k="think", who=0, kind="burger", at=0.2), dict(k="think", who=1, kind="phone", at=0.5), dict(k="think", who=2, kind="paper", at=0.8),
            dict(k="think", who=3, kind="chat", at=1.1)],
     labels=[("LUNCH. HOMEWORK. THEIR OWN LIFE.", 540, 230, "different", "dark", 42)], sfx=[(0.2, "pop", 0.4), (0.5, "pop", 0.4), (0.8, "pop", 0.4), (1.1, "pop", 0.4)],
     notes="The audience is thinking about lunch, assignments, their own lives")
shot(154, "sp_desert", A5, "Your embarrassing moment might be *unforgettable* to *YOU*...", say="Your embarrassing moment might be unforgettable to you...",
     hero=[(0, C.excited, dict(happy_eyes=1.0)), ("you", C.stand, dict(happy_eyes=1.0, mouth="smile", mouth_k=1.0, look=(1, 0), facing=0.6))],
     walks=[(("you", 0.2), "end", 540, 760)], icons=[dict(k="bubble", text="haha... oops", x=400, y=700, at=0.1)],
     sfx=[(0.1, "sparkle", 0.4)], notes="He laughs at himself and walks on confidently")
shot(158, "sp_desert", A5, "...but almost *invisible* to everyone else.",
     hero=[(0, ST, dict(x=540, facing=0.6, mouth="smile", mouth_k=0.8))], walks=[(0, "end", 540, 700)],
     extras=crowd([(140, "friend", C.phone_record, dict()), (300, "mom", C.present, dict(chatter=1.0)), (880, "pal", C.phone_ear, dict()), (1000, "dad", C.think, dict())]),
     sfx=[("invisible", "chime", 0.5)], cam=[(0, 600, 900, 1.25), ("end", 600, 940, 0.98)], notes="Camera pulls back: the busy street, nobody cared")

# ============================================================================= ACT 6 — THE FINAL PAYOFF (room/stage/desert/cream, uplift)
A6 = "uplift"
shot(162, "sp_room", A6, "So next time you feel like everyone's *judging* you...",
     hero=[(0, ST, dict(x=360, facing=0.5, look=(1, 0)))], sfx=[(0.0, "whoosh", 0.4)], notes="In front of the mirror")
BEATS[-1].mirror = 760
shot(166, "sp_room", A6, "Remember, people are usually thinking about *themselves*.",
     hero=[(0, C.cringe, dict(x=360)), ("themselves", C.confident, dict(x=360))],
     icons=[dict(k="eye", x=x, y=y, s=0.45, at=0.05, until=("themselves", -0.1)) for (x, y) in ((150, 520), (560, 380), (940, 560))],
     sfx=[("themselves", "deflate", 0.5)], notes="Imaginary eyes appear... and pop away")
BEATS[-1].mirror = 760
shot(170, "sp_stage", A6, "Not every mistake deserves your *attention*.",
     hero=[(0, ST, dict(x=420, facing=0.5, look=(1, -0.3))), (1.2, C.point_right, dict(x=420, arms=((-22, -12), (96, 90))))],
     icons=[dict(k="spot", tx=420, at=0.0, str=1.0, until=1.6), dict(k="switch", x=760, y=760, s=1.7, at=0.0, off=1.5)],
     sfx=[(1.5, "click", 0.8), (1.55, "rec_off", 0.5)], notes="He flips the switch: the imaginary spotlight goes OFF")
shot(174, "sp_desert", A6, "Stop living like you're constantly being *watched*.",
     hero=[(0, C.confident, dict(facing=0.6))], walks=[(0, "end", 140, 760)],
     extras=crowd([(300, "friend", C.phone_record, dict()), (900, "pal", C.present, dict(chatter=1.0))]),
     sfx=[(0.2, "step", 0.5), (1.0, "step", 0.5), ("watched", "chime", 0.5)], cam=[(0, 300, 900, 1.1), ("end", 720, 900, 1.1)],
     notes="He strides confidently through the crowded street")
shot(180, "sp_cream", A6, "Because while you're worrying about what everyone thinks of you, they're probably doing the exact *same* thing.",
     hero=[(0, ST, dict(look=(0, 0))), ("same", ST, dict(look=(0, 0), mouth="smile", mouth_k=0.8, brow_raise=0.5)), (("end", -2.2), C.wave, dict(k=0.6))],
     icons=[dict(k="logo", x=540, y=430, s=1.0, at=("end", -2.6))],
     labels=[("WHAT'S YOUR MOST EMBARRASSING MOMENT?", 540, 230, ("end", -2.4), "orange", 44)],
     sfx=[(("end", -2.6), "chime", 0.6), (("end", -0.9), "ding", 0.35)], cam=[(0, 540, 860, 1.35), ("end", 540, 900, 1.05)],
     notes="He turns to camera; cream background; channel emblem + question")


# ----------------------------------------------------------------------------- per-shot extras: mirror and split divider
for b in BEATS:
    mx = getattr(b, "mirror", None)
    if mx:
        base_u = b.under

        def u2(f, cam, t, T, S, base_u=base_u, mx=mx):
            base_u(f, cam, t, T, S)
        b.under = u2
        base_o = b.over

        def o2(f, cam, t, T, S, base_o=base_o, mx=mx):
            tr = S.get("hero") if mx == 760 else (S["extras"][0] if S.get("extras") else S.get("hero"))
            E4.mirror(f, cam, mx, HY, 1.0, tr, t)
            base_o(f, cam, t, T, S)
        b.over = o2
    if getattr(b, "divider", False):
        base_o2 = b.over

        def o3(f, cam, t, T, S, base_o2=base_o2):
            X, _ = cam.S(540, 0)
            ov = Image.new("RGBA", f.size, (0, 0, 0, 0))
            ImageDraw.Draw(ov).rectangle([0, 0, X, f.height], fill=(230, 57, 70, 40))
            f.alpha_composite(ov)
            aa = WD.AA((X - 10, 0, X + 10, f.height))
            aa.d.line(aa.pts([(X, 0), (X, f.height)]), fill=INK, width=14)
            aa.done(f)
            base_o2(f, cam, t, T, S)
        b.over = o3
