# Channel memory (creator's standing choices)

- **Narrator voice for new videos: Fenrir** (Kokoro `am_fenrir`, speed ~1.02, General American) — voice option 3
  from `channel/episodes/voice_options.mp4`. It is the default in `channel/sound.py` (`VOICES["N"]`).
  Episodes 2, 3 and 4 use Fenrir. Episode 1 keeps Michael (0.96), pinned in its own file.
- Character must be ACTIVE (creator request, ep11+): walking toward/away from camera in depth, running, jumping,
  spinning, looking around (the `Actor` rig in `ep11_deja_vu.py`), camera following him. Not a static 2D pose. Movement must be LOGICAL and in 3D depth (creator, ep15+): he walks in/out through real doorways with the wall occluding him (`occlude`/`draw_leaf` in `ep15_doorway.py`, one depth model `scale_at(y)` in `envs15.py`), carries props (`C.carry`), and uses `freeze`/`turn`/`push`/`juggle`/`scratch` moves to act out the line.
- Brand character: the stickman in `channel/character.py` (white round head, thick black lines, minimal face,
  orange scarf). Keep him identical in every video.
- Style: code-drawn and crisp; captions 1–3 words with highlighted key words. Use a DIFFERENT look of background
  for each new video, never repeating an earlier look (ep2 beige, ep3 illustrated rooms `envs3`, ep4 pastel studio +
  blueprint `envs4`, ep5 app world `envs5`, ep6 comic-poster palette: classroom/desert/stage `envs6`, ep7 moody cinematic `envs7`, ep8 notebook doodle
  `envs8`, ep9 8-bit game world `envs9` + chiptune, ep10 filter-vs-reality `envs10`, ep11 VHS time-loop `envs11` + synthwave/tape music, ep12 New-Year-vs-January calendar world `envs12` + party/winter/training/anthem music; active rig now in `motion.py`, ep13 'Memory Clockwork' teal/brass clock world + instant photos `envs13` + clockwork/golden_hour/grey_loop/freefall/kaleido/time_swell music); ep14 '3 AM Cinema' moonlit bedroom/velvet memory cinema/night-shift control room/scan lab/cringe archive/sunny street/dawn `envs14` + lullaby_3am/projector/alarm_pulse/midnight_lofi/day_whistle/sunrise_keys music; ep15 'Memory Hotel' retro mint/coral/mustard door world (kitchen/living room/hotel corridor/lobby/wireframe sim/film-edit bay) `envs15` + kitchen_funk/lobby_bossa/sim_glass/reel_swing/walkback_pizz/bright_keys music;  ep16 'Risograph Pop' fluoro pink+blue riso print world with halftone + misregistration (supermarket aisle/2 AM bedroom/inside-head studio/record lab/pop-art staff stage/park) `envs16` + uke_clap/musicbox_night/beatbox_studio/lab_bounce/kazoo_pop/loop_tape/lofi_fix music built on one original earworm jingle; the stickman never changes. Sign-off card: "LOWKEY EXPLAINED."
- CINEMATIC LOOK (creator chose this, ep14+): every episode sets `CINE` (+ per-set `CINE_ENV`) for `cine.py`: key light glow +
  light rays from the scene's light source, bloom, a per-episode colour grade, vignette, floating dust/particles, and soft contact
  shadows under every character, plus `aces` filmic tone mapping (~0.6) and `ao` contact shading where each set's wall meets the
  floor (`ao_y` per env). Light/grade touch ONLY the set (drawn before characters), so the stickman stays pure black/white.
  Keep it tasteful (light strength ~0.3–0.45); each episode gets its own grade. Reference: `channel/episodes/cinematic_before_after.jpg`.
- RETENTION KIT (creator approved, ep14+, `retain.py`): every episode sets `PROGRESS` (numbered 1-2-3 tracker that fills in
  per reason/step), `COMMENT_CTA` (animated 'COMMENT <WORD>' bubble on the ending ask), `AUTO_WHOOSH = True` (whoosh on hard cuts),
  `REVEALS` (riser + short music drop into the big reveal shots), and `CINE["dof"]` (background softly blurs on close-ups; opt a
  set out with `CINE_ENV[env]["dof"] = None` when he stands on it). Script needs a comment-bait ending line to match the CTA.
- STORY LOOP SCRIPTS (creator approved, ep14+): every script is built from chained 'dopamine loops': (1) STAKES (someone to
  root for, something at risk, urgency), (2) BIG QUESTION (enough context that a question pops up), (3) HEAD FAKE (set up A,
  snap to B), (4) RE-HOOK (open the next loop immediately, e.g. 'But the timing? That's a different problem.'). A 2-min video
  = ~4-5 loops, one per PROGRESS step, a new beat every ~20-30 s. Mark each loop's parts in script.md.
- EVERY new video gets its own unique style (visual look AND sound palette never reused from earlier
  episodes). Background music must keep changing within the video, section to section, in a smooth, good way.
- Music: matched to each scene's mood (`thriller`, `drive`, `stakes`, `emotional`), energetic, under the voice;
  sound effects synced to the action. Keep the pace fast (narrator ~1.1 speed, short pauses, cuts every 2–5 s).
  Target loudness −14 LUFS (`LUFS = -14.0` in the episode file).
- Deliver both a vertical Short (≤ 3 min, 1080×1920) and a 16:9 version (`ORIENT=landscape`) so it fills
  the screen on YouTube; plus a code-drawn curiosity-gap thumbnail (no AI-looking art).
- Thumbnail rule (always): the text must make the TOPIC obvious at a glance AND hook (e.g. 'I CAN HEAR YOUR
  THOUGHTS' + '...and it's terrifying'); max ~3–5 big words, high contrast, never cut off or covering the face.
- Facts checked with sources; YouTube upload only after the creator approves title, description and visibility.
