"""
Episode 13 - Why Every Year Goes Faster  (~2:00, 16:9 main + vertical)
Look: 'Memory Clockwork' (envs13): deep teal + polished brass machinery of time, cream instant photos as memories. Eight sets,
38 shots, every shot a different action/composition. Memories literally pop out as photos; routine days stack into one
copy-pasted photo; the clock-tower hands spin; gears turn.
The stickman is ACTIVE (motion.Actor): walks out of the clock face, sprints through the gear room, runs as 'young you' in the
summer field, fast-forward blur on the commute, climbs + free-falls into a net and bounces, walks the photo hallway, breaks
the loop by turning off the path, jumps on the dawn hill.
Music: clockwork -> golden_hour -> grey_loop -> clockwork -> golden_hour -> freefall -> grey_loop -> kaleido -> time_swell (all new).
"""
import math
import numpy as np
from PIL import Image
import character as C
import world as WD
import sound as SND
import envs13  # noqa: F401
import kit
from kit import V, pop
import ep06_spotlight as E6
from engine import Beat, N
from motion import Actor, follow_cam, punch

TITLE = "Why Every Year Goes Faster"
HOOKS = ["2026 is almost over... and you're thinking: where did it go?",
         "The clock didn't speed up. Your brain did.",
         "Why does a whole year now feel like a weekend?"]
HOOK_CHOICE = "1 - timed for the last week of December, when everyone is asking exactly this."
SOURCES = [
    "Proportional theory: Paul Janet (1877); see Scientific American 'Why Does Time Fly as We Get Older?' and Harvard SITN 'Why time speeds up as we get older'",
    "Wittmann & Lehnhoff (2005). Age effects in perception of time. Psychological Reports 97(3), 921-935 (n = 499, ages 14-94; perceived speed of the last 10 years rises with age up to ~50, then plateaus)",
    "Stetson, Fiesta & Eagleman (2007). Does time really slow down during a frightening event? PLoS ONE 2(12): e1295 (31 m free fall into a net; participants estimated their own fall ~36% longer than others' falls)",
    "Tse, Intriligator, Rivest & Cavanagh (2004). Attention and the subjective expansion of time. Perception & Psychophysics 66(7), 1171-1189 (oddball effect)",
    "Bejan (2019). Why the days seem shorter as we get older. European Review (presented in the video as a theory)",
    "Claudia Hammond (2012). Time Warped: Unlocking the Mysteries of Time Perception ('holiday paradox')",
]
YT_TITLE = "Why 2026 Went By So Fast (It's Your Brain)"
YT_DESCRIPTION = """2026 is almost over... and you're thinking: where did it go? The clock didn't speed up. Your brain did.

In this video:
- The math: at 8, one year is an eighth of your life. At 40, it's a fortieth.
- Your brain counts memories, not minutes, which is why people dropped from a tower remembered their fall lasting about a third longer.
- Routine deletes days: same alarm, same commute, same scroll... copy, paste.
- The holiday paradox: a great trip flies by, but feels huge when you look back.
- A bolder theory: your brain may catch fewer mental snapshots as you age.
- 4 ways to make 2027 feel LONG.

You can't add more hours to your year... but you can add more memories.

Sources: Janet (1877); Wittmann & Lehnhoff (2005); Stetson, Fiesta & Eagleman (2007), PLoS ONE; Tse et al. (2004); Bejan (2019), European Review; Claudia Hammond, Time Warped (2012).

Lowkey Explained."""
HASHTAGS = ["#psychology", "#timeflies", "#2026", "#newyear", "#brain", "#memory", "#animation", "#lowkeyexplained"]

LEAD, GAP, TARGET = 0.08, 0.24, None
FADE_IN, FADE_OUT = 0.05, 0.9
LUFS = -14.0
CAPTIONS = False
SND.VOICES["N"] = ("am_fenrir", 1.08)
SND.MUSIC_GAIN = 0.17
SND.PREROLL = 0.06
MUSIC_DROPS = []

HX, HY, HS = 540, 1300, 2.0
INK, WHITE = kit.INK, kit.WHITE
BRASS, DBRASS, TEAL, CREAM, RED, GRN, BLUE, GREY = (214, 164, 72), (150, 104, 40), (24, 86, 96), (250, 244, 228), (222, 70, 64), (60, 170, 110), (70, 130, 220), (120, 126, 134)
BEATS = []
R = E6.R
ST = C.stand
FAR = dict(y=1080, s=1.1)
MID = dict(y=1180, s=1.5)
PHOTO = [((255, 200, 120), (240, 140, 90)), ((140, 200, 240), (90, 150, 210)), ((150, 220, 150), (80, 160, 110)),
         ((250, 170, 190), (200, 110, 150)), ((255, 230, 140), (230, 170, 70)), ((180, 170, 240), (120, 110, 200))]
GREYPH = ((176, 180, 186), (140, 146, 154))


def mk(fn, x=HX, s=HS, y=HY, **kw):
    return fn(x=x, y=y, scale=s, **kw)


def H(w, fn, **kw):
    return (w, fn, kw)


# ----------------------------------------------------------------------------- props (vector, local units)
def plate(v, n, title, col=BRASS):
    """Engraved brass plate chapter card with rivets."""
    v.rr(-310, -170, 310, 170, 26, col, INK, 7)
    v.rr(-286, -146, 286, 146, 18, None, DBRASS, 4)
    for (x, y) in ((-266, -126), (266, -126), (-266, 126), (266, 126)):
        v.ell(x, y, 10, 10, DBRASS, INK, 3)
    v.text(0, -82, n, 40, (70, 44, 14))
    v.text(0, 0, title[0], 56, INK)
    if len(title) > 1 and title[1]:
        v.text(0, 74, title[1], 56, CREAM, stroke=5, sf=INK)


def tag(v, text, col, size=46, fg=WHITE):
    w = WD.font(WD.FONT_XB, 100).getlength(text) / 100 * size / 2 + 40
    v.rr(-w, -size * 0.95, w, size * 0.95, 12, col, INK, 5)
    v.ell(-w + 22, 0, 8, 8, CREAM, INK, 3)
    v.text(12, 2, text, size, fg)


