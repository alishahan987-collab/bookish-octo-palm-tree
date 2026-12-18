"""
Episode 9 - Why You Ace Mock Tests But Fail the Real Exam  (~2:40; script in episodes/ep09_exam_choke/script.md)
Look: 8-bit game world (envs9): mock test = PRACTICE MODE, real exam = BOSS LEVEL, working memory = health bar.
Music: a different chiptune groove per section (chip_eerie, chip_boss, chip_tick, chip_water, chip_power, chip_victory).
Narrator Fenrir. No burned-in captions. Sign-off: LOWKEY EXPLAINED.
"""
import math
import character as C
import world as WD
import sound as SND
import envs9
import kit
from kit import V, pop, hero_track, shake_cam
import ep06_spotlight as E6
import ep08_smart as E8
from engine import Beat, N

TITLE = "Why You Ace Mock Tests But Fail the Real Exam"
HOOKS = ["You scored 92 on the mock test. Same syllabus. Same you. Then the real exam starts and your brain goes blank.",
         "Your brain isn't failing you in exams. It's trying to protect you.",
         "Mocks: easy. Real exam: blank. Here's the science."]
HOOK_CHOICE = "1 - a relatable before/after the viewer has lived, with a question in the first 10 seconds."
SOURCES = [
    "de Quervain, Roozendaal, Nitsch, McGaugh & Hock (2000), 'Acute cortisone administration impairs retrieval of long-term declarative memory in humans', Nature Neuroscience 3, 313-314",
    "Beilock & Carr (2005), 'When high-powered people fail: working memory and choking under pressure in math', Psychological Science 16(2), 101-105",
    "Godden & Baddeley (1975), 'Context-dependent memory in two natural environments: on land and underwater', British Journal of Psychology 66(3), 325-331",
    "Ramirez & Beilock (2011), 'Writing about testing worries boosts exam performance in the classroom', Science 331, 211-213",
    "Jamieson, Mendes, Blackstock & Schmader (2010), 'Turning the knots in your stomach into bows: reappraising arousal improves performance on the GRE', Journal of Experimental Social Psychology 46(1), 208-212",
    "Smith, Floerke & Thomas (2016), 'Retrieval practice protects memory against acute stress', Science 354, 1046-1048",
]
YT_TITLE = "Why You Ace Mock Tests But Fail the Real Exam"
YT_DESCRIPTION = """You scored 92 on the mock. Same syllabus, same you. Then the real exam starts... and your brain goes blank. Why?

It's not that you forgot. Under pressure, stress hormones like cortisol make it harder to pull memories out, and worry eats the working memory you need to solve the question. Mocks feel easy because nothing is at stake, and because you practise in the same room where you learned.

How to beat the boss level:
1. Practise like it's real (timed, silent, no phone).
2. Dump the worry: write your fears down for 10 minutes before the exam.
3. Rename the feeling: a racing heart means your body is getting ready.
4. Test yourself instead of rereading.

Sources: de Quervain et al. (2000); Beilock & Carr (2005); Godden & Baddeley (1975); Ramirez & Beilock (2011); Jamieson et al. (2010); Smith, Floerke & Thomas (2016).

Lowkey Explained."""
HASHTAGS = ["#exams", "#studytips", "#psychology", "#testanxiety", "#students", "#brain", "#animation", "#lowkeyexplained"]

LEAD, GAP, TARGET = 0.08, 0.18, None
FADE_IN, FADE_OUT = 0.05, 0.8
LUFS = -14.0
CAPTIONS = False
SND.VOICES["N"] = ("am_fenrir", 1.12)
SND.MUSIC_GAIN = 0.16
SND.PREROLL = 0.06
MUSIC_DROPS = []

HX, HY, HS = 540, 1300, 2.0
INK, WHITE = kit.INK, kit.WHITE
PIX = envs9.PIX
RED, GRN, YEL, ORG = (232, 56, 72), (60, 200, 100), (255, 214, 64), (255, 140, 40)
PUR, CYAN, DARK = (150, 90, 240), (90, 220, 255), (30, 24, 50)
BEATS = []
R = E6.R
ST = C.stand


