# Own-voice Short: animatic (v1)

`own-voice-animatic.mp4`: 1080×1920, 30 fps, 91 s, H.264/AAC, loudness-normalised to -14 LUFS.
The narration is a **placeholder** (offline Piper voice `en_US-ryan-high`). It is not the final voice.

## Rebuild / swap in the final narration (e.g. Gemini "Fenrir")
1. Put one WAV per scene in a folder as `s1.wav … s9.wav`, plus `lines.json` (src/lines.json holds the script lines).
2. `python3 src/timeline.py <wav_dir> src/timeline.json`. Scene lengths and word cues re-time to the new audio.
3. `node src/render.js frames 30` (Playwright/Chromium). This also writes `src/sfx.json`.
4. `python3 src/mix.py <wav_dir>`. Mixes voice, sound effects and the music bed into `mix.wav`.
5. `ffmpeg -framerate 30 -i frames/f%05d.jpg -i src/mix.wav -c:v libx264 -crf 20 -pix_fmt yuv420p -c:a aac -b:a 192k -af loudnorm=I=-14:TP=-1.5 -shortest out.mp4`

Word timings are estimated from word length, not forced-aligned, so captions and cues can drift by about 0.1–0.3 s.
