# Channel memory (creator's standing choices)

- **Narrator voice for new videos: Fenrir** (Kokoro `am_fenrir`, speed ~1.02, General American) — voice option 3
  from `channel/episodes/voice_options.mp4`. It is the default in `channel/sound.py` (`VOICES["N"]`).
  Episode 1 (Michael 0.96) and Episode 2 (Michael 1.1) keep Michael; they pin it in their own files.
- Brand character: the stickman in `channel/character.py` (white round head, thick black lines, minimal face,
  orange scarf). Keep him identical in every video.
- Style: code-drawn and crisp; captions 1–3 words with highlighted key words. Use a DIFFERENT look of background
  for each new video (episode 3 used illustrated scenes in `channel/envs3.py`); the stickman never changes.
- Music: matched to each scene's mood (`thriller`, `drive`, `stakes`, `emotional`), energetic, under the voice;
  sound effects synced to the action. Keep the pace fast (narrator ~1.1 speed, short pauses, cuts every 2–5 s).
  Target loudness −14 LUFS (`LUFS = -14.0` in the episode file).
- Deliver both a vertical Short (≤ 3 min, 1080×1920) and a 16:9 version (`ORIENT=landscape`) so it fills
  the screen on YouTube; plus a code-drawn curiosity-gap thumbnail (no AI-looking art).
- Facts checked with sources; YouTube upload only after the creator approves title, description and visibility.
