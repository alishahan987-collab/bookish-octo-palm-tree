"""
Episode 8 - Are You Actually Smart?  (3:00; creator's script; Dunning-Kruger)
Look: notebook doodle (envs8). Narrator Fenrir. Captions on. Sign-off: LOWKEY EXPLAINED.
"""
import math
import numpy as np
from PIL import Image
import character as C
import world as WD
import props as PR
import sound as SND
import envs8  # noqa: F401
import kit
from kit import V, VS, pop, labh, hud, head_xy, shake_cam, hero_track, hud_scale
import ep04_own_voice as E4
import ep06_spotlight as E6
import ep07_read_minds as E7
from engine import Beat, N

TITLE = "Are You Actually Smart?"
HOOKS = ["What if the people who think they're incredibly intelligent are the least aware of how little they know?",
         "Two people take the same test. The confident one fails. The uncertain one aces it.",
         "Once you understand this, you might start questioning how smart you really are."]
HOOK_CHOICE = "1 — a reversal that pokes the viewer's self-image within 10 seconds."
SOURCES = [
    "Kruger & Dunning (1999), 'Unskilled and unaware of it: how difficulties in recognizing one's own incompetence lead to inflated self-assessments', Journal of Personality and Social Psychology 77(6), 1121–1134 (bottom-quartile participants scored around the 12th percentile but estimated around the 62nd)",
    "Dunning (2011), 'The Dunning–Kruger effect: on being ignorant of one's own ignorance', Advances in Experimental Social Psychology 44, 247–296",
    "Ehrlinger, Johnson, Banner, Dunning & Kruger (2008), 'Why the unskilled are unaware', Organizational Behavior and Human Decision Processes 105(1), 98–121",
]
YT_TITLE = "Are You Actually Smart? (The Dunning-Kruger Effect)"
YT_DESCRIPTION = """What if the people who think they're incredibly intelligent are the least aware of how little they know?

In 1999, psychologists Justin Kruger and David Dunning found that people with weaker skills in an area often overestimate their abilities — in their tests, the lowest scorers (around the 12th percentile) guessed they'd done better than most (around the 62nd). The same gap in knowledge that causes mistakes also hides them.

But it doesn't mean every confident person is stupid, or every insecure person is a genius. Judging your own ability accurately is a skill in itself.

Three questions: Can you admit when you're wrong? Can you change your mind with new evidence? Are you comfortable saying "I don't know"?

Sources: Kruger & Dunning (1999); Dunning (2011); Ehrlinger et al. (2008).

Lowkey Explained."""
HASHTAGS = ["#psychology", "#dunningkruger", "#intelligence", "#selfimprovement", "#brain", "#animation", "#stickman", "#lowkeyexplained"]

LEAD, GAP, TARGET = 0.08, 0.18, None
FADE_IN, FADE_OUT = 0.05, 0.8
LUFS = -14.0
CAPTIONS = False          # creator asked: no burned-in subtitles
SND.VOICES["N"] = ("am_fenrir", 1.12)
SND.MUSIC_GAIN = 0.17
SND.PREROLL = 0.06
MUSIC_DROPS = []

HX, HY, HS = 540, 1300, 2.0
INK, WHITE = kit.INK, kit.WHITE
YEL, PINK, MINT, BLUE = envs8.YEL, envs8.PINK, envs8.MINT, envs8.BLUE
RED, GRN, ORG = (226, 64, 70), (44, 170, 100), (244, 126, 36)
BEATS = []
R = E6.R
ST = C.stand
CONF = "pal"                      # the over-confident test taker


def mk(fn, x=HX, s=HS, y=HY, **kw):
    return fn(x=x, y=y, scale=s, **kw)


def H(w, fn, **kw):
    return (w, fn, kw)


