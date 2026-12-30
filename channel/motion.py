"""Active character rig (from ep11 on): keyframed poses + locomotion moves that carry the hero through the set,
including into depth (smaller scale, higher ground line, foreshortened stride). ep12 adds: slip-and-fall, sit,
pant (hands on knees), crouch (tie shoes), trudge, jog in place, cheer, push-up-ish 'drop', fist pump."""
import math
import numpy as np
import character as C
import world as WD

RUN_STRIDE = C.STRIDE * 1.5


class Actor(C.Track):
    """moves: list of dict(kind, t0, t1, x, y, s, ...). Position carries from move to move."""

    def __init__(self, keys, moves=(), seed=1, extra=False):
        super().__init__(keys, (), seed=seed, extra=extra)
        self.moves = sorted(moves, key=lambda m: m["t0"])
        k0 = self.keys[0][1]
        self.start = (k0["x"], k0["y"], k0["scale"])

    def loc(self, t):
        x, y, s = self.start
        for m in self.moves:
            x1, y1, s1 = m.get("x", x), m.get("y", y), m.get("s", s)
            if t >= m["t1"]:
                x, y, s = x1, y1, s1
                continue
            if t < m["t0"]:
                break
            u = (t - m["t0"]) / max(1e-6, m["t1"] - m["t0"])
            if m["kind"] in ("walk", "run", "trudge"):
                a = 0.12
                ue = (u * u / (2 * a * (1 - a)) if u < a else (1 - (1 - u) ** 2 / (2 * a * (1 - a)) if u > 1 - a else (u - a / 2) / (1 - a)))
            elif m["kind"] == "fall":
                ue = u * u                                   # gravity: accelerate
            else:
                ue = C.ease(u, "io")
            return x + (x1 - x) * ue, y + (y1 - y) * ue, s * (s1 / s) ** ue, m, u, (x, y, s)
        return x, y, s, None, 0.0, None

    def raw(self, t):
        p = super().raw(t)
        x, y, s, m, u, st = self.loc(t)
        p["x"], p["y"], p["scale"] = x, y, s
        if m is None:
            return p
        k = m["kind"]
        x0, y0, s0 = st
        dx = m.get("x", x0) - x0
        sg = 1 if dx > 0 else (-1 if dx < 0 else m.get("f", 1))
        if k in ("walk", "run", "trudge"):
            run = k == "run"
            depth = abs(math.log(max(1e-3, s / s0)))
            dist = abs(x - x0) / s + depth * 260
            ph = 2 * math.pi * dist / (RUN_STRIDE if run else C.STRIDE * (0.8 if k == "trudge" else 1.0)) + m.get("ph", 0.0)
            side = min(1.0, abs(dx) / max(1.0, abs(dx) + depth * 900 * s0)) if abs(dx) >= 40 else 0.0
            fs = sg * (0.45 + 0.55 * side)
            legs, arms = C.walk_cycle(ph, fs)
            if run:
                legs = tuple((a * 1.45, a * 1.45 + (b - a) * 1.5) for a, b in legs)
                arms = tuple((a * 1.6, a * 1.6 + 70 * sg) for a, b in arms)
                p["lean"] = 11 * sg * (0.4 + 0.6 * side)
                p["yoff"] = 10 * abs(math.sin(ph))
            elif k == "trudge":
                legs = tuple((a * 0.7, b * 0.7) for a, b in legs)
                arms = tuple((a * 0.3, a * 0.3 + 4) for a, b in arms)
                p["lean"] = 9 * sg
                p["tilt"] += 8
                p["look"] = (0.3 * sg, 0.9)
            else:
                p["lean"] = 3 * sg
                p["yoff"] = 3 * abs(math.cos(ph))
            p["legs"] = legs
            if not m.get("keep_arms"):
                p["arms"] = arms
            p["facing"] = m.get("face", 0.75 * sg if side > 0.3 else 0.35 * sg)
            p["walking"] = True
            p["_ph"] = ph
        elif k == "jog":                                     # jog in place (warm-up / training)
            ph = 2 * math.pi * 2.6 * (t - m["t0"])
            legs, arms = C.walk_cycle(ph, 0.45)
            p["legs"] = tuple((a * 1.2, a * 1.2 + (b - a) * 1.6) for a, b in legs)
            p["arms"] = tuple((a * 1.4, a * 1.4 + 75) for a, b in arms)
            p["yoff"] = 8 * abs(math.sin(ph))
            p["_ph"] = ph
        elif k == "jump":
            h = m.get("h", 120)
            if u < 0.18:
                c = math.sin(u / 0.18 * math.pi / 2)
                p["yoff"] = -14 * c
                p["legs"] = ((-14 - 10 * c, 22 * c), (14 + 10 * c, -22 * c))
            elif u < 0.84:
                v = (u - 0.18) / 0.66
                p["yoff"] = h * 4 * v * (1 - v)
                p["legs"] = ((-38, 18), (38, -18))
                if not m.get("keep_arms"):
                    p["arms"] = ((-140, -165), (140, 165))
                p["mouth"], p["mouth_k"] = "smile", 1.0
                p["lean"] = 6 * sg * (1 - 2 * v)
            else:
                c = math.sin((u - 0.84) / 0.16 * math.pi)
                p["yoff"] = -12 * c
                p["legs"] = ((-14 - 8 * c, 18 * c), (14 + 8 * c, -18 * c))
        elif k == "spin":
            p["facing"] = 0.85 * math.cos(2 * math.pi * m.get("n", 1) * u)
            p["arms"] = ((-70, -100), (70, 100))
            p["yoff"] = 8 * math.sin(math.pi * u)
        elif k == "look":
            a = math.sin(2 * math.pi * m.get("n", 1.5) * u)
            p["look"] = (a, -0.2)
            p["facing"] = 0.5 * a
            p["tilt"] += 7 * a
        elif k == "tremble":
            p["x"] += m.get("amp", 3.0) * math.sin(t * 70)
            p["yoff"] += 1.5 * math.sin(t * 53)
        elif k == "shiver":                                  # cold: arms hugged, fast small shake
            p["arms"] = (C.ik((22, 22), -1), C.ik((-22, 26), 1))
            p["x"] += 2.2 * math.sin(t * 90)
            p["tilt"] += 3 * math.sin(t * 40)
        elif k == "hop":
            p["yoff"] = m.get("h", 26) * abs(math.sin(math.pi * m.get("n", 3) * u))
        elif k == "skid":
            p["lean"] = -14 * sg * math.sin(math.pi * u)
            p["legs"] = ((-30 * sg, -20), (10, 4))
        elif k in ("slip", "sit"):                           # slip on ice: feet fly forward, lands sitting
            f = m.get("f", sg)
            if k == "slip" and u < 0.3:
                v = u / 0.3
                p["legs"] = ((70 * f * v, 70 * f * v), (40 * f * v, 50 * f * v))
                p["lean"] = -28 * f * v
                p["arms"] = ((-150, -120), (150, 120))
                p["yoff"] = 50 * math.sin(math.pi * v)
                p["eye_size"], p["mouth"], p["mouth_k"] = 1.3, "O", 1.0
            else:
                p["legs"] = ((84 * f, 88 * f), (78 * f, 84 * f))
                p["lean"] = -12 * f
                p["arms"] = ((-34 * f, -10 * f), (-20 * f, -4 * f))
                p["facing"] = 0.6 * f
                p["yoff"] = 0
                if k == "slip":
                    p["brow_angle"], p["mouth"], p["mouth_k"] = -1, "frown", 0.8
        elif k == "pant":                                    # out of breath, hands on knees
            f = m.get("f", 1)
            p["lean"] = 34 * f
            p["legs"] = ((-10 + 8 * f, -10), (10 + 8 * f, 6))
            p["arms"] = ((18 * f, 6 * f), (26 * f, 14 * f))
            p["facing"] = 0.7 * f
            p["yoff"] = -6 + 2.5 * math.sin(t * 14)
            p["mouth"], p["mouth_k"] = "O", 0.6 + 0.3 * math.sin(t * 14)
            p["eyes"] = 0.0
        elif k == "crouch":                                  # crouch down (tie shoes / pick something up)
            f = m.get("f", 1)
            c = min(1.0, u / 0.2) if u < 0.85 else (1 - u) / 0.15
            c = max(0.0, c)
            p["legs"] = ((-10 + 60 * f * c, -10 - 50 * f * c), (10 + 50 * f * c, 6 - 60 * f * c))
            p["lean"] = 30 * f * c
            wig = 8 * math.sin(t * 16) * c
            p["arms"] = ((40 * f * c + wig, 10 * f * c), (50 * f * c - wig, 20 * f * c))
            p["facing"] = 0.7 * f
            p["look"] = (0.4 * f, 1.0)
        elif k == "cheer":                                   # fist pumps
            a = abs(math.sin(math.pi * m.get("n", 3) * u))
            p["arms"] = ((-22, -12), (120 + 40 * a, 150 + 30 * a))
            p["yoff"] = 10 * a
            p["mouth"], p["mouth_k"], p["happy_eyes"] = "smile", 1.0, 1.0
        elif k == "fall":                                    # free fall: arms and legs flail, eyes wide
            w = t * 9
            p["arms"] = ((-150 + 25 * math.sin(w), -170 + 30 * math.sin(w + 1)), (150 + 25 * math.sin(w + 2), 170 + 30 * math.sin(w + 3)))
            p["legs"] = ((-30 + 22 * math.sin(w + 0.5), 10 + 30 * math.sin(w)), (30 + 22 * math.sin(w + 2), -10 + 30 * math.sin(w + 1)))
            p["tilt"] += 6 * math.sin(t * 3)
            p["eye_size"], p["mouth"], p["mouth_k"] = 1.35, "O", 1.0
        elif k == "bounce":                                  # landing in a net: squash and boing
            p["yoff"] = m.get("h", 90) * abs(math.sin(math.pi * 2 * u)) * (1 - u)
            p["arms"] = ((-120, -150), (120, 150))
            p["legs"] = ((-30, 20), (30, -20))
            p["mouth"], p["mouth_k"] = "smile", 0.8
        elif k == "blur":                                    # fast-forward: jittery double-speed fidget
            p["x"] += 18 * math.sin(t * 60)
            p["alpha"] = 0.75 + 0.25 * math.sin(t * 40)
            p["facing"] = 0.6 * math.sin(t * 20)
            ph = t * 30
            legs, arms = C.walk_cycle(ph, 0.5)
            p["legs"], p["arms"] = legs, arms
        elif k == "freeze":                                  # ep15: stops dead mid-stride, finger up... then nothing
            f = m.get("f", sg)
            c = min(1.0, u / 0.08)
            drop = C.ease((u - 0.35) / 0.4, "io") if u > 0.35 else 0.0
            p["legs"] = ((-18 * f * c + (1 - c) * p["legs"][0][0], -22 * f * c), (16 * f * c, 10 * f * c))
            up = C.ik((24 * f, -64 + 70 * drop), 1 if f > 0 else -1)
            p["arms"] = ((-22, -12), up) if f > 0 else (up, (22, 12))
            p["lean"] = 4 * f * (1 - drop)
            p["facing"] = 0.55 * f * (1 - 0.6 * drop)
            p["look"] = (0.2 * f * (1 - drop), -0.5 + 0.4 * drop)
            p["brow_raise"] = 0.8 * (1 - drop)
            p["mouth"], p["mouth_k"] = ("O", 0.6) if drop < 0.5 else ("flat", 0.6)
            p["eye_size"] = 1.0 + 0.15 * (1 - drop)
        elif k == "turn":                                    # smooth turn from facing a to facing b (in the spot)
            a, b_ = m.get("fa", -0.8), m.get("fb", 0.8)
            e = C.ease(u, "io")
            p["facing"] = a + (b_ - a) * e
            p["look"] = (0.9 * (a + (b_ - a) * min(1, e * 1.4)), p["look"][1])
            p["yoff"] += 4 * math.sin(math.pi * u)
            p["legs"] = ((-9 + 10 * math.sin(math.pi * u), -5), (9 - 10 * math.sin(math.pi * u), 5))
        elif k == "push":                                    # push a door open: arm reaches forward, body leans in
            f = m.get("f", sg)
            c = math.sin(math.pi * min(1.0, u / 0.7) / 2)
            up = C.ik((44 * f * c + 10 * f, 10 - 30 * c), 1 if f > 0 else -1)
            p["arms"] = ((-22, -12), up) if f > 0 else (up, (22, 12))
            p["lean"] = 9 * f * c
            p["facing"] = 0.7 * f
        elif k == "juggle":                                  # hands alternate up and down (juggling too many things)
            w = 2 * math.pi * m.get("hz", 2.4) * (t - m["t0"])
            p["arms"] = (C.ik((-26, 20 - 34 * max(0, math.sin(w))), -1), C.ik((26, 20 - 34 * max(0, -math.sin(w))), 1))
            p["look"] = (0.4 * math.sin(w), -0.9)
            p["eye_size"] = 1.15
        elif k == "scratch":                                 # scratching head, puzzled
            ww = 14 * math.sin(t * 22)
            p["arms"] = ((-22, -12), C.ik((18 + ww * 0.3, -62 + ww * 0.2), 1))
            p["tilt"] += 8
            p["look"] = (-0.4, -0.6)
            p["brow_tilt"] = 1.0
        elif k == "groove":                                  # ep16: bobbing to the beat (bpm), shoulders + head sway
            w = 2 * math.pi * m.get("bpm", 116) / 60 * (t - m["t0"])
            a = m.get("amp", 1.0)
            p["yoff"] += 7 * a * abs(math.sin(w / 2))
            p["tilt"] += 7 * a * math.sin(w / 2)
            p["lean"] = 3 * a * math.sin(w / 2)
            if not m.get("keep_arms"):
                p["arms"] = (C.ik((-30 - 6 * math.sin(w / 2), 4 - 14 * max(0, math.sin(w / 2))), -1),
                             C.ik((30 - 6 * math.sin(w / 2), 4 - 14 * max(0, -math.sin(w / 2))), 1))
            p["legs"] = ((-12 - 4 * math.sin(w / 2), -8), (12 - 4 * math.sin(w / 2), 8))
            p["mouth"], p["mouth_k"] = "smile", 0.8
        elif k == "hum":                                     # ep16: humming the earworm: mouth pulses on each note, eyes half shut, sway
            beat = 60 / m.get("bpm", 116)
            tl = t - m["t0"]
            on = 0.0
            for o, _, d in ((0.0, 0, 0.5), (0.5, 4, 0.5), (1.0, 9, 1.0), (2.0, 7, 0.5), (2.5, 4, 1.0)):
                if o * beat <= tl % (3.6 * beat) < (o + d * 0.9) * beat:
                    on = 1.0
            p["mouth"], p["mouth_k"] = ("O", 0.45 + 0.35 * on)
            p["tilt"] += 6 * math.sin(tl * 2 * math.pi / (2 * beat))
            p["eyes"] = 0.55
            p["yoff"] += 3 * on
        elif k == "chew":                                    # ep16: chewing gum: jaw (mouth) pumps, tiny head bob
            w = 2 * math.pi * m.get("hz", 2.6) * (t - m["t0"])
            c = 0.5 + 0.5 * math.sin(w)
            p["mouth"], p["mouth_k"] = ("flat", 0.4) if c < 0.5 else ("O", 0.25 + 0.3 * c)
            p["yoff"] += 2 * c
            p["tilt"] += 2 * math.sin(w)
        elif k == "shake":                                   # ep16: shaking head 'no'
            p["facing"] = 0.35 * math.sin(2 * math.pi * m.get("n", 3) * u) * (1 - u * 0.5)
            p["look"] = (0.6 * math.sin(2 * math.pi * m.get("n", 3) * u), p["look"][1])
        elif k == "glitch":
            rnd = np.random.default_rng(int(t * 60) + 7)
            if rnd.random() < 0.55:
                p["x"] += rnd.uniform(-38, 38)
                p["alpha"] = rnd.uniform(0.35, 1.0)
        return p

    def steps(self, crunch=False):
        out = []
        for m in self.moves:
            if m["kind"] in ("walk", "run", "trudge", "jog"):
                last = None
                for tt in np.arange(m["t0"], m["t1"], 1 / 120):
                    ph = self.raw(tt).get("_ph")
                    if ph is None:
                        continue
                    n = int(ph // math.pi)
                    if last is not None and n != last:
                        out.append((tt, "crunch" if crunch else "step", (0.4 if self.extra else 0.7)))
                    last = n
            elif m["kind"] == "jump":
                out.append((m["t0"] + 0.84 * (m["t1"] - m["t0"]), "land", 0.6))
            elif m["kind"] == "slip":
                out.append((m["t0"] + 0.3 * (m["t1"] - m["t0"]), "thud", 0.8))
        return out


def follow_cam(actor, dur, z=1.12, lag=0.35, dy=0.0, zin=0.35, x_bias=0.6, hs=2.0):
    keys, cx = [], None
    for tt in np.arange(0, dur + 0.1, 0.1):
        x, y, s, *_ = actor.loc(tt)
        tx = 540 + (x - 540) * x_bias
        cx = tx if cx is None else cx + (tx - cx) * min(1.0, 0.1 / lag)
        zz = z * (hs / s) ** zin
        keys.append((float(tt), cx, y - 200 * s + dy, zz))
    return keys


def punch(keys, t, amt=0.12, d=0.22):
    """Add a quick zoom punch at time t to a list of (t, cx, cy, z) camera keys."""
    base = _interp(keys, t)
    peak = (t + d * 0.35, base[0], base[1], base[2] * (1 + amt))
    after = (t + d, *_interp(keys, t + d))
    out = [k for k in keys if not (t - 1e-6 <= k[0] <= t + d + 1e-6)]
    out += [(t, *base), peak, after]
    return sorted(out, key=lambda k: k[0])


def _interp(keys, t):
    if t <= keys[0][0]:
        return keys[0][1:]
    if t >= keys[-1][0]:
        return keys[-1][1:]
    for (t0, *a), (t1, *b) in zip(keys[:-1], keys[1:]):
        if t0 <= t <= t1:
            u = WD.smooth((t - t0) / max(1e-6, t1 - t0))
            return tuple(x + (y - x) * u for x, y in zip(a, b))
    return keys[-1][1:]