def mk(fn, x=HX, s=HS, y=HY, **kw):
    return fn(x=x, y=y, scale=s, **kw)


def H(w, fn, **kw):
    return (w, fn, kw)


# ----------------------------------------------------------------------------- pixel props
def bitmap(v, rows, cell, pal, ox=0, oy=0):
    h, w = len(rows), len(rows[0])
    for j, row in enumerate(rows):
        for i, ch in enumerate(row):
            if ch != ".":
                x0, y0 = ox + (i - w / 2) * cell, oy + (j - h / 2) * cell
                v.poly([(x0, y0), (x0 + cell + 0.6, y0), (x0 + cell + 0.6, y0 + cell + 0.6), (x0, y0 + cell + 0.6)], pal[ch], None)


HEART = [".rr.rr.", "rwrrrrr", "rrrrrrr", "rrrrrrr", ".rrrrr.", "..rrr..", "...r..."]
GHOST = ["..ggg..", ".ggggg.", "gweggwe", "gggggggg"[:7], "ggggggg", "ggggggg", "g.g.g.g"]
LOCK = [".yyy.", "y...y", "y...y", "yyyyy", "yykyy", "yykyy", "yyyyy"]
DROP = ["..r..", ".rrr.", "rrwrr", "rrrrr", ".rrr."]


def panel(v, x0, y0, x1, y1, fill, edge=DARK, w=8):
    v.poly([(x0 - w, y0 - w), (x1 + w, y0 - w), (x1 + w, y1 + w), (x0 - w, y1 + w)], edge, None)
    v.poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], fill, None)
    v.poly([(x0, y0), (x1, y0), (x1, y0 + 10), (x0, y0 + 10)], tuple(min(255, c + 45) for c in fill), None)


def score_card(v, label, pct, col, tl):
    panel(v, -230, -120, 230, 120, DARK, col, 10)
    v.text(0, -62, label, 34, WHITE, PIX)
    n = int(round(pct * min(1, tl / 0.8)))
    v.text(0, 30, f"{n}%", 78, col, PIX)


def hp_bar(v, frac, label, tl):
    panel(v, -330, -70, 330, 70, DARK, WHITE, 6)
    v.text(0, -38, label, 24, WHITE, PIX)
    n = 10
    col = GRN if frac > 0.6 else (YEL if frac > 0.3 else RED)
    for i in range(n):
        x0 = -300 + i * 60
        on = i < round(frac * n)
        fl = col if on else (70, 64, 90)
        if on and frac <= 0.3 and int(tl * 6) % 2:
            fl = (255, 120, 120)
        v.poly([(x0, -6), (x0 + 52, -6), (x0 + 52, 46), (x0, 46)], fl, None)


def boss_paper(v, tl, hp=1.0):
    bob = 10 * math.sin(tl * 3)
    panel(v, -200, -260 + bob, 200, 260 + bob, (245, 242, 230), DARK, 10)
    v.text(0, -200 + bob, "EXAM", 56, RED, PIX)
    for j in range(5):
        v.poly([(-150, 80 + j * 36 + bob), (150 - 40 * (j % 2), 80 + j * 36 + bob), (150 - 40 * (j % 2), 92 + j * 36 + bob), (-150, 92 + j * 36 + bob)], (170, 170, 190), None)
    for s in (-1, 1):                                              # angry eyes + brows
        v.poly([(s * 90 - 34, -90 + bob), (s * 90 + 34, -90 + bob), (s * 90 + 34, -30 + bob), (s * 90 - 34, -30 + bob)], DARK, None)
        v.poly([(s * 90 - 12, -78 + bob), (s * 90 + 12, -78 + bob), (s * 90 + 12, -54 + bob), (s * 90 - 12, -54 + bob)], RED, None)
        v.poly([(s * 40, -110 + bob), (s * 140, -140 + bob), (s * 140, -124 + bob), (s * 40, -94 + bob)], DARK, None)
    for i in range(6):                                             # teeth
        x0 = -90 + i * 30
        v.poly([(x0, 0 + bob), (x0 + 26, 0 + bob), (x0 + 13, 26 + bob)], DARK, None)
    if hp is not None:
        v.poly([(-200, -320 + bob), (200, -320 + bob), (200, -292 + bob), (-200, -292 + bob)], DARK, None)
        v.poly([(-194, -314 + bob), (-194 + 388 * hp, -314 + bob), (-194 + 388 * hp, -298 + bob), (-194, -298 + bob)], RED, None)