def polaroid(v, text, scene, rot=0, grey=False):
    v.rr(-118, -140, 118, 150, 6, CREAM, INK, 5)
    c0, c1 = GREYPH if grey else scene
    v.rr(-100, -122, 100, 78, 2, c0, None)
    v.rr(-100, -22, 100, 78, 2, c1, None)
    v.ell(40, -70, 22, 22, (255, 250, 220) if not grey else (200, 204, 210), None)
    v.text(0, 114, text, 34, INK, fnt=WD.FONT_HAND)


def hands(v, tl, speed, h0=0.0):
    """Clock hands for the tower face (radius 380 in env units)."""
    a_m = h0 + speed * tl * 360
    a_h = h0 / 12 + speed * tl * 30
    for a, L, w in ((a_h, 210, 22), (a_m, 320, 14)):
        r = math.radians(a)
        v.line([(0, 0), (L * math.sin(r), -L * math.cos(r))], (40, 34, 30), w)
    v.ell(0, 0, 26, 26, BRASS, INK, 5)


def spin_gear(v, tl, r, teeth, col, speed):
    rot = tl * speed
    pts = []
    for i in range(teeth * 4):
        a = rot + 2 * math.pi * i / (teeth * 4)
        rr = r if (i % 4) in (0, 1) else r * 0.84
        pts.append((rr * math.cos(a), rr * math.sin(a)))
    v.poly(pts, col, INK, 5)
    v.ell(0, 0, r * 0.62, r * 0.62, None, DBRASS, 8)
    for k in range(5):
        a = rot + 2 * math.pi * k / 5
        v.line([(0, 0), (r * 0.62 * math.cos(a), r * 0.62 * math.sin(a))], DBRASS, 8)
    v.ell(0, 0, r * 0.16, r * 0.16, INK, None)


def pie(v, tl, n, label, col=BRASS, shrink_to=None):
    v.ell(0, 0, 170, 170, CREAM, INK, 7)
    frac = 1 / n
    if shrink_to:
        frac = 1 / n + (1 / shrink_to - 1 / n) * WD.smooth(WD.clip01((tl - 0.4) / 1.4))
    a1 = -90 + 360 * frac * WD.smooth(WD.clip01(tl / 0.6))
    pts = [(0, 0)] + [(170 * math.cos(math.radians(-90 + (a1 + 90) * k / 30)), 170 * math.sin(math.radians(-90 + (a1 + 90) * k / 30))) for k in range(31)]
    v.poly(pts, col, INK, 5)
    v.text(0, 230, label, 54, WHITE, stroke=6, sf=INK)


def survey(v, tl):
    v.rr(-360, -230, 360, 230, 22, CREAM, INK, 6)
    v.text(0, -190, "HOW FAST DID THE LAST 10 YEARS FEEL?", 26, INK)
    v.line([(-300, 160), (310, 160)], INK, 5)
    v.line([(-300, 160), (-300, -150)], INK, 5)
    for age, lab in ((14, "14"), (50, "50"), (94, "94")):
        x = -300 + 600 * (age - 14) / 80
        v.text(x, 196, lab, 28, INK)
    pts = []
    n = int(40 * WD.clip01(tl / 1.4)) + 1
    for k in range(n + 1):
        age = 14 + 80 * k / 40
        sp = (age - 14) / 36 if age < 50 else 1.0
        pts.append((-300 + 600 * (age - 14) / 80, 140 - 250 * (0.15 + 0.85 * sp)))
    if len(pts) > 1:
        v.line(pts, RED, 9)
    v.text(330, 200, "AGE", 24, INK, anchor="rm")


def falls(v, tl):
    v.rr(-380, -180, 380, 190, 22, CREAM, INK, 6)
    v.text(0, -136, "HOW LONG DID THE FALL FEEL?", 30, INK)
    for j, (lab, L, col) in enumerate((("WATCHING", 1.0, GREY), ("YOUR FALL", 1.36, RED))):
        y = -40 + 110 * j
        w = 400 * L * WD.smooth(WD.clip01((tl - 0.25 * j) / 0.9))
        v.text(-350, y, lab, 30, INK, anchor="lm")
        v.rr(-140, y - 26, -140 + max(20, w), y + 26, 12, col, INK, 4)
    if tl > 1.2:
        v.text(110, 140, "about 1/3 LONGER", 36, RED)


def feels(v, tl):
    v.rr(-360, -170, 360, 170, 22, CREAM, INK, 6)
    v.text(0, -126, "SAME LENGTH... BUT IT FEELS", 30, INK)
    for j, (lab, L, col) in enumerate((("FAMILIAR", 1.0, GREY), ("NEW", 1.3, (240, 150, 40)))):
        y = -30 + 100 * j
        w = 360 * L * WD.smooth(WD.clip01((tl - 0.25 * j) / 0.9))
        v.text(-330, y, lab, 32, INK, anchor="lm")
        v.rr(-120, y - 26, -120 + max(20, w), y + 26, 12, col, INK, 4)


def days(v, tl):
    names = ["MON", "TUE", "WED", "THU", "FRI", "SAT", "SUN"]
    sp = 520 * tl
    for k in range(18):
        x = 520 - (sp + k * 130) % (18 * 130) + 9 * 130
        a = 1 - min(1, abs(x) / 560)
        if a <= 0:
            continue
        v.rr(x - 54, -70, x + 54, 70, 10, CREAM, INK, 4)
        v.text(x, -30, names[k % 7], 30, (120, 120, 130))
        v.rr(x - 38, 0, x + 38, 50, 4, GREYPH[0], None)
    if tl > 1.0:
        v.text(0, 150, "52 WEEKS = A HANDFUL", 46, WHITE, stroke=6, sf=INK)


