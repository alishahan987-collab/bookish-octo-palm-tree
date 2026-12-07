"""
Episode 7 - What If You Could Hear Everyone's Thoughts?  (3:00 thriller, creator's script; NO captions)
Moody cinematic sets (envs7), thought bubbles carry the story, horror twist in the mirror. Narrator Fenrir.
"""
import math
import numpy as np
from PIL import Image, ImageDraw
import character as C
import world as WD
import props as PR
import sound as SND
import envs7  # noqa: F401
import kit
from kit import V, VS, pop, labh, hud, head_xy, shake_cam, hero_track, npc, hud_scale
import ep02_procrastination as E2
import ep04_own_voice as E4
import ep06_spotlight as E6
from engine import Beat, N

TITLE = "What If You Could Hear Everyone's Thoughts?"
HOOKS = ["Tomorrow morning, you wake up with a terrifying new ability: you can hear people's thoughts.",
         "Your mother says 'Good morning.' But her mind says something completely different.",
         "Then you look in the mirror... and you hear your OWN thoughts."]
HOOK_CHOICE = "1 + 2 — an ordinary morning turned uncanny within 10 seconds."
SOURCES = [
    "Rachman & de Silva (1978), 'Abnormal and normal obsessions', Behaviour Research and Therapy 16(4), 233–248 (most people have unwanted intrusive thoughts)",
    "Radomsky et al. (2014), 'Part 1—You can run but you can't hide: intrusive thoughts on six continents', Journal of Obsessive-Compulsive and Related Disorders 3(3), 269–279",
    "Epley, Keysar, Van Boven & Gilovich (2004), 'Perspective taking as egocentric anchoring and adjustment', JPSP 87(3), 327–339 (we often misjudge what others think)",
    "Frith & Frith (2006), 'The neural basis of mentalizing', Neuron 50(4), 531–534 (the brain constantly models other minds)",
]
YT_TITLE = "What If You Could Hear Everyone's Thoughts? (A Psychological Thriller)"
YT_DESCRIPTION = """Tomorrow morning, you wake up able to hear everyone's thoughts. At first you're unstoppable... until you walk into a crowded mall, and then the thoughts start coming from somewhere you can't identify.

This is fiction — real neuroscience doesn't support hearing other people's thoughts. But some things in it are real:
• Almost everyone has random, unwanted "intrusive thoughts". Having one doesn't mean you want to act on it.
• Your brain constantly predicts and guesses what other people are thinking — and often gets it wrong.

If you could read minds... would you really want to?

Sources: Rachman & de Silva (1978); Radomsky et al. (2014); Epley et al. (2004); Frith & Frith (2006)."""
HASHTAGS = ["#whatif", "#psychology", "#thriller", "#mindreading", "#brain", "#intrusivethoughts", "#animation", "#stickman"]

CAPTIONS = False
LEAD, GAP, TARGET = 0.08, 0.18, 180.0
FADE_IN, FADE_OUT = 0.05, 1.2
LUFS = -14.0
SND.VOICES["N"] = ("am_fenrir", 1.12)
SND.MUSIC_GAIN = 0.18
SND.PREROLL = 0.06
MUSIC_DROPS = []

HX, HY, HS = 540, 1300, 2.0
INK, WHITE = kit.INK, kit.WHITE
VIOLET, RED, GOLD = (170, 120, 255), (226, 64, 70), (240, 190, 80)
BEATS = []
R = E6.R
ST = C.stand


def mk(fn, x=HX, s=HS, y=HY, **kw):
    return fn(x=x, y=y, scale=s, **kw)


def H(w, fn, **kw):
    return (w, fn, kw)


# ----------------------------------------------------------------------------- new props
def thought(f, cam, X, Y, text, t, at, until=None, size=40, dark=False):
    """Glowing thought bubble with a thought in handwriting, at screen (X, Y)."""
    if t < at or (until is not None and t > until + 0.25):
        return
    u = pop(t, at, 0.3)
    a = 1.0 if until is None else WD.clip01((until + 0.25 - t) / 0.25)
    k = hud_scale(cam) * u * (1.6 if kit.LAND else 1.15)
    fnt = WD.font(WD.FONT_HAND, int(size * 2 * max(0.3, k)))
    tw = fnt.getlength(text) / 2
    w, h = tw + 70 * k, 110 * k
    v = VS(f, X, Y, w / 2 + 120, 1.0, alpha=a)
    fill = (40, 34, 60, 230) if dark else (255, 255, 255, 240)
    for (dx, dy, r) in ((-w * 0.32, h * 0.62, 11 * k), (-w * 0.42, h * 0.95, 7 * k)):
        v.ell(dx, dy, r, r, fill, INK, 3)
    blobs = [(-w * 0.32, 0, h * 0.62), (0, -h * 0.12, h * 0.7), (w * 0.32, 0, h * 0.62), (-w * 0.15, h * 0.12, h * 0.5), (w * 0.15, h * 0.12, h * 0.5)]
    for (cx, cy, r) in blobs:
        v.ell(cx, cy, r * 1.25 if abs(cx) > 1 else w * 0.42, r, VIOLET + (90,), None)
    for (cx, cy, r) in blobs:
        v.ell(cx, cy, (r * 1.25 if abs(cx) > 1 else w * 0.42) - 3, r - 3, fill, INK, 3)
    for (cx, cy, r) in blobs:
        v.ell(cx, cy, (r * 1.25 if abs(cx) > 1 else w * 0.42) - 6, r - 6, fill, None)
    v.done()
    img = WD.text_img(text, WD.FONT_HAND, int(size * max(0.3, k)), (236, 226, 255) if dark else INK)
    if a < 1:
        img.putalpha(img.getchannel("A").point(lambda p: int(p * a)))
    WD.paste(f, img, X - img.width / 2, Y - img.height / 2)