# ----------------------------------------------------------------------------- props
def test_paper(v, grade, score, col, tl):
    v.rr(-120, -160, 120, 160, 6, WHITE, INK, 5)
    for j in range(6):
        v.line([(-90, -90 + j * 40), (60 - 25 * (j % 2), -90 + j * 40)], (180, 186, 196), 6)
        mark = "x" if (grade in ("F", "D") and j % 3 != 0) or (grade == "A" and j == 4) else "v"
        cx, cy = 90, -90 + j * 40
        if tl > 0.15 * j:
            if mark == "v":
                v.line([(cx - 12, cy), (cx - 3, cy + 10), (cx + 14, cy - 12)], GRN, 6)
            else:
                v.line([(cx - 10, cy - 10), (cx + 10, cy + 10)], RED, 6)
                v.line([(cx - 10, cy + 10), (cx + 10, cy - 10)], RED, 6)
    if tl > 1.0:
        u = min(1, (tl - 1.0) / 0.3)
        v.ell(70, -120, 56 * u, 50 * u, None, col, 7)
        v.text(70, -122, grade, 60 * u + 1, col)
        v.text(-50, 130, score, 34, col)


def dk_chart(v, tl, show_actual):
    v.rr(-300, -230, 300, 230, 12, WHITE, INK, 6)
    v.text(0, -196, "PERCENTILE", 28, INK)
    base, top = 180, -150
    qs = [("BOTTOM 25%", 12, 62), ("2nd", 37, 54), ("3rd", 63, 66), ("TOP 25%", 87, 74)]
    for i, (lab, act, est) in enumerate(qs):
        x = -210 + i * 140
        u = WD.clip01(tl / 0.8)
        h_est = (base - top) * est / 100 * u
        v.rr(x - 40, base - h_est, x - 4, base, 4, YEL, INK, 3)
        if show_actual:
            ua = WD.clip01((tl - show_actual) / 0.8)
            h_act = (base - top) * act / 100 * ua
            v.rr(x + 4, base - h_act, x + 40, base, 4, BLUE, INK, 3)
        v.text(x, base + 26, lab, 18, INK)
    v.rr(-280, -170, -250, -150, 3, YEL, INK, 2)
    v.text(-180, -160, "THOUGHT", 20, INK)
    if show_actual:
        v.rr(-80, -170, -50, -150, 3, BLUE, INK, 2)
        v.text(10, -160, "ACTUAL", 20, INK)


def journal(v):
    v.rr(-160, -210, 160, 210, 8, WHITE, INK, 6)
    v.rr(-160, -210, 160, -130, 8, (60, 64, 80), None)
    v.text(0, -170, "J. PERS. SOC. PSYCH.", 22, WHITE)
    v.text(0, -90, "Unskilled and", 32, INK, WD.FONT_HAND)
    v.text(0, -50, "Unaware of It", 32, INK, WD.FONT_HAND)
    v.text(0, 0, "Kruger & Dunning", 24, (110, 110, 120))
    v.text(0, 40, "1999", 40, RED)
    for j in range(3):
        v.line([(-110, 90 + j * 30), (110 - 30 * j, 90 + j * 30)], (190, 194, 204), 6)


def qtree(v, tl, depth):
    """A 'knowledge' tree whose branches keep splitting into question marks."""
    def branch(x, y, ang, ln, d, t0):
        if d > depth or tl < t0:
            return
        u = WD.clip01((tl - t0) / 0.35)
        x2, y2 = x + math.sin(ang) * ln * u, y - math.cos(ang) * ln * u
        v.line([(x, y), (x2, y2)], (110, 120, 150), max(2, 9 - 2 * d))
        if u >= 1:
            if d == depth or tl < t0 + 0.35 + 0.3:
                v.text(x2, y2 - 18, "?", 30 + 6 * (depth - d), [RED, ORG, (140, 100, 220)][d % 3])
            branch(x2, y2, ang - 0.55, ln * 0.7, d + 1, t0 + 0.35)
            branch(x2, y2, ang + 0.55, ln * 0.7, d + 1, t0 + 0.45)
    branch(0, 200, 0, 150, 0, 0)


def qcard(v, n, text, on):
    v.rr(-330, -60, 330, 60, 18, YEL if on else WHITE, INK, 5)
    v.ell(-270, 0, 36, 36, ORG if on else (220, 220, 226), INK, 4)
    v.text(-270, 0, str(n), 40, WHITE)
    v.text(30, 0, text, 32, INK, WD.FONT_HAND)


