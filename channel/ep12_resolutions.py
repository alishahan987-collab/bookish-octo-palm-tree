"""
Episode 12 - Why Your New Year's Resolution Fails  (~1:55)
Look: 'New Year, real January' (envs12): festive gold-and-midnight countdown vs cold slate January, ending on a sunrise
track. Calendar-page wipes mark each new section. Nine sets, 36 shots, every shot a different action/composition.
The stickman is ACTIVE (motion.Actor): countdown jump, sprint into the gym, pant, trudge through snow, shiver,
slip on ice and sit, crouch to tie his shoes, jog, fist-pump, run the track past the quitters.
Music: nye_party -> newme_pop -> winter_keys -> twist_boom -> training -> anthem (all new). Fenrir, no captions.
"""
import math
import numpy as np
from PIL import Image
import character as C
import world as WD
import sound as SND
import envs12  # noqa: F401
import kit
from kit import V, pop
import ep06_spotlight as E6
from engine import Beat, N
from motion import Actor, follow_cam, punch

TITLE = "Why Your New Year's Resolution Fails"
HOOKS = ["Your New Year's resolution has an expiry date.",
         "Most people quit their resolution on the same day. Here's the date.",
         "Your brain is already planning to quit your resolution."]
HOOK_CHOICE = "1 - a concrete date (Jan 12) makes it specific, urgent and shareable before New Year."
SOURCES = [
    "Strava activity-data analyses ('Quitter's Day'): 2018 analysis of 31.5M January activities; current Strava x Runna framing names the second Tuesday of January, 12 Jan 2027",
    "Dai, Milkman & Riis (2014). The fresh start effect: temporal landmarks motivate aspirational behavior. Management Science 60(10), 2563-2582",
    "Lally, van Jaarsveld, Potts & Wardle (2010). How are habits formed: modelling habit formation in the real world. European Journal of Social Psychology 40(6), 998-1009 (median 66 days, range 18-254)",
    "Polivy & Herman (1985), dieting and binging; 'what-the-hell effect' term from Cochran & Tesser (1996)",
    "Oscarsson, Carlbring, Andersson & Rozental (2020). A large-scale experiment on New Year's resolutions. PLOS ONE 15(12): e0234097 (n = 1,066; approach 58.9% vs avoidance 47.1%)",
    "Norcross, Mrykalo & Blagys (2002). Auld lang syne: success predictors, change processes, and self-reported outcomes of New Year's resolvers and nonresolvers. Journal of Clinical Psychology 58(4), 397-405 (46% vs 4% at six months)",
    "Milne, Orbell & Sheeran (2002). Combining motivational and volitional interventions to promote exercise participation. British Journal of Health Psychology 7(2), 163-184 (widely reported: ~35-38% vs 91% with an if-then plan); Gollwitzer & Sheeran (2006) meta-analysis",
]
YT_TITLE = "Why Your New Year's Resolution Will Fail by January 12"
YT_DESCRIPTION = """Your New Year's resolution has an expiry date. Fitness app Strava even named it: Quitter's Day. In 2027, it lands on January 12th.

Why your brain quits so fast:
1. Motivation is a mood, not a plan. The "fresh start effect" gives you a burst after January 1... then it fades.
2. Too big, too fast. In one study a new habit took about 66 days to feel automatic, not 21.
3. The what-the-hell effect: miss one day and your brain says "it's ruined anyway".
4. "Don't" goals. In a study of 1,066 people, goals about DOING something beat goals about avoiding something.

The twist: resolutions DO work. People who made one were about ten times more likely to succeed six months later than people who just wanted to change. The goal isn't broken. The plan is.

The fixes: use an if-then plan, turn every "don't" into a "do", make it tiny, and never miss twice.

So when Quitter's Day comes... let everyone else quit.

Sources: Dai, Milkman & Riis (2014); Lally et al. (2010); Oscarsson et al. (2020); Norcross et al. (2002); Milne, Orbell & Sheeran (2002); Strava Quitter's Day data.

Lowkey Explained."""
HASHTAGS = ["#newyearsresolution", "#newyear2027", "#psychology", "#habits", "#motivation", "#selfimprovement", "#animation", "#lowkeyexplained"]

LEAD, GAP, TARGET = 0.08, 0.16, None
FADE_IN, FADE_OUT = 0.05, 0.8
LUFS = -14.0
CAPTIONS = False
SND.VOICES["N"] = ("am_fenrir", 1.08)
SND.MUSIC_GAIN = 0.17
SND.PREROLL = 0.06
MUSIC_DROPS = []

HX, HY, HS = 540, 1300, 2.0
INK, WHITE = kit.INK, kit.WHITE
GOLD, RED, GRN, BLUE, SLATE, CREAM, ORANGE = (255, 196, 60), (226, 58, 64), (46, 176, 110), (70, 130, 230), (96, 108, 128), (255, 251, 240), (244, 126, 36)
BEATS = []
R = E6.R
ST = C.stand
FAR = dict(y=1070, s=1.05)
MID = dict(y=1180, s=1.5)


def mk(fn, x=HX, s=HS, y=HY, **kw):
    return fn(x=x, y=y, scale=s, **kw)


def H(w, fn, **kw):
    return (w, fn, kw)


# ----------------------------------------------------------------------------- screen-space effects
def snow(f, t, amt=1.0, seed=1):
    W_, H_ = f.size
    rng = np.random.default_rng(seed)
    n = int(90 * amt * W_ / 1080)
    xs, ys, sp, r = rng.uniform(0, W_, n), rng.uniform(0, H_, n), rng.uniform(60, 160, n), rng.uniform(2, 6, n)
    lay = Image.new("RGBA", f.size, (0, 0, 0, 0))
    from PIL import ImageDraw
    d = ImageDraw.Draw(lay)
    for i in range(n):
        y = (ys[i] + sp[i] * t) % H_
        x = (xs[i] + 30 * math.sin(t * 1.3 + i)) % W_
        d.ellipse([x - r[i], y - r[i], x + r[i], y + r[i]], fill=(255, 255, 255, 200))
    f.alpha_composite(lay)


