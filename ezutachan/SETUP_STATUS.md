# Ezutachan setup status

Last updated: 2026-12-13 07:50 (Asia/Shanghai). Full readiness check on Maki's computer. Benchmark clip rendered
(first version); waiting on Maki's review. Not yet locked for script-only production.

## Verified working on Maki's computer (checked 2026-12-13, every row tested, not assumed)

| item | result | how it was checked |
|---|---|---|
| Machine | Windows 10 Pro 19045, Ryzen 5 2500U (4 cores / 8 threads), 14.9 GB RAM, C: 170 GB free (D: 484 GB, E: 188 GB) | system query |
| Graphics | Radeon Vega 8 (driver 31.0.21927, 2026-11-30) + Radeon 530 (2022 driver). Blender uses the Vega 8 ("Power saving" GPU setting for blender.exe) | system query + registry |
| Python 3.12.10 + 7 engine packages (numpy, scipy, pillow, opencv, soundfile, pocketsphinx, edge-tts) | OK | `python setup_check.py` = ALL READY |
| Blender 5.1.2 (EEVEE) | OK | rendered the benchmark: 343 frames at 1080x1920, 24 samples, 3 jobs |
| Render speed (final quality) | about 19 s per frame per job, 3 jobs at once = about 6.4 s per finished frame | file times of the benchmark frames |
| FFmpeg / FFprobe 8.0.1 | OK | encoded the benchmark, measured loudness, black-frame scan |
| Git 2.52 | OK | version + repo work |
| Roblox Player + Studio, ROBLOX_API_KEY | OK | `setup_check.py` |
| ElevenLabs connector | OK. Starter plan, 115 of 40,000 credits used, resets 2027-01-12 09:39 | `account_get_usage` |
| ElevenLabs speech | OK. Luke voice, eleven_v4, 33-character test line = 16 credits | real generation |
| ElevenLabs audio download to this PC | OK (curl from elevenlabsusercontent.com) | downloaded + ffprobe: mp3 44.1 kHz mono |
| Word timing (free, offline) | OK. `ezutachan/tools/align_lines.py` (new). On the benchmark lines it agrees with the stored times within 0.05 s median (narration) and 0.13 s (excited friend line) | `--check` run |
| Official music | OK. `ezutachan/assets/audio/background-music/ezutachan_theme.mp3`, 3:02, same file as the project library | size match + used in benchmark |
| Ezutachan reference sheets | OK. All 12 copied to `ezutachan/assets/references/ezutachan/` (private, not in git) | sizes match the library |
| Ezutachan 3D character | built: `assets/avatars_classic/ezutachan/` (R6, black zip hoodie, Brown Fringed Hair 13379434904) | turnaround + benchmark frames |
| Cast / sets / sounds / fonts | 33 characters, 19 sets, 142 sound files, Montserrat 800/900 + Fredoka | file listing |
| Claude skills | ezutachan-episode, make-town-video, town-story-scripts, new-character, setup (repo); in-this-town-producer, remotion, blocky-3d-story-video (installed) | skill list |
| Blender MCP | running (Claude desktop extension); not needed by the engine | process list |

## Benchmark (first version, 2026-12-13)

`bounce/clips/ezu_benchmark/out.mp4` + `out.srt`: 11.43 s, 1080x1920, 30 fps, H.264 High yuv420p, AAC 48 kHz,
-14.6 LUFS integrated, -3.9 dBTP true peak, music bed about 24 dB under the voice, 16 sound effects, 0 black frames,
9 caption groups. Shows: Ezutachan running then holding an envelope, Mia (Jessica voice) with her letter, a
happy-to-shocked face change, dialogue lip sync, 4+ camera angles, driveway set with houses and extras.

Problems I found by looking at frames (to fix before Maki locks the look):
1. Ezutachan's eyes are mostly hidden under his fringe in medium and close shots; the references show clear eyes.
2. His jeans are light, faded and ripped; the references show dark, clean indigo jeans.
3. When he holds the envelope at his side in the two-shot it sits at knee height and reads as floating.
4. In the "completely blank" shots the held letter floats beside him near the mailbox post instead of clearly in
   his hand.
5. Mia's head is darker than her arms and legs (cast colour mismatch).
6. Captions sit on his chest (not his face). Fine for now; watch it in close-ups.
I cannot watch or listen to video: voice, music level and lip-sync timing need Maki's ears.

## Not installed (on purpose)

| item | why not |
|---|---|
| Node.js / npm / Remotion / Three.js / React Three Fiber | not used: Blender draws real Roblox R6 rigs with real Roblox animation data, and the engine already does the timeline, captions, mix and encode. Install only if a future caption style needs Remotion (`winget install OpenJS.NodeJS.LTS`). |
| ELEVENLABS_API_KEY in keys.env | empty; not needed while Claude makes voices through the connector |
| Whisper | not needed: the script is known, so forced alignment is more exact and free |

## Limits to know

- A full-quality render takes about 3.2 hours per 60 s episode (2.4 h for 45 s, 4.8 h for 90 s) on this PC.
  Low-res previews are much faster. Renders keep about 1.5 GB of frames per 11 s, so about 8 GB per 60 s episode
  until the episode is packaged and its frames are cleaned up.
- Windows puts this PC to sleep after 30 min idle on mains power. Long renders need the PC awake: before a render Claude asks the
  Claude app to keep the PC awake (request_keep_awake), or Maki sets Sleep "when plugged in" to Never.
- Close heavy apps during a render: 3 Blender jobs use about 2 GB RAM each.

## Waiting on Maki

1. Watch and listen to the benchmark (voice, music level, lip sync, captions).
2. OK the look fixes above (clear eyes, dark jeans), then approve the fixed benchmark. Then settings are locked.
3. Confirm you have the rights to use the background music on monetized videos.

## Decisions made

- 2026-12-12 Maki: look A (black zip hoodie), voice Luke, ElevenLabs limit 40,000 credits/month (only what each
  video needs), finals and character building on Maki's computer, repo stays public (fork), Roblox key in keys.env.
- Engine additions: Ezutachan face set + lip sync, 2-4 word captions (white, black outline, yellow active word,
  Montserrat ExtraBold) + SRT, 30 fps, voice track joiner, episode packager with measured report, free word aligner.
- Official clothing: black zip-up hoodie (sheets -2, -4, -6, -8, -10, -12 + the written brief agree). Navy jacket
  sheets (-1, -3, -5, -7, -9, -11) are not used, except -5 for face expressions.
- Architecture: Blender engine + ElevenLabs connector + engine post-production. Remotion and Three.js not needed.
- The Windows GPU setting: HKCU\Software\Microsoft\DirectX\UserGpuPreferences, value = full path of
  `C:\Program Files\Blender Foundation\Blender 5.1\blender.exe`, data `GpuPreference=1;` (delete it to undo).
  A new Blender version in a new folder needs the same setting again.
- Claude's desktop app redirects files written into AppData; install tools system-wide or under Downloads.