def flip_arrow(v, tl, flip_at):
    u = WD.clip01((tl - flip_at) / 0.5) if flip_at is not None else 0
    ang = math.pi * WD.smooth(u)
    v.rr(-220, -70, 220, 70, 20, WHITE, INK, 5)
    for i, (txt, col) in enumerate((("OLD OPINION", (150, 150, 160)), ("NEW EVIDENCE", GRN))):
        v.text(-110 + 220 * i, -100, txt, 22, col)
    cx = 0
    dx = 120 * math.cos(ang)
    v.line([(cx - dx, 0), (cx + dx, 0)], RED if u < 0.5 else GRN, 14)
    tip = cx + dx
    s = 1 if math.cos(ang) > 0 else -1
    v.poly([(tip, -26), (tip + 40 * s, 0), (tip, 26)], RED if u < 0.5 else GRN, None)


def signoff(v, tl):
    v.rr(-340, -90, 340, 90, 24, YEL, INK, 7)
    v.text(0, 0, "LOWKEY EXPLAINED.", 56, INK)


def icon(f, cam, it, t, T, S):
    k = it["k"]
    at = R(T, it.get("at", 0.0))
    until = R(T, it.get("until"))
    if k in ("test", "dk", "journal", "qtree", "qcard", "flip", "signoff"):
        if t < at or (until is not None and t > until + 0.25):
            return
        tl = t - at
        u = pop(t, at, 0.35)
        x, y, s = it.get("x", 540), it.get("y", 600), it.get("s", 1.0)
        boost = 1.0 if k in ("qcard", "signoff") else 1.35
        v = V(f, cam, x, y + 6 * math.sin(t * 2 + x), 620, s * u * boost, rot=it.get("rot", 0))
        if k == "test":
            test_paper(v, it["grade"], it["score"], it.get("col", RED), tl)
        elif k == "dk":
            dk_chart(v, tl, R(T, it["actual"]) - at if it.get("actual") is not None else None)
        elif k == "journal":
            journal(v)
        elif k == "qtree":
            qtree(v, tl, it.get("depth", 3))
        elif k == "qcard":
            qcard(v, it["n"], it["text"], t > R(T, it.get("on", 999)))
        elif k == "flip":
            flip_arrow(v, tl, R(T, it["flip"]) - at if it.get("flip") is not None else None)
        elif k == "signoff":
            signoff(v, tl)
        v.done()
        return
    E7.icon(f, cam, it, t, T, S)


# ----------------------------------------------------------------------------- shot builder
def shot(env, music, lines, hero=(), icons=(), extras=None, cam=None, sfx=(), walks=(), shake=None, until=None, labels=(),
         drop=False, notes=""):
    n = len(BEATS) + 1
    if isinstance(lines, str):
        lines = [lines]
    lns = [N(x[0], say=x[1]) if isinstance(x, tuple) else N(x) for x in lines]

    def build(T):
        keys = [(R(T, w), mk(fn, **kw), "io") for (w, fn, kw) in hero]
        cams = [(R(T, w), *c) for (w, *c) in (cam or [(0, 540, 900, 1.08), ("end", 540, 900, 1.16)])]
        if shake:
            cams = shake_cam(cams, R(T, shake[0]), R(T, shake[1]), amp=shake[2] if len(shake) > 2 else 7, seed=n)
        if drop:
            MUSIC_DROPS.append((T.b.start - 0.05, T.b.start + 0.7))
        d = dict(cam=cams, sfx=[(R(T, w), nm, g) for (w, nm, g) in sfx])
        if keys:
            d["hero"] = hero_track(keys, walks=[(R(T, a), R(T, b), x0, x1) for (a, b, x0, x1) in walks])
        if extras:
            d["extras"] = E6.crowd(extras)(T)
        return d

    def over(f, cam, t, T, S):
        for it in icons:
            icon(f, cam, it, t, T, S)
        for lb in labels:
            txt, x, y, at = lb[:4]
            labh(f, cam, txt, x, y, t, R(T, at), lb[4] if len(lb) > 4 else "dark", lb[5] if len(lb) > 5 else 52, rot=lb[6] if len(lb) > 6 else 0)

    BEATS.append(Beat(f"s{n:02d}", music, env, lns, build, over=over, music=music, until=until, pad=0.1, notes=dict(action=notes)))


def two_takers(conf_pose=ST, conf_kw=None, me_pose=ST, me_kw=None):
    return [(760, CONF, conf_pose, dict(facing=-0.4, **(conf_kw or {})))]


