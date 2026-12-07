"""
Episode 3 - What If Every Lie You Told Erased One Memory?  (story Short, ~1:20)
Creator's script; narrator Fenrir (channel default), friend / mother voices, illustrated backgrounds.
"""
import math
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import character as C
import world as WD
import props as PR
import sound as SND
import envs3  # noqa: F401  (registers the new environments)
import kit
from kit import V, pop, ramp, lab, labh, hud, head_xy, shake_cam, INK, RED, YEL, GRN, BLU, ORG, WHITE, LS
from character import Track
from engine import Beat, Line, N, CV

TITLE = "What If Every Lie You Told Erased One Memory?"
HOOKS = [
    "Stickman texts \"I'm 2 minutes away!\" — from bed, in pajamas — and a memory explodes out of his head.",
    "What if every lie you told erased one memory from your life?",
    "One lie. One memory. Gone forever.",
]
HOOK_CHOICE = "1 + 2 — a relatable, funny lie on screen in the first second, then the question as the first spoken line."
SOURCES = [
    "Vrij, Fisher, Mann & Leal (2006), 'Detecting deception by manipulating cognitive load', Trends in Cognitive Sciences 10(4), 141–142",
    "Vrij et al. (2008), 'Increasing cognitive load to facilitate lie detection: the benefit of recalling an event in reverse order', Law and Human Behavior 32, 253–265",
    "Walczyk et al. (2003), 'Cognitive mechanisms underlying lying: a question-response time approach', Applied Cognitive Psychology 17, 755–774",
    "Schweitzer, Hershey & Bradlow (2006), 'Promises and lies: restoring violated trust', Organizational Behavior and Human Decision Processes 101, 1–19",
    "Garrett, Lazzaro, Ariely & Sharot (2016), 'The brain adapts to dishonesty', Nature Neuroscience 19, 1727–1732",
]
YT_TITLE = "What If Every Lie You Told Erased a Memory?"
YT_DESCRIPTION = """One lie. One memory. Gone forever.

A stickman discovers that every lie he tells — fake compliments, excuses, "I'm fine" — erases a random memory. Then his mom asks about the broken vase, and his most precious memory is on the line.

The real science: lying increases cognitive load — your brain has to build a false story, remember it, and avoid contradictions. And while lies don't erase memories, research shows trust damaged by deception is hard to rebuild.

Sources: Vrij et al. (2006, 2008); Walczyk et al. (2003); Schweitzer, Hershey & Bradlow (2006); Garrett et al. (2016).

Would you risk your favorite memory for one little lie?"""
HASHTAGS = ["#shorts", "#whatif", "#psychology", "#story", "#animation", "#stickman", "#lying", "#trust"]

# faster pace (creator request): tighter pauses, quicker narrator
LEAD, GAP = 0.08, 0.18
FADE_IN, FADE_OUT = 0.05, 0.4
SND.VOICES.update(N=("am_fenrir", 1.1), C=("am_puck", 1.08), M=("af_heart", 1.02), F=("am_liam", 1.08))
SND.MUSIC_GAIN = 0.17
SND.PREROLL = 0.06
LUFS = -14.0
MUSIC_DROPS = []

HX, HY, HS = 540, 1300, 2.0
GOLD = (255, 200, 70)
SKY = (150, 206, 255)
BEATS = []


def beat(*a, **k):
    k.setdefault("pad", 0.14)
    BEATS.append(Beat(*a, **k))


def K(t, pose, e="io"):
    return (t, pose, e)


def H(fn, x=HX, y=HY, s=HS, **kw):
    return fn(x=x, y=y, scale=s, **kw)


def MOM(text, **kw):
    return Line("X", text, voice="M", who="Mother", mouth=False, **kw)


def FRIEND(text, **kw):
    return Line("X", text, voice="F", who="Friend", mouth=False, **kw)


def hero(keys, walks=(), bob=True):
    keys = sorted(keys, key=lambda k: k[0])
    if bob:
        extra = []
        for i, ((t0, p0, _), (t1, p1, _)) in enumerate(zip(keys[:-1], keys[1:])):
            n = int((t1 - t0) / 0.5)
            for j in range(1, n):
                u = j / n
                m = C.blend(p0, p1, u)
                sg = 1 if (i + j) % 2 else -1
                m["lean"] += 2.0 * sg
                m["tilt"] -= 3.0 * sg
                extra.append((t0 + (t1 - t0) * u, m, "io"))
        keys = sorted(keys + extra, key=lambda k: k[0])
    return Track(keys, walks, seed=1)


def npc(keys, walks=(), seed=7):
    return Track(sorted(keys, key=lambda k: k[0]), walks, seed=seed)


def talking(base, t0, t1, fn, **kw):
    """Keys that make a side character talk (chatter) between t0 and t1."""
    return [K(t0 - 0.05, fn(chatter=0.0, **kw)), K(t0, fn(chatter=1.0, **kw)), K(t1, fn(chatter=1.0, **kw)), K(t1 + 0.05, fn(chatter=0.0, **kw))]


class _Id:
    z = 1.0

    def S(self, x, y):
        return x, y


IDCAM = _Id()


class VS(V):
    """Vector layer at a screen position (for things attached to a character)."""

    def __init__(self, frame, X, Y, R, k, rot=0.0, alpha=1.0):
        self.frame, self.alpha = frame, alpha
        self.X, self.Y, self.k = X, Y, k
        self.c, self.sn = math.cos(math.radians(rot)), math.sin(math.radians(rot))
        r = R * k + 14
        self.aa = WD.AA((X - r, Y - r, X + r, Y + r))
        self.d = self.aa.d


def ground_screen(track, t, cam):
    p = track.pose(t)
    X, Y = cam.S(p["x"], p["y"])
    return X, Y, p["scale"] * cam.z, p


def hand_screen(track, t, cam, side=1):
    p = track.pose(t)
    j = C.joints(p)
    X, Y = cam.S(p["x"], p["y"])
    h = j["arms"][side][2] * p["scale"] * cam.z
    return X + h[0], Y + h[1]


# ----------------------------------------------------------------------------- memory spheres
def _grad(D, c0, c1):
    t = np.linspace(0, 1, D)[:, None, None]
    return Image.fromarray((np.array(c0) * (1 - t) + np.array(c1) * t).repeat(D, axis=1).astype(np.uint8), "RGB").convert("RGBA")


def _fig(img, pose, x, y, scale, alpha=1.0):
    p = dict(pose)
    p["alpha"] = alpha
    im, (ox, oy) = C.render(p, scale)
    WD.paste(img, im, x + ox, y + oy)