def stackcopy(v, tl):
    for k in range(6, -1, -1):
        off = 26 * k * (1 - WD.smooth(WD.clip01((tl - 0.6) / 0.8)))
        v.rr(-118 + off, -140 - off * 0.4, 118 + off, 150 - off * 0.4, 6, CREAM, INK, 5)
        v.rr(-100 + off, -122 - off * 0.4, 100 + off, 78 - off * 0.4, 2, GREYPH[1], None)
    v.text(0, 114, "same day", 34, INK, fnt=WD.FONT_HAND)
    if tl > 0.4:
        v.text(0, -200, "CTRL+C  CTRL+V", 44, WHITE, stroke=6, sf=INK)


def burst(v, tl, n=10, seed=3):
    rng = np.random.default_rng(seed)
    for k in range(n):
        a = 2 * math.pi * k / n + rng.uniform(-0.2, 0.2)
        u = WD.smooth(WD.clip01((tl - 0.06 * k) / 0.7))
        if u <= 0.01:
            continue
        d = 170 + 200 * u                                    # start away from the centre so the face stays clear
        x, y = d * math.cos(a), d * math.sin(a) * 0.8 - 40
        s = 0.42
        sc = PHOTO[k % 6]
        v.rr(x - 118 * s, y - 140 * s, x + 118 * s, y + 150 * s, 3, CREAM, INK, 3)
        v.rr(x - 100 * s, y - 122 * s, x + 100 * s, y + 78 * s, 1, sc[0], None)
        v.rr(x - 100 * s, y - 22 * s, x + 100 * s, y + 78 * s, 1, sc[1], None)


def frames(v, tl):
    """Film strips: many mental snapshots at 8 vs fewer at 40 (theory)."""
    v.rr(-380, -230, 380, 230, 22, (30, 30, 36), BRASS, 6)
    v.text(0, -192, "MENTAL SNAPSHOTS PER DAY (THEORY)", 28, CREAM)
    for j, (lab, n, col) in enumerate((("AGE 8", 12, (255, 200, 120)), ("AGE 40", 5, (150, 156, 166)))):
        y = -70 + 170 * j
        v.text(-350, y, lab, 32, CREAM, anchor="lm")
        x0, x1 = -170, 350
        v.rr(x0, y - 50, x1, y + 50, 4, (14, 14, 18), None)
        for h in range(16):
            hx = x0 + 10 + h * (x1 - x0 - 20) / 16
            v.rr(hx, y - 46, hx + 12, y - 36, 2, CREAM, None)
            v.rr(hx, y + 36, hx + 12, y + 46, 2, CREAM, None)
        shown = int(n * WD.clip01((tl - 0.3 * j) / 1.0))
        for k in range(shown):
            fx = x0 + 12 + k * (x1 - x0 - 24) / n
            v.rr(fx, y - 28, fx + (x1 - x0 - 24) / n - 8, y + 28, 3, col, None)


def fixcard(v, n, line1, line2, col):
    v.rr(-330, -150, 330, 150, 22, CREAM, INK, 7)
    v.ell(-230, 0, 80, 80, col, INK, 6)
    v.text(-230, 4, str(n), 96, WHITE, stroke=5, sf=INK)
    v.text(-120, -36, line1, 50, INK, anchor="lm")
    v.text(-120, 40, line2, 40, col, anchor="lm", stroke=3, sf=INK)


def counter(v, tl, a, b):
    u = WD.clip01(tl / 1.0)
    val = int(a + (b - a) * u)
    v.rr(-150, -70, 150, 70, 14, (30, 30, 36), BRASS, 7)
    v.text(0, 4, f"{val}", 80, (255, 220, 120))


def bubble(v, text):
    w = WD.font(WD.FONT_XB, 100).getlength(text) / 100 * 22 + 60
    v.ell(-w * 0.2, 0, w, 70, WHITE, INK, 5)
    v.ell(-w * 0.55, 105, 22, 22, WHITE, INK, 4)
    v.ell(-w * 0.7, 150, 12, 12, WHITE, INK, 4)
    v.text(-w * 0.2, 2, text, 42, INK, fnt=WD.FONT_HAND)


def signoff(v):
    v.rr(-380, -84, 380, 84, 20, BRASS, INK, 7)
    v.rr(-360, -66, 360, 66, 14, None, DBRASS, 4)
    v.text(0, 6, "LOWKEY EXPLAINED.", 56, INK)


HALF = dict(plate=180, tag=50, polaroid=150, pie=180, survey=240, falls=190, feels=180, days=90, stack=210, fix=160,
            counter=80, bubble=75, sign=90, frames=240)


def icon(f, cam, it, t, T, S):
    k = it["k"]
    at = R(T, it.get("at", 0.0))
    until = R(T, it.get("until"))
    if t < at or (until is not None and t > until + 0.2):
        return
    tl = t - at
    if k == "flash":
        a = 1 - tl / 0.18
        if a > 0:
            f.alpha_composite(Image.new("RGBA", f.size, (*it.get("col", (255, 255, 255)), int(200 * a))))
        return
    if k == "tint":
        a = it.get("a", 60) * min(1.0, tl / 0.4)
        f.alpha_composite(Image.new("RGBA", f.size, (*it["col"], int(a))))
        return
    if k == "brain":
        kit.brain(f, cam, it["x"], it["y"], it.get("s", 1.0) * pop(t, at, 0.3), t, look=(math.sin(t * 2), 0), wobble=it.get("wobble", 0.0))
        return
    x, y, s = it.get("x", 540), it.get("y", 560), it.get("s", 1.0)
    if WD.LANDSCAPE and k in HALF:
        top = cam.cy - WD.OUT_H / 2 / cam.z
        y = max(y, top + 70 / cam.z + HALF[k] * s)
    fade = 1 - WD.clip01((t - until) / 0.2) if until is not None else 1.0
    if k in ("hands", "gear", "burst", "days"):              # no pop-in: these are part of the world / animated
        v = V(f, cam, x, y, 800, s, alpha=fade)
        if k == "hands":
            hands(v, tl, it.get("speed", 1.0), it.get("h0", 0.0))
        elif k == "gear":
            spin_gear(v, t, it.get("r", 120), it.get("teeth", 10), it.get("col", BRASS), it.get("speed", 1.0))
        elif k == "burst":
            burst(v, tl, it.get("n", 10), it.get("seed", 3))
        else:
            days(v, tl)
        v.done()
        return
    u = pop(t, at, 0.3)
    v = V(f, cam, x, y + 4 * math.sin(t * 2 + x), 700, s * u, rot=it.get("rot", 0), alpha=fade)
    if k == "plate":
        plate(v, it["n"], it["title"], it.get("col", BRASS))
    elif k == "tag":
        tag(v, it["text"], it.get("col", TEAL), it.get("size", 46), it.get("fg", WHITE))
    elif k == "polaroid":
        polaroid(v, it["text"], PHOTO[it.get("sc", 0)], grey=it.get("grey", False))
    elif k == "pie":
        pie(v, tl, it["n"], it["label"], it.get("col", BRASS), it.get("to"))
    elif k == "survey":
        survey(v, tl)
    elif k == "falls":
        falls(v, tl)
    elif k == "feels":
        feels(v, tl)
    elif k == "stack":
        stackcopy(v, tl)
    elif k == "frames":
        frames(v, tl)
    elif k == "fix":
        fixcard(v, it["n"], it["l1"], it["l2"], it.get("col", RED))
    elif k == "counter":
        counter(v, tl, it["a"], it["b"])
    elif k == "bubble":
        bubble(v, it["text"])
    elif k == "sign":
        signoff(v)
    v.done()


