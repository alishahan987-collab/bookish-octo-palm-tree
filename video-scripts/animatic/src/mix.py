# Mixes narration + synthesized SFX + a light plucked music bed into mix.wav (48 kHz stereo).
import json, wave, os, sys
import numpy as np
D = os.path.dirname(os.path.abspath(__file__)); VO = sys.argv[1]
SR = 48000; rng = np.random.default_rng(7)
TL = json.load(open(f'{D}/timeline.json')); SFX = json.load(open(f'{D}/sfx.json'))
N = int((TL['total'] + 0.5) * SR); out = np.zeros(N)
def env(n, a=.005, r=.1):
    t = np.arange(n) / SR; e = np.minimum(1, t / a) * np.exp(-t / r); return e
def tone(f, dur, a=.005, r=.1, kind='sin'):
    n = int(dur * SR); t = np.arange(n) / SR; ph = 2 * np.pi * np.cumsum(np.broadcast_to(f, n)) / SR if np.ndim(f) else 2 * np.pi * f * t
    w = np.sin(ph) if kind == 'sin' else np.sign(np.sin(ph)) * .5
    return w * env(n, a, r)
def noise(dur, a=.01, r=.15): n = int(dur * SR); return rng.standard_normal(n) * env(n, a, r)
def lp(x, k):  # simple one-pole low-pass, k in (0,1)
    y = np.zeros_like(x); s = 0
    for i, v in enumerate(x): s += k * (v - s); y[i] = s
    return y
lib = {
 'beep': tone(1000, .18, r=.2) * .5,
 'send': np.concatenate([tone(np.linspace(500, 1400, int(.25 * SR)), .25, a=.01, r=.3)]) * .35,
 'blip': tone(880, .08, r=.05) * .4,
 'scratch': lp(noise(.45, .002, .18), .35) * 1.3 + tone(np.linspace(300, 80, int(.45 * SR)), .45, r=.2, kind='sq') * .25,
 'tapestop': tone(np.linspace(440, 40, int(.5 * SR)), .5, a=.002, r=.5, kind='sq') * .25,
 'pop': tone(np.linspace(900, 300, int(.09 * SR)), .09, a=.001, r=.04) * .55,
 'whoosh': lp(noise(.45, .2, .12), .12) * 2.2,
 'thump': tone(np.linspace(120, 50, int(.25 * SR)), .25, a=.001, r=.08) * .9,
 'shimmer': sum(tone(f, .9, a=.02, r=.35) for f in (1318, 1760, 2093)) * .12,
 'buzz': tone(110, .6, a=.02, r=.3, kind='sq') * .15,
 'click': tone(2500, .03, a=.0005, r=.01) * .7,
 'ding': (tone(1568, .8, r=.3) + tone(2093, .8, r=.25) * .5) * .3,
 'warn': np.concatenate([tone(740, .14, r=.1, kind='sq'), tone(520, .2, r=.12, kind='sq')]) * .22,
 'alarm': np.concatenate([tone(988, .12, r=.08, kind='sq'), np.zeros(int(.05 * SR)), tone(988, .12, r=.08, kind='sq')]) * .2,
 'tick': tone(3000, .02, a=.0005, r=.006) * .35,
 'heart': np.concatenate([tone(60, .12, a=.002, r=.05), np.zeros(int(.08 * SR)), tone(55, .14, a=.002, r=.06)]) * 1.0,
 'sting': (tone(220, .7, r=.3, kind='sq') + tone(233, .7, r=.3, kind='sq')) * .12,
 'flip': lp(noise(.12, .002, .03), .4) * 1.2,
}
for e in SFX:
    s = lib[e['name']]; i = int(e['t'] * SR); j = min(N, i + len(s)); out[i:j] += s[:j - i] * .6
# narration
vo = np.zeros(N)
for k, sc in enumerate(TL['scenes']):
    w = wave.open(f'{VO}/s{k+1}.wav'); sr = w.getframerate(); x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16) / 32768.0
    if w.getnchannels() == 2: x = x.reshape(-1, 2).mean(1)
    x = np.interp(np.arange(int(len(x) * SR / sr)) * sr / SR, np.arange(len(x)), x)
    i = int((sc['start'] + sc['voStart']) * SR); j = min(N, i + len(x)); vo[i:j] += x[:j - i]
vo *= .9 / max(1e-6, np.abs(vo).max())
# music bed: Karplus-Strong plucks, I-V-vi-IV arpeggio @ 112 bpm, silent during scene 8's opening beat
def pluck(f, dur=.6):
    n = int(dur * SR); p = int(SR / f); buf = rng.uniform(-1, 1, p); y = np.zeros(n)
    for i in range(n): y[i] = buf[i % p]; buf[i % p] = .996 * .5 * (buf[i % p] + buf[(i + 1) % p])
    return y
notes = {'C4': 261.6, 'E4': 329.6, 'G4': 392, 'B3': 246.9, 'D4': 293.7, 'A3': 220, 'F3': 174.6, 'A4': 440, 'C5': 523.3}
chords = [['C4', 'E4', 'G4', 'C5'], ['B3', 'D4', 'G4', 'D4'], ['A3', 'C4', 'E4', 'A4'], ['F3', 'A3', 'C4', 'A3']]
cache = {k: pluck(v) for k, v in notes.items()}
mus = np.zeros(N); step = 60 / 112 / 2; t = 0; k = 0
s8 = TL['scenes'][7]; mute = (s8['start'], s8['start'] + s8['voStart'])
while t < TL['total']:
    if not (mute[0] <= t < mute[1]):
        n = chords[(k // 8) % 4][k % 4]; s = cache[n]; i = int(t * SR); j = min(N, i + len(s)); mus[i:j] += s[:j - i]
    t += step; k += 1
mus *= .07 / max(1e-6, np.abs(mus).max())
# duck music under voice
venv = np.convolve(np.abs(vo), np.ones(2400) / 2400, mode='same'); mus *= 1 - .55 * np.clip(venv * 12, 0, 1)
mix = vo + out + mus
mix[-int(.08 * SR):] = 0
mix *= .95 / max(1e-6, np.abs(mix).max())
st = np.stack([mix, mix], 1); st = (st * 32767).astype(np.int16)
w = wave.open(f'{D}/mix.wav', 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(st.tobytes()); w.close()
print('mix ok', round(N / SR, 2), 's, sfx events', len(SFX))