def heart(v, tl, word, rate=2.0, ready=False):
    beat = 1 + 0.12 * max(0, math.sin(tl * rate * 2 * math.pi)) ** 8
    bitmap(v, HEART, 34 * beat, dict(r=GRN if ready else RED, w=WHITE))
    if word:
        panel(v, -170, 150, 170, 220, DARK, GRN if ready else RED, 6)
        v.text(0, 186, word, 34, WHITE, PIX)


def cortisol(v, tl):
    for i in range(9):
        x = -300 + (i * 83) % 600
        y = -260 + ((tl * 260 + i * 120) % 520)
        bitmap(v, DROP, 12, dict(r=RED, w=WHITE), x, y)
    panel(v, -170, -330, 170, -270, DARK, RED, 6)
    v.text(0, -298, "CORTISOL", 28, WHITE, PIX)


def mem_block(v, tl, locked, label="ANSWER"):
    panel(v, -150, -150, 150, 150, CYAN if not locked else (90, 100, 140), DARK, 10)
    v.text(0, -96, label, 28, DARK, PIX)
    if locked:
        bitmap(v, LOCK, 26, dict(y=YEL, k=DARK), 0, 40)
    else:
        g = 0.5 + 0.5 * math.sin(tl * 4)
        v.poly([(-60, 0), (60, 0), (60, 90), (-60, 90)], (int(255 * g), 255, int(255 * g)), None)
        v.text(0, 46, "SAVED", 22, DARK, PIX)


def ghost(v, tl, text):
    dy = 14 * math.sin(tl * 4)
    bitmap(v, GHOST, 30, dict(g=(200, 200, 230), w=WHITE, e=DARK), 0, dy)
    if text:
        panel(v, -260, 150, 260, 214, DARK, PUR, 6)
        v.text(0, 182, text, 28, WHITE, PIX)


def study_card(v, lines, col=CYAN):
    panel(v, -330, -150, 330, 150, DARK, col, 8)
    for j, (txt, c) in enumerate(lines):
        v.text(0, -90 + j * 60, txt, 30, c, PIX)


def tip_card(v, n, text, on):
    panel(v, -340, -60, 340, 60, YEL if on else (70, 64, 90), DARK, 8)
    v.poly([(-330, -50), (-230, -50), (-230, 50), (-330, 50)], ORG if on else (110, 100, 130), None)
    v.text(-280, 4, str(n), 44, WHITE, PIX)
    v.text(55, 4, text, 36, DARK if on else WHITE, PIX)


def worry_note(v, tl, crumple):
    u = WD.clip01(crumple)
    sx = 1 - 0.75 * u
    panel(v, -170 * sx, -200 * sx, 170 * sx, 200 * sx, WHITE, DARK, 6)
    if u < 0.5:
        v.text(0, -140, "MY WORRIES", 24, RED, PIX)
        for j, w in enumerate(("what if I fail", "parents?", "too hard", "no time")):
            if tl > 0.3 + 0.35 * j:
                v.text(0, -70 + j * 60, w, 20, DARK, PIX)


def plab(v, text, bg, fg, size=40):
    w = len(text) * size / 2 + 40
    panel(v, -w, -size * 0.9, w, size * 0.9, bg, DARK, 8)
    v.text(0, 4, text, size, fg, PIX)