def float_text(f, X, Y, text, t, at, size=64, col=(235, 230, 255), until=None):
    if t < at or (until is not None and t > until + 0.4):
        return
    a = WD.clip01((t - at) / 0.4) * (1.0 if until is None else WD.clip01((until + 0.4 - t) / 0.4))
    a *= 0.75 + 0.25 * math.sin(t * 23) * math.sin(t * 7)                    # flicker
    img = WD.text_img(text, WD.FONT_HAND, size, col, stroke=2, stroke_fill=(20, 10, 30))
    img.putalpha(img.getchannel("A").point(lambda p: int(p * a)))
    WD.paste(f, img, X - img.width / 2 + 3 * math.sin(t * 40), Y - img.height / 2)


def dark(f, amt):
    if amt > 0.01:
        f.alpha_composite(Image.new("RGBA", f.size, (8, 6, 18, int(255 * min(0.85, amt)))))


def glitch(f, t, amt):
    if amt <= 0.01:
        return
    rng = np.random.default_rng(int(t * 30))
    for _ in range(int(2 + 6 * amt)):
        y = int(rng.uniform(0, f.height - 40))
        h = int(rng.uniform(6, 30))
        dx = int(rng.uniform(-40, 40) * amt)
        strip = f.crop((0, y, f.width, y + h))
        f.paste(strip, (dx, y))


def folder(v):
    v.poly([(-60, -40), (-20, -40), (-8, -28), (60, -28), (60, 44), (-60, 44)], GOLD, INK, 5)
    v.rr(-14, -6, 14, 22, 4, (90, 90, 110), INK, 3)
    v.ell(0, -8, 10, 12, None, INK, 4)


def mirror2(f, cam, x, s, t, pose, smile=False):
    """Mirror at world x showing a reflection with its OWN pose (the twist)."""
    v = V(f, cam, x, HY - 300 * s, 360, s)
    v.rr(-150, -240, 150, 240, 30, (150, 176, 180), (60, 70, 76), 16)
    v.ell(-70, -150, 26, 54, (190, 210, 214), None)
    v.done()
    p = dict(pose)
    p["facing"], p["look"] = -p["facing"], (-p["look"][0], p["look"][1])
    if smile:
        p.update(mouth="smile", mouth_k=1.0, brow_angle=0.9, happy_eyes=0.0, eye_size=1.0, look=(-0.4, -0.1))
    sc = p["scale"] * cam.z * 0.8
    im, (ox, oy) = C.render(p, sc)
    X, Y = cam.S(x, HY - 300 * s)
    rx, ry = 140 * s * cam.z, 228 * s * cam.z
    layer = Image.new("RGBA", (int(2 * rx), int(2 * ry)), (0, 0, 0, 0))
    WD.paste(layer, im, rx + ox, ry + 205 * s * cam.z + oy)
    m = Image.new("L", layer.size, 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, layer.width - 1, layer.height - 1], radius=int(24 * cam.z), fill=210)
    layer.putalpha(Image.fromarray(np.minimum(np.array(layer.getchannel("A")), np.array(m))))
    WD.paste(f, layer, X - rx, Y - ry)


def icon(f, cam, it, t, T, S):
    k = it["k"]
    at = R(T, it.get("at", 0.0))
    until = R(T, it.get("until"))
    if k == "tb":
        who = it.get("who", "hero")
        tr = S.get("hero") if who == "hero" else S["extras"][who]
        if it.get("pos"):
            X, Y = hud(cam, *it["pos"])
        else:
            (hx, hy), _ = head_xy(tr, min(t, at + 5), cam)
            X, Y = hx + it.get("dx", 0) * cam.z, hy - it.get("up", 150) * cam.z
        thought(f, cam, X, Y, it["text"], t, at, until, it.get("size", 40), it.get("dark", False))
    elif k == "swarm":
        rng = np.random.default_rng(it.get("seed", 1))
        texts = it["texts"]
        for i in range(it.get("n", 14)):
            txt = texts[i % len(texts)]
            x, y = rng.uniform(150, 930), rng.uniform(200, 1000)
            a0 = at + i * it.get("step", 0.12)
            X, Y = hud(cam, x, y)
            thought(f, cam, X, Y, txt, t, a0, None, it.get("size", 30))
    elif k == "float":
        X, Y = hud(cam, it.get("x", 540), it.get("y", 400))
        float_text(f, X, Y, it["text"], t, at, int(it.get("size", 64) * hud_scale(cam) * (1.6 if kit.LAND else 1.1)), until=until)
    elif k == "dark":
        dark(f, it.get("amt", 0.4) * WD.clip01((t - at) / 0.4) if t >= at else 0)
    elif k == "glitch":
        if t >= at and (until is None or t <= until):
            glitch(f, t, it.get("amt", 0.5) * (0.4 + 0.6 * abs(math.sin(t * 9))))
    elif k == "folder":
        if t >= at:
            tr = S["extras"][it["who"]]
            (hx, hy), _ = head_xy(tr, t, cam)
            v = VS(f, hx, hy - 150 * cam.z, 90, cam.z * pop(t, at))
            folder(v)
            v.done()
    elif k == "mirror2":
        tr = S["hero"]
        mirror2(f, cam, it.get("x", 780), 1.0, t, tr.pose(t), smile=t > R(T, it.get("smile", 999)))
    else:
        E6.icon(f, cam, it, t, T, S)


