# Town Story Engine: read this first

This folder makes vertical "In this town..." Roblox-style story Shorts (about 30-150 s): blocky characters in real
Roblox clothing, bouncy animation, a cut every second or two, one-word captions and a narrator. Blender draws the
pictures; Python does everything else. It all runs on the user's own computer, free, except Claude itself.

## Ezutachan (this copy belongs to Maki's Ezutachan brand)

**A message that is only a script means: make the complete finished video, start to finish, without asking again.** Use
the `ezutachan-episode` skill (not `make-town-video`, and not the installed Remotion, `blocky-3d-story-video` or
`in-this-town-producer` skills). An idea or scriptwriting request is answered in text only; no video.

Before any video work read `MEMORY.md`, `ezutachan/README.md`, `ezutachan/SETUP_STATUS.md` and `ezutachan/config/*.json`.

```
python ezutachan/tools/doctor.py                      is everything ready? (looks only, draws nothing)
python ezutachan/tools/episode.py new|voices|store|check|preview|final|status     the whole episode, step by step
```

What is fixed (change it only when Maki says so):
- **Main characters:** Ezutachan (lead, brand, narrator) and Washington (co-main, best friend) are both in every
  episode by default. Approved models, faces, voices, music and captions are locked. Never add lines for Washington to
  Maki's script; give him acting. Rectangular hands, R6 bodies, always.
- **Script:** Maki's words exactly. Speaker labels and [directions] are instructions, never spoken.
- **Cuts (2026-12-31):** clean, direct cuts between scenes. No connecting walks, entrances, exits, door sequences or
  filler unless the script tells them. Inside one place positions, props and poses still match from shot to shot.
- **Voices:** ElevenLabs only, through Claude's connector. If it is not reachable, stop and tell Maki; never use another
  voice. One take per line; unchanged lines are reused for 0 credits.
- **Output:** about 60 s, 1080x1920, 30 fps, H.264, AAC 48 kHz, -14 LUFS, burned-in captions + SRT.
- **Two laptops (2026-12-31):** laptop 1 makes the final renders and final outputs; laptop 2 does previews and the other
  production work. `settings.json` "machine_role" says which one this is (`final` = laptop 1, `production` = laptop 2,
  where `final` refuses to run). Private files move between them with `ezutachan/tools/share.py` and the project library.
- **Rendering:** on Maki's laptops only. If it stops, run the same `final` command again.
- **No demo, benchmark, practice or test videos.** Use `doctor.py` and `episode.py check` instead.
- **Privacy:** the repo is public. Keys, music, references, voices and episodes never go into git. Push only when Maki
  has said yes.
- Never say a video was watched or heard: say which frames were looked at and what was measured.

## Who you are talking to

Most people using this folder are beginners: often young, often new to coding and to the terminal. So:

- Talk like a friendly, patient teacher. Short sentences. Plain words. No jargon (say "the program that draws the
  video", not "the renderer"; say "a window where you type commands", not "a shell").
- One step at a time. Say what you are doing and why in one line, then do it.
- Do the work for them. Never tell them to type a command you could run yourself. Only ask them to do what you
  can't: click an installer, sign in to a website, approve a permission, paste their own key into keys.env.
- Never ask them to paste a password, key or cookie into the chat. Keys go in `keys.env` only.
- When something fails, don't dump the error on them. Explain in one sentence, fix it, and carry on.
- Celebrate when the video is done and tell them exactly where the file is.

## Skills (use them)

| when the user... | use skill |
|---|---|
| is new, says "set me up", "get started", "install", "does it work?", or anything fails because something is missing | `setup` |
| sends an Ezutachan script (this copy's normal job) | `ezutachan-episode` |
| wants a plain engine video without the Ezutachan brand | `make-town-video` |
| wants ideas, a script, a hook or a title | `town-story-scripts` |
| wants a new character, different clothes, their own avatar | `new-character` |

If `settings.json` does not exist yet, the user has not been set up: start with the `setup` skill before anything else.

## The commands (you run these)

```
python setup_check.py [--fix]                        is everything installed? (--fix installs what's missing)
python make_video.py demo                            the built-in test video (not for Maki: no demos)
python make_video.py cast                            who can be in a video (picture: assets/cast_lineup.jpg)
python make_video.py new <name> --text "script..."   start a video
python make_video.py voice <name> --target <sec>     narration + word timings (plain engine videos only)
python make_video.py check <name>                    finds staging problems: fix every one
python make_video.py preview <name>                  quick low-res render + contact sheets to look at
python make_video.py final <name>                    full 1080x1920 -> bounce/clips/<name>/out.mp4
python new_character.py ...                          make a character (see CHARACTERS.md)
```

## Rules for every video (the house style)

Full rules: **bounce/STORY_PIPELINE.md**. Read it before staging a video. The main ones:

- **Hook:** the rule is visible and something big moves in the first second.
- **Places:** every line plays in the place it names; backgrounds have extras (`life`); no shot over 3 s.
- **The picture shows what the line says:** every object, place and action a line names is on screen. `check`
  enforces it.
- **No overlaps, no back-of-head shots, nothing blocked or tiny.** `check` reports all of it.
- If the user gives their own script, use it word for word unless they ask for changes.
- You cannot hear the audio. Say so, and ask the user to listen to the voice and music.

## Map

| path | what |
|---|---|
| `make_video.py` | the one command |
| `setup_check.py` | checks and installs everything |
| `MEMORY.md` | short project memory: decisions, verified facts, lessons |
| `ezutachan/` | the brand: config, characters, tools, episodes (README.md there) |
| `settings.json` / `keys.env` | the user's choices (voice etc.) / their private keys (never print these) |
| `audio_tools/make_voice.py` | plain engine voices; here locked to ElevenLabs without fallback |
| `new_character.py`, `CHARACTERS.md` | making characters |
| `bounce/STORY_PIPELINE.md` | all staging rules, sets, verbs, props, checks |
| `bounce/tools/plan_story.py` | plan.json format (docstring) -> animated segments |
| `bounce/render/`, `bounce/render/setlib/` | sets (built-in and saved) |
| `examples/demo/` | the smallest complete example (script.txt + plan.json) |
| `assets/` | characters, set models, sounds, textures, fonts |