def signoff(v, tl):
    panel(v, -380, -110, 380, 110, YEL, DARK, 12)
    v.text(0, -40, "LEVEL CLEAR", 30, ORG, PIX)
    v.text(0, 30, "LOWKEY EXPLAINED.", 40, DARK, PIX)


KINDS = ("score", "hp", "boss", "heart", "cort", "mem", "ghost", "study", "tip", "note", "plab", "sign")


def icon(f, cam, it, t, T, S):
    k = it["k"]
    if k not in KINDS:
        return E8.icon(f, cam, it, t, T, S)
    at = R(T, it.get("at", 0.0))
    until = R(T, it.get("until"))
    if t < at or (until is not None and t > until + 0.25):
        return
    tl = t - at
    u = pop(t, at, 0.3)
    x, y, s = it.get("x", 540), it.get("y", 600), it.get("s", 1.0)
    boost = 1.15 if k in ("tip", "plab", "sign") else 1.4
    v = V(f, cam, x, y, 640, s * u * boost, rot=it.get("rot", 0))
    if k == "score":
        score_card(v, it["label"], it["pct"], it.get("col", GRN), tl)
    elif k == "hp":
        a, b = it.get("frm", 1.0), it.get("to", it.get("frm", 1.0))
        t0, t1 = R(T, it.get("t0", 0.0)), R(T, it.get("t1", 0.5))
        frac = a + (b - a) * WD.smooth(WD.clip01((t - t0) / max(0.05, t1 - t0)))
        hp_bar(v, frac, it.get("label", "WORKING MEMORY"), tl)
    elif k == "boss":
        boss_paper(v, tl, it.get("hp", 1.0))
    elif k == "heart":
        ready = it.get("ready") is not None and t >= R(T, it["ready"])
        word = (it.get("word2") if ready else it.get("word"))
        heart(v, tl, word, it.get("rate", 2.0), ready)
    elif k == "cort":
        cortisol(v, tl)
    elif k == "mem":
        lk = it.get("lock")
        mem_block(v, tl, lk is not None and t >= R(T, lk), it.get("label", "ANSWER"))
    elif k == "ghost":
        ghost(v, tl, it.get("text"))
    elif k == "study":
        study_card(v, it["lines"], it.get("col", CYAN))
    elif k == "tip":
        tip_card(v, it["n"], it["text"], t >= R(T, it.get("on", 0)))
    elif k == "note":
        cr = (t - R(T, it["crumple"])) / 0.4 if it.get("crumple") is not None else 0
        worry_note(v, tl, cr)
    elif k == "plab":
        plab(v, it["text"], it.get("bg", YEL), it.get("fg", DARK), it.get("size", 40))
    elif k == "sign":
        signoff(v, tl)
    v.done()


# ----------------------------------------------------------------------------- shot builder
def shot(env, music, lines, hero=(), icons=(), extras=None, cam=None, sfx=(), shake=None, notes=""):
    n = len(BEATS) + 1
    if isinstance(lines, str):
        lines = [lines]
    lns = [N(x[0], say=x[1]) if isinstance(x, tuple) else N(x) for x in lines]

    def build(T):
        keys = [(R(T, w), mk(fn, **kw), "io") for (w, fn, kw) in hero]
        cams = [(R(T, w), *c) for (w, *c) in (cam or [(0, 540, 900, 1.08), ("end", 540, 900, 1.16)])]
        if shake:
            cams = shake_cam(cams, R(T, shake[0]), R(T, shake[1]), amp=shake[2] if len(shake) > 2 else 7, seed=n)
        d = dict(cam=cams, sfx=[(R(T, w), nm, g) for (w, nm, g) in sfx])
        if keys:
            d["hero"] = hero_track(keys, walks=[])
        if extras:
            d["extras"] = E6.crowd(extras)(T)
        return d

    def over(f, cam, t, T, S):
        for it in icons:
            icon(f, cam, it, t, T, S)

    BEATS.append(Beat(f"s{n:02d}", music, env, lns, build, over=over, music=music, until=None, pad=0.1, notes=dict(action=notes)))