# ----------------------------------------------------------------------------- shot builder
def shot(env, music, lines, hero=(), icons=(), extras=None, cam=None, sfx=(), walks=(), shake=None, until=None, labels=(),
         drop=False, notes="", under=()):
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

    def und(f, cam, t, T, S):
        for it in list(under) + [i for i in icons if i["k"] == "dark"]:   # darkness sits behind the characters
            icon(f, cam, it, t, T, S)

    def over(f, cam, t, T, S):
        for it in icons:
            if it["k"] != "dark":
                icon(f, cam, it, t, T, S)
        for lb in labels:
            txt, x, y, at = lb[:4]
            labh(f, cam, txt, x, y, t, R(T, at), lb[4] if len(lb) > 4 else "dark", lb[5] if len(lb) > 5 else 52)

    BEATS.append(Beat(f"s{n:02d}", music, env, lns, build, under=und, over=over, music=music, until=until, pad=0.1,
                      notes=dict(action=notes)))


def sit_bed(**kw):
    return C.P(**{**dict(facing=0.35, lean=-6, legs=((86, 92), (90, 94))), **kw})


# ============================================================================= 0:00–0:20 THE HOOK (morning, mystery)
M = "mystery"
shot("m_morning", M, ["Tomorrow morning, you wake up with a *terrifying* new ability."],
     hero=[H(0, C.P, x=420, y=HY - 150, legs=((86, 92), (90, 94)), lean=-60, eyes=0.0), H(1.2, C.P, x=420, y=HY - 150, legs=((86, 92), (90, 94)), lean=-6, eyes=1.0, eye_size=1.3, brow_raise=0.8)],
     under=[dict(k="bed")], cam=[(0, 540, 960, 1.3), (1.2, 540, 980, 1.15), ("end", 540, 940, 1.25)],
     sfx=[(0.1, "birds", 0.4), (1.2, "whoosh_up", 0.4)], notes="Morning: he wakes, sits up in bed")
shot("m_morning", M, ["You can hear people's *thoughts*."],
     hero=[H(0, ST, eye_size=1.4, brow_raise=1.0), H("thoughts", C.hands_on_head)],
     icons=[dict(k="float", text="...hear...", x=300, y=420, at=0.2, size=50), dict(k="float", text="...thoughts...", x=780, y=360, at=0.5, size=50)],
     sfx=[(0.2, "magic", 0.5), ("thoughts", "bass_drop", 0.5)], cam=[(0, 540, 860, 1.5), ("end", 540, 880, 1.3)], notes="Whispers float around his head")
shot("m_morning", M, ["Your mother says, \"Good morning.\"", "But her mind says something completely *different*."],
     hero=[H(0, ST, x=320, facing=0.5, look=(1, 0)), H("different", ST, x=320, facing=0.5, look=(1, 0), eye_size=1.4, brow_raise=1.0)],
     extras=[(760, "mom", ST, dict(keys=[(0, ST, dict(facing=-0.5, mouth="smile", mouth_k=0.9, chatter=1.0)), (("good", 0.9), ST, dict(facing=-0.5, mouth="smile", mouth_k=1.0))]))],
     icons=[dict(k="bubble", text="Good morning!", x=760, y=700, at="mother", until=("different", -0.2), style="light"),
            dict(k="tb", who=0, text="ugh... he forgot the dishes AGAIN", at="mind", size=36)],
     sfx=[("mind", "magic", 0.5)], notes="Mom smiles 'Good morning' — her thought bubble says otherwise")
shot("m_street", M, ["You walk past a stranger.", "He smiles."],
     hero=[H(0, ST, facing=0.6, look=(1, 0))], walks=[(0, "end", 160, 420)],
     extras=[(820, "pal", ST, dict(facing=-0.6, mouth="smile", mouth_k=1.0, happy_eyes=1.0))],
     sfx=[(0.2, "step", 0.5), (0.8, "step", 0.5), ("smiles", "ding", 0.3)], cam=[(0, 400, 900, 1.1), ("end", 600, 900, 1.15)], notes="Dusk street: a friendly stranger")
shot("m_street", M, ["But inside his head?", "He's imagining pushing someone off a *building*."],
     hero=[H(0, ST, x=420, facing=0.6, look=(1, 0)), H("building", C.shocked, x=420)],
     extras=[(820, "pal", ST, dict(facing=-0.6, mouth="smile", mouth_k=1.0, happy_eyes=1.0))],
     icons=[dict(k="tb", who=0, text="what if I pushed someone off a roof?", at="imagining", size=34, dark=True), dict(k="dark", amt=0.3, at="imagining")],
     sfx=[("inside", "heartbeat", 0.7), ("building", "impact", 0.5)], cam=[(0, 600, 860, 1.3), ("end", 680, 840, 1.45)],
     notes="His smile... and a dark intrusive thought")
shot("m_bathroom", M, ["Wait. It gets *worse*.", "You look in the mirror."],
     hero=[H(0, ST, x=360, facing=0.5, look=(1, 0)), H("mirror", ST, x=360, facing=0.5, look=(1, 0), eye_size=1.2)],
     icons=[dict(k="mirror2", x=780)], sfx=[(("worse", 0.45), "scratch", 0.45), ("mirror", "whoosh", 0.4)], notes="In front of the bathroom mirror")
