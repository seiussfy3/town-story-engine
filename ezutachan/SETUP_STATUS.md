# Ezutachan setup status

Last updated: 2026-12-13 (Maki's computer set up, Ezutachan built)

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

## Maki's computer (checked 2026-12-13)

| item | result |
|---|---|
| Machine | Windows 10 Pro 19045, AMD Ryzen 5 2500U (4 cores / 8 threads), 14.9 GB RAM, C: 178 GB free |
| Graphics | AMD Radeon Vega 8 (built-in, 1 GB shared) + Radeon 530 (2 GB). No NVIDIA card. |
| Installed | Git 2.52, Python 3.12.10 (all users, packages in Program Files), FFmpeg 8.0.1, Blender 5.1.2 (same as the cloud) |
| `setup_check.py` | ALL READY; Roblox Player + Studio installed; ROBLOX_API_KEY in keys.env works |
| Character building | works (Ezutachan built here) |
| EEVEE (the video renderer) | **crashes** in the AMD OpenGL driver (atio6axx.dll), even on an empty scene. Vulkan refused: drivers too old. |
| Cycles on the CPU | works (turnaround: 4 views in about 5.5 min) |

So this PC cannot draw videos yet. Fix options: update the AMD graphics driver, or set Blender to the
"Power saving" GPU in Windows graphics settings, then re-test; otherwise render in the cloud.
Note: Claude's desktop app redirects files written into AppData; install tools system-wide or under Downloads.

## Not available / limits

| item | status |
|---|---|
| GPU | none in the cloud machine (4 CPUs, 15 GB RAM, 60 GB disk). Full 1080x1920 renders here would take many hours per episode. |
| ElevenLabs direct API from code | not tested; the connector works, so voices are made through it |
| Free Microsoft voice (edge) | blocked by the cloud network; not needed (ElevenLabs is the official voice) |
| Lip sync | not in the engine yet - to build |
| Ezutachan 3D character | BUILT 2026-12-13 (hair: Brown Fringed Hair 13379434904), see characters/ezutachan/ |

## Waiting on Maki

1. Approve the official design: black hoodie (recommended) or navy jacket.
2. Pick Ezutachan's ElevenLabs voice from samples.
3. Monthly ElevenLabs spending limit.
4. Where final videos render: your computer (GPU, fast) or the cloud (slow).
5. Confirm you have the rights to use the background music on monetized videos.
6. ~~Optional: a free Roblox API key in keys.env~~ done 2026-12-13 (in keys.env on Maki's PC, not in git).
7. Fix or decide local video rendering (EEVEE crashes on this PC's AMD driver, see above).

## Decisions made

- Official clothing proposal: black zip-up hoodie (6 of 12 sheets + the written brief agree).
- Architecture: Blender engine + ElevenLabs + engine post-production. Remotion and Three.js not needed for now.