# ============================================================================= HOOK 0:00–0:20 (page, mystery)
M = "mystery"
shot("nb_page", M, ["What if I told you that some people who think they're incredibly *intelligent*..."],
     hero=[H(0, ST, x=300, facing=0.5, look=(1, 0))],
     extras=[(760, CONF, C.confident, dict(facing=-0.4, mouth="smile", mouth_k=1.0, brow_angle=0.8))],
     labels=[("GENIUS?", 760, 520, "intelligent", "yellow", 54, -6)], sfx=[(0.0, "whoosh", 0.4), ("intelligent", "sparkle", 0.5)],
     cam=[(0, 540, 900, 1.25), ("end", 600, 900, 1.08)], notes="A smug 'genius' strikes a pose")
shot("nb_page", M, ["Are actually the *least* aware of how little they know?"],
     hero=[H(0, ST, x=300, facing=0.5, look=(1, 0), brow_tilt=1.0)],
     extras=[(760, CONF, C.confident, dict(facing=-0.4, mouth="smile", mouth_k=1.0))],
     icons=[dict(k="mark", kind="?", x=760, y=600, at="least", size=50)], labels=[("LEAST AWARE", 540, 260, "least", "red", 56)],
     sfx=[("least", "wahwah", 0.3)], notes="...least aware")
shot("nb_page", M, ["And what if the people who constantly *question* their intelligence..."],
     hero=[H(0, C.think, x=420, look=(0, -1)), H("question", C.confused, x=420)],
     icons=[dict(k="mark", kind="?", x=320, y=620, at=0.4, size=30), dict(k="mark", kind="?", x=540, y=560, at=0.7, size=36),
            dict(k="mark", kind="?", x=600, y=700, at=1.0, size=26)], sfx=[("question", "pop", 0.4)], notes="Our hero doubts himself")
shot("nb_page", M, ["Are sometimes the ones who understand the *most*?"],
     hero=[H(0, C.confused, x=420), H("most", ST, x=420, brow_raise=0.8, eye_size=1.3)],
     icons=[dict(k="burst", x=420, y=700, at="most")], labels=[("UNDERSTANDS MOST", 540, 260, "most", "green", 52)],
     sfx=[("most", "chime", 0.5)], notes="Twist")
shot("nb_page", M, ["There's a psychological phenomenon that *explains* this."],
     hero=[H(0, C.present)], icons=[dict(k="brain", x=540, y=540, s=1.1, at=0.2, mood="happy")], sfx=[(0.2, "magic", 0.4)],
     cam=[(0, 540, 880, 1.15), ("end", 540, 880, 1.05)], notes="The brain appears")
shot("nb_page", M, ["And once you understand it, you might start questioning how smart you *really* are."],
     hero=[H(0, ST, look=(0, 0)), H("really", C.point_right, arms=((-22, -12), (60, 40)), look=(0, 0), brow_raise=0.8)],
     labels=[("ARE YOU ACTUALLY SMART?", 540, 250, "questioning", "yellow", 54)], sfx=[("really", "stamp", 0.6)],
     cam=[(0, 540, 900, 1.08), ("end", 540, 840, 1.5)], until=None, notes="He points straight at the viewer")

# ============================================================================= PART 1 THE ILLUSION 0:20–0:55 (exam, quirky)
M = "quirky"
shot("nb_exam", M, ["Imagine two people taking the same difficult *test*."],
     hero=[H(0, C.stand, x=320, facing=0.4, look=(0.6, 0.5))],
     extras=[(760, CONF, ST, dict(facing=-0.4, look=(-0.6, 0.5)))],
     icons=[dict(k="test", x=320, y=820, s=0.55, at="test", grade="", score="", col=RED), dict(k="test", x=760, y=820, s=0.55, at="test", grade="", score="")],
     sfx=[("test", "page", 0.6)], notes="Two students, same exam")
shot("nb_exam", M, ["The first person finishes *quickly*, smiles confidently, and believes they got almost everything right."],
     hero=[H(0, C.think, x=320, look=(0.4, 0.6))],
     extras=[(760, CONF, C.confident, dict(facing=-0.4, mouth="smile", mouth_k=1.0, happy_eyes=1.0))],
     icons=[dict(k="tb", who=0, text="nailed it. 100%.", at="smiles", size=34), dict(k="clock", x=540, y=420, s=0.7, speed=6.0)],
     sfx=[("quickly", "whoosh", 0.4), ("smiles", "ding", 0.4)], cam=[(0, 540, 900, 1.08), ("smiles", 700, 860, 1.35), ("end", 700, 860, 1.38)],
     notes="The confident one finishes fast, smug")