shot("m_bathroom", M, ["And suddenly...", ("You hear your *OWN* thoughts.", "You hear your own thoughts.")],
     hero=[H(0, ST, x=360, facing=0.5, look=(1, 0), eye_size=1.3), H("own", C.hands_on_head, x=360)],
     icons=[dict(k="mirror2", x=780), dict(k="tb", text="what am I doing with my life?", at="own", size=36),
            dict(k="tb", text="did I lock the door?", pos=(300, 300), at=("own", 0.4), size=30)],
     sfx=[("suddenly", "riser", 0.4), ("own", "bass_drop", 0.7)], cam=[(0, 540, 900, 1.1), ("own", 420, 820, 1.55), ("end", 420, 820, 1.6)],
     until=20.0, notes="His own thoughts, LOUD")

# ============================================================================= 0:20–0:45 THE POWER (office, drive)
M = "drive"
shot("m_office", M, ["At first, you're *unstoppable*."],
     hero=[H(0, C.confident, facing=0.2)], sfx=[(0.0, "whoosh_up", 0.5), ("unstoppable", "chime", 0.5)],
     cam=[(0, 540, 820, 1.5), ("end", 540, 900, 1.1)], notes="Confident hero pose")
shot("m_office", M, ["You enter a job *interview*.", "Before the interviewer even speaks, you know what questions he's planning to ask."],
     hero=[H(0, ST, x=320, facing=0.6, look=(1, 0)), H("know", C.confident, x=320, facing=0.5)],
     extras=[(780, "dad", ST, dict(facing=-0.5, look=(-1, 0)))],
     icons=[dict(k="tb", who=0, text="Q1: Why should we hire you?", at="speaks", size=32),
            dict(k="tb", who=0, text="Q2: Biggest weakness?", at="questions", size=32, dx=0, up=270)],
     sfx=[("speaks", "pop", 0.4), ("questions", "pop", 0.4)], cam=[(0, 540, 900, 1.08), ("know", 420, 860, 1.3), ("end", 520, 880, 1.15)],
     notes="He reads the interviewer's questions before they're asked")
shot("m_street", M, ["You meet someone new.", "Instantly, you know whether they *like* you."],
     hero=[H(0, ST, x=360, facing=0.5, look=(1, 0)), H("like", C.excited, x=360)],
     extras=[(740, "mom", ST, dict(facing=-0.5, mouth="smile", mouth_k=0.8))],
     icons=[dict(k="tb", who=0, text="he seems nice :)", at="instantly", size=34), dict(k="mark", kind="heart", x=740, y=600, at="like", size=40)],
     sfx=[("instantly", "pop", 0.4), ("like", "sparkle", 0.5)], notes="A new person likes him — he knows instantly")
shot("m_meeting", M, ["You could detect *lies*, discover *secrets*, and predict people's *reactions*."],
     hero=[H(0, C.present)], labels=[("LIES", 220, 300, "lies", "red", 50), ("SECRETS", 540, 230, "secrets", "dark", 50), ("REACTIONS", 860, 300, "reactions", "blue", 50)],
     sfx=[("lies", "stamp", 0.5), ("secrets", "stamp", 0.5), ("reactions", "stamp", 0.5)], cam=[(0, 540, 900, 1.12), ("end", 540, 880, 1.04)],
     notes="Three powers stamp in")
shot("m_mall", M, ["You'd basically have access to everyone's private *database*."],
     hero=[H(0, C.confident, x=540)],
     extras=[(180, "friend", ST, dict()), (340, "pal", ST, dict()), (760, "mom", ST, dict()), (920, "dad", ST, dict())],
     icons=[dict(k="folder", who=i, at=0.2 + 0.15 * i) for i in range(4)], sfx=[(0.2 + 0.15 * i, "pop", 0.4) for i in range(4)],
     notes="Locked folders float above everyone's heads — all open to him")
shot("m_void", M, ["But there's one *problem*.", ("Your brain doesn't have an *OFF* button.", "Your brain doesn't have an off button.")],
     hero=[H(0, ST, x=320, facing=0.5), H("off", C.cringe, x=320)],
     icons=[dict(k="switch", x=760, y=740, s=1.6, at=0.1, off=999), dict(k="mark", kind="x", x=760, y=560, at="off", size=50)],
     labels=[("NO OFF BUTTON", 540, 250, "off", "red", 56)], sfx=[("problem", "bass_drop", 0.5), ("off", "click", 0.7), (("off", 0.2), "buzz", 0.5)],
     until=45.0, notes="He flips the switch — nothing turns off")

# ============================================================================= 0:45–1:10 THE NIGHTMARE (mall, thriller_b)
M = "thriller_b"
shot("m_mall", M, ["You walk into a shopping mall."],
     hero=[H(0, ST, facing=0.6, look=(1, 0))], walks=[(0, "end", 200, 540)],
     extras=[(120, "friend", ST, dict(facing=0.5)), (760, "pal", C.phone_record, dict()), (900, "mom", ST, dict(facing=-0.5)), (1000, "dad", ST, dict(facing=-0.4))],
     sfx=[(0.0, "crowd", 0.6)], cam=[(0, 400, 900, 1.1), ("end", 540, 920, 1.02)], notes="Busy mall")