def confetti(f, t, t0, seed=2):
    if t < t0:
        return
    W_, H_ = f.size
    rng = np.random.default_rng(seed)
    from PIL import ImageDraw
    lay = Image.new("RGBA", f.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    cols = [(255, 196, 60), (255, 90, 120), (90, 200, 255), (120, 230, 140), (255, 255, 255)]
    tt = t - t0
    for i in range(int(110 * W_ / 1080)):
        x0, vy, ph = rng.uniform(0, W_), rng.uniform(220, 420), rng.uniform(0, 6)
        y = -40 + vy * tt - rng.uniform(0, 600)
        if y < -40 or y > H_ + 40:
            continue
        x = x0 + 40 * math.sin(tt * 3 + ph)
        w = 14 * abs(math.cos(tt * 6 + ph)) + 3
        d.rectangle([x - w / 2, y - 7, x + w / 2, y + 7], fill=cols[i % 5] + (235,))
    f.alpha_composite(lay)


def pagewipe(f, t, label="JAN", d=0.32):
    """Calendar page tearing upward off the frame (section transition)."""
    if t >= d:
        return
    from PIL import ImageDraw
    W_, H_ = f.size
    u = WD.smooth(t / d)
    off = -H_ * u
    rot_lift = int(80 * u)
    lay = Image.new("RGBA", f.size, (0, 0, 0, 0))
    dd = ImageDraw.Draw(lay)
    dd.rectangle([0, off, W_, off + H_ + rot_lift], fill=CREAM + (255,))
    dd.rectangle([0, off, W_, off + H_ * 0.22], fill=RED + (255,))
    fnt = WD.font(WD.FONT_XB, int(H_ * 0.09))
    dd.text((W_ / 2, off + H_ * 0.11), label, font=fnt, fill=(255, 255, 255, 255), anchor="mm")
    fnt2 = WD.font(WD.FONT_XB, int(H_ * 0.28))
    dd.text((W_ / 2, off + H_ * 0.6), "2027", font=fnt2, fill=(60, 50, 50, 255), anchor="mm")
    f.alpha_composite(lay)


# ----------------------------------------------------------------------------- props (vector, local units)
def chapter(v, n, title, col):
    v.rr(-300, -200, 300, 200, 18, CREAM, INK, 6)
    v.rr(-300, -200, 300, -80, 18, col, None)
    v.rr(-300, -110, 300, -80, 0, col, None)
    for k in range(5):
        x = -220 + 110 * k
        v.ell(x, -200, 12, 22, None, (60, 60, 70), 5)
    v.text(0, -140, f"REASON {n}" if isinstance(n, int) else n, 44, WHITE)
    v.text(0, 10, title[0], 56, INK)
    if len(title) > 1:
        v.text(0, 90, title[1], 56, col)


def sticker(v, text, col, size=46, fg=WHITE):
    w = WD.font(WD.FONT_XB, 100).getlength(text) / 100 * size / 2 + 40
    v.rr(-w, -size * 0.95, w, size * 0.95, size * 0.45, col, INK, 5)
    v.text(0, 2, text, size, fg)


def countdown(v, tl, seq):
    i = min(len(seq) - 1, int(tl / 0.55))
    txt = seq[i]
    k = 1 + 0.25 * max(0, 1 - (tl - i * 0.55) / 0.2)
    v.text(0, 0, txt, int(230 * k) if len(txt) < 3 else int(170 * k), GOLD, stroke=10, sf=INK)


def fireworks(v, tl, bursts):
    for (dt, x, y, col, r) in bursts:
        a = tl - dt
        if a < 0 or a > 1.6:
            continue
        rad = r * (1 - math.exp(-a * 4))
        fade = max(0.0, 1 - a / 1.6)
        c = tuple(int(255 - (255 - q) * fade) if False else q for q in col)
        for k in range(18):
            ang = 2 * math.pi * k / 18
            px, py = x + rad * math.cos(ang), y + rad * math.sin(ang) + 40 * a * a
            s = 7 * fade + 1
            v.ell(px, py, s, s, c, None)
            v.line([(x + rad * 0.7 * math.cos(ang), y + rad * 0.7 * math.sin(ang) + 30 * a * a), (px, py)], c, 2 * fade + 0.5)


def cal_circle(v, tl):
    u = WD.smooth(tl / 0.6)
    pts = [(78 * math.cos(math.radians(-100 + 380 * u * k / 40)), 60 * math.sin(math.radians(-100 + 380 * u * k / 40))) for k in range(41)]
    v.line(pts, RED, 10)


def gym_chart(v, tl):
    v.rr(-330, -200, 330, 200, 20, WHITE, INK, 6)
    v.text(0, -160, "GYM VISITS", 40, INK)
    pts = []
    for k in range(11):
        x = -280 + 56 * k
        y = 110 - (40 if k < 4 else 40 + 190 * math.exp(-(k - 4) * 0.35))
        pts.append((x, y))
    n = 1 + int(10 * WD.clip01(tl / 1.2))
    v.line(pts[:n + 1], BLUE, 9)
    v.line([(-280 + 56 * 4, -120), (-280 + 56 * 4, 130)], RED, 4)
    v.text(-280 + 56 * 4, 165, "JAN 1", 30, RED)


def you_label(v, text, col):
    sticker(v, text, col, 40)


def checklist(v, tl, items):
    v.rr(-300, -60 - 70 * len(items) / 2, 300, 60 + 70 * len(items) / 2, 20, CREAM, INK, 6)
    for j, it in enumerate(items):
        if tl < 0.45 * j:
            continue
        y = -70 * len(items) / 2 + 40 + 76 * j
        v.rr(-260, y - 22, -216, y + 22, 8, WHITE, INK, 4)
        v.text(-190, y, it, 40, INK, anchor="lm")


def clock(v, tl, txt, ring=True):
    sh = 8 * math.sin(tl * 60) if ring and int(tl * 3) % 2 == 0 else 0
    v.ell(-60 + sh, -120, 30, 30, (200, 60, 60), INK, 4)
    v.ell(60 + sh, -120, 30, 30, (200, 60, 60), INK, 4)
    v.rr(-150 + sh, -100, 150 + sh, 100, 40, (230, 60, 64), INK, 6)
    v.rr(-120 + sh, -70, 120 + sh, 70, 20, (20, 24, 30), None)
    v.text(sh, 2, txt, 74, (120, 255, 160))


def habit_bar(v, tl):
    v.text(0, -150, "DAYS UNTIL IT FEELS AUTOMATIC", 34, WHITE, stroke=5, sf=INK)
    v.rr(-380, -60, 380, 60, 30, (40, 40, 48), INK, 5)
    u = WD.smooth(WD.clip01(tl / 1.6))
    w = 760 * u
    v.rr(-380, -60, -380 + max(60, w), 60, 30, GRN, None)
    x21 = -380 + 760 * 21 / 66
    v.line([(x21, -80), (x21, 80)], WHITE, 6)
    v.text(x21, 120, "21?", 46, WHITE, stroke=5, sf=INK)
    if tl > 1.0:
        v.line([(x21 - 40, 90), (x21 + 40, 150)], RED, 9)
    v.text(-380 + w, -100 if u > 0.05 else -100, str(int(66 * u)), 56, GOLD, stroke=6, sf=INK)


def bars(v, tl, a, b, la, lb, ca=GRN, cb=(150, 150, 160), title=None, big=None):
    if title:
        v.text(0, -330, title, 40, WHITE, stroke=5, sf=INK)
    for j, (val, lab, col) in enumerate(((a, la, ca), (b, lb, cb))):
        x = -150 + 300 * j
        h = 440 * val / 100 * WD.smooth(WD.clip01((tl - 0.2 * j) / 0.9))
        v.rr(x - 90, 220 - h, x + 90, 220, 14, col, INK, 5)
        v.text(x, 210 - h - 40, f"{val:g}%", 54, WHITE, stroke=6, sf=INK)
        v.text(x, 270, lab, 38, WHITE, stroke=5, sf=INK)
    if big and tl > 1.1:
        v.text(0, -240, big, 90, GOLD, stroke=8, sf=INK)


def dominoes(v, tl):
    for k in range(7):
        x = -330 + 110 * k
        start = 0.25 * k
        a = 0 if tl < start else min(70, (tl - start) / 0.25 * 70)
        r = math.radians(a)
        pts = [(0, 0), (0, -150), (40, -150), (40, 0)]
        rot = [(x + px * math.cos(r) - py * math.sin(r), 120 + px * math.sin(r) + py * math.cos(r)) for px, py in pts]
        v.poly(rot, WHITE if k else RED, INK, 5)


def note(v, text, col=(255, 236, 120), crossed=False):
    v.poly([(-170, -110), (170, -120), (180, 110), (-160, 120)], col, INK, 4)
    v.text(5, 0, text, 40, INK, fnt=WD.FONT_HAND)
    if crossed:
        v.line([(-150, 0), (160, 6)], RED, 10)


def ifthen(v, tl):
    v.rr(-360, -170, 360, 170, 24, CREAM, INK, 6)
    v.rr(-330, -140, -20, 140, 18, BLUE, None)
    v.rr(20, -140, 330, 140, 18, GRN, None)
    v.text(-175, -80, "IF", 60, WHITE)
    v.text(175, -80, "THEN", 60, WHITE)
    v.text(-175, 30, "7:00 AM", 44, WHITE)
    v.text(175, 30, "SHOES ON", 44, WHITE)
    v.poly([(-12, -30), (16, 0), (-12, 30)], INK, None)


def blocks(v, tl):
    s = 1 - 0.55 * WD.smooth(WD.clip01((tl - 0.3) / 1.0))
    v.rr(-160 * s, 160 - 320 * s, 160 * s, 160, 16, (240, 90, 80), INK, 6)
    v.text(0, 160 - 160 * s, "GYM 2 HRS" if s > 0.55 else "2 MIN", int(60 * max(0.5, s)), WHITE)


def chain(v, tl, miss_at=2):
    for k in range(7):
        x = -330 + 110 * k
        v.rr(x - 46, -46, x + 46, 46, 12, CREAM, INK, 5)
        if tl > 0.18 * k:
            if k == miss_at:
                v.line([(x - 26, -26), (x + 26, 26)], RED, 9)
                v.line([(x + 26, -26), (x - 26, 26)], RED, 9)
            else:
                v.line([(x - 26, 0), (x - 6, 22), (x + 28, -24)], GRN, 9)
    if tl > 1.4:
        v.text(0, 110, "NEVER MISS TWICE", 54, GOLD, stroke=6, sf=INK)


def stamp(v, text, col):
    v.rr(-330, -80, 330, 80, 14, None, col, 12)
    v.text(0, 4, text, 76, col)


def bubble(v, text):
    w = WD.font(WD.FONT_XB, 100).getlength(text) / 100 * 22 + 60
    v.ell(-w * 0.2, 0, w, 70, WHITE, INK, 5)
    v.ell(-w * 0.55, 105, 22, 22, WHITE, INK, 4)
    v.ell(-w * 0.7, 150, 12, 12, WHITE, INK, 4)
    v.text(-w * 0.2, 2, text, 42, INK, fnt=WD.FONT_HAND)


def signoff(v):
    v.rr(-380, -84, 380, 84, 20, CREAM, INK, 7)
    v.rr(-380, -84, 380, -50, 20, RED, None)
    v.text(0, 12, "LOWKEY EXPLAINED.", 56, INK)


HALF = dict(chapter=210, sticker=50, count=130, chart=210, label=45, check=200, clock=150, habit=170, bars=340,
            domino=60, note=125, ifthen=175, blocks=170, chain=60, stamp=85, bubble=75, sign=90)


def icon(f, cam, it, t, T, S):
    k = it["k"]
    at = R(T, it.get("at", 0.0))
    until = R(T, it.get("until"))
    if k == "wipe":
        pagewipe(f, t, it.get("label", "JAN"))
        return
    if k == "snow":
        snow(f, t, it.get("amt", 1.0))
        return
    if t < at or (until is not None and t > until + 0.2):
        return
    tl = t - at
    if k == "confetti":
        confetti(f, t, at)
        return
    if k == "flash":
        a = 1 - tl / 0.18
        if a > 0:
            f.alpha_composite(Image.new("RGBA", f.size, (*it.get("col", (255, 255, 255)), int(200 * a))))
        return
    x, y, s = it.get("x", 540), it.get("y", 560), it.get("s", 1.0)
    if WD.LANDSCAPE and k in HALF:
        top = cam.cy - WD.OUT_H / 2 / cam.z
        y = max(y, top + 70 / cam.z + HALF[k] * s)
    fade = 1 - WD.clip01((t - until) / 0.2) if until is not None else 1.0
    if k in ("fw", "circle"):
        v = V(f, cam, x, y, 700, s, alpha=fade)
        if k == "fw":
            fireworks(v, tl, it["bursts"])
        else:
            cal_circle(v, tl)
        v.done()
        return
    u = pop(t, at, 0.3)
    v = V(f, cam, x, y + 4 * math.sin(t * 2 + x), 700, s * u, rot=it.get("rot", 0), alpha=fade)
    if k == "chapter":
        chapter(v, it["n"], it["title"], it.get("col", RED))
    elif k == "sticker":
        sticker(v, it["text"], it.get("col", RED), it.get("size", 46), it.get("fg", WHITE))
    elif k == "count":
        countdown(v, tl, it["seq"])
    elif k == "chart":
        gym_chart(v, tl)
    elif k == "label":
        you_label(v, it["text"], it.get("col", SLATE))
    elif k == "check":
        checklist(v, tl, it["items"])
    elif k == "clock":
        clock(v, tl, it["text"], it.get("ring", True))
    elif k == "habit":
        habit_bar(v, tl)
    elif k == "bars":
        bars(v, tl, it["a"], it["b"], it["la"], it["lb"], title=it.get("title"), big=it.get("big"))
    elif k == "domino":
        dominoes(v, tl)
    elif k == "note":
        note(v, it["text"], it.get("col", (255, 236, 120)), t >= R(T, it.get("cross", 1e9)))
    elif k == "ifthen":
        ifthen(v, tl)
    elif k == "blocks":
        blocks(v, tl)
    elif k == "chain":
        chain(v, tl)
    elif k == "stamp":
        stamp(v, it["text"], it.get("col", RED))
    elif k == "bubble":
        bubble(v, it["text"])
    elif k == "sign":
        signoff(v)
    v.done()


# ----------------------------------------------------------------------------- shot builder
def ex(x, fn=ST, moves=(), y=HY, s=HS, keys=(), **kw):
    """An extra (party guest / gym crowd / quitter): grey style, optional moves and later pose keys."""
    return dict(x=x, y=y, s=s, fn=fn, kw=kw, moves=moves, keys=keys)


def shot(env, music, lines, hero=(), moves=(), icons=(), cam=None, sfx=(), extras=(), follow=None, punches=(), crunch=False, notes=""):
    n = len(BEATS) + 1
    if isinstance(lines, str):
        lines = [lines]
    lns = [N(x[0], say=x[1]) if isinstance(x, tuple) else N(x) for x in lines]

    def mvs(T, spec):
        out = []
        for (kind, a, b, kw) in spec:
            d = dict(kw)
            d.update(kind=kind, t0=R(T, a), t1=R(T, b))
            out.append(d)
        return out

    def build(T):
        keys = [(R(T, w), mk(fn, **kw), "io") for (w, fn, kw) in (hero or [H(0, ST)])]
        actor = Actor(keys, mvs(T, moves), seed=n)
        if follow:
            cams = follow_cam(actor, T.dur, **follow)
        else:
            cams = [(R(T, w), *c) for (w, *c) in (cam or [(0, 540, 900, 1.08), ("end", 540, 900, 1.16)])]
        for p in punches:
            cams = punch(cams, R(T, p))
        actors = []
        for i, e in enumerate(extras):
            ek = [(0.0, e["fn"](x=e["x"], y=e["y"], scale=e["s"], **e["kw"]), "io")]
            ek += [(R(T, w), fn(x=e["x"], y=e["y"], scale=e["s"], **{**e["kw"], **kw}), "io") for (w, fn, kw) in e["keys"]]
            actors.append(("extra", Actor(ek, mvs(T, e["moves"]), seed=n * 10 + i, extra=True)))
        actors.append(("hero", actor))
        sf = [(R(T, w), nm, g) for (w, nm, g) in sfx] + actor.steps(crunch)
        return dict(cam=cams, sfx=sf, hero=actor, actors=actors)

    def over(f, cam, t, T, S):
        for it in icons:
            icon(f, cam, it, t, T, S)

    BEATS.append(Beat(f"s{n:02d}", music, env, lns, build, over=over, music=music, until=None, pad=0.1, notes=dict(action=notes)))


def lab(text, y=330, at=0.0, col=RED, x=540, size=46, **kw):
    return dict(k="sticker", text=text, col=col, x=x, y=y, at=at, size=size, **kw)


def mv(kind, a, b, **kw):
    return (kind, a, b, kw)


WIPE = dict(k="wipe")
SNOW = dict(k="snow")
FW = [(0.0, 300, 300, (255, 196, 60), 150), (0.35, 760, 220, (255, 90, 140), 180), (0.8, 520, 420, (120, 220, 255), 140),
      (1.3, 240, 200, (140, 255, 160), 130), (1.7, 820, 380, (255, 220, 120), 160), (2.2, 480, 160, (255, 120, 200), 170)]
CAL12 = 540 - 128.6 * envs12.CAL_SC / WD.SPREAD                     # Jan 12 cell on the wall calendar (design x)

# ============================================================================= HOOK (nye_party)
M = "nye_party"
shot("n_roof", M, ["Your New Year's resolution has an *expiry date*."],
     hero=[H(0, C.excited, x=540, **MID)], moves=[mv("jump", 0.0, 0.7, h=120), mv("cheer", 0.7, "end", n=3)],
     extras=[ex(220, C.excited, y=1160, s=1.45, costume="friend", moves=[mv("hop", 0, 3, h=24, n=6)]),
             ex(860, C.excited, y=1160, s=1.45, costume="pal", moves=[mv("hop", 0.1, 3, h=20, n=5)])],
     icons=[dict(k="fw", x=540, y=0, at=0.0, bursts=FW), dict(k="confetti", at=0.0), lab("EXPIRES:  JAN 12", y=420, at="expiry", col=RED, size=50)],
     sfx=[(0.0, "firework", 0.6), (0.0, "cheer", 0.5), (0.8, "firework", 0.4), ("expiry", "stamp", 0.5)],
     cam=[(0, 540, 860, 1.05), ("end", 540, 900, 1.18)], notes="Midnight rooftop party: jump, fireworks, confetti")
shot("n_cal", M, ["Fitness app Strava even gave it a name:", "*Quitter's Day*."],
     hero=[H(0, ST, x=1180), H("quitter's", C.point_left, x=760, look=(-1, -0.4))], moves=[mv("run", 0.0, ("name", 0.0), x=760), mv("skid", ("name", 0.0), ("name", 0.35), x=760)],
     icons=[WIPE, lab("QUITTER'S DAY", y=1080, at="quitter's", col=SLATE, size=56)], sfx=[(0.0, "flip", 0.6), ("quitter's", "impact", 0.4)],
     follow=dict(z=1.05, x_bias=0.35), notes="Sprints in front of the giant January calendar")
shot("n_cal", M, ["In 2027, it lands on January *12th*."],
     hero=[H(0, C.point_left, x=760, look=(-1, -0.4)), H("12th", C.shocked, x=760)],
     icons=[dict(k="circle", x=CAL12, y=envs12.cal_y(615), at="12th", s=envs12.CAL_SC)], sfx=[("12th", "scratch", 0.4)],
     cam=[(0, 560, 760, 1.2), ("12th", CAL12 + 90, envs12.cal_y(640), 1.65), ("end", CAL12 + 90, envs12.cal_y(640), 1.7)], notes="Red marker circles the 12th; camera dives in")
shot("n_street", M, ["So why does your brain quit so *fast*?"],
     hero=[H(0, C.sad, x=540)], moves=[mv("trudge", 0.0, "end", x=540, **FAR, f=1)], icons=[SNOW, WIPE],
     sfx=[(0.0, "flip", 0.5), (0.1, "wind" if False else "whoosh", 0.3)], crunch=True,
     cam=[(0, 540, 900, 1.1), ("end", 540, 860, 1.3)], notes="He trudges away into the grey snowy street")

# ============================================================================= THE MAGIC OF JANUARY 1 (newme_pop)
M = "newme_pop"
shot("n_roof", M, ["January first feels like a *superpower*."],
     hero=[H(0, C.confident, x=540)], moves=[mv("spin", ("feels", 0.0), ("superpower", 0.0), n=1), mv("cheer", "superpower", "end", n=2)],
     icons=[dict(k="confetti", at=0.0), lab("NEW YEAR = NEW ME", y=380, at="superpower", col=(150, 80, 220))],
     sfx=[("superpower", "sparkle", 0.6)], cam=[(0, 540, 900, 1.25), ("end", 540, 900, 1.1)], notes="Spin and fist pumps")
shot("n_gym", M, ["Scientists call it the *fresh start effect*:", "after a new beginning, gym visits *jump*."],
     hero=[H(0, ST, x=-80)], moves=[mv("run", 0.0, ("call", 0.3), x=380), mv("jog", ("fresh", 0.0), "end")],
     extras=[ex(720, moves=[mv("jog", 0, 9)], y=1140, s=1.4, costume="friend"), ex(900, moves=[mv("jog", 0.2, 9)], y=1100, s=1.2, costume="pal"),
             ex(140, moves=[mv("jog", 0.1, 9)], y=1080, s=1.1)],
     icons=[lab("FRESH START EFFECT", y=330, at="fresh", col=BLUE), dict(k="chart", x=600, y=640, at="beginning", s=0.75)],
     sfx=[(0.0, "whistle", 0.5), ("jump", "pop", 0.6)], follow=dict(z=1.08, x_bias=0.4), notes="Packed January gym; visits chart spikes after Jan 1")
shot("n_cal", M, ["It feels like an *old* you...", "and a *new* you."],
     hero=[H(0, ST, x=740), H("new", C.excited, x=740)], moves=[mv("jump", "new", ("new", 0.8), h=110)],
     extras=[ex(340, C.sad, s=2.0)],
     icons=[dict(k="label", text="OLD YOU · 2026", x=340, y=620, at="old", col=SLATE), dict(k="label", text="NEW YOU · 2027", x=740, y=620, at="new", col=ORANGE)],
     sfx=[("old", "deflate", 0.4), ("new", "sparkle", 0.6)], cam=[(0, 540, 900, 1.1), ("end", 560, 900, 1.12)], notes="Grey old self vs bright new self")
shot("n_cal", M, ["But the new you has a *problem*."],
     hero=[H(0, C.excited, x=740), H("problem", C.confused, x=740)],
     icons=[lab("PROBLEM", y=520, x=760, at="problem", col=RED, size=60, rot=-6)], sfx=[("problem", "scratch", 0.5)],
     cam=[(0, 740, 800, 1.5), ("end", 740, 780, 1.75)], punches=["problem"], notes="Close-up; record scratch")

# ============================================================================= REASON 1 (winter_keys)
M = "winter_keys"
shot("n_street", M, ["Reason one:", "motivation is a *mood*, not a plan."],
     hero=[H(0, ST, **FAR)], moves=[mv("walk", 0.0, "end", x=540, y=1300, s=2.0, f=1)],
     icons=[SNOW, WIPE, dict(k="chapter", n=1, title=("MOTIVATION", "IS A MOOD"), x=540, y=520, at=0.15, s=0.85, col=BLUE)],
     sfx=[(0.0, "flip", 0.6)], crunch=True, cam=[(0, 540, 860, 1.05), ("end", 540, 900, 1.15)], notes="Walks toward us through snow")
shot("n_roof", M, ["The fireworks end,", "the party's *over*..."],
     hero=[H(0, ST, x=540, look=(0, -0.5)), H("over", C.sad, x=540)],
     extras=[ex(300, moves=[mv("walk", ("party's", 0.0), "end", x=-120)], costume="friend"), ex(800, moves=[mv("walk", ("party's", 0.2), "end", x=1200)], costume="pal")],
     icons=[dict(k="fw", x=540, y=0, at=0.0, bursts=FW[:2])], sfx=[(0.0, "firework", 0.3), ("over", "deflate", 0.5)],
     cam=[(0, 540, 900, 1.1), ("end", 540, 900, 1.25)], notes="Guests leave; he is alone")
shot("n_street", M, ["and on a cold Tuesday morning,", "the mood is *gone*."],
     hero=[H(0, C.sad, x=540, **MID)], moves=[mv("shiver", 0.0, "end")],
     icons=[SNOW, lab("TUE  6:00 AM", y=340, at=0.0, col=SLATE)], sfx=[(0.0, "whoosh", 0.3), ("gone", "deflate", 0.5)],
     cam=[(0, 540, 880, 1.45), ("end", 540, 900, 1.3)], notes="Shivering in the snow")

# ============================================================================= REASON 2
shot("n_bed", M, ["Reason two:", "you go from zero to *everything*."],
     hero=[H(0, C.excited, x=380)], moves=[mv("jump", ("everything", -0.2), ("everything", 0.6), h=150)],
     icons=[WIPE, dict(k="chapter", n=2, title=("TOO BIG,", "TOO FAST"), x=640, y=480, at=0.15, s=0.75, col=(150, 80, 220))],
     sfx=[(0.0, "flip", 0.6), ("everything", "whoosh_up", 0.4)], cam=[(0, 540, 900, 1.08), ("end", 520, 900, 1.15)], notes="Leaps out of bed")
shot("n_bed", M, ["Gym every day.", "No sugar.", "Wake up at *five*."],
     hero=[H(0, ST, x=380), H("sugar", C.confused, x=380), H("five", C.hands_on_head, x=380)], moves=[mv("tremble", "five", "end")],
     icons=[dict(k="check", items=["GYM EVERY DAY", "NO SUGAR", "WAKE UP AT 5"], x=700, y=520, at=0.0, s=0.7),
            dict(k="clock", text="5:00", x=760, y=920, at="five", s=0.6)],
     sfx=[(0.0, "pop", 0.4), ("sugar", "pop", 0.4), ("five", "alarm", 0.4)], cam=[(0, 560, 880, 1.2), ("end", 560, 860, 1.3)], notes="The list grows; alarm rings")
shot("n_board", M, ["But in one study, a new habit took about *66 days* to feel automatic,", "not *21*."],
     hero=[H(0, C.think, x=-60)], moves=[mv("walk", 0.0, ("habit", 0.0), x=300), ],
     icons=[dict(k="habit", x=560, y=560, at="habit", s=0.85)],
     sfx=[("66", "ding", 0.5), ("21", "buzz", 0.4)], follow=dict(z=1.1, x_bias=0.3), notes="66-day bar fills past the '21' myth")
shot("n_gym", M, ["Most people quit before week *three*."],
     hero=[H(0, ST, x=380)], moves=[mv("pant", 0.0, "end", f=1)],
     extras=[ex(720, moves=[mv("walk", 0.2, "end", x=1250)], costume="friend"), ex(880, moves=[mv("walk", 0.6, "end", x=1300)], costume="pal"),
             ex(160, y=1120, s=1.4, moves=[mv("walk", 0.4, "end", x=-200)])],
     icons=[lab("WEEK 3", y=340, at="three", col=SLATE)], sfx=[("quit", "deflate", 0.4)],
     cam=[(0, 540, 900, 1.12), ("end", 480, 900, 1.25)], notes="The crowd walks out; he is out of breath")

# ============================================================================= REASON 3
shot("n_ice", M, ["Reason three:", "you miss *one* day."],
     hero=[H(0, ST, **FAR)], moves=[mv("run", 0.0, ("one", -0.1), x=540, y=1260, s=1.9, f=1), mv("slip", ("one", -0.1), "end", f=1)],
     icons=[WIPE, dict(k="chapter", n=3, title=("ONE SLIP", ""), x=540, y=420, at=0.15, s=0.7, col=(40, 150, 200), until=("one", -0.3))],
     sfx=[(0.0, "flip", 0.6), ("one", "whoosh", 0.4)], crunch=True, cam=[(0, 540, 880, 1.05), ("one", 540, 920, 1.15), ("end", 540, 960, 1.3)],
     notes="Jogging on the icy path... SLIPS")
shot("n_ice", M, ["And your brain says:", "\"Well, it's *ruined* anyway.\""],
     hero=[H(0, C.sad, x=540, y=1260, s=1.9)], moves=[mv("sit", 0.0, "end", f=1)],
     icons=[dict(k="bubble", text="it's ruined anyway...", x=640, y=640, at="well", s=0.85)], sfx=[("ruined", "deflate", 0.4)],
     cam=[(0, 560, 980, 1.35), ("end", 580, 960, 1.45)], notes="Sits on the ice, defeated")
shot("n_board", M, ["Psychologists actually call this", "the *what-the-hell* effect."],
     hero=[H(0, C.confused, x=760), H("effect", C.shocked, x=760)], moves=[mv("look", 0.0, ("what-the-hell", 0.0), n=1)],
     icons=[lab("THE \"WHAT-THE-HELL\" EFFECT", y=1080, at="what-the-hell", col=RED, size=44)],
     sfx=[("effect", "impact", 0.5)], cam=[(0, 640, 880, 1.15), ("end", 640, 860, 1.2)], punches=["effect"], notes="Named on the research board")
shot("n_kitchen", M, ["One slip turns into *giving up*."],
     hero=[H(0, C.sad, x=840)], icons=[dict(k="domino", x=440, y=620, at=0.1, s=0.8)],
     sfx=[(0.1, "click", 0.4), (0.35, "click", 0.4), (0.6, "click", 0.4), (0.85, "click", 0.4), (1.1, "click", 0.4), ("giving", "deflate", 0.4)],
     cam=[(0, 560, 880, 1.15), ("end", 600, 880, 1.2)], notes="Dominoes topple")

# ============================================================================= REASON 4
shot("n_kitchen", M, ["Reason four:", "your goal is a *don't*."],
     hero=[H(0, ST, x=-80)], moves=[mv("walk", 0.0, ("goal", 0.0), x=420)],
     icons=[WIPE, dict(k="chapter", n=4, title=("\"DON'T\"", "GOALS"), x=640, y=460, at=0.15, s=0.7, col=(230, 120, 40))],
     sfx=[(0.0, "flip", 0.6), ("don't", "buzz", 0.4)], follow=dict(z=1.08, x_bias=0.4), notes="Walks into the kitchen")
shot("n_kitchen", M, ["\"Don't eat junk.\"", "\"Stop *scrolling*.\""],
     hero=[H(0, C.cross_arms, x=420), H("stop", C.phone_record, x=420)],
     icons=[dict(k="note", text="DON'T EAT JUNK", x=180, y=520, at="don't", s=0.7, rot=-4), dict(k="note", text="STOP SCROLLING", x=760, y=620, at="stop", s=0.7, rot=5, col=(255, 190, 210))],
     sfx=[("don't", "pop", 0.5), ("stop", "pop", 0.5)], cam=[(0, 480, 880, 1.25), ("end", 480, 900, 1.15)], notes="Sticky notes on the fridge")
shot("n_board", M, ["In a study of over a thousand people,", "goals about *doing* something beat goals about *avoiding* something."],
     hero=[H(0, C.point_right, x=220, look=(1, -0.3))],
     icons=[dict(k="bars", a=58.9, b=47.1, la="DO", lb="DON'T", title="1,066 PEOPLE · 1 YEAR", x=640, y=600, at="study", s=0.75)],
     sfx=[("study", "page", 0.5), ("doing", "ding", 0.5)], cam=[(0, 480, 880, 1.1), ("end", 480, 900, 1.15)], notes="Oscarsson 2020 bars")

# ============================================================================= TWIST (twist_boom)
M = "twist_boom"
shot("n_cal", M, ["But here's the *twist*."],
     hero=[H(0, ST)], moves=[mv("spin", 0.0, "end", n=1)], icons=[dict(k="flash", at="twist", col=(255, 220, 120))],
     sfx=[(0.0, "scratch", 0.6)], cam=[(0, 540, 900, 1.3), ("end", 540, 900, 1.12)], punches=["twist"], notes="Record scratch + spin")
shot("n_cal", M, ["Resolutions *do* work."],
     hero=[H(0, C.confident, x=380)], moves=[mv("cheer", "work", "end", n=2)],
     icons=[dict(k="stamp", text="THEY WORK", x=660, y=540, at="work", s=0.8, col=GRN, rot=-6)], sfx=[("work", "stamp", 0.7)],
     cam=[(0, 520, 900, 1.15), ("end", 520, 900, 1.15)], notes="THEY WORK stamp")
shot("n_board", M, ["People who made one were about *ten times* more likely to succeed six months later", "than people who just *wanted* to change."],
     hero=[H(0, C.point_right, x=220, look=(1, -0.3)), H("ten", C.excited, x=220)], moves=[mv("jump", "ten", ("ten", 0.8), h=110)],
     icons=[dict(k="bars", a=46, b=4, la="MADE ONE", lb="JUST WISHED", title="SUCCESS AFTER 6 MONTHS", big="10×", x=640, y=620, at="people", s=0.75)],
     sfx=[("people", "page", 0.5), ("ten", "sparkle", 0.6)], cam=[(0, 480, 880, 1.1), ("end", 480, 900, 1.12)], notes="Norcross 2002: 46% vs 4%")
shot("n_street", M, ["The goal isn't broken.", "The *plan* is."],
     hero=[H(0, ST, x=540, **MID), H("plan", C.point_self, x=540, y=1300, s=2.0)], moves=[mv("walk", ("broken", 0.0), ("plan", 0.0), x=540, y=1300, s=2.0, f=1)],
     icons=[SNOW, lab("FIX THE PLAN", y=380, at="plan", col=GRN, size=56)], sfx=[("plan", "ding", 0.5)], crunch=True,
     cam=[(0, 540, 880, 1.15), ("end", 540, 880, 1.3)], notes="Walks to camera with intent")

# ============================================================================= FIXES (training)
M = "training"
shot("n_bed", M, ["Fix one:", "use an *if-then* plan."],
     hero=[H(0, C.present, x=360)], icons=[WIPE, dict(k="chapter", n="FIX 1", title=("IF-THEN", "PLAN"), x=660, y=470, at=0.15, s=0.7, col=GRN)],
     sfx=[(0.0, "flip", 0.6), (0.2, "whistle", 0.5)], cam=[(0, 540, 900, 1.1), ("end", 520, 900, 1.15)], notes="Training montage begins")
shot("n_bed", M, ["\"If it's 7 a.m.,", "then I put on my *shoes*.\""],
     hero=[H(0, ST, x=380)], moves=[mv("crouch", ("then", 0.0), "end", f=1)],
     icons=[dict(k="clock", text="7:00", x=780, y=960, at=0.0, s=0.55), dict(k="ifthen", x=540, y=430, at=0.1, s=0.75)],
     sfx=[(0.0, "alarm", 0.35), ("shoes", "click", 0.5)], cam=[(0, 540, 880, 1.12), ("end", 460, 960, 1.3)], notes="7:00 alarm; he crouches to tie his shoes")
shot("n_gym", M, ["In one study, about a third of people exercised regularly...", "but with an if-then plan, *91 percent* did."],
     hero=[H(0, ST, x=240)], moves=[mv("jog", 0.0, "end")],
     icons=[dict(k="bars", a=91, b=35, la="IF-THEN", lb="NO PLAN", title="EXERCISED EVERY WEEK", x=660, y=640, at="study", s=0.72)],
     sfx=[("study", "page", 0.5), ("91", "sparkle", 0.6)], cam=[(0, 480, 880, 1.1), ("end", 480, 900, 1.12)], notes="Milne 2002 bars while he jogs")
shot("n_kitchen", M, ["Fix two: turn every \"don't\" into a \"*do*\".", "Not \"stop scrolling\"...", "\"read *ten* pages\"."],
     hero=[H(0, ST, x=420), H("do", C.confident, x=420), H("read", C.present, x=420)],
     icons=[dict(k="note", text="STOP SCROLLING", x=760, y=560, at=0.0, s=0.75, rot=5, col=(255, 190, 210), cross="not", until=("read", -0.1)),
            dict(k="note", text="READ 10 PAGES", x=760, y=560, at="read", s=0.8, rot=-3, col=(170, 240, 180))],
     sfx=[("do", "ding", 0.5), ("not", "buzz", 0.4), ("read", "pop", 0.6)], cam=[(0, 560, 880, 1.15), ("end", 600, 880, 1.2)], notes="DON'T note crossed out, DO note replaces it")
shot("n_street", M, ["Fix three: make it *tiny*.", "Two push-ups. Two minutes.", "Just *show up*."],
     hero=[H(0, ST, x=300, **MID)], moves=[mv("hop", ("tiny", 0.0), ("tiny", 0.6), h=20, n=2), mv("walk", ("just", 0.0), "end", x=560, y=1300, s=2.0, f=1)],
     icons=[SNOW, dict(k="blocks", x=760, y=600, at="tiny", s=0.7)], sfx=[("tiny", "pop", 0.5), ("show", "ding", 0.5)], crunch=True,
     cam=[(0, 500, 880, 1.15), ("end", 540, 900, 1.15)], notes="The big block shrinks to 2 MIN; he steps out")
shot("n_ice", M, ["Fix four: missed a day?", "*Never* miss twice."],
     hero=[H(0, ST, x=540, y=1260, s=1.9)], moves=[mv("sit", 0.0, ("never", -0.4), f=1), mv("jump", ("never", -0.4), ("never", 0.4), h=60),
                                                     mv("run", ("never", 0.4), "end", x=1250, y=1260, s=1.9)],
     icons=[dict(k="chain", x=540, y=460, at=0.0, s=0.8)], sfx=[("never", "whistle", 0.5)], crunch=True,
     cam=[(0, 540, 940, 1.2), ("end", 640, 920, 1.15)], notes="He gets up off the ice and runs on")

# ============================================================================= ENDING (anthem)
M = "anthem"
shot("n_track", M, ["So when Quitter's Day *comes*..."],
     hero=[H(0, ST, x=540, **FAR)], moves=[mv("run", 0.0, "end", x=540, y=1180, s=1.5, f=1)],
     extras=[ex(240, C.sad, y=1150, s=1.4, moves=[mv("trudge", 0.2, "end", x=-200)]), ex(820, C.sad, y=1110, s=1.25, costume="friend", moves=[mv("trudge", 0.0, "end", x=1250)])],
     icons=[WIPE], sfx=[(0.0, "flip", 0.5)], cam=[(0, 540, 880, 1.05), ("end", 540, 880, 1.12)], notes="Sunrise track: quitters leave, he runs toward us")
shot("n_track", M, ["let everyone else *quit*."],
     hero=[H(0, ST, x=540, y=1180, s=1.5)], moves=[mv("run", 0.0, "end", x=540, y=1300, s=2.0, f=1)],
     extras=[ex(260, C.sad, y=1200, s=1.6, keys=[(0.3, C.sad, dict(legs=((84, 88), (78, 84)), lean=-8, yoff=0))]),
             ex(830, C.sad, y=1160, s=1.45, costume="pal", moves=[mv("trudge", 0.0, "end", x=1250)])],
     sfx=[("quit", "deflate", 0.3)], cam=[(0, 540, 880, 1.12), ("end", 540, 900, 1.25)], notes="He runs past them")
shot("n_track", M, ["You'll still be *running*."],
     hero=[H(0, C.excited)], moves=[mv("jump", "running", ("running", 0.9), h=170), mv("cheer", ("running", 0.9), "end", n=2)],
     icons=[dict(k="confetti", at="running")], sfx=[("running", "cheer", 0.6), ("running", "whoosh_up", 0.4)],
     cam=[(0, 540, 900, 1.2), ("end", 540, 900, 1.1)], notes="Victory jump at sunrise")
shot("n_track", M, [("LOWKEY EXPLAINED.", "Lowkey explained.")],
     hero=[H(0, C.wave, k=0.6)], icons=[dict(k="sign", x=540, y=500, at=0.0, s=0.85)], sfx=[(0.0, "chime", 0.6)],
     cam=[(0, 540, 900, 1.08), ("end", 540, 900, 1.08)], notes="Sign-off")
