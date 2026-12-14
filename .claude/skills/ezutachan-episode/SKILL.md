---
name: ezutachan-episode
description: Make a full Ezutachan episode from a script (a message that is only a script means this). Covers voice lines on ElevenLabs within the credit budget, staging with Ezutachan, lip sync, grouped captions, the final render on Maki's computer and the Ezutachan_Episode_NNN delivery files with a measured report.
---

# Make an Ezutachan episode

Read first: `ezutachan/README.md`, `ezutachan/SETUP_STATUS.md`, `ezutachan/config/*.json`, `bounce/STORY_PIPELINE.md`.
Ezutachan's look, voice (Luke, `XwoZPZxbynR76suxXMHd`), music and caption style are locked. Never swap any of
them, or the voice provider, without Maki saying so.

Washington (co-main, Ezutachan's best friend, added 2026-12-14) is in the cast of every episode by default:
`"cast": {"ezutachan": "ezutachan", "washington": "washington"}`. His voice is in `voice-registry.json`
(`washington`). Maki's words stay exact: never write lines for him into Maki's script. Stage him beside Ezutachan,
reacting and complicating things (`wink`, `confused`, `scared`, `shock`, `celebrate`, `dance`, `laugh`). Lines the
script gives to "Washington" (or "W:", "Wash:") are his dialogue. Never cast `jax` with him.

## 0. Machine

- Cloud: `bash ezutachan/scripts/cloud_setup.sh` then `bash ezutachan/scripts/sync_assets.sh` (music + references
  come from the project folder, never from git). Use the "Ezutachan studio" environment: the default one cannot
  download ElevenLabs audio (403 from elevenlabsusercontent.com).
- Finals (1080x1920) and character building run on Maki's computer through Remote Control. The cloud has no
  graphics card: use it for staging, checks and low-res stills only.

## 1. Script -> lines

- Use Maki's words exactly. No added lines, no calls to action.
- Split into lines in `ezutachan/episodes/Ezutachan_Episode_NNN/lines.json` (same format as
  `ezutachan/benchmark/lines.json`): `id`, `speaker`, `kind` (`narration` | `dialogue` | `thought`), `text`,
  `voice_id`, `file`, `words`, `duration`, plus top-level `credits_used` (from the account after generating). Narration is Ezutachan's voice and never moves a mouth; only `dialogue`
  lines get lip sync.
- Supporting voices: reuse the one in `voice-registry.json` for that character; for a new character pick one from
  the ElevenLabs voice list and add it to the registry.

## 2. Budget, then voices

- Count characters: about 0.5 credits per character (eleven_v4). Target 1,500 credits or less per 60-90 s episode.
  Check `account_get_usage` first; stop and ask Maki if the episode would pass the monthly 40,000.
- One take per line (`generations_count` 1). Never regenerate a line whose text, voice and model are unchanged:
  if lines.json already has a file for it, reuse it. At most one retake for a clearly broken line.
- Download each finished line next to lines.json (they stay out of git): `creative_get_generations` gives a
  `full_res_url`; `curl -s -f -o <file> "<url>"` works on Maki's PC (verified 2026-12-13).
- The connector returns no word timings. Fill `words` with `python ezutachan/tools/align_lines.py <lines.json>`
  (free, offline pocketsphinx alignment, snapped to the real speech; it refuses a line it cannot align). Every
  line should say `missed 0`. Only for a line it fails, use Scribe speech-to-text with timestamps on the
  connector (costs credits).

## 3. Stage

- `python make_video.py new <name> --text "..."`, then write `bounce/clips/<name>/plan.json` with
  `"fps": 30, "face_style": "classic", "caption_style": "group"` and `"cast": {"ezutachan": "ezutachan", ...}`.
- `python ezutachan/tools/dialogue_track.py bounce/clips/<name> <lines.json> <audio dir>` makes `audio/vo.wav`,
  `timings.json` (with `lines`, used for lip sync and caption breaks) and `script.txt`. Copy the official music to
  `bounce/clips/<name>/audio/music.mp3`.
- Stage every beat by STORY_PIPELINE rules. Hook: Ezutachan big in frame and moving in the first second.
- Two people facing each other with raised held items cover faces: give the one not showing the item
  `"arm": "down"`. A `hop` keeps a held item up.
- `python make_video.py check <name>` must say 0 problems. Then render a few stills
  (`SEG=<beat> python bounce/run.py bounce/clips/<name>/story.py --fps 30 --res 540x960 --samples 8 --sheet-only
  --frames N-N --out ...`) and look at them: faces visible, props not overlapping, subject not tiny.

## 4. Render (Maki's computer)

Takes about 3.2 h per 60 s (6.4 s per finished frame). Windows sleeps after 30 min idle: first ask the Claude app
to keep the PC awake (`request_keep_awake`), and run the render in the background.

`python bounce/tools/story_render.py bounce/clips/<name> --res 1080x1920 --samples 24 --quality final --jobs 3`
-> `out.mp4` + `out.srt` + `caption_groups.json`. The mix ducks the music and masters to -14 LUFS, -1 dBTP.

## 5. Package and report

`python ezutachan/tools/package_episode.py bounce/clips/<name> <NNN> --title "..." --lines <lines.json>`
writes the seven `Ezutachan_Episode_NNN*` files and a report with measured specs and loudness. Fix every
**FIX** row. Say plainly that you cannot watch or listen, and ask Maki to check the voices, music level and
lip sync.