shot("m_mall", M, ["Hundreds of people.", "Thousands of *thoughts*."],
     hero=[H(0, ST, eye_size=1.3)], extras=[(160, "friend", ST, dict()), (330, "mom", ST, dict()), (760, "pal", ST, dict()), (930, "dad", ST, dict())],
     icons=[dict(k="swarm", texts=["...", "hmm", "ugh", "?!", "lol", "sigh"], at="thousands", n=12, step=0.08, size=26)],
     sfx=[("thousands", "riser", 0.5)], cam=[(0, 540, 900, 1.15), ("end", 540, 960, 0.98)], notes="Thought bubbles multiply")
shot("m_mall", M, [("\"Did I lock my car?\"", "Did I lock my car?"), ("\"I hate my boss.\"", "I hate my boss."),
                   ("\"Why did I say that five years ago?\"", "Why did I say that five years ago?"), ("\"What's for dinner?\"", "What's for dinner?")],
     hero=[H(0, C.cringe, x=540)], extras=[(160, "friend", ST, dict()), (330, "mom", ST, dict()), (760, "pal", ST, dict()), (930, "dad", ST, dict())],
     icons=[dict(k="tb", who=0, text="did I lock my car?", at=("L", 0), size=32), dict(k="tb", who=3, text="I hate my boss.", at="hate", size=32),
            dict(k="tb", who=1, text="why did I say that 5 years ago?", at="why", size=30), dict(k="tb", who=2, text="what's for dinner?", at="dinner", size=32)],
     sfx=[("hate", "pop", 0.4), ("why", "pop", 0.4), ("dinner", "pop", 0.4)],
     cam=[(0, 300, 860, 1.4), ("hate", 860, 860, 1.4), ("why", 380, 860, 1.4), ("dinner", 720, 860, 1.4), ("end", 540, 900, 1.05)],
     notes="Whip-pans between strangers' thoughts")
shot("m_mall", M, ["And suddenly, all those thoughts hit you *simultaneously*."],
     hero=[H(0, C.hands_on_head, eye_size=1.4)], extras=[(160, "friend", ST, dict()), (330, "mom", ST, dict()), (760, "pal", ST, dict()), (930, "dad", ST, dict())],
     icons=[dict(k="swarm", texts=["did I lock my car?", "I hate my boss", "what's for dinner?", "so tired", "is she mad at me?", "late again"], at=0.1, n=16, step=0.06, size=26),
            dict(k="glitch", at="simultaneously", amt=0.6)],
     sfx=[(0.1, "crowd", 0.8), ("simultaneously", "impact", 0.7), ("simultaneously", "alarm", 0.4)], shake=("simultaneously", "end", 10),
     notes="Overload: bubbles everywhere, glitch, shake")
shot("m_mall", M, ["You try to *focus*.", "*Impossible*."],
     hero=[H(0, C.think, eye_size=1.2), H("impossible", C.cringe)],
     icons=[dict(k="swarm", texts=["blah", "ugh", "hmm", "?!", "..."], at=0.0, n=10, step=0.05, size=26), dict(k="red_vig", at=0)],
     sfx=[("impossible", "buzz", 0.6)], cam=[(0, 540, 840, 1.45), ("end", 540, 840, 1.5)], notes="He tries to focus — impossible")
shot("m_mall", M, ["You cover your ears.", "Nothing changes."],
     hero=[H(0, C.fingers_in_ears)], icons=[dict(k="swarm", texts=["...", "hmm", "ugh", "why", "?!"], at=0.0, n=10, step=0.05, size=26)],
     sfx=[("cover", "deflate", 0.4), ("nothing", "heartbeat", 0.7)], notes="Fingers in ears — the thoughts keep coming")
shot("m_void", M, ["Because you're not hearing *voices*.", "You're hearing *thoughts*."],
     hero=[H(0, C.fingers_in_ears), H("thoughts", C.shocked)],
     icons=[dict(k="brain", x=540, y=520, s=1.1, at="thoughts", mood="confused")],
     sfx=[("thoughts", "bass_drop", 0.6)], cam=[(0, 540, 880, 1.2), ("end", 540, 860, 1.32)], until=70.0, notes="It's inside: thoughts, not voices")

# ============================================================================= 1:10–1:35 THE SCIENCE (void/meeting, curious)
M = "curious"
shot("m_void", M, ["Here's something *fascinating*.", "Your brain already produces thoughts without your conscious *permission*."],
     hero=[H(0, C.think, look=(0, -1))], icons=[dict(k="brain", x=540, y=540, s=1.3, at=0.1, mood="happy"),
                                                 dict(k="swarm", texts=["idea!", "memory", "what if...", "hmm"], at="produces", n=6, step=0.15, size=28)],
     sfx=[(0.1, "magic", 0.5), ("permission", "ding", 0.5)], notes="The brain sprouts thoughts on its own")
shot("m_meeting", M, ["Ever had a completely random, *disturbing* thought?", "Maybe imagining shouting something inappropriate during a serious meeting?"],
     hero=[H(0, ST, x=540, look=(0, -0.2)), H("shouting", ST, x=540, eye_size=1.4, brow_raise=1.0)],
     extras=[(200, "dad", C.present, dict(facing=0.5, chatter=1.0)), (360, "mom", ST, dict(look=(-1, 0))), (800, "pal", ST, dict(look=(-1, 0)))],
     icons=[dict(k="tb", text="BANANA!!!", at="shouting", size=46)], sfx=[("shouting", "pop", 0.5)],
     cam=[(0, 540, 900, 1.06), ("shouting", 540, 840, 1.45), ("end", 540, 840, 1.5)], notes="Serious meeting... he imagines yelling BANANA")
