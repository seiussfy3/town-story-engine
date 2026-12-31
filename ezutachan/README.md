# Ezutachan production system

Maki's brand layer on top of the Town Story Engine (the rest of this repo). The engine draws real blocky Roblox
(R6) characters in real Roblox clothing with Blender, animates them with Roblox's own animation data
(`assets/anims/r6.json`), and cuts, captions and mixes the video. This folder adds Ezutachan's identity, the
ElevenLabs voice, the official music and the per-episode records.

## Architecture (chosen 2026-12-12)

| job | tool | why |
|---|---|---|
| 3D characters, sets, animation, cameras, lighting | **Blender 5.x** via `bounce/` | real R6 rigs + Roblox anims + 40+ built-in sets already look like Roblox stories |
| voice + dialogue | **ElevenLabs** (Claude connector) | Maki's chosen voice service; one voice per character, cached per line |
| word timing for captions | `ezutachan/tools/align_lines.py` (free offline forced alignment of the known script to each line's real audio); ElevenLabs Scribe only for a line it cannot align | real timings, never guessed; the connector returns audio without word times |
| captions, music ducking, -14 LUFS master, encode | engine post step (`story_render.py`, `audio_tools/mix.py`, FFmpeg) | already built and tested |
| Remotion | **not used for now** | the engine already does the timeline, captions and mix; add it only if a caption style needs it |
| Three.js / React Three Fiber | **not used** | Blender gives better lighting and uses the real Roblox meshes |

Added to the engine for this brand (all built): both main characters, lip sync, ElevenLabs lines with a cache, 2-4
word captions with a yellow active word + SRT, resumable renders, checks before drawing, episode packaging + report.

## How an episode is made

Maki sends a script in the chat. Claude does the rest with `tools/episode.py`:

| step | command | what happens |
|---|---|---|
| 1 | `episode.py new --script <file>` | next episode number, exact spoken lines, speakers, voices |
| 2 | `episode.py voices <n>` | which lines need a voice and the credits; Claude makes them on ElevenLabs |
| 3 | `episode.py store <n>` | real word times (free, offline) and the voice cache |
| 4 | staging | Claude writes `director.md` and `plan.json` |
| 5 | `episode.py check <n>` | exact words, voices, faces, props, sounds, staging, continuity: nothing is drawn |
| 6 | `episode.py preview <n>` | small version; Claude looks at the frames and fixes what is wrong |
| 7 | `episode.py final <n>` | 1080x1920, packaged and measured. Stopped? The same command continues |

`episode.py status` shows where every episode stands; `doctor.py` checks the whole system without drawing.

| tool | job |
|---|---|
| `tools/brand.py` | reads `config/*.json` for the others: change a setting there, not in the code |
| `tools/preflight.py` | finds missing or wrong things in an episode's files in seconds |
| `tools/make_clip.py` | one source folder -> checked, rendered clip (`make_clip.sh` calls it) |
| `tools/align_lines.py`, `dialogue_track.py` | word times, voice track |
| `tools/package_episode.py` | the seven delivery files + measured report |
| `tools/share.py` | carries private assets and episode sources between the two laptops as a checked zip |
| `tools/make_faces.py` | the characters' faces and talking mouths |
| `requirements-verified.txt` | the exact package versions that were checked together |

## Main cast

| who | role | model | voice |
|---|---|---|---|
| **Ezutachan** | lead, brand identity, narrator | `assets/avatars_classic/ezutachan` | Luke `XwoZPZxbynR76suxXMHd` (approved) |
| **Washington** (2026-12-14) | co-main, Ezutachan's best friend: funny, loyal, a bit chaotic | `assets/avatars_classic/washington` | Sheldon `ujcXHLWtGPYXnqBoMBgg` (approved 2026-12-14) |

Both are in every episode by default (`config/production-settings.json` "default_cast" and "duo_rules"). Each
has his own face set in `assets/faces_by_avatar/<name>/`. Details: `characters/<name>/README.md`.

Acting verbs added for the duo (any character can use them): `laugh`, `dance`, `celebrate`, `scared`,
`confused` (see `bounce/STORY_PIPELINE.md`, "Acting kit").

## Where things live

- `config/` - permanent settings (character, voices, captions, audio, render, budget)
- `assets/references`, `assets/audio` - Maki's private files (NOT in git: this repo is public): character sheets, the
  animation style reference, official music, extra sound effects, voice cache
- `readiness_test/`, `direction_test/`, `washington_test/`, `benchmark/` - finished test sources from setup, kept as
  examples of the file formats; do not render them again
- `episodes/Ezutachan_Episode_NNN/` - one folder per episode, never overwritten (private, not in git)
- `SETUP_STATUS.md` - what is installed, verified and still missing

## New cloud machine? (only if Maki asks for it: rendering stays on Maki's PC)

`bash ezutachan/scripts/cloud_setup.sh` installs Blender 5.1 (official `bpy` package), the graphics library it
needs without a GPU, the Python packages, and copies the private assets. About 3 minutes.