# ----------------------------------------------------------------------------- shot builder
def ex(x, fn=ST, moves=(), y=HY, s=HS, keys=(), **kw):
    return dict(x=x, y=y, s=s, fn=fn, kw=kw, moves=moves, keys=keys)


def shot(env, music, lines, hero=(), moves=(), icons=(), cam=None, sfx=(), extras=(), follow=None, punches=(), notes=""):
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
        sf = [(R(T, w), nm, g) for (w, nm, g) in sfx] + actor.steps()
        return dict(cam=cams, sfx=sf, hero=actor, actors=actors)

    def over(f, cam, t, T, S):
        for it in icons:
            icon(f, cam, it, t, T, S)

    BEATS.append(Beat(f"s{n:02d}", music, env, lns, build, over=over, music=music, until=None, pad=0.1, notes=dict(action=notes)))


def lab(text, y=330, at=0.0, col=TEAL, x=540, size=46, **kw):
    return dict(k="tag", text=text, col=col, x=x, y=y, at=at, size=size, **kw)


def mv(kind, a, b, **kw):
    return (kind, a, b, kw)


CLOCK = dict(k="hands", x=540, y=envs13.CLK_Y, s=envs13.CLK_R / 380)
DROP = envs13.DROP_Y
GEARS = [dict(k="gear", x=170, y=250, r=150, teeth=12, col=BRASS, speed=0.6), dict(k="gear", x=930, y=330, r=190, teeth=14, col=(200, 150, 64), speed=-0.48)]

# ============================================================================= HOOK (clockwork)
M = "clockwork"
shot("m_tower", M, ["2026 is almost *over*..."],
     hero=[H(0, ST, **FAR)], moves=[mv("walk", 0.0, "end", x=540, y=1300, s=2.0, f=1)],
     icons=[dict(CLOCK, speed=1.2, h0=300), dict(k="counter", a=2025, b=2026, x=230, y=1060, at=0.3, s=0.7, until="end")],
     sfx=[(0.0, "bong", 0.5)], cam=[(0, 540, 760, 1.0), ("end", 540, 880, 1.12)], notes="Walks out of the giant clock face toward us; hands sweep")
shot("m_tower", M, ["and you're thinking: *where did it go?*"],
     hero=[H(0, C.confused)], moves=[mv("look", 0.0, "end", n=1.5)],
     icons=[dict(CLOCK, speed=6.0, h0=200), dict(k="bubble", text="where did it go?", x=700, y=660, at="where", s=0.85)],
     sfx=[("where", "ffwd", 0.4)], cam=[(0, 560, 880, 1.3), ("end", 560, 860, 1.4)], notes="Looks around while the clock hands spin wildly")
shot("m_gears", M, ["Here's the creepy part.", "The clock didn't speed up."],
     hero=[H(0, ST, x=-100)], moves=[mv("run", 0.0, ("creepy", 0.4), x=440), mv("skid", ("creepy", 0.4), ("creepy", 0.8), x=440)],
     icons=GEARS + [lab("THE CLOCK: NORMAL", y=420, at="clock", col=TEAL)],
     sfx=[("creepy", "tock", 0.6), ("clock", "ticks", 0.4)], follow=dict(z=1.1, x_bias=0.45), notes="Sprints into the gear room and skids")
shot("m_gears", M, ["*Your brain* did."],
     hero=[H(0, C.point_self, x=440)], icons=GEARS + [dict(k="brain", x=700, y=640, at="brain", s=1.4, wobble=1.0)],
     sfx=[("brain", "impact", 0.5)], cam=[(0, 560, 860, 1.25), ("end", 580, 840, 1.45)], punches=["brain"], notes="Pink brain pops up, wobbling")

# ============================================================================= CHILDHOOD (golden_hour)
M = "golden_hour"
shot("m_summer", M, ["Remember being *eight*?"],
     hero=[H(0, C.excited, x=-60, y=1340, s=1.25)], moves=[mv("run", 0.0, "end", x=620, y=1340, s=1.25), mv("hop", ("eight", 0.0), ("eight", 0.6), h=30, n=2)],
     icons=[dict(k="tint", col=(255, 200, 120), a=30), lab("AGE 8", y=520, at="eight", col=(230, 140, 60))],
     sfx=[(0.0, "birds", 0.4)], follow=dict(z=1.15, x_bias=0.5, hs=1.25), notes="Young you (smaller) runs through the golden field")