shot("m_void", M, ["That's called an *intrusive thought*."], hero=[H(0, C.point_right, arms=((-22, -12), (150, 160)))],
     labels=[("INTRUSIVE THOUGHT", 540, 260, "intrusive", "red", 62)], sfx=[("intrusive", "stamp", 0.7)], notes="Title stamp")
shot("m_void", M, ["It doesn't mean you *want* to do it."], hero=[H(0, C.present, mouth="smile", mouth_k=0.6)],
     labels=[("THOUGHT", 540, 330, 0.2, "blue", 52), ("WANT", 540, 560, "want", "red", 52)], icons=[dict(k="neq", at=("want", -0.1))],
     sfx=[("want", "ding", 0.5)], notes="THOUGHT ≠ WANT")
shot("m_void", M, ["Your brain generates mental possibilities, memories, associations, and impulses *constantly*."],
     hero=[H(0, C.think, look=(0, -1))],
     icons=[dict(k="brain", x=540, y=520, s=1.2, at=0.0, mood="neutral"),
            dict(k="swarm", texts=["possibility", "memory", "link", "impulse", "what if", "remember?"], at=0.2, n=10, step=0.22, size=28)],
     sfx=[(0.2, "ticks", 0.5)], notes="A constant stream of mental stuff")
shot("m_mall", M, ["Now imagine hearing everyone's *unfiltered* mental activity."],
     hero=[H(0, C.hands_on_head)], extras=[(180, "friend", ST, dict()), (360, "mom", ST, dict()), (740, "pal", ST, dict()), (920, "dad", ST, dict())],
     icons=[dict(k="swarm", texts=["...", "ugh", "why?", "random!", "what if"], at=0.0, n=12, step=0.1, size=26)], sfx=[("unfiltered", "riser", 0.4)],
     notes="Everyone's unfiltered thoughts")
shot("m_void", M, ["You wouldn't just discover their *secrets*.", "You'd discover thoughts they themselves don't *agree* with."],
     hero=[H(0, C.think, x=320, look=(1, -0.5)), H("agree", C.confused, x=320)],
     extras=[(780, "pal", C.cringe, dict(facing=-0.5))],
     icons=[dict(k="folder", who=0, at="secrets"), dict(k="tb", who=0, text="why did I even think that?!", at="agree", size=30, up=300)],
     sfx=[("secrets", "pop", 0.4), ("agree", "wahwah", 0.25)], until=None, notes="Even the thinker disagrees with his own thought")

# ============================================================================= 1:35–2:00 THE RELATIONSHIP TRAP (street/morning/apartment, stakes)
M = "stakes"
shot("m_street", M, ["Now imagine reading your best friend's mind.", "He says you're his closest *friend*."],
     hero=[H(0, ST, x=340, facing=0.5, mouth="smile", mouth_k=0.6)],
     extras=[(740, "friend", ST, dict(keys=[(0, ST, dict(facing=-0.5, mouth="smile", mouth_k=1.0, chatter=1.0)), ("end", ST, dict(facing=-0.5, mouth="smile", mouth_k=1.0))]))],
     icons=[dict(k="bubble", text="You're my best friend!", x=740, y=700, at="says", style="light")], sfx=[("says", "ding", 0.3)],
     notes="Best friend: 'You're my best friend!'")
shot("m_street", M, ["But you discover he's *jealous* of your success."],
     hero=[H(0, ST, x=340, facing=0.5, eye_size=1.3, brow_raise=0.8)],
     extras=[(740, "friend", ST, dict(facing=-0.5, mouth="smile", mouth_k=1.0))],
     icons=[dict(k="tb", who=0, text="why does HE get everything?", at="jealous", size=32, dark=True)], sfx=[("jealous", "bass_drop", 0.5)],
     cam=[(0, 540, 900, 1.08), ("end", 660, 860, 1.35)], notes="...his thought is jealous")
shot("m_morning", M, ["Your girlfriend says she loves your *haircut*.", "But secretly, she *hates* it."],
     hero=[H(0, ST, x=340, facing=0.5, mouth="smile", mouth_k=0.8), H("hates", ST, x=340, facing=0.5, mouth="flat", mouth_k=0.6, brow_angle=-0.6)],
     extras=[(760, "mom", ST, dict(facing=-0.5, mouth="smile", mouth_k=1.0, happy_eyes=1.0))],
     icons=[dict(k="bubble", text="Love the haircut!", x=760, y=700, at="loves", until=("hates", -0.3), style="light"),
            dict(k="tb", who=0, text="what did he DO to his hair?!", at="hates", size=32)],
     sfx=[("hates", "wahwah", 0.3)], notes="'Love the haircut!' — she secretly hates it")
shot("m_apartment", M, ["Your father says he's *fine*.", "But you discover he's worried about something he never told anyone."],
     hero=[H(0, ST, x=340, facing=0.5), H("worried", C.sad, x=340, facing=0.5)],
     extras=[(760, "dad", ST, dict(facing=-0.5, mouth="smile", mouth_k=0.4))],
     icons=[dict(k="bubble", text="I'm fine.", x=760, y=700, at="fine", until=("worried", -0.3), style="light"),
            dict(k="tb", who=0, text="the test results... I can't tell them", at="worried", size=30, dark=True)],
     sfx=[("worried", "heartbeat", 0.6)], notes="Dad: 'I'm fine' — a hidden worry")