def P(text, x=540, y=330, at=0.0, bg=YEL, fg=DARK, size=40):
    return dict(k="plab", text=text, x=x, y=y, at=at, bg=bg, fg=fg, size=size)


# ============================================================================= HOOK (chip_eerie)
M = "chip_eerie"
shot("px_home", M, [("You scored *92* on the mock test.", "You scored ninety-two on the mock test.")],
     hero=[H(0, C.excited, x=320)], icons=[dict(k="score", label="MOCK TEST", pct=92, col=GRN, x=700, y=560, s=0.75, at=0.2)],
     sfx=[(0.2, "blip", 0.5), (1.0, "coin", 0.5)], notes="Practice mode: MOCK 92%")
shot("px_home", M, ["Same syllabus. Same *you*."],
     hero=[H(0, C.confident)], icons=[P("SAME SYLLABUS", y=420, at=0.0), P("SAME YOU", y=560, at="you", bg=CYAN)],
     sfx=[(0.0, "blip", 0.4), ("you", "blip", 0.5)], notes="Same everything")
shot("px_arena", M, ["Then the real exam starts... and your brain goes *blank*."],
     hero=[H(0, ST, x=300, facing=0.5), H("blank", C.shocked, x=300)],
     icons=[dict(k="boss", x=760, y=780, s=0.75, at=0.1), dict(k="hp", x=540, y=330, s=0.8, frm=1.0, to=0.0, t0="blank", t1=("blank", 0.5), at=0.4)],
     sfx=[(0.1, "bass_drop", 0.5), ("blank", "hurt", 0.6)], shake=("blank", ("blank", 0.6), 9), notes="BOSS LEVEL: exam monster, memory bar hits zero")
shot("px_arena", M, ["*Why*?"], hero=[H(0, C.confused, x=300)],
     icons=[dict(k="score", label="REAL EXAM", pct=41, col=RED, x=700, y=560, s=0.75, at=0.0), dict(k="mark", kind="?", x=300, y=640, at=0.1, size=60)],
     sfx=[(0.0, "blip", 0.5), (0.6, "wahwah", 0.3)], cam=[(0, 540, 880, 1.3), ("end", 540, 880, 1.35)], notes="REAL 41%")

# ============================================================================= PART 1 THE FREEZE (chip_boss)
M = "chip_boss"
shot("px_vault", M, ["It's not that you *forgot*.", "The answer is still in there."],
     hero=[H(0, C.think, x=320, look=(1, -0.4))], icons=[dict(k="mem", x=740, y=640, at="answer")],
     sfx=[("answer", "coin", 0.5)], notes="Memory vault: the answer block is saved")
shot("px_arena", M, ["In the real exam, your brain thinks it's in *danger*."],
     hero=[H(0, ST, x=320), H("danger", C.hands_on_head, x=320)],
     icons=[dict(k="heart", x=740, y=620, at=0.2, word="DANGER", rate=2.5)],
     sfx=[(0.2, "heartbeat", 0.5), ("danger", "hurt", 0.5)], notes="Alarm: DANGER")
shot("px_arena", M, ["Your heart *races*.", "Stress hormones flood in."],
     hero=[H(0, C.hands_on_head, x=320)],
     icons=[dict(k="heart", x=740, y=560, at=-1, rate=4.5), dict(k="cort", x=540, y=700, s=0.9, at="hormones")],
     sfx=[(0.0, "heartbeat", 0.6), ("hormones", "riser", 0.4)], shake=("races", "hormones", 4), notes="Heart races; red cortisol drops rain")
shot("px_vault", M, ["One of them, *cortisol*, makes it harder to pull memories out, even the ones you know well."],
     hero=[H(0, C.think, x=320), H("harder", C.sad, x=320)],
     icons=[dict(k="cort", x=540, y=560, s=0.8, at=0.0), dict(k="mem", x=740, y=760, at=0.2, lock="harder")],
     sfx=[("cortisol", "blip", 0.5), ("harder", "buzz", 0.5)], notes="The answer block gets locked")