shot("nb_exam", M, ["The second person *struggles*, questions every answer, and leaves feeling completely uncertain."],
     hero=[H(0, C.think, x=320, look=(0.4, 0.6)), H("questions", C.hands_on_head, x=320), H("uncertain", C.sad, x=320)],
     extras=[(760, CONF, C.confident, dict(facing=-0.4))],
     icons=[dict(k="sweat", at=0.3), dict(k="tb", text="is #4 right? wait...", at="questions", size=32)],
     sfx=[("struggles", "deflate", 0.4)], cam=[(0, 380, 860, 1.35), ("end", 400, 880, 1.3)], notes="Our hero struggles and doubts")
shot("nb_exam", M, ["But here's the *twist*."],
     hero=[H(0, ST, x=320, brow_raise=0.8)], extras=[(760, CONF, C.confident, dict(facing=-0.4))],
     sfx=[(0.0, "scratch", 0.6), ("twist", "bass_drop", 0.5)], cam=[(0, 540, 900, 1.3), ("end", 540, 900, 1.05)], drop=True, notes="Record scratch")
shot("nb_exam", M, ["The confident person performs *terribly*."],
     hero=[H(0, ST, x=320, look=(1, 0))], extras=[(760, CONF, C.shocked, dict(facing=-0.4))],
     icons=[dict(k="test", x=760, y=560, s=0.95, at=0.0, grade="F", score="32%", col=RED)], sfx=[(1.0, "stamp", 0.6), (1.1, "wahwah", 0.3)],
     cam=[(0, 760, 760, 1.4), ("end", 760, 780, 1.35)], notes="Big red F")
shot("nb_exam", M, ["And the uncertain person scores significantly *higher*."],
     hero=[H(0, C.shocked, x=320), H("higher", C.excited, x=320)], extras=[(760, CONF, C.sad, dict(facing=-0.4))],
     icons=[dict(k="test", x=320, y=560, s=0.95, at=0.0, grade="A", score="91%", col=GRN), dict(k="burst", x=320, y=560, at=("higher", 0.1), col=YEL)],
     sfx=[(1.0, "stamp", 0.6), ("higher", "chime", 0.6)], cam=[(0, 320, 760, 1.4), ("end", 340, 800, 1.3)], notes="Green A")
shot("nb_exam", M, ["*Why*?"], hero=[H(0, C.confused, x=540)], icons=[dict(k="mark", kind="?", x=540, y=640, at=0.05, size=70)],
     sfx=[(0.0, "pop", 0.6)], cam=[(0, 540, 860, 1.5), ("end", 540, 860, 1.55)], notes="Why?")
shot("nb_library", M, ["Because intelligence isn't just about *knowing* things."],
     hero=[H(0, C.present)], labels=[("KNOWING THINGS", 540, 260, "knowing", "blue", 54)], sfx=[("knowing", "page", 0.6)],
     notes="Library: knowledge")
shot("nb_library", M, ["It's also about recognizing what you *don't* know."],
     hero=[H(0, C.think, look=(0, -1)), H("don't", C.point_self, brow_raise=0.7)],
     labels=[("KNOWING WHAT YOU DON'T", 540, 260, "don't", "green", 50)], icons=[dict(k="magnifier", x=540, y=760, at="recognizing", s=1.0)],
     sfx=[("don't", "ding", 0.5)], until=None, notes="...and knowing what you don't")

# ============================================================================= PART 2 THE PSYCHOLOGY 0:55–1:35 (research, discovery)
M = "discovery"
shot("nb_research", M, ["In *1999*, psychologists David Dunning and Justin Kruger published a famous *study*."],
     hero=[H(0, ST, x=280, facing=0.5, look=(1, -0.3))], icons=[dict(k="journal", x=720, y=620, s=1.0, at=0.1, rot=-3)],
     sfx=[(0.1, "page", 0.7), ("study", "ding", 0.4)], notes="The 1999 paper: 'Unskilled and Unaware of It'")