shot("m_street", M, ["Suddenly, every conversation becomes *suspicious*.", "You start questioning everyone."],
     hero=[H(0, C.cross_arms, brow_angle=0.9, look=(-1, 0)), H("questioning", C.cross_arms, brow_angle=0.9, look=(1, 0))],
     extras=[(180, "friend", ST, dict()), (900, "mom", ST, dict())],
     icons=[dict(k="mark", kind="?", x=180, y=700, at="suspicious", size=40), dict(k="mark", kind="?", x=900, y=700, at="questioning", size=40)],
     sfx=[("suspicious", "buzz", 0.4)], notes="Paranoid side-eye at everyone")
shot("m_void", M, ["But here's the *twist*:", "A thought isn't necessarily someone's true opinion.", "And knowing every thought doesn't mean *understanding* a person."],
     hero=[H(0, ST, look=(0, -0.4)), H("understanding", C.present, mouth="smile", mouth_k=0.5)],
     labels=[("THOUGHT", 540, 300, "thought", "blue", 52), ("TRUE OPINION", 540, 540, "opinion", "green", 46)],
     icons=[dict(k="neq", at=("opinion", -0.1))], sfx=[("twist", "bass_drop", 0.5), ("opinion", "ding", 0.5)], until=None,
     notes="THOUGHT ≠ TRUE OPINION")

# ============================================================================= 2:00–2:25 THE DARK REVELATION (apartment, thriller)
M = "thriller"
shot("m_apartment", M, ["You decide to stay *alone*.", "No people. No noise.", "Finally, *silence*."],
     hero=[H(0, ST, x=540, look=(0, -0.2)), H("silence", ST, x=540, eyes=0.0, mouth="smile", mouth_k=0.4)],
     sfx=[("silence", "deflate", 0.3)], cam=[(0, 540, 900, 1.05), ("end", 540, 880, 1.2)], drop=True, notes="Night apartment, alone, quiet")
shot("m_apartment", M, ["Until...", "You hear a thought."],
     hero=[H(0, ST, eyes=0.0), H("hear", ST, eye_size=1.4, brow_raise=1.0)], icons=[dict(k="dark", amt=0.25, at=0)],
     sfx=[("hear", "heartbeat", 0.7)], notes="Eyes snap open")
shot("m_apartment", M, [("\"He's alone.\"", "He's alone.")],
     hero=[H(0, ST, eye_size=1.4, brow_raise=1.0, look=(-1, 0))], icons=[dict(k="dark", amt=0.35, at=0), dict(k="float", text="\"He's alone.\"", x=760, y=380, at=0.0, size=70)],
     sfx=[(0.0, "riser", 0.4)], notes="Text floats in the dark")
shot("m_apartment", M, ["You look around.", "*Nobody*."],
     hero=[H(0, ST, look=(-1, 0), eye_size=1.3), H(0.8, ST, look=(1, 0), eye_size=1.3), H("nobody", ST, look=(0, 0), eye_size=1.4)],
     icons=[dict(k="dark", amt=0.35, at=0)], cam=[(0, 360, 900, 1.3), (0.8, 720, 900, 1.3), ("end", 540, 880, 1.15)], notes="He looks left, right... nobody")
shot("m_apartment", M, ["Another thought:", ("\"He's listening.\"", "He's listening.")],
     hero=[H(0, C.cringe, eye_size=1.3)], icons=[dict(k="dark", amt=0.45, at=0), dict(k="float", text="\"He's listening.\"", x=300, y=340, at="listening", size=70),
                                                dict(k="glitch", at="listening", amt=0.4)],
     sfx=[("listening", "impact", 0.5)], shake=("listening", "end", 4), notes="Another thought — glitch")
shot("m_apartment", M, ["Your heartbeat *accelerates*."],
     hero=[H(0, C.hands_on_head)], icons=[dict(k="dark", amt=0.5, at=0), dict(k="red_vig", at=0)],
     sfx=[(0.0, "heartbeat", 0.9), (0.6, "heartbeat", 0.9), (1.1, "heartbeat", 1.0)], cam=[(0, 540, 840, 1.4), ("end", 540, 820, 1.65)], notes="Heartbeat")
shot("m_apartment", M, ["You realize something *strange*.", "The thoughts aren't coming from outside anymore.",
                        "They're coming from somewhere you can't *identify*."],
     hero=[H(0, ST, eye_size=1.4, look=(0, -1)), H("identify", C.shocked)],
     icons=[dict(k="dark", amt=0.55, at=0), dict(k="float", text="...", x=200, y=500, at="outside", size=80), dict(k="float", text="...", x=880, y=420, at="somewhere", size=80),
            dict(k="glitch", at="identify", amt=0.5)],
     sfx=[("outside", "riser", 0.4), ("identify", "bass_drop", 0.6)], until=145.0, notes="The voices have no source")

# ============================================================================= 2:25–2:45 THE FINAL TWIST (bathroom, horror)
M = "horror"
shot("m_bathroom", M, ["Then you hear a *familiar* voice.", "Your own."],
     hero=[H(0, ST, x=360, facing=0.5, look=(1, 0), eye_size=1.3)], icons=[dict(k="mirror2", x=780), dict(k="dark", amt=0.4, at=0)],
     sfx=[("familiar", "magic", 0.3)], notes="Bathroom, dark. A familiar voice: his own")
shot("m_bathroom", M, [("\"Don't turn around.\"", "Don't turn around."), "You *freeze* in place."],
     hero=[H(0, ST, x=360, facing=0.5, eye_size=1.6, brow_raise=1.0, mouth="O", mouth_k=0.6)],
     icons=[dict(k="mirror2", x=780), dict(k="dark", amt=0.5, at=0), dict(k="float", text="\"Don't turn around.\"", x=540, y=300, at=0.0, size=66)],
     sfx=[(0.0, "riser", 0.4), (("freeze", 0.5), "rec_off", 0.6)], drop=True, notes="'Don't turn around.' He freezes")