shot("px_vault", M, ["In one study, people given a cortisol-like drug an hour before a memory test recalled *fewer* words they had learned the day before."],
     hero=[H(0, C.present, x=300)],
     icons=[dict(k="study", x=540, y=520, s=0.85, at=0.1, lines=[("STUDY  2000", CYAN), ("CORTISOL BEFORE TEST", WHITE), ("= FEWER WORDS", RED)])],
     sfx=[(0.1, "page", 0.5), ("fewer", "deflate", 0.4)], notes="de Quervain et al. 2000")

# ============================================================================= PART 2 THE WORRY TAX (chip_tick)
M = "chip_tick"
shot("px_arena", M, ["But there's a second thief.", "*Worry.*"],
     hero=[H(0, ST, x=320, look=(1, 0))], icons=[dict(k="ghost", x=760, y=640, at="worry", text="WORRY")],
     sfx=[(("worry", 0.45), "whoosh", 0.35)], notes="A worry ghost floats in")
shot("px_arena", M, [("\"What if I *fail*?\" \"What will everyone say?\"", "What if I fail? What will everyone say?")],
     hero=[H(0, C.hands_on_head, x=540)],
     icons=[dict(k="tb", text="what if I fail?", at=0.0, size=34), dict(k="tb", text="what will they say?", at="everyone", size=34, dx=120, up=330)],
     sfx=[(0.0, "pop", 0.4), ("everyone", "pop", 0.4)], notes="Worry thoughts")
shot("px_vault", M, ["Those thoughts don't just feel bad.", "They use up your *working memory*, the mental desk space you need to solve the question."],
     hero=[H(0, C.think, x=540)],
     icons=[dict(k="hp", x=540, y=360, s=0.9, frm=1.0, to=0.4, t0="working", t1="question", at=0.0),
            dict(k="ghost", x=300, y=640, s=0.6, at="working"), dict(k="ghost", x=780, y=660, s=0.6, at=("working", 0.5))],
     sfx=[("working", "hurt", 0.4), ("question", "hurt", 0.4)], notes="Worry ghosts drain the WORKING MEMORY bar")
shot("px_vault", M, ["And here's the wild part: under pressure, the students with the *strongest* working memory often choke the most,"],
     hero=[H(0, C.excited, x=540), H("choke", C.shocked, x=540)],
     icons=[dict(k="hp", x=540, y=360, s=0.9, frm=1.0, to=0.2, t0="choke", t1=("choke", 0.6), at=0.0, label="STRONG MEMORY")],
     sfx=[("strongest", "powerup", 0.4), ("choke", "hurt", 0.6)], shake=("choke", ("choke", 0.5), 7), notes="The strongest bar drops the most")
shot("px_vault", M, ["because pressure *steals* exactly what they rely on."],
     hero=[H(0, C.sad, x=540)], icons=[dict(k="hp", x=540, y=360, s=0.9, frm=0.2, at=-1, label="STRONG MEMORY"), P("PRESSURE = THIEF", y=560, at="steals", bg=RED, fg=WHITE)],
     sfx=[("steals", "buzz", 0.5)], notes="Pressure is the thief")

# ============================================================================= PART 3 MOCK VS REAL (chip_water)
M = "chip_water"
shot("px_home", M, ["So why do mocks feel *easy*?"], hero=[H(0, C.confident)], sfx=[(0.0, "whoosh", 0.4)],
     icons=[P("PRACTICE MODE?", y=420, at="easy", bg=GRN, fg=WHITE)], notes="Back in the bedroom")
shot("px_home", M, ["During a mock, nothing's at *stake*.", "Your desk space is free."],
     hero=[H(0, C.present)], icons=[P("STAKES: 0", y=330, at="stake", bg=CYAN), dict(k="hp", x=540, y=520, s=0.9, frm=1.0, at="free")],
     sfx=[("stake", "blip", 0.5), ("free", "coin", 0.5)], notes="Full bar")