shot("m_summer", M, ["One summer lasted *forever*."],
     hero=[H(0, C.excited, x=620, y=1340, s=1.25)], moves=[mv("jump", 0.1, 0.9, h=140), mv("spin", 1.0, "end", n=1)],
     icons=[dict(k="tint", col=(255, 200, 120), a=30), dict(k="polaroid", text="summer!", sc=4, x=320, y=560, at="summer", s=0.9, rot=-6)],
     sfx=[("summer", "shutter", 0.5)], cam=[(0, 600, 980, 1.2), ("end", 560, 960, 1.1)], notes="Jumps and spins; a summer photo pops")
shot("m_summer", M, ["Every day was full of *firsts*:", "first bike, first best friend, first day of school."],
     hero=[H(0, C.excited, x=300, y=1340, s=1.25)], moves=[mv("run", 0.0, ("bike", 0.0), x=460, y=1340, s=1.25), mv("hop", "friend", ("friend", 0.6), h=26, n=2)],
     extras=[ex(820, C.wave, y=1340, s=1.25, costume="friend", moves=[mv("walk", "friend", ("friend", 1.0), x=640)])],
     icons=[dict(k="tint", col=(255, 200, 120), a=30), dict(k="polaroid", text="first bike", sc=1, x=230, y=520, at="bike", s=0.6, rot=-7),
            dict(k="polaroid", text="best friend", sc=3, x=540, y=470, at="friend", s=0.6, rot=4), dict(k="polaroid", text="school!", sc=2, x=850, y=530, at="school", s=0.6, rot=-3)],
     sfx=[("bike", "shutter", 0.5), ("friend", "shutter", 0.5), ("school", "shutter", 0.5), ("bike", "bikebell", 0.4)],
     cam=[(0, 540, 960, 1.1), ("end", 560, 960, 1.12)], notes="Young you meets a friend; three 'first' photos pop")
shot("m_loop", "grey_loop", ["Now a whole year vanishes like a *weekend*."],
     hero=[H(0, ST, x=540)], moves=[mv("blur", 0.0, "end")],
     icons=[dict(k="days", x=540, y=460, at=0.0)],
     sfx=[(0.0, "ffwd", 0.5), ("weekend", "copy", 0.4)], cam=[(0, 540, 880, 1.15), ("end", 540, 880, 1.25)], notes="Grown-up you in fast-forward blur; days fly past")

# ============================================================================= NOT JUST YOU + REASON 1 (clockwork)
M = "clockwork"
shot("m_tower", M, ["And it's not just *you*."],
     hero=[H(0, ST, x=320)], moves=[mv("walk", 0.0, "end", x=600)],
     extras=[ex(820, moves=[mv("look", 0, 2, n=1)], s=1.9), ex(160, y=1180, s=1.5, moves=[mv("walk", 0, 3, x=-160)])],
     icons=[dict(CLOCK, speed=1.0, h0=40)], cam=[(0, 500, 900, 1.08), ("end", 560, 900, 1.12)], notes="Others in the tower, all checking the time")
shot("m_tower", M, ["In a survey of nearly 500 people, the older they were,", "the faster the last ten years seemed to *fly*...", "until about age *fifty*."],
     hero=[H(0, C.point_right, x=200, look=(1, -0.3))],
     icons=[dict(CLOCK, speed=0.5, h0=90), dict(k="survey", x=640, y=600, at="survey", s=0.8)],
     sfx=[("survey", "page", 0.5), ("fifty", "ding", 0.5)], cam=[(0, 480, 880, 1.1), ("end", 480, 880, 1.15)], notes="Wittmann & Lehnhoff curve rises to 50 then flattens")
shot("m_gears", M, ["Reason one: the *math*."],
     hero=[H(0, C.present, x=300)], icons=GEARS + [dict(k="plate", n="REASON 1", title=("THE", "MATH"), x=660, y=520, at=0.1, s=0.8)],
     sfx=[(0.0, "tock", 0.6), ("math", "stamp", 0.5)], cam=[(0, 520, 900, 1.08), ("end", 520, 900, 1.14)], notes="Brass chapter plate")
shot("m_summer", M, ["When you're eight, one year is an *eighth* of your whole life."],
     hero=[H(0, C.present, x=280, y=1340, s=1.25)], moves=[mv("hop", ("eighth", 0.0), ("eighth", 0.5), h=24, n=2)],
     icons=[dict(k="tint", col=(255, 200, 120), a=30), dict(k="pie", n=8, label="1 / 8", x=680, y=620, at="year", s=0.85)],
     sfx=[("eighth", "pop", 0.6)], cam=[(0, 520, 960, 1.15), ("end", 520, 960, 1.2)], notes="Big golden slice for young you")
shot("m_tower", M, ["At forty, it's a *fortieth*."],
     hero=[H(0, C.shocked, x=320)], moves=[mv("tremble", "fortieth", "end")],
     icons=[dict(CLOCK, speed=0.4, h0=200), dict(k="pie", n=40, label="1 / 40", x=720, y=640, at="forty", s=0.85, col=GREY)],
     sfx=[("fortieth", "deflate", 0.5)], cam=[(0, 540, 900, 1.15), ("end", 560, 900, 1.25)], notes="Tiny grey sliver for 40-year-old you")
shot("m_gears", M, ["Every new year is a *smaller slice*."],
     hero=[H(0, ST, x=760)], moves=[mv("walk", 0.0, "end", x=420)],
     icons=GEARS + [dict(k="pie", n=8, to=60, label="EVERY YEAR", x=380, y=560, at=0.0, s=0.75, col=RED)],
     sfx=[("smaller", "whoosh", 0.4)], follow=dict(z=1.1, x_bias=0.3), notes="Slice shrinks while he walks past")
shot("m_tower", M, ["It's an idea from the eighteen-hundreds...", "and it's only *part* of the story."],
     hero=[H(0, C.think, x=420)], moves=[mv("walk", ("only", 0.0), "end", x=620)],
     icons=[dict(CLOCK, speed=-0.6, h0=120), lab("SINCE THE 1800s", y=880, at=0.1, col=DBRASS)],
     sfx=[(0.0, "tock", 0.5), ("part", "whoosh", 0.4)], cam=[(0, 520, 880, 1.15), ("end", 560, 880, 1.12)], notes="Clock hands run backwards to the 1800s")