shot("m_bathroom", M, ["Another thought follows:", ("\"He's been listening for too long.\"", "He's been listening for too long.")],
     hero=[H(0, ST, x=360, facing=0.5, eye_size=1.6, brow_raise=1.0, mouth="O", mouth_k=0.6)],
     icons=[dict(k="mirror2", x=780), dict(k="dark", amt=0.55, at=0), dict(k="float", text="\"He's been listening for too long.\"", x=540, y=300, at="been", size=56),
            dict(k="glitch", at="long", amt=0.5)],
     sfx=[("long", "impact", 0.5)], cam=[(0, 540, 880, 1.2), ("end", 460, 840, 1.45)], notes="Creeping push-in")
shot("m_bathroom", M, ["You slowly turn around.", "There's *nobody* there."],
     hero=[H(0, ST, x=360, facing=0.5, eye_size=1.5), H(1.2, ST, x=360, facing=-0.6, look=(-1, 0), eye_size=1.5)],
     icons=[dict(k="dark", amt=0.5, at=0)], sfx=[(0.3, "whoosh", 0.4), ("nobody", "deflate", 0.4)],
     cam=[(0, 360, 860, 1.4), ("end", 200, 900, 1.15)], notes="He turns — empty room")
shot("m_bathroom", M, ["Then you look at your *reflection*.", "It's *smiling*.", "But you're *not*."],
     hero=[H(0, ST, x=360, facing=0.5, look=(1, 0), eye_size=1.6, brow_raise=1.0, mouth="O", mouth_k=0.7)],
     icons=[dict(k="mirror2", x=780, smile="smiling"), dict(k="dark", amt=0.5, at=0), dict(k="glitch", at=("not", 0.2), amt=0.7)],
     sfx=[("reflection", "riser", 0.4), ("smiling", "bass_drop", 0.8), ("not", "glass", 0.5)],
     cam=[(0, 560, 880, 1.15), ("smiling", 780, 640, 2.0), ("not", 360, 820, 1.9), ("end", 560, 860, 1.25)],
     shake=(("not", 0.1), "end", 6), until=161.5, notes="The reflection smiles. He doesn't.")

# ============================================================================= 2:45–3:00 ENDING (void, emotional)
M = "emotional"
shot("m_void", M, ["Remember, this is *fiction*.", "Real neuroscience doesn't support the ability to hear other people's thoughts."],
     hero=[H(0, ST, look=(0, -0.2), mouth="smile", mouth_k=0.5)], labels=[("FICTION", 540, 260, "fiction", "yellow", 64)],
     sfx=[(0.0, "chime", 0.5)], notes="Calm: FICTION")
shot("m_street", M, ["But your brain does something equally fascinating:", "It constantly *predicts*, *interprets*, and *guesses* what other people might be thinking."],
     hero=[H(0, C.think, x=540, look=(-0.6, -0.6))], extras=[(200, "friend", ST, dict()), (880, "mom", ST, dict())],
     icons=[dict(k="tb", who=0, text="(he's mad?)", at="predicts", size=30, dark=False), dict(k="tb", who=1, text="(she's bored?)", at="guesses", size=30)],
     sfx=[("predicts", "pop", 0.4), ("guesses", "pop", 0.4)], notes="He guesses others' thoughts in small bubbles")
shot("m_street", M, ["Sometimes, it gets things completely *wrong*.", "So here's the question:", "If you could read minds...", ("Would you really *want* to?", "Would you really want to?")],
     hero=[H(0, C.confused), H("question", ST, look=(0, 0)), H("want", ST, look=(0, 0), brow_raise=0.6, mouth="smile", mouth_k=0.3)],
     extras=[(200, "friend", ST, dict(mouth="smile", mouth_k=1.0, happy_eyes=1.0)), (880, "mom", ST, dict(mouth="smile", mouth_k=1.0, happy_eyes=1.0))],
     icons=[dict(k="mark", kind="x", x=540, y=560, at="wrong", size=40)], labels=[("WOULD YOU?", 540, 250, "want", "dark", 64)],
     sfx=[("wrong", "buzz", 0.4), ("want", "chime", 0.6)], cam=[(0, 540, 900, 1.06), ("question", 540, 860, 1.35), ("end", 540, 850, 1.45)],
     until=180.0, notes="He looks at us: would you really want to?")


# extra icon kinds used above: neq and red vignette
_base_icon = icon


def icon(f, cam, it, t, T, S):  # noqa: F811
    if it["k"] == "neq":
        at = R(T, it.get("at", 0))
        if t >= at:
            E4.neq(f, *hud(cam, 540, 445), hud_scale(cam) * pop(t, at, 0.3))
        return
    if it["k"] == "bed":
        v = V(f, cam, 560, HY - 90, 420, 1.0)
        v.rr(-380, -150, -300, 90, 10, (170, 120, 96), INK, 5)
        v.rr(-380, -20, 360, 70, 12, (196, 146, 116), INK, 5)
        v.rr(-370, -50, 350, -4, 18, (250, 246, 240), INK, 4)
        v.rr(-360, -80, -220, -40, 22, WHITE, INK, 4)
        v.done()
        return
    if it["k"] == "red_vig":
        kit.red_vignette(f, 0.35 + 0.15 * math.sin(t * 8))
        return
    _base_icon(f, cam, it, t, T, S)