shot("px_home", M, ["And you practise in the same room, same chair, same snacks.", "Memory *loves* context."],
     hero=[H(0, C.present, x=420), H("loves", C.excited, x=420)],
     icons=[P("SAME ROOM", x=760, y=360, at="room", size=30), P("SAME CHAIR", x=760, y=470, at="chair", size=30, bg=CYAN),
            P("SAME SNACKS", x=760, y=580, at="snacks", size=30, bg=ORG), dict(k="heart", x=420, y=520, s=0.6, at="loves", rate=1.2)],
     sfx=[("room", "blip", 0.4), ("chair", "blip", 0.4), ("snacks", "blip", 0.4), ("loves", "coin", 0.5)], notes="Context")
shot("px_sea", M, ["Scuba divers who learned words underwater remembered them *better* underwater than on land."],
     hero=[H(0, ST, x=320, look=(1, -0.3)), H("better", C.excited, x=320)],
     icons=[dict(k="study", x=540, y=520, s=0.85, at=0.2, col=CYAN, lines=[("DIVERS 1975", CYAN), ("LEARN UNDERWATER", WHITE), ("RECALL BETTER THERE", GRN)])],
     sfx=[(0.2, "page", 0.5), ("better", "coin", 0.5)], notes="Godden & Baddeley 1975")
shot("px_arena", M, ["Change the room, the clock, the silence... and recall gets *harder*."],
     hero=[H(0, ST, x=320), H("harder", C.confused, x=320)],
     icons=[dict(k="clock", x=760, y=560, s=0.8, at="clock", speed=3.0), dict(k="hp", x=540, y=400, s=0.8, frm=1.0, to=0.5, t0="harder", t1=("harder", 0.5), at=0.0)],
     sfx=[("room", "whoosh", 0.4), ("harder", "hurt", 0.4)], notes="New room, new clock: bar drops")

# ============================================================================= PART 4 BEAT THE BOSS (chip_power)
M = "chip_power"
TIPS = ("PLAY IT REAL", "DUMP WORRY", "RENAME IT", "TEST YOURSELF")
shot("px_hills", M, ["So how do you *beat* it?"], hero=[H(0, C.confident)],
     icons=[dict(k="tip", n=i + 1, text=t, x=540, y=360 + i * 140, s=0.95, at=0.15 + 0.15 * i, on=99) for i, t in enumerate(TIPS)],
     sfx=[(0.0, "powerup", 0.5)] + [(0.15 + 0.15 * i, "blip", 0.4) for i in range(4)], notes="Power-up level: four tips")
shot("px_hills", M, ["*One.* Practise like it's real: timed papers, silent room, no phone."],
     hero=[H(0, C.present, x=360)],
     icons=[dict(k="tip", n=1, text=TIPS[0], x=540, y=330, s=0.95, at=-1, on="one"), dict(k="clock", x=760, y=620, s=0.75, at="timed", speed=2.0),
            P("NO PHONE", x=760, y=820, at="phone", bg=RED, fg=WHITE, size=30)],
     sfx=[("one", "coin", 0.5), ("timed", "blip", 0.4), ("phone", "blip", 0.4)], notes="Tip 1")
shot("px_hills", M, ["Make the mock feel *scary*, so the exam feels normal."],
     hero=[H(0, C.confident, x=360)], icons=[dict(k="boss", x=760, y=640, s=0.55, at=0.0, hp=0.3), P("BOSS = NORMAL", y=330, at="normal", bg=GRN, fg=WHITE)],
     sfx=[("scary", "hurt", 0.3), ("normal", "coin", 0.5)], notes="The boss shrinks")