shot("nb_research", M, ["They discovered something *fascinating*."],
     hero=[H(0, C.excited, x=280)], icons=[dict(k="journal", x=720, y=620, s=1.0, at=-1.0, rot=-3), dict(k="burst", x=720, y=620, at="fascinating")],
     sfx=[("fascinating", "sparkle", 0.5)], cam=[(0, 720, 700, 1.4), ("end", 540, 880, 1.06)], notes="Excited")
shot("nb_research", M, ["People with weaker skills in certain areas often *overestimate* their abilities."],
     hero=[H(0, C.point_right, x=240, arms=((-22, -12), (96, 90)))],
     icons=[dict(k="dk", x=700, y=640, s=1.0, at=0.1)], labels=[("OVERESTIMATE", 540, 230, "overestimate", "red", 52)],
     sfx=[(0.1, "riser", 0.3), ("overestimate", "stamp", 0.5)], notes="Chart: what each group THOUGHT")
shot("nb_research", M, ["*Why*?"], hero=[H(0, C.confused, x=240)],
     icons=[dict(k="dk", x=700, y=640, s=1.0, at=-2.0, actual=0.05), dict(k="mark", kind="?", x=240, y=640, at=0.05, size=50)],
     sfx=[(0.05, "deflate", 0.5)], notes="ACTUAL bars appear: bottom group ~12th vs thought ~62nd")
shot("nb_research", M, ["Because the same lack of knowledge that makes them perform poorly can also prevent them from recognizing their *mistakes*."],
     hero=[H(0, C.think, x=300, look=(1, -0.4))],
     extras=[(760, CONF, C.confident, dict(facing=-0.4, mouth="smile", mouth_k=1.0))],
     icons=[dict(k="tb", who=0, text="no mistakes here!", at="poorly", size=32), dict(k="mark", kind="x", x=700, y=900, at="mistakes", size=40),
            dict(k="mark", kind="x", x=840, y=980, at=("mistakes", 0.15), size=34)],
     sfx=[("mistakes", "buzz", 0.4)], notes="Mistakes he can't see")
shot("nb_page", M, ["Think about it.", "If you don't understand a subject, how would you know how much you're *missing*?"],
     hero=[H(0, C.think, look=(0, -1)), H("missing", C.shocked)],
     icons=[dict(k="test", x=540, y=560, s=0.8, at="subject", grade="?", score="???", col=(140, 100, 220))],
     sfx=[("missing", "bass_drop", 0.5)], notes="A test you can't even grade")
shot("nb_page", M, ["This became known as the *Dunning-Kruger effect*.", ],
     hero=[H(0, C.present)], labels=[("THE DUNNING-KRUGER EFFECT", 540, 270, "dunning-kruger", "yellow", 56)],
     sfx=[("dunning-kruger", "stamp", 0.7)], cam=[(0, 540, 860, 1.3), ("end", 540, 900, 1.06)], notes="Title stamp")
shot("nb_page", M, ["But there's an important *detail*."], hero=[H(0, C.point_right, arms=((-22, -12), (150, 160)))],
     icons=[dict(k="mark", kind="!", x=700, y=560, at="detail", size=50)], sfx=[("detail", "ding", 0.5)], notes="!")
shot("nb_exam", M, ["It doesn't mean every *confident* person is stupid."],
     hero=[H(0, ST, x=320, facing=0.4)], extras=[(760, "friend", C.confident, dict(facing=-0.4, mouth="smile", mouth_k=0.8))],
     icons=[dict(k="test", x=760, y=560, s=0.8, at=0.1, grade="A", score="95%", col=GRN)], sfx=[(1.1, "chime", 0.4)],
     notes="Confident AND right")
shot("nb_exam", M, ["And it doesn't mean every *insecure* person is intelligent."],
     hero=[H(0, ST, x=320, facing=0.4)], extras=[(760, "mom", C.cringe, dict(facing=-0.4))],
     icons=[dict(k="test", x=760, y=560, s=0.8, at=0.1, grade="D", score="48%", col=RED)], sfx=[(1.1, "buzz", 0.4)], notes="Insecure AND wrong")
shot("nb_page", M, ["It means accurately judging your own ability is itself a *skill*."],
     hero=[H(0, C.confident)], labels=[("SELF-ASSESSMENT = A SKILL", 540, 260, "skill", "green", 50)], sfx=[("skill", "chime", 0.6)],
     until=None, notes="The real lesson")