# ============================================================================= REASON 2 (golden_hour -> freefall)
M = "golden_hour"
shot("m_hall", M, ["Reason two:", "your brain doesn't time your life with a *clock*."],
     hero=[H(0, ST, x=540, y=1300, s=2.0)], moves=[mv("walk", 0.0, "end", x=540, **FAR, f=1)],
     icons=[dict(k="plate", n="REASON 2", title=("MEMORIES,", "NOT MINUTES"), x=540, y=520, at=0.1, s=0.75, until=("brain", 0.0))],
     sfx=[(0.0, "tock", 0.5)], cam=[(0, 540, 900, 1.12), ("end", 540, 840, 1.25)], notes="Walks AWAY from us down the photo hallway")
shot("m_hall", M, ["It looks back and *counts memories*."],
     hero=[H(0, C.think, **MID)], moves=[mv("look", 0.0, "end", n=1)],
     icons=[dict(k="burst", x=540, y=900, at="counts", n=10), dict(k="counter", a=0, b=10, x=540, y=420, at="counts", s=0.7)],
     sfx=[("counts", "shutter", 0.4), (("counts", 0.3), "shutter", 0.3), (("counts", 0.6), "shutter", 0.3)],
     cam=[(0, 540, 840, 1.2), ("end", 540, 840, 1.3)], notes="Photos burst out around him and get counted")
M = "freefall"
shot("m_drop", M, ["In one experiment, scientists dropped people from a *tower*..."],
     hero=[H(0, ST, x=230, y=DROP, s=0.9)], moves=[mv("tremble", 0.0, "end", amp=2.0), mv("look", 0.2, 1.4, n=0.5)],
     sfx=[(0.0, "wind", 0.25)], cam=[(0, 320, DROP - 100, 1.5), ("tower", 260, DROP - 150, 1.8), ("end", 260, DROP - 140, 1.85)],
     notes="On the tiny platform at the top of the tower, legs shaking")
shot("m_drop", M, ["into a *net*."],
     hero=[H(0, ST, x=230, y=DROP, s=0.9)], moves=[mv("jump", 0.0, 0.25, h=40), mv("fall", 0.25, ("net", 0.25), x=520, y=1350, s=1.6),
                                                   mv("bounce", ("net", 0.25), "end", h=110)],
     sfx=[(0.0, "wind", 0.6), (("net", 0.25), "boing", 0.7)], follow=dict(z=1.05, lag=0.15, x_bias=0.6, dy=40, hs=1.6, zin=0.2),
     notes="Free fall with the camera tracking down, bounces in the net")
shot("m_drop", M, ["They remembered their own fall lasting about a *third longer* than someone else's."],
     hero=[H(0, C.excited, x=560, y=1350, s=1.6)],
     extras=[ex(240, y=DROP, s=0.9, moves=[mv("fall", 1.0, 2.6, x=470, y=1350, s=1.5)])],
     icons=[dict(k="falls", x=600, y=640, at="remembered", s=0.75)], sfx=[("remembered", "page", 0.5), ("third", "ding", 0.5)],
     cam=[(0, 540, 900, 1.0), ("end", 560, 920, 1.05)], notes="Another person falls in the background; bars compare")
shot("m_hall", M, ["Fear packed in *more memories*,", "so it *felt* longer."],
     hero=[H(0, C.shocked, **MID)], icons=[dict(k="burst", x=540, y=900, at="memories", n=16, seed=7)],
     sfx=[("memories", "heartbeat", 0.5), ("felt", "sparkle", 0.5)], cam=[(0, 540, 860, 1.35), ("end", 540, 860, 1.2)],
     notes="Dense burst of photos")

# ============================================================================= REASON 3 (grey_loop)
M = "grey_loop"
shot("m_loop", M, ["Reason three: routine *deletes* days."],
     hero=[H(0, ST, x=320)], icons=[dict(k="plate", n="REASON 3", title=("ROUTINE", "DELETES DAYS"), x=680, y=500, at=0.1, s=0.72, col=(170, 176, 184))],
     sfx=[(0.0, "tock", 0.5), ("deletes", "glitch", 0.4)], cam=[(0, 520, 900, 1.1), ("end", 520, 900, 1.12)], notes="Grey chapter plate")
shot("m_loop", M, ["Same alarm.", "Same commute.", "Same *scroll*."],
     hero=[H(0, ST, x=-80), H("scroll", C.phone_record, x=540)], moves=[mv("walk", 0.0, ("scroll", 0.0), x=540)],
     extras=[ex(-80, y=1180, s=1.5, alpha=0.4, moves=[mv("walk", 0.0, ("scroll", 0.0), x=540)], keys=[("scroll", C.phone_record, {})]),
             ex(-80, y=1100, s=1.15, alpha=0.25, moves=[mv("walk", 0.0, ("scroll", 0.0), x=540)], keys=[("scroll", C.phone_record, {})])],
     sfx=[(0.0, "alarm", 0.4), ("commute", "step", 0.4), ("scroll", "swipe", 0.5)], cam=[(0, 480, 880, 1.1), ("end", 540, 880, 1.15)],
     notes="Hero and two see-through copies walk the exact same path")
shot("m_loop", M, ["Your brain saves it as *one* day...", "copy, *paste*."],
     hero=[H(0, C.phone_record, x=300)], icons=[dict(k="stack", x=700, y=560, at=0.1, s=0.9)],
     sfx=[("one", "copy", 0.5), ("paste", "copy", 0.6)], cam=[(0, 520, 880, 1.15), ("end", 560, 860, 1.25)], punches=["paste"],
     notes="Identical grey photos slide into one")
shot("m_gears", M, ["Fifty-two weeks get squeezed into a *handful* of memories."],
     hero=[H(0, C.hands_on_head, x=540)], icons=GEARS + [dict(k="days", x=540, y=560, at=0.0)],
     sfx=[(0.0, "ffwd", 0.4), ("handful", "deflate", 0.4)], cam=[(0, 540, 880, 1.15), ("end", 540, 860, 1.2)], notes="Conveyor of days")
