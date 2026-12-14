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

Gaps the engine does not have yet (to be built during the benchmark):
1. Ezutachan's character (`assets/avatars_classic/ezutachan`) from the official design.
2. Lip sync: talking mouth shapes driven by each speaker's dialogue audio (narration keeps mouths closed).
3. ElevenLabs as the voice route via the connector, with multi-speaker dialogue and caching.
4. 2-5 word caption groups with a yellow active word + an SRT export (the engine does one word at a time).
5. Episode packaging: `Ezutachan_Episode_NNN.*` files + report.

## Main cast

| who | role | model | voice |
|---|---|---|---|
| **Ezutachan** | lead, brand identity, narrator | `assets/avatars_classic/ezutachan` | Luke `XwoZPZxbynR76suxXMHd` (approved) |
| **Washington** (2026-12-14) | co-main, Ezutachan's best friend: funny, loyal, a bit chaotic | `assets/avatars_classic/washington` | Sheldon `ujcXHLWtGPYXnqBoMBgg` (waiting for approval) |

Both are in every episode by default (`config/production-settings.json` "default_cast" and "duo_rules"). Each
has his own face set in `assets/faces_by_avatar/<name>/`. Details: `characters/<name>/README.md`.

Acting verbs added for the duo (any character can use them): `laugh`, `dance`, `celebrate`, `scared`,
`confused` (see `bounce/STORY_PIPELINE.md`, "Acting kit").

## Where things live

- `config/` - permanent settings (character, voices, captions, audio, render, budget)
- `assets/references`, `assets/audio` - Maki's private files, copied from the project folder by
  `scripts/sync_assets.sh` (NOT in git: this repo is public)
- `episodes/episode-NNN/` - one folder per episode, never overwritten
- `SETUP_STATUS.md` - what is installed, verified and still missing

## New cloud machine?

`bash ezutachan/scripts/cloud_setup.sh` installs Blender 5.1 (official `bpy` package), the graphics library it
needs without a GPU, the Python packages, and copies the private assets. About 3 minutes.