# ============================================================================= PART 3 THE OTHER SIDE 1:35–2:10 (night, curious)
M = "curious"
shot("nb_night", M, ["Now consider the *opposite* situation."], hero=[H(0, ST, x=540)], sfx=[(0.0, "whoosh", 0.4)],
     cam=[(0, 540, 900, 1.2), ("end", 540, 900, 1.06)], notes="Night study desk")
shot("nb_night", M, ["You study something *deeply*."],
     hero=[H(0, C.stand, look=(0.3, 0.9), lean=8, arms=(C.ik((10, 44), -1), C.ik((26, 46), 1)))], sfx=[(0.1, "page", 0.6), (0.9, "page", 0.5)],
     notes="Deep study, pages turning")
shot("nb_night", M, ["The more you learn, the more *complicated* it becomes."],
     hero=[H(0, C.think, x=300, look=(1, -0.6))], icons=[dict(k="qtree", x=720, y=620, s=1.1, at=0.1, depth=2)],
     sfx=[(0.4, "pop", 0.4), (0.8, "pop", 0.4)], notes="A tree of questions starts growing")
shot("nb_night", M, ["You discover *exceptions*, unanswered questions, and things you never knew existed."],
     hero=[H(0, C.think, x=300, look=(1, -0.6)), H("existed", C.shocked, x=300)], icons=[dict(k="qtree", x=720, y=620, s=1.1, at=-1.4, depth=4)],
     sfx=[("exceptions", "pop", 0.4), ("existed", "pop", 0.4)], notes="The tree keeps splitting")
shot("nb_night", M, ["Suddenly, what once seemed *simple* becomes incredibly complex."],
     hero=[H(0, C.hands_on_head, x=300)], icons=[dict(k="qtree", x=720, y=620, s=1.1, at=-3.0, depth=5)],
     labels=[("SIMPLE?", 540, 240, "simple", "light", 52, -4)], sfx=[("complex", "riser", 0.4)], shake=("complex", "end", 4), notes="Overwhelming")
shot("nb_night", M, ["And you begin *questioning* yourself."], hero=[H(0, C.sad, x=540)], icons=[dict(k="tb", text="do I really know this?", at=0.2, size=32)],
     sfx=[(0.2, "deflate", 0.4)], notes="Self-doubt")
shot("nb_library", M, ["This is why genuine *expertise* can sometimes come with greater awareness of uncertainty."],
     hero=[H(0, C.present, mouth="smile", mouth_k=0.5)], labels=[("EXPERTS SEE UNCERTAINTY", 540, 250, "expertise", "blue", 48)],
     sfx=[("expertise", "chime", 0.5)], notes="Expertise brings awareness")
shot("nb_library", M, ["The more you understand a subject, the more clearly you see its *limitations*."],
     hero=[H(0, C.think, look=(0, -1)), H("limitations", C.point_right, arms=((-22, -12), (150, 160)))],
     icons=[dict(k="magnifier", x=540, y=600, s=1.2, at="clearly")], sfx=[("limitations", "ding", 0.5)], until=None, notes="Seeing the edges of knowledge")

# ============================================================================= PART 4 SO, ARE YOU SMART? 2:10–2:45 (debate, drive)
M = "drive"
shot("nb_debate", M, ["So how do you know if you're actually *intelligent*?"], hero=[H(0, C.think, look=(0, -1))],
     labels=[("ARE YOU SMART?", 540, 330, "intelligent", "yellow", 56)], sfx=[(0.0, "whoosh_up", 0.4)], notes="The debate stage")
shot("nb_debate", M, ["Start with *three* questions."], hero=[H(0, C.present)],
     icons=[dict(k="qcard", n=i + 1, text=t, x=540, y=380 + i * 140, s=0.8, at=0.2 + 0.2 * i) for i, t in enumerate(("Can I admit I'm wrong?", "Can I change my mind?", "Can I say 'I don't know'?"))],
     sfx=[(0.2, "pop", 0.4), (0.4, "pop", 0.4), (0.6, "pop", 0.4)], notes="Three question cards")