@lru_cache(maxsize=64)
def mem_scene(kind, D, ghost=False):
    """Square picture of a memory (D px). Used inside spheres and photographs."""
    if kind == "bike":
        img = _grad(D, (176, 220, 248), (236, 246, 250))
        d = ImageDraw.Draw(img)
        d.ellipse([-D * 0.3, D * 0.74, D * 1.3, D * 1.5], fill=(128, 196, 120), outline=INK, width=max(2, D // 120))
        d.ellipse([D * 0.68, D * 0.08, D * 0.86, D * 0.26], fill=(255, 224, 120))
        gy = D * 0.8
        for wx in (0.38, 0.64):
            r = D * 0.085
            d.ellipse([D * wx - r, gy - 2 * r, D * wx + r, gy], outline=INK, width=max(2, D // 70))
        d.line([(D * 0.38, gy - D * 0.085), (D * 0.5, gy - D * 0.2), (D * 0.64, gy - D * 0.085)], fill=RED, width=max(2, D // 60))
        d.line([(D * 0.5, gy - D * 0.2), (D * 0.6, gy - D * 0.21)], fill=RED, width=max(2, D // 60))
        _fig(img, C.excited(happy_eyes=1, arms=((60, 80), (70, 90)), legs=((-25, 10), (25, -10)), facing=0.4), D * 0.5, gy - D * 0.09, D / 640)
        _fig(img, C.stand(costume="dad", happy_eyes=1, mouth="smile", mouth_k=1, facing=0.5, arms=((-22, -12), C.ik((40, 30), 1))),
             D * 0.27, gy + D * 0.02, D / 470)
    elif kind == "laugh":
        img = _grad(D, (255, 236, 184), (255, 206, 150))
        d = ImageDraw.Draw(img)
        d.rectangle([0, D * 0.8, D, D], fill=(214, 168, 120))
        _fig(img, C.excited(happy_eyes=1, facing=0.3), D * 0.36, D * 0.82, D / 520)
        _fig(img, C.excited(costume="friend", happy_eyes=1, facing=-0.3), D * 0.66, D * 0.82, D / 520, alpha=0.18 if ghost else 1.0)
        if ghost:
            f = WD.font(WD.FONT_XB, int(D * 0.3))
            d = ImageDraw.Draw(img)
            d.text((D * 0.66, D * 0.38), "?", font=f, fill=(150, 150, 160), anchor="mm")
    elif kind == "hug":
        img = _grad(D, (255, 214, 196), (250, 166, 170))
        d = ImageDraw.Draw(img)
        d.ellipse([D * 0.12, D * 0.08, D * 0.4, D * 0.36], fill=(255, 236, 190))
        d.rectangle([0, D * 0.82, D, D], fill=(226, 150, 140))
        _fig(img, C.stand(costume="mom", happy_eyes=1, mouth="smile", mouth_k=1, facing=0.6, lean=10,
                          arms=(C.ik((40, 24), 1), C.ik((46, 30), 1))), D * 0.42, D * 0.84, D / 440)
        _fig(img, C.excited(happy_eyes=1, facing=-0.6, arms=(C.ik((-30, -10), -1), C.ik((-24, -6), -1))), D * 0.64, D * 0.84, D / 680)
    else:  # birthday
        img = _grad(D, (222, 212, 255), (196, 186, 250))
        d = ImageDraw.Draw(img)
        d.rectangle([0, D * 0.8, D, D], fill=(170, 150, 230))
        d.rectangle([D * 0.56, D * 0.62, D * 0.8, D * 0.8], fill=(255, 238, 240), outline=INK, width=max(2, D // 90))
        d.rectangle([D * 0.56, D * 0.62, D * 0.8, D * 0.67], fill=(244, 128, 160))
        for cx in (0.62, 0.68, 0.74):
            d.line([(D * cx, D * 0.62), (D * cx, D * 0.55)], fill=BLU, width=max(2, D // 90))
            d.ellipse([D * cx - D * 0.012, D * 0.52, D * cx + D * 0.012, D * 0.55], fill=(255, 190, 60))
        _fig(img, C.excited(happy_eyes=1, facing=0.4), D * 0.34, D * 0.82, D / 560)
    return img


@lru_cache(maxsize=32)
def _glow(R, col):
    S = int(R * 3.2)
    small = Image.new("L", (max(4, S // 6), max(4, S // 6)), 0)
    c = S / 12
    ImageDraw.Draw(small).ellipse([c - R / 6, c - R / 6, c + R / 6, c + R / 6], fill=200)
    mask = small.filter(ImageFilter.GaussianBlur(max(1, R / 18))).resize((S, S), Image.BILINEAR)
    g = Image.new("RGBA", (S, S), col + (255,))
    g.putalpha(mask)
    return g


@lru_cache(maxsize=48)
def _disc(kind, D):
    sc = mem_scene(kind, D)
    m = Image.new("L", (D * 2, D * 2), 0)
    ImageDraw.Draw(m).ellipse([0, 0, D * 2 - 1, D * 2 - 1], fill=255)
    out = sc.copy()
    out.putalpha(m.resize((D, D), Image.LANCZOS))
    return out


def sphere(frame, X, Y, R, t, kind, gold=False, crack=0.0, alpha=1.0, seed=1):
    """Glowing memory sphere at screen (X, Y), radius R px."""
    if R < 3 or alpha <= 0.01:
        return
    col = GOLD if gold else SKY
    Rq = max(8, int(round(R / 6)) * 6)
    g = _glow(Rq, col)
    if alpha < 0.99:
        g = g.copy(); g.putalpha(g.getchannel("A").point(lambda v: int(v * alpha)))
    gs = g.resize((int(g.width * R / Rq), int(g.height * R / Rq)), Image.BILINEAR)
    WD.paste(frame, gs, X - gs.width / 2, Y - gs.height / 2)
    D = int(R * 1.8)
    if D >= 8:
        disc = _disc(kind, max(8, int(round(D / 8)) * 8)).resize((D, D), Image.BILINEAR)
        if alpha < 0.99:
            disc.putalpha(disc.getchannel("A").point(lambda v: int(v * alpha)))
        WD.paste(frame, disc, X - D / 2, Y - D / 2)
    v = VS(frame, X, Y, R * 1.2, 1.0, alpha=alpha)
    rim = (255, 236, 160) if gold else (220, 240, 255)
    v.ell(0, 0, R * 0.95, R * 0.95, None, rim, max(3, R * 0.07))
    v.ell(0, 0, R, R, None, INK, max(2, R * 0.025))
    v.ell(-R * 0.42, -R * 0.42, R * 0.2, R * 0.11, (255, 255, 255, 170), None)
    if crack > 0:
        rng = np.random.default_rng(seed)
        n = 6
        for i in range(n):
            u = WD.clip01(crack * n - i)
            if u <= 0:
                continue
            a = rng.uniform(0, 2 * math.pi)
            pts = [(math.cos(a) * R * 0.15, math.sin(a) * R * 0.15)]
            for k in range(4):
                a += rng.uniform(-0.6, 0.6)
                r = R * (0.15 + 0.22 * (k + 1)) * u
                pts.append((math.cos(a) * r, math.sin(a) * r))
            v.line(pts, (255, 255, 255), max(2, R * 0.035))
            v.line(pts, INK, max(1, R * 0.015))
    v.done()


def shatter(frame, X, Y, R, t, t0, gold=False, seed=3):
    """Glass shards flying out of a sphere that burst at t0."""
    if t < t0 or t > t0 + 1.1:
        return
    u = t - t0
    rng = np.random.default_rng(seed)
    v = VS(frame, X, Y, R * 4.5, 1.0, alpha=WD.clip01(1 - u / 1.1))
    col = (255, 226, 140) if gold else (200, 230, 255)
    for i in range(22):
        a = rng.uniform(0, 2 * math.pi)
        sp = rng.uniform(1.6, 3.4) * R
        dx, dy = math.cos(a) * sp * u, math.sin(a) * sp * u + 1.6 * R * u * u
        s = rng.uniform(0.12, 0.28) * R
        rot = rng.uniform(0, 6) + u * rng.uniform(-8, 8)
        pts = [(dx + s * math.cos(rot + q), dy + s * math.sin(rot + q) * 0.7) for q in (0, 2.2, 4.1)]
        v.poly(pts, col, INK, max(1.5, R * 0.02))
    v.done()
    PR.burst(frame, X, Y, t, t0, (255, 255, 255))
    PR.flash(frame, 0.35 * WD.clip01(1 - u / 0.18))


def escape(track, t, cam, t0, dur, to, rise=1.0):
    """Sphere position/radius as it leaves the hero's head at t0 and travels to screen point `to`."""
    (hx, hy), _ = head_xy(track, min(t, t0), cam)
    u = WD.smooth((t - t0) / dur) if t > t0 else 0.0
    X = hx + (to[0] - hx) * u
    Y = hy + (to[1] - hy) * u - 40 * math.sin(u * math.pi) * rise
    return X, Y, u


# ----------------------------------------------------------------------------- other props
def phone_chat(frame, X, Y, k, t, t_send, text="I'm 2 minutes away!", alpha=1.0):
    if k <= 0.02:
        return
    v = VS(frame, X, Y, 520, k, alpha=alpha)
    v.rr(-250, -460, 250, 460, 60, (30, 32, 40), INK, 6)
    v.rr(-226, -430, 226, 430, 44, (244, 246, 250), None)
    v.rr(-226, -430, 226, -300, 44, WHITE, None)
    v.ell(-160, -360, 36, 36, (255, 196, 120), None)
    v.text(-110, -360, "Sam", 50, INK, WD.FONT_B, anchor="lm")
    v.rr(-200, -230, 120, -130, 40, (226, 230, 238), None)
    v.text(-180, -180, "where are you??", 36, INK, WD.FONT_B, anchor="lm")
    if t < t_send:
        n = int(min(len(text), max(0, (t - 0.0) / max(0.01, t_send - 0.05) * len(text))))
        v.rr(-210, 330, 210, 400, 34, WHITE, (200, 204, 212), 3)
        v.text(-186, 365, text[:n] + ("|" if int(t * 6) % 2 else ""), 34, INK, WD.FONT_B, anchor="lm")
    else:
        u = pop(t, t_send, 0.3)
        w = 400 * u
        v.rr(190 - w, -90, 210, 10, 40 * max(u, 0.2), ORG, None)
        if u > 0.6:
            v.text(190 - w + 26, -40, text, 36, WHITE, WD.FONT_XB, anchor="lm")
            v.text(200, 36, "Delivered", 26, (140, 146, 156), WD.FONT_B, anchor="rm")
    v.done()


def blanket(frame, track, t, cam):
    X, Y, k, p = ground_screen(track, t, cam)
    v = VS(frame, X, Y, 170, k)
    v.poly([(-22, -30), (125, -26), (138, 10), (-30, 12)], (96, 128, 214), INK, 3.5)
    for x in (10, 45, 80, 112):
        v.line([(x, -26), (x + 6, 10)], (240, 244, 255), 3)
    v.done()


def book(frame, X, Y, k, rot=0):
    v = VS(frame, X, Y, 40, k, rot=rot)
    v.rr(-16, -20, 16, 20, 3, (226, 64, 56), INK, 3)
    v.line([(-10, -20), (-10, 20)], INK, 2)
    v.done()


def photo(frame, X, Y, w, t, at, rot=-6):
    u = pop(t, at, 0.35)
    if u <= 0.02:
        return
    w = w * u
    D = int(w * 0.82)
    img = mem_scene("laugh", 320, ghost=True).resize((D, D), Image.LANCZOS)
    card = Image.new("RGBA", (int(w), int(w * 1.18)), (255, 255, 255, 255))
    ImageDraw.Draw(card).rectangle([0, 0, card.width - 1, card.height - 1], outline=INK, width=max(2, int(w / 90)))
    card.alpha_composite(img, (int((w - D) / 2), int((w - D) / 2)))
    card = card.rotate(rot, expand=True, resample=Image.BICUBIC)
    WD.paste(frame, card, X - card.width / 2, Y - card.height / 2)


def card(v, x, y, text, size, bg, fg=WHITE):
    kit.pill(v, x, y, text, size, bg, fg)


def load_meter(frame, cam, x, y, s, level):
    v = V(frame, cam, x, y, 200, s)
    v.rr(-160, -40, 160, 40, 40, WHITE, INK, 6)
    w = 300 * WD.clip01(level)
    col = tuple(int(a + (b - a) * WD.clip01(level)) for a, b in zip(GRN, RED))
    if w > 40:
        v.rr(-150, -30, -150 + w, 30, 30, col, None)
    v.text(0, -76, "BRAIN LOAD", 38, WHITE)
    v.done()


def trust_heart(frame, cam, x, y, s, t, crack, alpha=1.0):
    if s <= 0.02:
        return
    v = V(frame, cam, x, y, 260, s, alpha=alpha)
    pts = []
    for k in range(80):
        q = 2 * math.pi * k / 80
        pts.append((16 * math.sin(q) ** 3 * 11, -(13 * math.cos(q) - 5 * math.cos(2 * q) - 2 * math.cos(3 * q) - math.cos(4 * q)) * 11))
    v.poly(pts, (255, 150, 170), INK, 8)
    v.ell(-70, -60, 40, 26, (255, 214, 224), None)
    v.text(0, -10, "TRUST", 64, WHITE, stroke=3, sf=(200, 60, 90))
    if crack > 0:
        path = [(-10, -130), (20, -70), (-20, -20), (16, 40), (-8, 100), (0, 150)]
        n = max(2, int(len(path) * WD.clip01(crack)) + 1)
        v.line(path[:n], INK, 7)
        if crack > 0.6:
            v.line([(20, -70), (80, -60)], INK, 5)
            v.line([(-20, -20), (-90, 0)], INK, 5)
    v.done()


def tower(frame, cam, x, y, s, t, t_build, t_fall):
    v = V(frame, cam, x, y - 300 * s, 700, s)
    for i in range(6):
        at = t_build + i * 0.18
        u = pop(t, at, 0.3)
        if u <= 0.01:
            continue
        by = 260 - i * 92
        dx, dy, rot = 0.0, 0.0, 0.0
        if t > t_fall:
            f = t - t_fall
            dx = (i - 1) * 60 * f * (1 if i % 2 else -0.6) * f * 2
            dy = 420 * f * f * (0.3 + 0.15 * i)
            rot = (i + 1) * 0.35 * f * (1 if i % 2 else -1)
        c, sn = math.cos(rot), math.sin(rot)
        corners = [(-120, -42), (120, -42), (120, 42), (-120, 42)]
        pts = [(dx + px * c - py * sn, by + dy + (px * sn + py * c) * u) for px, py in corners]
        v.poly(pts, [(244, 196, 120), (230, 160, 110), (246, 210, 150)][i % 3], INK, 5)
        if u > 0.7:
            v.text(dx, by + dy, f"YEAR {i + 1}", 34, INK)
    v.done()


# ============================================================================= SCENE 1 — HOOK (bedroom, thriller)
BED_X, BED_Y = 430, 1062


def bed_pose(**kw):
    return C.P(**{**dict(x=BED_X, y=BED_Y, scale=HS, facing=0.35, lean=-6, legs=((86, 92), (90, 94)), nightcap=1.0,
                         arms=((-26, -16), C.ik((24, -22), 1)), prop="phone", look=(0.8, 0.3)), **kw})


def b01(T):
    t_send, t_out, t_boom = 0.7, 1.75, 2.25
    keys = [K(0, bed_pose(mouth="smile", mouth_k=0.8, happy_eyes=1.0)),
            K(t_out - 0.05, bed_pose(mouth="smile", mouth_k=0.8, happy_eyes=1.0)),
            K(t_boom, bed_pose(eye_size=1.4, brow_raise=1.0, mouth="O", mouth_k=1.0, look=(0.3, -1), lean=-14), "back"),
            K(T.L(0) + 0.6, bed_pose(arms=(C.ik((-24, -66), -1), C.ik((24, -66), 1)), prop=None, eye_size=1.3, brow_raise=1.0,
                                     mouth="O", mouth_k=0.8, look=(0, -1))),
            K(T.dur, bed_pose(arms=(C.ik((-24, -66), -1), C.ik((24, -66), 1)), prop=None, eye_size=1.2, brow_raise=0.8,
                              mouth="frown", mouth_k=0.6, look=(0.4, -0.6)))]
    cam = [(0, 520, 900, 1.55), (1.0, 520, 900, 1.55), (1.5, 540, 950, 1.05), (t_boom, 540, 940, 1.1), (T.dur, 540, 930, 1.18)]
    cam = shake_cam(cam, t_boom, t_boom + 0.5, amp=12, seed=2)
    return dict(cam=cam, hero=hero(keys, bob=False), t=(t_send, t_out, t_boom),
                sfx=[(0.15, "click", 0.4), (0.35, "click", 0.4), (0.55, "click", 0.4), (t_send, "send", 0.7), (1.05, "whoosh", 0.6),
                     (t_out, "magic", 0.6), (t_boom, "glass", 0.9), (t_boom, "bass_drop", 0.7)])


def b01o(f, cam, t, T, S):
    t_send, t_out, t_boom = S["t"]
    blanket(f, S["hero"], t, cam)
    if t < 1.5:
        u = WD.smooth((t - 1.0) / 0.5) if t > 1.0 else 0.0
        hxs, hys = hand_screen(S["hero"], t, cam)
        X = WD.OUT_W / 2 + (hxs - WD.OUT_W / 2) * u
        Y = WD.OUT_H * 0.45 + (hys - WD.OUT_H * 0.45) * u
        k = (1.05 if not kit.LAND else 0.95) * (1 - u) + 0.05 * u
        phone_chat(f, X, Y, k, t, t_send, alpha=1 - WD.clip01((t - 1.35) / 0.15))
    if t_out <= t < t_boom:
        X, Y, u = escape(S["hero"], t, cam, t_out, t_boom - t_out, hud(cam, 540, 470))
        sphere(f, X, Y, 30 + 130 * u * cam.z / 1.1, t, "birthday")
    X, Y = hud(cam, 540, 470)
    shatter(f, X, Y, 160 * cam.z / 1.1, t, t_boom)
    if t > t_boom:
        WD.draw_label(f, "BOOM!", *hud(cam, 540, 300), t, t_boom, style="yellow", size=int(90 * LS), rot=-8)


beat("b01", "HOOK", "bedroom_night", [N("What if *EVERY* lie you told erased one *memory* from your life?")], b01, over=b01o, music="thriller",
     lead=2.45, notes=dict(action="Phone screen: he texts \"I'm 2 minutes away!\" — zoom out: he's in bed in pajamas and a nightcap. BOOM: a glowing memory sphere (his birthday) shoots out of his head and shatters",
                           camera="Phone close-up, fast zoom-out reveal, shake on the burst", sound="Typing clicks, send, whoosh, magic rise, glass shatter + bass drop"))


def b02(T):
    keys = [K(0, H(C.shocked, nightcap=1.0, look=(0, -1))), K(T.w("one", 1), H(C.hands_on_head, nightcap=1.0, look=(0, -1)), "back"),
            K(T.w("forever"), H(C.sad, nightcap=1.0, look=(0, -0.6)), "back"), K(T.dur, H(C.sad, nightcap=1.0, tilt=-8))]
    return dict(cam=[(0, 540, 900, 1.08), (T.dur, 540, 880, 1.18)], hero=hero(keys),
                sfx=[(T.w("lie"), "stamp", 0.6), (T.w("memory"), "magic", 0.4), (T.w("forever"), "glass", 0.6)])


def b02o(f, cam, t, T, S):
    wl, wm, wf = T.w("lie"), T.w("memory"), T.w("forever")
    v = V(f, cam, 540, 560, 420, 1.0)
    if t > wl:
        kit.pill(v, -230, 0, "1 LIE", 54 * pop(t, wl) + 0.01, RED)
    if t > wm - 0.2:
        v.text(-60, 0, "=", 90 * pop(t, wm - 0.2), WHITE)
    v.done()
    X, Y = cam.S(700, 560)
    if t < wf:
        sphere(f, X, Y, 95 * cam.z * pop(t, wm, 0.4), t, "bike")
    else:
        shatter(f, X, Y, 95 * cam.z, t, wf, seed=5)
    if t > wf + 0.1:
        WD.draw_label(f, "GONE FOREVER", *hud(cam, 540, 380), t, wf + 0.1, style="red", size=int(70 * LS))


beat("b02", "HOOK", "memory_space", [N("One *lie*. One *memory*. Gone *forever*.")], b02, over=b02o, music="thriller",
     notes=dict(action="Dream space: '1 LIE = ' a memory sphere — which shatters on 'forever'", camera="Push-in", sound="Stamp, magic, glass"))


# ============================================================================= SCENE 2 — THE RULES (street, drive)
def b03(T):
    l0e, l1s, l1e = T.E(0), T.L(1), T.E(1)
    t_out, t_boom = l1e + 0.05, l1e + 1.25
    fr = lambda **kw: H(C.stand, x=790, costume="friend", facing=-0.5, arms=((-22, -12), C.ik((-14, 8), -1)), **kw)
    fkeys = [K(0, fr())] + talking(None, T.L(0), l0e, fr) + [K(T.dur, fr(brow_raise=0.4))]
    keys = [K(0, H(C.stand, x=360, facing=0.4, look=(1, 0))),
            K(l1s, H(C.present, x=360, facing=0.4, happy_eyes=1.0, mouth="smile", mouth_k=1.0), "back"),
            K(l1e, H(C.excited, x=360, facing=0.4, happy_eyes=1.0), "back"),
            K(t_out + 0.1, H(C.stand, x=360, facing=0.3, look=(0, -1), brow_raise=0.8, eye_size=1.2)),
            K(t_boom + 0.1, H(C.shocked, x=360, look=(0, -1), lean=-6), "back"),
            K(T.dur, H(C.shocked, x=360, look=(0.2, -0.8)))]
    return dict(cam=[(0, 560, 940, 1.12), (l1s, 480, 920, 1.22), (t_out, 520, 860, 1.12), (T.dur, 540, 880, 1.1)],
                hero=hero(keys), extras=[npc(fkeys)], t=(t_out, t_boom),
                sfx=[(T.L(1) - 0.1, "pop", 0.4), (t_out, "magic", 0.6), (t_boom, "glass", 0.85)])


def b03o(f, cam, t, T, S):
    t_out, t_boom = S["t"]
    fr = S["extras"][0]
    X, Y = hand_screen(fr, t, cam, 0)
    book(f, X, Y - 10 * cam.z, 2.0 * cam.z, rot=-10)
    if T.L(0) < t < T.E(0):
        (hx, hy), _ = head_xy(fr, t, cam)
        WD.sound_arcs(f, IDCAM, hx - 70, hy + 10, t, 180, WD.BLUE, 2, 1.2, 0.4, 0.8)
    to = hud(cam, 560, 520)
    if t_out <= t < t_boom:
        X, Y, u = escape(S["hero"], t, cam, t_out, 0.8, to)
        sphere(f, X, Y, 30 + 120 * u * cam.z, t, "bike")
    shatter(f, *to, 150 * cam.z, t, t_boom, seed=7)
    if t > t_out + 0.6:
        lab(f, "MEMORY: RIDING A BIKE WITH DAD", *hud(cam, 540, 300), t, t_out + 0.6, "light", 40, until=t_boom + 0.4)


beat("b03", "RULES", "street_day", [FRIEND("Did you read my *book*?"), CV("Yeah! Absolutely *loved* it!")], b03, over=b03o,
     music="drive", pad=1.45,
     notes=dict(action="A friend in a cap holds up a book; the stickman beams 'loved it!' — a sphere floats out of his head (riding a bike with Dad) and shatters",
                camera="Two-shot, push to him, tilt up to the sphere", sound="Magic rise, glass shatter"))

LIES = [("\"LOVE YOUR HAIRCUT!\"", "compliments", 300), ("\"MY WIFI DIED...\"", "excuses", 470), ("\"OH YEAH, I KNOW THAT!\"", "pretending", 640)]


def b04(T):
    keys = [K(0, H(C.stand, look=(0, -1)))]
    for i, (_, w, _) in enumerate(LIES):
        tw = T.w(w)
        keys.append(K(tw, H(C.present if i != 1 else C.confused, look=((-1, 0, 1)[i] * 0.8, -1), brow_raise=0.6), "back"))
    keys.append(K(T.dur, H(C.confused, look=(0.2, -1))))
    return dict(cam=[(0, 540, 880, 1.08), (T.dur, 540, 900, 1.14)], hero=hero(keys),
                sfx=[(T.L(0), "stamp", 0.45)] + [(T.w(w), "pop", 0.6) for _, w, _ in LIES] + [(T.w(w) + 0.45, "glass", 0.35) for _, w, _ in LIES])


def b04o(f, cam, t, T, S):
    for i, (txt, w, y) in enumerate(LIES):
        tw = T.w(w)
        X, Y = hud(cam, 540, y)
        WD.draw_label(f, txt, X, Y, t, tw, style="light", size=int(44 * LS), rot=(-4, 3, -2)[i])
        sx = X + (230 if i != 2 else 270) * LS
        if t < tw + 0.45:
            sphere(f, sx, Y, 34 * pop(t, tw + 0.05), t, ("laugh", "bike", "birthday")[i])
        shatter(f, sx, Y, 34, t, tw + 0.45, seed=11 + i)
    if t > T.w("counted"):
        WD.draw_label(f, "EVEN TINY LIES", *hud(cam, 540, 190), t, T.w("counted") - 0.1, style="red", size=int(56 * LS))


beat("b04", "RULES", "memory_space", [N("Even tiny lies *counted*."), N("Fake *compliments*, *excuses*, *pretending* to know things you didn't.")],
     b04, over=b04o, music="drive",
     notes=dict(action="Three little lies pop up as speech labels — each one pops a tiny memory sphere beside it", camera="Slow push", sound="Pops + small glass breaks"))


def b05(T):
    keys = [K(0, H(C.think, look=(0, -1))), K(T.w("stealing"), H(C.hands_on_head, look=(0, -1)), "back"), K(T.dur, H(C.sad, look=(0, -1)))]
    return dict(cam=[(0, 540, 900, 1.1), (T.dur, 540, 880, 1.16)], hero=hero(keys),
                sfx=[(T.w("stealing") + 0.15 + 0.35 * i, "glass", 0.3, -0.5 + 0.5 * i) for i in range(3)])


SPH_ROW = [("birthday", 250), ("laugh", 400), ("bike", 550), ("hug", 700), ("laugh", 850)]


def b05o(f, cam, t, T, S):
    ws = T.w("stealing")
    gone = {1: ws + 0.15, 3: ws + 0.5, 0: ws + 0.85}
    v = V(f, cam, 540, 520, 520, 1.0)
    v.line([(-360, 0), (360, 0)], (200, 170, 255), 6)
    v.done()
    for i, (kind, x) in enumerate(SPH_ROW):
        X, Y = cam.S(x, 520 + 12 * math.sin(t * 2 + i))
        tg = gone.get(i)
        if tg is None or t < tg:
            sphere(f, X, Y, 52 * cam.z * pop(t, 0.05 * i), t, kind)
        else:
            shatter(f, X, Y, 52 * cam.z, t, tg, seed=20 + i)
    lab(f, "HIS PAST", *hud(cam, 540, 380), t, 0.1, "light", 46)


beat("b05", "RULES", "memory_space", [N("Every lie was *stealing* a random piece of his past.")], b05, over=b05o, music="drive",
     notes=dict(action="His past as a row of glowing memory spheres — random ones burst and vanish", camera="Push-in", sound="Three glass breaks panned across"))


# ============================================================================= SCENE 3 — WORSE (thriller)
def b06(T):
    l1e = T.E(1)
    t_out, t_boom = l1e + 0.05, l1e + 1.15
    fr = lambda **kw: H(C.stand, x=790, costume="friend", facing=-0.5, brow_angle=-0.4, brow_raise=0.6, **kw)
    fkeys = [K(0, fr())] + talking(None, T.L(0), T.E(0), fr) + [K(T.dur, fr())]
    grin = dict(mouth="grimace", mouth_k=1.0, eyes=1.0, eye_size=1.2)
    keys = [K(0, H(C.sad, x=360, facing=0.4, look=(1, 0.3))),
            K(T.L(1), H(C.confident, x=360, facing=0.4, **grin), "back"),
            K(l1e, H(C.confident, x=360, facing=0.4, tilt=6, **grin)),
            K(t_boom + 0.1, H(C.sad, x=360, facing=0.3, look=(0, -1)), "back"), K(T.dur, H(C.sad, x=360, look=(0, -1)))]
    return dict(cam=[(0, 560, 940, 1.12), (T.L(1), 420, 900, 1.3), (t_out, 520, 860, 1.12), (T.dur, 540, 880, 1.1)],
                hero=hero(keys), extras=[npc(fkeys)], t=(t_out, t_boom),
                sfx=[(t_out, "magic", 0.5), (t_boom, "glass", 0.85)])


def b06o(f, cam, t, T, S):
    t_out, t_boom = S["t"]
    if T.L(1) < t < t_out:
        (hx, hy), _ = head_xy(S["hero"], t, cam)
        v = VS(f, hx + 60 * cam.z, hy - 40 * cam.z, 30, cam.z)
        v.poly([(0, -14), (8, 2), (0, 9), (-8, 2)], (120, 196, 255), INK, 2.5)
        v.done()
    to = hud(cam, 560, 520)
    if t_out <= t < t_boom:
        X, Y, u = escape(S["hero"], t, cam, t_out, 0.75, to)
        sphere(f, X, Y, 30 + 120 * u * cam.z, t, "laugh")
    shatter(f, *to, 150 * cam.z, t, t_boom, seed=9)
    if t > t_out + 0.5:
        lab(f, "MEMORY: LAUGHING WITH HIS BEST FRIEND", *hud(cam, 540, 300), t, t_out + 0.5, "light", 36, until=t_boom + 0.4)


beat("b06", "WORSE", "street_day", [FRIEND("Are you *okay*?"), CV("I'm perfectly *fine*!")], b06, over=b06o, music="thriller", pad=1.35,
     notes=dict(action="Friend looks worried; he forces a huge fake grin, sweating — the 'laughing with his best friend' sphere escapes and shatters",
                camera="Punch-in on the fake grin", sound="Magic rise, glass"))


def b07(T):
    l0e = T.E(0)
    p_sit = lambda **kw: C.P(**{**dict(x=BED_X, y=BED_Y, scale=HS, facing=0.35, lean=2, legs=((86, 92), (90, 94)),
                                       arms=(C.ik((10, -24), -1), C.ik((28, -24), 1)), look=(0.6, 0.2)), **kw})
    keys = [K(0, p_sit()), K(T.w("who's") - 0.1, p_sit(brow_tilt=1.0, eye_size=1.2, tilt=10), "back"),
            K(l0e + 0.3, p_sit(eye_size=1.3, brow_raise=0.9, tilt=12, mouth="O", mouth_k=0.5)),
            K(T.dur, p_sit(look=(0, 1), brow_angle=-1, mouth="frown", mouth_k=0.6, tilt=-4))]
    return dict(cam=[(0, 560, 920, 1.25), (T.dur, 560, 940, 1.15)], hero=hero(keys),
                sfx=[(0.0, "page", 0.7), (T.w("who's"), "wahwah", 0.25), (T.w("realizing"), "heartbeat", 0.6)])


def b07o(f, cam, t, T, S):
    blanket(f, S["hero"], t, cam)
    X, Y = hud(cam, 790, 600)
    photo(f, X, Y, 330 * LS * (1.15 if kit.LAND else 1), t, 0.0, rot=-6)
    if t > T.w("who's"):
        WD.mark(f, "?", X + 120 * LS, Y - 170 * LS, t, T.w("who's"), size=int(60 * LS))


beat("b07", "WORSE", "bedroom_night", [CV("Wait... who's *that*?"), N("He was losing memories without even *realizing* it.")], b07, over=b07o,
     music="thriller", notes=dict(action="Night. He studies an old photo: him laughing with... a faded blank figure. He can't remember his best friend",
                                  camera="Close on the photo, ease out", sound="Page, sad trombone hint, heartbeat"))


def b08(T):
    keys = [K(0, H(C.think, look=(0, -1))), K(T.w("load"), H(C.point_right, look=(0.6, -1), arms=((-22, -12), (150, 160))), "back"),
            K(T.dur, H(C.think, look=(0.3, -1)))]
    return dict(cam=[(0, 540, 880, 1.12), (T.dur, 540, 880, 1.06)], hero=hero(keys),
                sfx=[(0.0, "whoosh", 0.5), (T.w("cognitive"), "impact", 0.5), (T.w("load"), "stamp", 0.6)])


def b08o(f, cam, t, T, S):
    wc = T.w("cognitive")
    kit.brain(f, cam, 540, 600, 1.6 * pop(t, 0.05), t, look=(0, 0.3), sweat=0.0)
    lab(f, "REAL SCIENCE", *hud(cam, 540, 240), t, 0.15, "yellow", 46)
    lab(f, "COGNITIVE LOAD", *hud(cam, 540, 360), t, wc, "orange", 70)


beat("b08", "SCIENCE", "memory_space", [N("And there's a real psychological connection:"), N("lying increases *cognitive load*.")], b08, over=b08o,
     music="thriller", notes=dict(action="Brain pops up; 'COGNITIVE LOAD' stamps in", camera="Gentle pull-back", sound="Whoosh, impact, stamp"))

TASKS = [("BUILD A FALSE STORY", "construct"), ("REMEMBER WHAT YOU SAID", "remember"), ("AVOID CONTRADICTIONS", "contradictions")]


def b09(T):
    keys = [K(0, H(C.think, x=540, s=1.7, look=(0, -1)))]
    for i, (_, w) in enumerate(TASKS):
        keys.append(K(T.w(w), H(C.hands_on_head if i == 2 else C.shocked, x=540, s=1.7, look=(0, -1), lean=-3 * i), "back"))
    keys.append(K(T.dur, H(C.cringe, x=540, s=1.7)))
    return dict(cam=[(0, 540, 860, 1.1), (T.dur, 540, 870, 1.18)], hero=hero(keys),
                sfx=[(T.w(w), "stamp", 0.6) for _, w in TASKS] + [(T.w("contradictions") + 0.3, "alarm", 0.4)])


def b09o(f, cam, t, T, S):
    ws = [T.w(w) for _, w in TASKS]
    n = sum(1 for w in ws if t > w)
    squash = 1 - 0.08 * n
    kit.brain(f, cam, 540, 660 + 20 * n, 1.6 * squash, t, look=(0, -0.6), sweat=1.0 if n >= 2 else 0.0, wobble=1.0 if n == 3 else 0.0)
    for i, ((txt, _), tw) in enumerate(zip(TASKS, ws)):
        drop = WD.back((t - tw) / 0.35) if t > tw else 0
        if drop > 0:
            X, Y = (WD.OUT_W * 0.22, 640 - i * 150) if kit.LAND else hud(cam, 540, 530 - i * 95)
            WD.draw_label(f, txt, X, Y - 300 * (1 - drop), t, tw, style=("blue", "orange", "red")[i], size=int(44 * LS))
    X, Y = (WD.OUT_W * 0.78, 330) if kit.LAND else hud(cam, 540, 225)
    lvl = 0.15 + 0.28 * n
    load_meter(f, cam, *kit.world_of(cam, X, Y), 1.35 / cam.z, lvl)


beat("b09", "SCIENCE", "memory_space",
     [N("Your brain has to *construct* a false story, *remember* what you said, and avoid *contradictions*.")], b09, over=b09o, music="thriller",
     notes=dict(action="Three heavy blocks — BUILD A FALSE STORY, REMEMBER WHAT YOU SAID, AVOID CONTRADICTIONS — drop onto the brain one by one; it squashes and sweats; BRAIN LOAD meter hits red",
                camera="Slow push-in", sound="Three stamps, alarm"))


def b10(T):
    keys = [K(0, H(C.cringe, look=(0, -1))), K(T.w("every") - 0.1, H(C.sad, lean=8, look=(0, 1)), "back"),
            K(T.dur, H(C.sad, lean=12, yoff=-6, look=(0, 1)))]
    return dict(cam=[(0, 540, 900, 1.1), (T.dur, 540, 900, 1.2)], hero=hero(keys),
                sfx=[(T.w("every"), "ticks", 0.6), (T.w("day"), "heartbeat", 0.6)])


def b10o(f, cam, t, T, S):
    X, Y = hud(cam, 540, 520)
    PR.calendar(f, X, Y, t, T.w("every") - 0.2, 1, 365)


beat("b10", "SCIENCE", "memory_space", [N("Imagine doing that *every single day*.")], b10, over=b10o, music="thriller",
     notes=dict(action="A day counter flips 1 → 365 while he slumps, exhausted", camera="Push-in", sound="Ticking, heartbeat"))


# ============================================================================= SCENE 4 — THE BIGGEST STAKE (living room, stakes)
def mom_pose(**kw):
    return H(C.cross_arms, x=780, costume="mom", facing=-0.5, brow_angle=0.8, mouth="flat", mouth_k=0.6, **kw)


def b11(T):
    walk_end = 0.9
    mk = [K(0, mom_pose())] + talking(None, T.L(0), T.E(0), lambda **kw: mom_pose(**kw))
    mk += [K(T.w("vase") + 0.05, H(C.point_right, x=780, costume="mom", facing=0.4, look=(1, 0.8), brow_angle=0.8, arms=((-22, -12), (60, 50))), "back"),
           K(T.dur, H(C.point_right, x=780, costume="mom", facing=0.0, look=(-1, 0), brow_angle=0.8, arms=((-22, -12), (60, 50))))]
    keys = [K(0, H(C.stand, x=110, facing=0.75)), K(walk_end, H(C.stand, x=400, facing=0.5, look=(1, 0))),
            K(walk_end + 0.3, H(C.wave, x=400, facing=0.5, k=0.0)),
            K(T.L(0), H(C.stand, x=400, facing=0.5, look=(1, 0), eye_size=1.1)),
            K(T.w("vase") + 0.1, H(C.shocked, x=400, facing=0.5, look=(1, 0.6), lean=-6), "back"),
            K(T.dur, H(C.cringe, x=400, facing=0.4))]
    return dict(cam=[(0, 380, 940, 1.1), (walk_end, 560, 920, 1.12), (T.dur, 600, 900, 1.2)],
                hero=hero(keys, walks=[(0.0, walk_end, 110, 400)], bob=False), extras=[npc(mk, seed=9)],
                sfx=[(0.0, "click", 0.5), (T.E(0) + 0.08, "impact", 0.5), (T.E(0) + 0.12, "glass", 0.25)])


beat("b11", "STAKE", "living_room", [MOM("Did you break my favorite *vase*?")], b11, music="stakes", lead=1.0,
     notes=dict(action="He walks in through the front door, waves... Mom, arms crossed, points at the shattered vase on the floor",
                camera="Follow him in, settle on the two of them", sound="Door click, footsteps, impact"))


def gold_center(cam):
    return hud(cam, 540, 470)


def b12(T):
    mk = [K(0, H(C.cross_arms, x=780, costume="mom", facing=-0.5, brow_angle=0.6, mouth="flat", mouth_k=0.5)),
          K(T.dur, H(C.cross_arms, x=780, costume="mom", facing=-0.5, brow_angle=0.6, tilt=-6, mouth="flat", mouth_k=0.5))]
    keys = [K(0, H(C.cringe, x=400, facing=0.4)), K(0.5, H(C.shocked, x=400, look=(0.2, -1), eye_size=1.3), "back"),
            K(T.w("understood"), H(C.stand, x=400, look=(0.2, -1), eye_size=1.2, brow_raise=0.8)),
            K(T.dur, H(C.stand, x=400, look=(0.2, -1), eye_size=1.1, brow_angle=-0.8, mouth="frown", mouth_k=0.4))]
    return dict(cam=[(0, 600, 900, 1.15), (0.6, 520, 820, 1.08), (T.dur, 520, 800, 1.14)], hero=hero(keys), extras=[npc(mk, seed=9)],
                sfx=[(0.3, "magic", 0.9), (0.35, "riser", 0.35), (T.w("precious"), "heartbeat", 0.8)])


def b12o(f, cam, t, T, S):
    X, Y = gold_center(cam)
    R = 210 * cam.z * pop(t, 0.3, 0.6) * (1 + 0.02 * math.sin(t * 4))
    sphere(f, X, Y, R, t, "hug", gold=True)
    if t > T.w("precious"):
        lab(f, "HIS MOST PRECIOUS MEMORY", *hud(cam, 540, 170), t, T.w("precious"), "yellow", 44)


beat("b12", "STAKE", "living_room", [N("Suddenly, he *understood*."), N("Another lie could erase his most *precious* memory.")], b12, over=b12o,
     music="stakes", notes=dict(action="A massive GOLDEN sphere rises above him: Mom hugging him as a little kid", camera="Tilt up to the sphere",
                                sound="Magic shimmer, riser, heartbeat"))


def b13(T):
    keys = [K(0, H(C.stand, x=400, facing=0.4, look=(1, 0))), K(T.L(0), H(C.stand, x=400, facing=0.4, look=(1, 0), brow_angle=-0.4)),
            K(T.E(0) + 0.2, H(C.stand, x=400, facing=0.4, look=(0, -1), eye_size=1.3, brow_raise=1.0, mouth="O", mouth_k=0.8), "back"),
            K(T.dur, H(C.cringe, x=400, facing=0.3))]
    cam = [(0, 520, 820, 1.14), (T.dur, 520, 800, 1.3)]
    cam = shake_cam(cam, T.E(0), T.dur, amp=6, seed=4)
    S = dict(cam=cam, hero=hero(keys), extras=[npc([K(0, H(C.cross_arms, x=780, costume="mom", facing=-0.5, brow_raise=0.5))], seed=9)],
             sfx=[(T.L(0) + 0.3, "crack", 0.8), (T.E(0) + 0.1, "crack", 0.9), (T.E(0) + 0.5, "crack", 1.0), (T.E(0), "heartbeat", 0.9)])
    return S


def b13o(f, cam, t, T, S):
    X, Y = gold_center(cam)
    crack = WD.clip01((t - T.L(0) - 0.2) / (T.dur - T.L(0)))
    jit = 4 * math.sin(t * 50) * crack
    sphere(f, X + jit, Y, 210 * cam.z, t, "hug", gold=True, crack=crack, seed=8)
    kit.red_vignette(f, 0.5 * crack)


beat("b13", "STAKE", "living_room", [CV("No, I...")], b13, over=b13o, music="stakes", pad=1.3,
     notes=dict(action="He opens his mouth: 'No, I...' — the golden sphere starts CRACKING, shaking; red pulse", camera="Creeping push-in with shake",
                sound="Cracks building, heartbeat"))


# ============================================================================= SCENE 5 — THE TWIST
def b14(T):
    MUSIC_DROPS.append((T.b.start + T.L(0) - 0.15, T.b.start + T.E(0) + 0.1))
    mk = [K(0, H(C.cross_arms, x=780, costume="mom", facing=-0.5, brow_raise=0.5))]
    mk += talking(None, T.L(1), T.E(1), lambda **kw: H(C.stand, x=780, costume="mom", facing=-0.5, happy_eyes=1.0, mouth="smile", mouth_k=1.0, **kw))
    mk += [K(T.L(1) - 0.3, H(C.stand, x=780, costume="mom", facing=-0.5, mouth="smile", mouth_k=0.8)),
           K(T.dur, H(C.stand, x=780, costume="mom", facing=-0.5, happy_eyes=1.0, mouth="smile", mouth_k=1.0))]
    keys = [K(0, H(C.cringe, x=400, facing=0.4)), K(0.35, H(C.stand, x=400, facing=0.5, look=(1, 0.2), brow_angle=-0.6), "back"),
            K(T.L(0), H(C.point_self, x=400, facing=0.5, look=(1, 0), brow_angle=-0.5)),
            K(T.E(0), H(C.sad, x=400, facing=0.5, look=(1, 0.3))),
            K(T.E(1), H(C.stand, x=400, facing=0.5, happy_eyes=1.0, mouth="smile", mouth_k=0.8), "back"),
            K(T.dur, H(C.stand, x=400, facing=0.5, happy_eyes=1.0, mouth="smile", mouth_k=1.0))]
    return dict(cam=[(0, 520, 820, 1.2), (T.L(0), 520, 900, 1.15), (T.L(1), 640, 920, 1.12), (T.dur, 580, 860, 1.1)],
                hero=hero(keys), extras=[npc(mk, seed=9)],
                sfx=[(T.E(0) + 0.05, "chime", 0.7), (T.E(1) + 0.1, "sparkle", 0.6), (T.E(1) + 0.3, "magic", 0.5)])


def b14o(f, cam, t, T, S):
    X, Y = gold_center(cam)
    heal = WD.clip01((t - T.E(0)) / 0.8)
    back = WD.smooth((t - T.E(1) - 0.2) / 0.7) if t > T.E(1) + 0.2 else 0.0
    (hx, hy), _ = head_xy(S["hero"], t, cam)
    sphere(f, X + (hx - X) * back, Y + (hy - Y) * back, 210 * cam.z * (1 - 0.85 * back), t, "hug", gold=True,
           crack=1.0 - heal, seed=8, alpha=1 - WD.clip01((back - 0.85) / 0.15))
    if back > 0.95:
        PR.burst(f, hx, hy, t, T.E(1) + 0.9, (255, 220, 120))
    if t > T.E(1):
        _, (wx, wy) = head_xy(S["extras"][0], t, cam)
        kit.hearts(f, cam, wx, wy - 30, t, T.E(1), every=0.35, n=6)


beat("b14", "TWIST", "living_room", [CV("Yes, Mom. I broke it. I'm *sorry*."), MOM("It's okay. Just be *careful*.")], b14, over=b14o,
     music="emotional", pad=1.0,
     notes=dict(action="He stops, breathes — tells the truth. The cracks heal; Mom smiles; the golden sphere floats back into his head",
                camera="Ease to a warm two-shot", sound="Music drops out under the confession; chime, sparkle"))


def b15(T):
    hug_h = H(C.stand, x=560, facing=0.6, happy_eyes=1.0, mouth="smile", mouth_k=1.0, arms=(C.ik((30, 10), 1), C.ik((40, 16), 1)), lean=6)
    hug_m = H(C.stand, x=700, costume="mom", facing=-0.6, happy_eyes=1.0, mouth="smile", mouth_k=1.0,
              arms=(C.ik((-40, 16), -1), C.ik((-30, 10), -1)), lean=-6)
    keys = [K(0, H(C.stand, x=400, facing=0.6, happy_eyes=1.0)), K(0.5, hug_h), K(T.dur, hug_h)]
    mk = [K(0, H(C.stand, x=780, costume="mom", facing=-0.6, happy_eyes=1.0, mouth="smile", mouth_k=1.0)), K(0.5, hug_m), K(T.dur, hug_m)]
    return dict(cam=[(0, 600, 900, 1.15), (T.dur, 630, 880, 1.3)], hero=hero(keys, walks=[(0.0, 0.5, 400, 560)], bob=False),
                extras=[npc(mk, walks=[(0.0, 0.5, 780, 700)], seed=9)], sfx=[(T.w("truth"), "chime", 0.6)])


def b15o(f, cam, t, T, S):
    _, (wx, wy) = head_xy(S["hero"], t, cam)
    kit.hearts(f, cam, wx + 60, wy - 30, t, 0.4, every=0.3, n=8)
    lab(f, "TRUTH", *hud(cam, 540, 300), t, T.w("truth"), "green", 70)


beat("b15", "TWIST", "living_room", [N("He finally chose the *truth*.")], b15, over=b15o, music="emotional",
     notes=dict(action="They hug; hearts; 'TRUTH'", camera="Slow push-in", sound="Chime"))


def b16(T):
    keys = [K(0, H(C.stand, look=(0, -1))), K(T.w("twist"), H(C.point_self, brow_raise=0.8), "back"),
            K(T.L(1), H(C.present, brow_raise=0.4)), K(T.dur, H(C.present, tilt=6))]
    return dict(cam=[(0, 540, 880, 1.2), (T.dur, 540, 900, 1.1)], hero=hero(keys),
                sfx=[(0.0, "scratch", 0.6), (T.w("twist"), "bass_drop", 0.6), (T.w("don't"), "ding", 0.6)])


def b16o(f, cam, t, T, S):
    lab(f, "THE REAL TWIST", *hud(cam, 540, 230), t, T.w("twist") - 0.1, "yellow", 60)
    X, Y = hud(cam, 540, 500)
    if t > T.L(1):
        sphere(f, X, Y, 120 * cam.z * pop(t, T.L(1), 0.4), t, "hug", gold=True)
        WD.mark(f, "check", X + 130 * cam.z, Y - 100 * cam.z, t, T.w("memories") + 0.1, size=int(46 * LS))


beat("b16", "LESSON", "lesson", [N("But here's the real *twist*:"), N("Lies *don't* erase memories in real life.")], b16, over=b16o, music="drive",
     notes=dict(action="Record scratch to a dark stage: 'THE REAL TWIST'. A memory sphere stays safe — check mark", camera="Ease out",
                sound="Scratch, bass drop, ding"))


def b17(T):
    wd, wt = T.w("destroy"), T.w("trust")
    keys = [K(0, H(C.present, look=(0, -1))), K(wd, H(C.shocked, look=(0, -1)), "back"), K(wt + 0.1, H(C.hands_on_head, look=(0, -1)), "back"),
            K(T.dur, H(C.sad, look=(0, -1)))]
    return dict(cam=[(0, 540, 880, 1.1), (T.dur, 540, 860, 1.2)], hero=hero(keys),
                sfx=[(wd, "crack", 0.8), (wt, "crack", 1.0), (wt + 0.05, "impact", 0.5)])


def b17o(f, cam, t, T, S):
    wd, wt = T.w("destroy"), T.w("trust")
    crack = 0.35 * WD.clip01((t - wd) / 0.3) + 0.65 * WD.clip01((t - wt) / 0.3)
    trust_heart(f, cam, 540 + 3 * math.sin(t * 40) * (crack > 0.5), 580, 1.05 * pop(t, 0.05, 0.4), t, crack)


beat("b17", "LESSON", "lesson", [N("They can *destroy* something just as valuable:"), N("*trust*.")], b17, over=b17o, music="drive", gap=0.3,
     notes=dict(action="A glass heart labelled TRUST cracks on 'destroy' and splits on 'trust'", camera="Push-in", sound="Cracks, impact"))


def b18(T):
    keys = [K(0, H(C.cringe)), K(T.w("save"), H(C.stand, happy_eyes=1.0, mouth="smile", mouth_k=0.7, arms=(C.ik((-14, -50), -1), (22, 12))), "back"),
            K(T.dur, H(C.stand, happy_eyes=1.0, mouth="smile", mouth_k=0.6, tilt=6))]
    return dict(cam=[(0, 540, 880, 1.15), (T.dur, 540, 880, 1.08)], hero=hero(keys), sfx=[(T.w("today"), "ding", 0.5)])


def b18o(f, cam, t, T, S):
    lab(f, "SAVED FACE... TODAY", *hud(cam, 540, 380), t, T.w("embarrassment"), "light", 54)
    WD.mark(f, "check", *hud(cam, 540, 540), t, T.w("today"), size=int(60 * LS))


beat("b18", "LESSON", "lesson", [N("Because one lie might save you from *embarrassment* today...")], b18, over=b18o, music="drive",
     notes=dict(action="He wipes his brow, relieved: 'SAVED FACE... TODAY' with a check", camera="Ease out", sound="Ding"))


def b19(T):
    wr, wc = T.w("relationships"), T.w("cost")
    keys = [K(0, H(C.stand, x=240, s=1.7, facing=0.5, look=(1, -0.5))),
            K(wc + 0.2, H(C.shocked, x=240, s=1.7, facing=0.5, look=(1, -0.6), lean=-8), "back"),
            K(T.dur, H(C.hands_on_head, x=240, s=1.7, facing=0.4))]
    mk = [K(0, H(C.stand, x=860, s=1.7, costume="mom", facing=-0.5, look=(-1, -0.5))),
          K(wc + 0.3, H(C.sad, x=860, s=1.7, costume="mom", facing=-0.5)), K(T.dur, H(C.sad, x=860, s=1.7, costume="mom", facing=-0.5))]
    cam = [(0, 540, 860, 1.1), (T.dur, 540, 880, 1.06)]
    cam = shake_cam(cam, T.w("years") + 0.15, T.w("years") + 0.7, amp=8, seed=6)
    return dict(cam=cam, hero=hero(keys), extras=[npc(mk, seed=9)],
                sfx=[(wr - 0.1 + 0.18 * i, "pop", 0.4) for i in range(6)] + [(T.w("years") + 0.1, "impact", 0.8), (T.w("years") + 0.2, "glass", 0.4)])


def b19o(f, cam, t, T, S):
    tower(f, cam, 550, HY, 1.0, t, T.w("repeated") - 0.6, T.w("years") + 0.1)


beat("b19", "LESSON", "lesson", [N("But *repeated* lies can cost you *relationships* built over *years*.")], b19, over=b19o, music="drive",
     notes=dict(action="Between him and Mom, a tower of blocks builds up: YEAR 1 … YEAR 6 — then it collapses on 'years'",
                camera="Wide, shake on the collapse", sound="Pops as blocks stack, impact as it falls"))


def b20(T):
    keys = [K(0, H(C.stand, look=(0, -1))), K(T.w("favorite"), H(C.stand, look=(0, -1), happy_eyes=1.0, mouth="smile", mouth_k=0.6)),
            K(T.w("lie"), H(C.think, look=(0.6, -0.6), brow_raise=0.6), "back"), K(T.dur, H(C.think, look=(0.6, -0.6), tilt=-8))]
    return dict(cam=[(0, 540, 860, 1.05), (T.dur, 540, 840, 1.15)], hero=hero(keys),
                sfx=[(0.1, "magic", 0.6), (T.w("lie"), "stamp", 0.5)])


def b20o(f, cam, t, T, S):
    X, Y = hud(cam, 540, 480)
    sphere(f, X, Y, 170 * cam.z * pop(t, 0.05, 0.5) * (1 + 0.02 * math.sin(t * 3)), t, "hug", gold=True)
    lab(f, "WOULD YOU RISK IT?", *hud(cam, 540, 220), t, T.w("lie"), "red", 64)


beat("b20", "LESSON", "lesson", [N("Would you risk your *favorite memory* for one little *lie*?")], b20, over=b20o, music="drive", pad=0.7,
     notes=dict(action="The golden sphere glows over him; 'WOULD YOU RISK IT?'", camera="Slow push-in", sound="Magic shimmer, stamp"))