shot("px_hills", M, ["*Two.* Dump your worries.", "Students who spent ten minutes writing about their fears right before a big exam scored *higher*."],
     hero=[H(0, C.present, x=340)],
     icons=[dict(k="tip", n=2, text=TIPS[1], x=540, y=330, s=0.95, at=-1, on="two"), dict(k="note", x=760, y=660, s=0.9, at="writing", crumple="higher"),
            dict(k="score", label="EXAM", pct=90, col=GRN, x=760, y=660, s=0.7, at=("higher", 0.3))],
     sfx=[("two", "coin", 0.5), ("writing", "page", 0.5), ("higher", "powerup", 0.5)], notes="Write the worries, crumple, score up (Ramirez & Beilock 2011)")
shot("px_hills", M, ["*Three.* Rename the feeling.", "A racing heart doesn't mean you're failing; it means your body is getting *ready*."],
     hero=[H(0, C.think, x=340), H("ready", C.excited, x=340)],
     icons=[dict(k="tip", n=3, text=TIPS[2], x=540, y=330, s=0.95, at=-1, on="three"),
            dict(k="heart", x=760, y=600, s=0.9, at="racing", word="DANGER", word2="READY", ready="ready", rate=3.0)],
     sfx=[("three", "coin", 0.5), ("racing", "heartbeat", 0.5), ("ready", "powerup", 0.5)], notes="Heart: DANGER -> READY")
shot("px_hills", M, ["Students told that scored higher on GRE *math*."],
     hero=[H(0, C.excited)], icons=[dict(k="study", x=540, y=520, s=0.85, at=0.0, col=GRN, lines=[("STUDY  2010", GRN), ("STRESS = FUEL", WHITE), ("GRE MATH: HIGHER", YEL)])],
     sfx=[(0.0, "page", 0.4), ("math", "coin", 0.5)], notes="Jamieson et al. 2010")
shot("px_hills", M, ["Number *four.* Test yourself, don't just reread.", "Memories you practise pulling out hold up better under *stress*."],
     hero=[H(0, C.present, x=340), H("stress", C.confident, x=340)],
     icons=[dict(k="tip", n=4, text=TIPS[3], x=540, y=330, s=0.95, at=-1, on="four"), dict(k="mem", x=760, y=660, s=0.8, at="memories"),
            dict(k="cort", x=760, y=660, s=0.6, at="stress")],
     sfx=[("four", "coin", 0.5), ("memories", "blip", 0.4), ("stress", "powerup", 0.5)], notes="Memory stays unlocked even in the cortisol rain (Smith et al. 2016)")

# ============================================================================= ENDING (chip_victory)
M = "chip_victory"
shot("px_sunset", M, ["You don't fail the real exam because you're not smart *enough*."],
     hero=[H(0, ST, look=(0, -0.2))], sfx=[(0.0, "chime", 0.4)], cam=[(0, 540, 900, 1.2), ("end", 540, 900, 1.08)], notes="Calm sunset")
shot("px_sunset", M, ["You fail because your brain is trying to *protect* you."],
     hero=[H(0, C.point_self, mouth="smile", mouth_k=0.5)], icons=[dict(k="heart", x=540, y=560, s=0.8, at="protect", rate=1.0, word="PROTECT", ready=0)],
     sfx=[("protect", "chime", 0.5)], notes="A calm green heart")
shot("px_sunset", M, ["Train it to feel *safe*... and it'll show what you really know."],
     hero=[H(0, C.confident), H("know", C.excited)],
     icons=[dict(k="boss", x=780, y=620, s=0.5, at=0.0, hp=0.0), dict(k="score", label="REAL EXAM", pct=92, col=GRN, x=540, y=440, s=0.8, at="know")],
     sfx=[("safe", "blip", 0.4), ("know", "levelup", 0.6)], notes="Boss defeated: REAL 92%")
shot("px_sunset", M, [("LOWKEY EXPLAINED.", "Lowkey explained.")],
     hero=[H(0, C.wave, k=0.6)], icons=[dict(k="sign", x=540, y=500, at=0.0)], sfx=[(0.0, "coin", 0.6)],
     cam=[(0, 540, 900, 1.05), ("end", 540, 900, 1.05)], notes="Sign-off card")
