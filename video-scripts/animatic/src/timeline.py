# Builds timeline.json from per-scene narration WAVs (vo/s1..s9.wav). Word times are estimated
# proportionally to word length + punctuation pauses (good enough for an animatic).
import json, wave, re, sys, os
VO = sys.argv[1]; OUT = sys.argv[2]
lines = json.load(open(os.path.join(VO, 'lines.json')))
lead = [0.35, 0.25, 0.25, 0.25, 0.25, 0.25, 0.25, 1.0, 0.25]   # silence before VO in each scene
tail = [0.45, 0.55, 0.6, 0.6, 0.7, 0.7, 1.3, 0.7, 1.6]          # hold after VO
scenes, t0 = [], 0.0
for i, text in enumerate(lines):
    w = wave.open(os.path.join(VO, f's{i+1}.wav')); vd = w.getnframes() / w.getframerate()
    toks = text.split()
    def weight(tok):
        wt = len(re.sub(r'[^A-Za-z0-9]', '', tok)) + 2.5
        if tok.endswith('...'): wt += 9
        elif tok[-1] in '.?!': wt += 7
        elif tok[-1] in ',:;': wt += 3.5
        return wt
    ws = [weight(t) for t in toks]; tot = sum(ws); acc = 0; words = []
    speak = vd - 0.12
    for tok, wt in zip(toks, ws):
        # pause weight belongs after the word: word starts at acc
        words.append({'w': tok, 't': round(lead[i] + 0.06 + speak * acc / tot, 3)})
        acc += wt
    dur = lead[i] + vd + tail[i]
    scenes.append({'start': round(t0, 3), 'dur': round(dur, 3), 'voStart': lead[i], 'voDur': round(vd, 3), 'words': words})
    t0 += dur
json.dump({'total': round(t0, 3), 'scenes': scenes}, open(OUT, 'w'), indent=1)
print('total', round(t0, 2), [round(s['dur'], 2) for s in scenes])