shot("nb_debate", M, ["First: Can you admit when you're *wrong*, without immediately defending yourself?"],
     hero=[H(0, C.cross_arms, x=320, brow_angle=0.8), H("wrong", C.point_self, x=320, mouth="smile", mouth_k=0.5)],
     extras=[(760, "friend", C.present, dict(facing=-0.4, chatter=1.0))],
     icons=[dict(k="qcard", n=1, text="Can I admit I'm wrong?", x=540, y=380, s=0.8, at=-1, on="wrong"),
            dict(k="bubble", text="You're right, I was wrong.", x=320, y=640, at=("wrong", 0.3), style="light")],
     sfx=[("wrong", "ding", 0.5)], notes="He admits he was wrong")
shot("nb_debate", M, ["Second: Can you change your opinion when new *evidence* appears?"],
     hero=[H(0, C.think, x=320, look=(1, -0.4)), H("evidence", C.excited, x=320)],
     icons=[dict(k="flip", x=720, y=600, s=1.0, at=0.1, flip="evidence"), dict(k="qcard", n=2, text="Can I change my mind?", x=540, y=300, s=0.7, at=-1, on="evidence")],
     sfx=[("evidence", "whoosh", 0.6), ("evidence", "chime", 0.4)], notes="Opinion arrow flips with new evidence")
shot("nb_debate", M, [("Third: Are you comfortable saying, \"I don't know\"?", "Third: Are you comfortable saying, I don't know?")],
     hero=[H(0, ST), H("know", C.confused, mouth="smile", mouth_k=0.6)],
     icons=[dict(k="bubble", text="I don't know.", x=540, y=640, at="saying", style="yellow"),
            dict(k="qcard", n=3, text="Can I say 'I don't know'?", x=540, y=320, s=0.7, at=-1, on="know")],
     sfx=[("know", "ding", 0.5)], notes="'I don't know.' — said with a smile")
shot("nb_debate", M, ["Because intelligence isn't about *winning* every argument."],
     hero=[H(0, C.cross_arms, x=320, brow_angle=0.9)], extras=[(760, CONF, C.cross_arms, dict(facing=-0.4, brow_angle=0.9))],
     icons=[dict(k="mark", kind="x", x=540, y=560, at="winning", size=50)], labels=[("WINNING", 540, 300, "winning", "red", 52)],
     sfx=[("winning", "buzz", 0.5)], notes="Two stubborn debaters: winning isn't the point")
shot("nb_debate", M, ["It's about being willing to *change your mind* when reality proves you wrong."],
     hero=[H(0, C.cross_arms, x=320), H("change", C.present, x=320, mouth="smile", mouth_k=0.8)],
     extras=[(760, CONF, C.cross_arms, dict(facing=-0.4))],
     labels=[("CHANGE YOUR MIND", 540, 300, "change", "green", 52)], sfx=[("change", "chime", 0.6)], until=None,
     notes="He opens up and changes his mind")

# ============================================================================= ENDING 2:45–3:00 (page, emotional)
M = "emotional"
shot("nb_page", M, ["Here's something worth *remembering*.", "The goal isn't to *feel* intelligent."],
     hero=[H(0, ST, look=(0, -0.3)), H("feel", C.point_right, arms=((-22, -12), (150, 160)))], sfx=[(0.0, "chime", 0.4)],
     labels=[("NOT: FEEL SMART", 540, 260, "feel", "light", 50)], notes="Calm")
shot("nb_page", M, ["The goal is to become more *accurate* about the world...", "And about *yourself*."],
     hero=[H(0, C.present), H("yourself", C.point_self, mouth="smile", mouth_k=0.6)],
     labels=[("BE ACCURATE", 540, 260, "accurate", "green", 52)], sfx=[("yourself", "ding", 0.4)], notes="Be accurate")
shot("nb_page", M, ["Because sometimes, the biggest obstacle to intelligence...", "Is believing you already have *enough* of it.",
                    ("LOWKEY EXPLAINED.", "Lowkey explained.")],
     hero=[H(0, ST, look=(0, 0)), H("enough", ST, look=(0, 0), brow_raise=0.6, mouth="smile", mouth_k=0.4), H("lowkey", C.wave, k=0.6)],
     icons=[dict(k="signoff", x=540, y=500, s=1.0, at="lowkey")], sfx=[("enough", "bass_drop", 0.4), ("lowkey", "chime", 0.6)],
     cam=[(0, 540, 880, 1.2), ("enough", 540, 840, 1.45), ("lowkey", 540, 900, 1.05), ("end", 540, 900, 1.05)], until=None,
     notes="Sign-off card: LOWKEY EXPLAINED.")