shot("m_gears", M, ["One engineer has an even *bolder* theory."],
     hero=[H(0, C.confused, x=760)], moves=[mv("walk", 0.0, "end", x=520)],
     icons=GEARS + [lab("BOLD THEORY", y=420, at="bolder", col=(150, 80, 200))], sfx=[("bolder", "riser", 0.3)],
     follow=dict(z=1.12, x_bias=0.3), notes="Walks through the gears, curious")
shot("m_tower", M, ["As we age, our brains may process images more slowly...", "so we catch fewer mental *snapshots* each day,", "and life seems to play on *fast-forward*."],
     hero=[H(0, ST, x=220)], moves=[mv("blur", "fast-forward", "end")],
     icons=[dict(CLOCK, speed=3.0, h0=0), dict(k="frames", x=640, y=600, at="process", s=0.72)],
     sfx=[("snapshots", "shutter", 0.4), ("fast-forward", "ffwd", 0.5)], cam=[(0, 480, 880, 1.1), ("end", 480, 880, 1.14)],
     notes="Film strips: 12 snapshots at 8 vs 5 at 40; he goes fast-forward")

# ============================================================================= NEW THINGS + TWIST (kaleido)
M = "kaleido"
shot("m_city", M, ["But *new* things stand out."],
     hero=[H(0, ST, **FAR)], moves=[mv("walk", 0.0, "end", x=540, y=1300, s=2.0, f=1), mv("look", ("new", 0.0), "end", n=1)],
     icons=[dict(k="flash", at="new", col=(255, 230, 160))], sfx=[("new", "sparkle", 0.6)],
     cam=[(0, 540, 820, 1.0), ("end", 540, 880, 1.12)], notes="Colour floods in: he walks into a new city, looking around")
shot("m_city", M, ["In lab tests, something new seems to last *longer* than something familiar."],
     hero=[H(0, C.point_right, x=220, look=(1, -0.3))], icons=[dict(k="feels", x=640, y=600, at="lab", s=0.78)],
     sfx=[("lab", "page", 0.5), ("longer", "ding", 0.5)], cam=[(0, 480, 880, 1.1), ("end", 480, 880, 1.12)], notes="Oddball effect bars")
shot("m_city", M, ["That's why a great trip *flies by* while you're on it..."],
     hero=[H(0, C.excited, x=-100)], moves=[mv("run", 0.0, "end", x=1200)],
     extras=[ex(300, C.wave, y=1180, s=1.5, costume="friend"), ex(780, C.excited, y=1120, s=1.3, costume="pal")],
     icons=[dict(k="polaroid", text="day 1", sc=1, x=260, y=520, at=0.3, s=0.6, rot=-8), dict(k="polaroid", text="day 2", sc=3, x=540, y=480, at=0.8, s=0.6, rot=5),
            dict(k="polaroid", text="day 3", sc=2, x=820, y=530, at=1.3, s=0.6, rot=-4)],
     sfx=[(0.3, "shutter", 0.4), (0.8, "shutter", 0.4), (1.3, "shutter", 0.4), ("flies", "whoosh", 0.5)],
     follow=dict(z=1.05, x_bias=0.55), notes="Sprints across the city, photos snapping as he goes")
shot("m_hall", M, ["but feels *huge* when you look back."],
     hero=[H(0, ST, x=540, **FAR)], moves=[mv("walk", 0.0, ("huge", 0.0), x=540, y=1300, s=2.0, f=1), mv("spin", ("huge", 0.0), "end", n=0.5)],
     icons=[dict(k="burst", x=540, y=900, at="huge", n=14, seed=11)], sfx=[("huge", "magic", 0.5)],
     cam=[(0, 540, 840, 1.05), ("end", 540, 880, 1.15)], notes="Walks back through the hallway, turns to see the wall of trip photos")
shot("m_hall", M, ["Every new day left behind a *pile* of memories."],
     hero=[H(0, C.excited, x=540)], moves=[mv("hop", "pile", ("pile", 0.6), h=24, n=2)],
     icons=[dict(k="polaroid", text="day 1", sc=1, x=300, y=640, at=0.1, s=0.55, rot=-8), dict(k="polaroid", text="day 2", sc=3, x=360, y=560, at=0.3, s=0.55, rot=6),
            dict(k="polaroid", text="day 3", sc=2, x=760, y=620, at=0.5, s=0.55, rot=-5), dict(k="polaroid", text="day 4", sc=5, x=720, y=520, at=0.7, s=0.55, rot=7),
            dict(k="counter", a=0, b=73, x=540, y=380, at="pile", s=0.7)],
     sfx=[(0.1, "shutter", 0.3), (0.3, "shutter", 0.3), (0.5, "shutter", 0.3), (0.7, "shutter", 0.3), ("pile", "sparkle", 0.5)],
     cam=[(0, 540, 880, 1.15), ("end", 540, 860, 1.2)], notes="Trip photos stack up; memory counter climbs")
shot("m_hall", M, ["Psychologist Claudia Hammond calls it the *holiday paradox*."],
     hero=[H(0, C.present, x=380)], icons=[lab("THE HOLIDAY PARADOX", y=420, at="holiday", col=(240, 150, 40), size=50),
                                           dict(k="polaroid", text="the trip!", sc=1, x=740, y=780, at="holiday", s=0.85, rot=6)],
     sfx=[("holiday", "stamp", 0.5)], cam=[(0, 540, 880, 1.15), ("end", 560, 880, 1.2)], notes="Named, with the trip photo")

# ============================================================================= FIXES + ENDING (time_swell)
M = "time_swell"
shot("m_hill", M, ["So how do you make 2027 feel *long*?"],
     hero=[H(0, ST, **FAR)], moves=[mv("walk", 0.0, "end", x=420, y=1300, s=2.0, f=1)],
     icons=[dict(k="counter", a=2026, b=2027, x=860, y=340, at="2027", s=0.75)], sfx=[("long", "bong", 0.4)],
     cam=[(0, 600, 860, 1.0), ("end", 540, 880, 1.1)], notes="Dawn hilltop, giant hourglass; he walks up toward us")
