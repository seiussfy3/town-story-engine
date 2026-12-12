# Ezutachan setup status

Last updated: 2026-12-12 (Phase 1 done; benchmark in progress)

## Verified working (in the Claude cloud machine)

| item | result | how it was checked |
|---|---|---|
| Python 3.13 + engine packages | OK | `setup_check.py` |
| FFmpeg / FFprobe 6.1 | OK | read the music and reference video |
| Node.js 22 / npm 10 / Git | OK | version commands |
| Blender 5.1.2 | OK | official `bpy` from PyPI + `/opt/blender-shim/blender`; `setup_check.py` says ALL READY |
| 3D rendering (EEVEE, CPU only) | OK but slow | test video frames drawn: about 24 s per frame per job at 540x960 |
| ElevenLabs connector | OK | account call: Starter plan, 40,000 credits/month, 0 used; price estimate call works |
| Official music | OK | 3:02, MP3 320 kbps 44.1 kHz stereo, copied to assets/audio/background-music |
| Ezutachan references | OK | 12 sheets read; clothing conflict found (see below) |
| Style reference video | OK | 4:30, 576x1024, 30 fps; one-word white captions mid-screen, cuts every 1-2 s |
| Engine fonts | OK | Fredoka, Montserrat 800/900 (OFL) |
| Characters | 33 ready-made | `assets/cast_lineup.jpg` |

## Not available / limits

| item | status |
|---|---|
| GPU | none in the cloud machine (4 CPUs, 15 GB RAM, 60 GB disk). Full 1080x1920 renders here would take many hours per episode. |
| ElevenLabs direct API from code | not tested; the connector works, so voices are made through it |
| Free Microsoft voice (edge) | blocked by the cloud network; not needed (ElevenLabs is the official voice) |
| Lip sync | built: dialogue lines move the speaker's mouth from the real voice; narration keeps mouths still |
| Ezutachan 3D character | design A approved; being built on Maki's computer (needs the local Roblox install) |

## Waiting on Maki

1. Approve Ezutachan's turnaround picture (once it is built on your computer).
2. Approve the benchmark clip; then the settings are locked.
3. Confirm you have the rights to use the background music on monetized videos.
4. For new cloud sessions, pick the "Ezutachan studio" environment (it can download ElevenLabs audio).

## Decisions made

- 2026-12-12 Maki: look A (black zip hoodie), voice Luke, ElevenLabs limit 40,000 credits/month (only what each
  video needs), finals and character building on Maki's computer, repo stays public (fork), Roblox key in keys.env.
- Engine additions: Ezutachan face set + lip sync, 2-4 word captions (white, black outline, yellow active word,
  Montserrat ExtraBold) + SRT, 30 fps, voice track joiner, episode packager with measured report.

- Official clothing proposal: black zip-up hoodie (6 of 12 sheets + the written brief agree).
- Architecture: Blender engine + ElevenLabs + engine post-production. Remotion and Three.js not needed for now.
