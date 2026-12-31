# Project memory (Ezutachan)

Short, lasting facts for whoever works here next. Details live in the files named below. This file is public with the
repo: never write keys, passwords, tokens, account or payment details here.

## Maki's standing decisions
- A message with only a script = make the complete finished video. Ideas and scripts on request = text only.
- Maki's words are used exactly. Washington never gets extra lines, only acting.
- Clean direct cuts, no filler scenes, walks, entrances, exits or doors unless the script tells them (2026-12-31; this
  replaced the 2026-12-15 "show every move between places" rule).
- About 60 s, 1080x1920, 30 fps. Never pad, never cut words.
- ElevenLabs only, no silent fallback; up to 40,000 credits a month, one take per line, reuse unchanged lines.
- Official music in every episode, 20-23 dB under speech (set to 21). Maki confirmed the rights (2026-12-15).
- Two laptops (2026-12-31): laptop 1 = final renders and final outputs; laptop 2 = previews and the other production
  work. Hand-over with `ezutachan/tools/share.py` (see the `ezutachan-episode` skill, section 0).
- Local rendering on Maki's laptops only. No purchases, no cloud rendering, no demo, benchmark or practice videos.
- The repo is public: no publishing, pushing or sharing of private files without Maki's yes. Never force-push.

## Locked (approved 2026-12-12 to 2026-12-15)
- Ezutachan: black zip hoodie, dark indigo jeans, eyes visible under the fringe. Voice Luke `XwoZPZxbynR76suxXMHd`.
- Washington: blond spiky hair, green hoodie, beige cargo pants. Voice Sheldon `ujcXHLWtGPYXnqBoMBgg`.
- Both `eleven_v4`. Captions: Montserrat ExtraBold, white, yellow active word, 2-4 words, 70% down.

## Verified facts (speed and graphics: laptop 1 only)
- Final render about 4.2 s per frame, 2.1 h per 60 s (16 samples, 2 jobs, Vega 8; measured 2026-12-14). Indoor
  `home_living` is about twice as slow per frame.
- `eleven_v4` costs 0.5 credits per character. The connector gives no word times: `align_lines.py` makes them.
- These voices speak 2.4 words per second: about 130-150 words for 60 s (measured 2026-12-31).
- Blender on this PC needs the Windows setting GpuPreference=1 for blender.exe (Radeon 530 crashed before).
- Windows sleep crashed renders before; run the same `final` command again to continue.

## Laptop 2 (`DESKTOP-VKRMBR2`, i5-10310U, Intel UHD, 4 GB RAM that cannot be upgraded)
- One Blender job at a time; the scripts work it out from the memory (`settings.fit_jobs`). Close Chrome and other apps first.
- First preview of a scene: about 18 min for 12 s (2026-12-25). Finals are refused here (`machine_role`). If Maki ever
  wants one here: 8 samples (Maki's yes, 2026-12-25), 2.8 to 4.3 h per 60 s.
- Same Python packages and Blender as laptop 1; FFmpeg is 9.1 there and 8.0.1 on laptop 1.
- Its Windows time zone is US Pacific with a China clock: dates from it can be 16 h off.

## Assumed, not proven yet
- The full new command chain on a real episode (episode 001 will show it), keep-awake over a 2 h render, and whether
  Maki likes the quiet place sound that was switched on 2026-12-31.

## Lessons
- Technical PASS is not enough: look at real frames of every shot, and the first seconds of any run frame by frame.
- Claude cannot hear: always ask Maki to listen to voices, music level and lip sync.
- Flat held things hide faces; signs and pizza boxes need a high camera (see the `ezutachan-episode` skill).

## Where things are
`CLAUDE.md` rules, `ezutachan/README.md` workflow, `ezutachan/SETUP_STATUS.md` what was checked and how,
`ezutachan/config/` settings, `.claude/skills/ezutachan-episode/` the production steps, `bounce/STORY_PIPELINE.md` staging.