shot("m_city", M, ["One: do *firsts*.", "A new place, a new route, a new person."],
     hero=[H(0, C.wave, x=380)], extras=[ex(820, C.wave, y=1260, s=1.9, costume="friend", moves=[mv("walk", 0, 1.4, x=700)])],
     icons=[dict(k="fix", n=1, l1="DO FIRSTS", l2="place · route · person", x=540, y=460, at=0.0, s=0.8, col=(240, 150, 40))],
     sfx=[(0.0, "pop", 0.5), ("person", "chime", 0.4)], cam=[(0, 560, 880, 1.08), ("end", 560, 880, 1.12)], notes="He meets someone new")
shot("m_loop", M, ["Two: break the loop.", "Even take a *different way* home."],
     hero=[H(0, ST, x=200)], moves=[mv("walk", 0.0, ("different", 0.0), x=460), mv("spin", ("different", 0.0), ("different", 0.5), n=0.5),
                                    mv("run", ("different", 0.5), "end", x=540, **FAR, f=1)],
     extras=[ex(80, alpha=0.4, y=1180, s=1.5, moves=[mv("walk", 0.0, "end", x=1200)]), ex(-100, alpha=0.3, y=1100, s=1.15, moves=[mv("walk", 0.2, "end", x=1150)])],
     icons=[dict(k="fix", n=2, l1="BREAK THE LOOP", l2="take a new way home", x=540, y=430, at=0.0, s=0.8, col=GRN), dict(k="tint", col=(255, 220, 160), a=20, at="different")],
     sfx=[("different", "whoosh_up", 0.5)], cam=[(0, 480, 880, 1.08), ("end", 540, 860, 1.1)], notes="Copies keep walking the loop; he turns and runs off into depth")
shot("m_tower", M, ["Three: put the phone *down*...", "so the moment actually gets *recorded*."],
     hero=[H(0, C.phone_record, x=420), H("down", ST, x=420), H("recorded", C.excited, x=420)], moves=[mv("look", ("down", 0.2), ("recorded", 0.0), n=1)],
     icons=[dict(CLOCK, speed=0.2, h0=0), dict(k="fix", n=3, l1="PHONE DOWN", l2="let it record", x=540, y=930, at=0.0, s=0.7, col=BLUE, until=("recorded", -0.1)),
            dict(k="burst", x=420, y=900, at="recorded", n=8, seed=5)],
     sfx=[("down", "click", 0.5), ("recorded", "shutter", 0.6)], cam=[(0, 500, 880, 1.12), ("end", 480, 880, 1.2)], notes="Lowers the phone, looks around; photos pop")
shot("m_hall", M, ["Four: mark your days.", "*One photo*, one line, every night."],
     hero=[H(0, ST, x=200), H("photo", C.point_right, x=420, look=(1, -0.3))], moves=[mv("walk", 0.0, ("photo", 0.0), x=420)],
     icons=[dict(k="fix", n=4, l1="MARK YOUR DAYS", l2="1 photo + 1 line", x=540, y=420, at=0.0, s=0.75, col=RED),
            dict(k="polaroid", text="dec 24", sc=5, x=760, y=820, at="photo", s=0.75, rot=4)],
     sfx=[("photo", "shutter", 0.6)], follow=dict(z=1.1, x_bias=0.35), notes="Hangs tonight's photo on the wall")
shot("m_gears", M, ["You can't add more hours to your year..."],
     hero=[H(0, C.sad, x=540)], moves=[mv("look", 0.0, "end", n=0.5)],
     icons=[dict(GEARS[0], speed=0.15), dict(GEARS[1], speed=-0.12)], sfx=[(0.0, "tock", 0.4)],
     cam=[(0, 540, 820, 1.0), ("end", 540, 860, 1.15)], notes="The gears slow down; he looks up at them")
shot("m_hill", M, ["but you can add more *memories*."],
     hero=[H(0, C.confident, x=420)], moves=[mv("jump", "memories", ("memories", 0.8), h=150)],
     icons=[dict(k="burst", x=420, y=900, at="memories", n=14, seed=2)], sfx=[("memories", "sparkle", 0.6), ("memories", "whoosh_up", 0.4)],
     cam=[(0, 500, 900, 1.15), ("end", 520, 880, 1.1)], notes="Jumps; memories burst into the dawn")
shot("m_hill", M, ["And that's how a year feels *long*."],
     hero=[H(0, C.excited, x=420)], moves=[mv("run", 0.0, ("long", 0.0), x=640, **FAR), mv("cheer", ("long", 0.0), "end", n=2)],
     sfx=[("long", "bong", 0.5)], cam=[(0, 540, 880, 1.1), ("end", 620, 820, 1.0)], notes="Runs up to the hourglass and cheers")
shot("m_hill", M, ["So tell me:", "what's *one* memory you'll keep from 2026?"],
     hero=[H(0, C.point_right, x=640, look=(-0.6, -0.2), **FAR), H("memory", C.present, x=640, **FAR)], moves=[mv("walk", 0.0, "end", x=520, y=1300, s=2.0, f=1)],
     icons=[dict(k="bubble", text="one memory from 2026?", x=640, y=640, at="memory", s=0.85)], sfx=[("memory", "pop", 0.5)],
     cam=[(0, 600, 820, 1.0), ("end", 540, 880, 1.15)], notes="Walks back down toward camera and asks the viewer")
shot("m_tower", M, [("LOWKEY EXPLAINED.", "Lowkey explained.")],
     hero=[H(0, C.wave, k=0.6)], icons=[dict(CLOCK, speed=0.05, h0=0), dict(k="sign", x=540, y=880, at=0.0, s=0.85)],
     sfx=[(0.0, "chime", 0.6)], cam=[(0, 540, 900, 1.08), ("end", 540, 900, 1.08)], notes="Sign-off under the clock")
