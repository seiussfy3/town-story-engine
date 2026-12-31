# Ezutachan setup status

Last updated: 2026-12-31 (Asia/Shanghai). The system is ready for scripts. No episode exists yet: the first is 001.
Quick check any time, draws nothing: `python ezutachan/tools/doctor.py`.

**Which computer is this?** `DESKTOP-FHKOHCV`, Ryzen 5 2500U, 15 GB = laptop 1 ("the old PC" in older notes).
`DESKTOP-VKRMBR2`, Core i5-10310U, 4 GB = laptop 2 ("the new laptop" in older notes).

## Laptop 2 brought up to date (2026-12-31)

Nothing was drawn in this pass. "Tested" = really run on laptop 2 on 2026-12-31.

| item | result | how |
|---|---|---|
| Machine | `DESKTOP-VKRMBR2`, Windows 11 Pro 22631, i5-10310U, 4 GB RAM, Intel UHD (driver 31.0.101.2125), 200 GB disk space free | system query |
| Programs | Python 3.12.10, the 7 packages at exactly the versions in `requirements-verified.txt`, Blender 5.1.2 (EEVEE), Git 2.56.1. FFmpeg is 9.1 here and 8.0.1 on laptop 1; the finished video is encoded on laptop 1 | tested: `doctor.py`, `pip check` |
| Engine | laptop 1's setup and laptop 2's own two commits (memory-based job limits, per-computer samples, keep-awake) joined on branch `claude/laptop-2-setup` | both test sources: check gives 0 problems |
| Jobs | 1 Blender job at a time for previews, worked out from the memory | tested |
| Render lock | a second render of the same clip is refused, the lock is removed at the end | tested without drawing |
| Role | `"machine_role": "production"` in this laptop's `settings.json`: `final` stops with a message and points to laptop 1 | tested |
| Private files | official music, 9 extra sounds + credits, 12 Ezutachan sheets, Washington's picture (laptop 1's three zips, unpacked with `share.py`: every file hash right), style reference video | tested between the two real laptops: laptop 1 -> library -> laptop 2 |
| ElevenLabs | same account through Claude's connector: active, 310 of 40,000 credits; Luke and Sheldon available; no key needed | asked the account; no speech made |

Not tested here on purpose: drawing with the joined version. The last pictures drawn on laptop 2 are from 2026-12-25 to
2026-12-30 with the same Blender and graphics driver (next table). Episode 001's preview will be the first with it.

### First setup of laptop 2 (2026-12-25, every row tested on it)

| item | result | how it was checked |
|---|---|---|
| Machine | Fujitsu FMVU28041Z, Windows 11 Pro 22631, Core i5-10310U (4 cores / 8 threads), **4 GB RAM (3.65 usable, one onboard module, cannot be upgraded)**, Intel UHD, 256 GB SSD (about 190 GB free) | system query |
| Git 2.56.1, Python 3.12.10 + the 7 engine packages, FFmpeg 9.1, Blender 5.1.2 | OK, installed for all users in `C:\Program Files` from the official downloads (winget on this laptop crashes) | signatures or checksums, `python setup_check.py` |
| pocketsphinx | 5.0.4 (5.1.1 has no ready-made Windows package; `setup_check.py` now asks for ready-made ones) | word times identical to the stored ones on the readiness lines |
| Private files | official music, 12 Ezutachan sheets, animation-style reference (project library), 13 voice lines (ElevenLabs flows, 0 credits) | sizes match, FFprobe |
| ElevenLabs connector | OK, 310 of 40,000 credits used | `account_get_usage` |
| Staging check | `direction_test`: 0 problems, continuity ok | `make_clip.sh ... check` |
| Final-quality frames | outdoors about 9.4 s per frame, inside the house about 16 s, 1 job, 16 samples; looked at, correct | 3 frames each at 1080x1920 |
| Test video, start to finish (preview size) | OK in 17.7 min: 12.43 s, 373 frames, 540x960, 30 fps, H.264 High yuv420p, AAC 48 kHz stereo, -14.1 LUFS, -1.9 dBTP, 0 black sections, captions = script, music 23.6 dB under the voice | `make_clip.sh ezutachan/washington_test washington_test preview`, FFprobe, contact sheets looked at |
| Test video at full quality, 8 samples | OK: 12.43 s, 373 frames, 1080x1920, 12.0 MB, 5.2-5.4 s per frame outdoors; every report row PASS (-14.1 LUFS, -1.9 dBTP, 0 black frames, captions = script). Four frames compared with 16 samples: 0.1-0.3 of 255 apart, no pixel off by more than 20 | `make_clip.sh ... final` + `package_episode.py` into a temporary folder |
| Sleep during a render | happened 3 times in that test (Start menu sleep and idle sleep). Each time the beat restarted by itself and kept its frames; the finished video has no gap | event log against the frame times |

What is different on laptop 2:
- **One Blender job at a time.** A final-quality job takes about 2.2 GB; two would not fit. The scripts work this out from
  the memory (`settings.fit_jobs`), so the job counts in `render-settings.json` stay as upper limits.
- **8 samples per frame on this laptop only** (Maki said yes on 2026-12-25): `"final_samples": 8` in this laptop's
  `settings.json` (private, not in git; without the line the engine uses 16). A 60 s final then takes about 2.8 hours
  (outdoors) to 4.3 hours (indoors) instead of 4.7 to 8 hours; the old PC stays on 16 samples (2.1 hours). Difference
  to 16 samples: 0.4 of 255 on average, slightly more grain in the shadows when zoomed in. Vulkan gave no gain.
- Free memory drops to almost nothing during a final: ask Maki to close Chrome and other apps first, keep it plugged in
  with the lid open. The Claude app's keep-awake did not stop an idle sleep on 2026-12-25, so `story_render.py` now
  asks Windows itself to stay awake while it runs (`settings.stay_awake`, checked with `powercfg /requests`) and warns
  when the laptop is on battery. Closing the lid or choosing Sleep still stops the render until it wakes up.
- The Windows time zone was US Pacific with a China clock (16 hours off in UTC, seen 2026-12-25). Check `Get-TimeZone`
  before trusting a date from this laptop.
- Only on the old PC, not here: `keys.env` with the Roblox key (needed only for NEW characters with Roblox catalog
  items), `ezutachan/assets/references/washington/washington_reference_01.png` (model already built), full-size old
  test videos in `bounce/clips/`. The Roblox app is not installed (not needed for videos).

## Laptop 1: full technical setup (2026-12-31, Maki's setup brief)

No video was made in this pass, as Maki asked. "Tested" = really run on this PC on 2026-12-31.

| item | result | how |
|---|---|---|
| Programs | Windows 10 Pro 19045, Python 3.12.10, 7 packages at the versions in `requirements-verified.txt`, FFmpeg/FFprobe 8.0.1 (H.264, AAC, MP3), Blender 5.1.2 | tested: `setup_check.py`, `pip check` |
| Graphics | Blender draws with OpenGL on the Radeon Vega 8 (driver 31.0.21927.6001) | tested: one 64x64 still, the only picture drawn |
| Radeon 530 | Windows does not see it right now (listed as not present). Not needed: the Vega 8 is the approved card for rendering | device query |
| Characters | Ezutachan 25 expressions, Washington 27, all with 3 talking mouths; R6, rectangular hands | files tested, turnaround pictures looked at next to the references |
| ElevenLabs | Starter, active, 310 of 40,000 credits; Luke, Sheldon and `eleven_v4` available | asked the account; no speech made |
| Provider lock | no key and no connector audio = it stops; no other voice is used | tested |
| Voice cache and timing | 6 old lines through new -> store -> voices: 6 of 6 timed, 0 credits; one changed word asks for that one line only; changed back = from the cache | tested on a scratch copy |
| Script reader | labels, [directions], thoughts, curly quotes, numbering; Maki's words compared one by one with lines and plan | tested on scratch scripts |
| Preflight | 14 planted mistakes (wrong voice, extra word, missing set, face, prop, sound...) all found, exit 1 | tested |
| Mix | -14.0 LUFS, -1.8 dBTP, music about 22 dB under the voice, a 9 s track looped with crossfades, quiet place sound | tested on existing audio |
| Resume | empty, half-written and newest frames are dropped and redrawn; the stamp covers animation, code, cast and assets | tested on scratch frames, not in a real interrupted render |
| Render lock, keep-awake | a second render of the same clip is refused; Windows accepts the keep-awake call | tested; not yet over a 2 h render |
| Packaging | all 7 files and every report row PASS on the existing direction test video | tested into a scratch folder |
| Direct cuts | old "show every move between places" rule removed from the check, skill and pipeline | direction test 0 problems, Washington test 0. The old readiness test now shows 6 (it is an old source, left as it is) |
| Privacy | keys, settings, music, references, voices, episodes ignored by git; none tracked; no key-shaped text found in the history | tested |

**Not tested, on purpose:** a complete script-to-MP4 run with the new commands. Episode 001 will be the first one. Its
parts have worked before (tables below) or were tested one by one (table above).

Changed for Maki to know: quiet place sound (street, hallway, rain) is now on, 4 dB under the engine's level. The
approved videos had none, and it can read as hiss. Maki should listen for it in episode 001; one switch turns it off
(`config/audio-settings.json` "ambience").

**Two laptops (2026-12-31):** this section describes laptop 1 (final renders). Laptop 2 does previews and production. The
transfer tool `share.py` was tested here with scratch folders (round trip, damaged zip, wrong files, finished episode,
same number with another story). The asset zips reached laptop 2 intact; an episode has not travelled yet.

Speaking speed: 2.4 words per second in 83 finished words, so **about 130-150 words make 60 s**.

---

# Earlier checks (2026-12-12 to 2026-12-15)

Maki APPROVED benchmark v2 on 2026-12-14: Ezutachan's look, voice, captions and music level are locked and script-only
production is on. Washington added as co-main character the same day; Maki approved his look and voice (Sheldon) and
how Luke says "Ezutachan" after the test scene.

## Verified working on the OLD PC (checked 2026-12-13, every row tested, not assumed)

| item | result | how it was checked |
|---|---|---|
| Machine | Windows 10 Pro 19045, Ryzen 5 2500U (4 cores / 8 threads), 14.9 GB RAM, C: 170 GB free (D: 484 GB, E: 188 GB) | system query |
| Graphics | Radeon Vega 8 (driver 31.0.21927, 2026-11-30) + Radeon 530 (2022 driver). Blender uses the Vega 8 ("Power saving" GPU setting for blender.exe) | system query + registry |
| Python 3.12.10 + 7 engine packages (numpy, scipy, pillow, opencv, soundfile, pocketsphinx, edge-tts) | OK | `python setup_check.py` = ALL READY |
| Blender 5.1.2 (EEVEE) | OK | rendered the benchmark: 343 frames at 1080x1920, 24 samples, 3 jobs |
| Render speed (final quality) | 4.1-4.4 s per finished frame at 16 samples with 2 jobs (was 6.4 s at 24 samples, 3 jobs). 16 samples look the same as 24 (mean pixel difference 0.3 of 255, checked outdoors and indoors) | timed test renders of the same 14 frames, 2026-12-14 |
| FFmpeg / FFprobe 8.0.1 | OK | encoded the benchmark, measured loudness, black-frame scan |
| Git 2.52 | OK | version + repo work |
| Roblox Player + Studio, ROBLOX_API_KEY | OK | `setup_check.py` |
| ElevenLabs connector | OK. Starter plan, 310 of 40,000 credits used (2026-12-14), resets 2027-01-12 09:39 | `account_get_usage` |
| ElevenLabs speech | OK. Luke voice, eleven_v4, 33-character test line = 16 credits | real generation |
| ElevenLabs audio download to this PC | OK (curl from elevenlabsusercontent.com) | downloaded + ffprobe: mp3 44.1 kHz mono |
| Word timing (free, offline) | OK. `ezutachan/tools/align_lines.py` (new). On the benchmark lines it agrees with the stored times within 0.05 s median (narration) and 0.13 s (excited friend line) | `--check` run |
| Official music | OK. `ezutachan/assets/audio/background-music/ezutachan_theme.mp3`, 3:02, same file as the project library | size match + used in benchmark |
| Ezutachan reference sheets | OK. All 12 copied to `ezutachan/assets/references/ezutachan/` (private, not in git) | sizes match the library |
| Ezutachan 3D character | built: `assets/avatars_classic/ezutachan/` (R6, black zip hoodie, Brown Fringed Hair 13379434904) | turnaround + benchmark frames |
| Cast / sets / sounds / fonts | 33 characters, 19 sets, 142 sound files, Montserrat 800/900 + Fredoka | file listing |
| Claude skills | ezutachan-episode, make-town-video, town-story-scripts, new-character, setup (repo); in-this-town-producer, remotion, blocky-3d-story-video (installed) | skill list |
| Blender MCP | running (Claude desktop extension); not needed by the engine | process list |

## Benchmark v2 (2026-12-13, APPROVED 2026-12-14)

`bounce/clips/ezu_benchmark/Ezutachan_Benchmark_v2.mp4` + `.srt` (v1 kept next to it): 11.43 s, 1080x1920,
30 fps, H.264 High yuv420p, AAC 48 kHz stereo, 8.8 MB, -14.6 LUFS integrated, LRA 2.4, -3.9 dBTP true peak,
voice RMS -19.6 dB, music bed -43.6 dB (about 24 dB under the voice), 16 sound effects, 0 black frames,
9 caption groups. No new ElevenLabs credits: v2 reuses the v1 voice lines.

Fixed since v1 (each checked on rendered frames):
1. Eyes: his face is drawn lower (`make_faces.py` EZU_EYES_DY=26, EZU_MOUTH_DY=10) so the fringe no longer hides it.
2. Jeans: repainted clean dark indigo (`ezutachan/characters/ezutachan/pants.png`), character rebuilt.
3. Held items: `propinfo.grip_down` puts the item at the fist, so the envelope and letter sit in his hand.
   Letters are smaller (1.0 x 1.28) so they no longer cover the close-up.
4. Captions moved from 63.5% to 70% down the screen (`post.py` GROUP base): off chests and held papers.
5. Engine bug found in v1 and v2a: a ground "hole" flashed under running feet (the run bounce dips below the
   floor). Holes now come only from real sinking (baked "sink" depth). Checked: no hole when running, hole still
   appears for a sink.
6. Talking mouths follow the mood (`make_faces.py` talk_mouth): red ovals when shocked, open frown when sad or
   worried, instead of a grin shape on every face.

Still open (small): Mia's face is darker than her arms in sunlight. Her colours match; it is the shadow of her
hair (lighting), not a cast error. I cannot watch or listen to video: voice, music level and lip-sync timing need
Maki's ears.

## Washington, co-main character (added 2026-12-14)

| item | state |
|---|---|
| 3D model | built: `assets/avatars_classic/washington/` (recipe `avatars_classic/washington.json`), turnaround `ezutachan/characters/washington/turnaround.jpg` |
| clothes | painted by `ezutachan/characters/washington/make_clothes.py` (green hoodie, white tee, beige cargo pants, black sneakers) |
| hair | Blonde Spiky Hair 13344402340, recoloured golden with the new `accessory_colors` in `build_avatar.py` |
| faces | 27 expressions x 4 mouths in `assets/faces_by_avatar/washington/` (`make_faces.py washington`), with his `wink` |
| voice | ElevenLabs Sheldon `ujcXHLWtGPYXnqBoMBgg`, eleven_v4 (registry: `config/voice-registry.json`) |
| acting verbs (all characters) | `laugh`, `dance`, `celebrate`, `scared`, `confused` (STORY_PIPELINE "Acting kit") |
| test scene | `ezutachan/washington_test/` (`bash ezutachan/washington_test/make_test.sh final`), 4 lines, 82 credits. Rendered 2026-12-14: `bounce/clips/washington_test/Ezutachan_Washington_Test.mp4` (12.4 s, 1080x1920 30 fps H.264, AAC 48 kHz, -14.8 LUFS, true peak -3.7 dBTP, no black frames) |
| default cast | both, every episode (`config/production-settings.json` "default_cast", "duo_rules") |

## Production readiness check (2026-12-14, Maki asked for it after approving Washington)

Every row was run on this PC, not assumed. Test source: `ezutachan/readiness_test/` (6 lines, both characters,
school front + driveway + dining room, walking, running, sitting, phones, a pizza box, countdown signs).

| item | result |
|---|---|
| Tools | `setup_check.py`: all ready (Python 3.12, packages, FFmpeg, Blender 5.1.2, Roblox key). ElevenLabs 310 of 40,000 credits |
| Voices | Luke + Sheldon, eleven_v4, one take per line, 113 credits for 6 lines (227 characters) |
| Word timing | aligner gets every word; shouted "Run! Get inside!" and whispered "Three... two... one..." now use the new speech-burst fallback (marked `"align": "envelope"` in lines.json) |
| Staging check | 0 problems; it now also sees tall table dressing (the dining table ham hid Ezutachan in one angle) |
| Frame inspection | 3 low-res previews, every 6th frame looked at. Fixed: countdown signs seen edge-on (signs now always turn to the camera), pink phone case (now dark), pizza box cut off / unreadable (shoot it from "high"), table edge across close-ups (shoulder height) |
| Final render | `bounce/clips/readiness_test/out.mp4`: 18.43 s, 1080x1920, 30 fps, H.264 High yuv420p, AAC 48 kHz stereo, -14.2 LUFS, -1.9 dBTP, 0 black frames, captions = script (31 words), music 23.2 dB under the voice |
| Re-mixed after fixes | both test videos re-muxed and re-packaged with the fixes; all rows PASS, 553 and 1,594 frames present |
| Sleep during a render | happened for real (15:16): two Blender jobs crashed. Fixed: a crashed beat restarts by itself and keeps its frames; `make_clip.sh ... resume` kept 4 finished beats and continued the other 2 from frame 16 |
| One-beat fix | after changing one beat, the preview re-drew only that beat (5 of 6 kept): bakes are repeatable |
| Loudness | one-pass landed -14.8, two-pass -14.4: replaced by measure + gain + peak limiter: -14.1 (WAV), -14.2 (MP4), no added delay (checked by cross-correlation) |
| Packaging | `package_episode.py ... next`: all 7 files, every report row PASS, thumbnail without burned-in captions (looked at) |
| Render speed | 16 samples = same picture as 24, 2 jobs: about 4.2 s per frame (2.1 h per 60 s) |
| Long video | 53.13 s dry run (16 existing lines: benchmark + Washington test + readiness test, no new credits): 1,594 frames rendered at final quality in 2 h 25 min including finishing (17:35-20:17, other work running alongside), every report row PASS: -14.1 LUFS, -2.0 dBTP, 0 black frames, 108 caption words = script, music 23.3 dB under the voice. Frames looked at across the whole timeline |
| Frame count | the final mux dropped 1-3 end frames (`-shortest`): fixed (audio padded, cut at the video length); the report now has a "Video frames" row |

## Direction upgrades (2026-12-15, after Maki's readiness-test feedback)

Maki: the run to the house then a sudden cut inside was abrupt; "treat each video as one continuous animated
story". Everything below is in the reusable system (STORY_PIPELINE "Direction kit", the episode skill, the checks),
not just in the test. Test source `ezutachan/direction_test/` (reuses the readiness voice lines: 0 new credits).

| item | result |
|---|---|
| Moving between places (the rule changed 2026-12-31 to direct cuts; the doors stay for scripts that need them) | real hinged front doors (driveway house + new set `home_living` = Ezutachan's house inside, with porch); enter / come_in / open / close; wordless bridge beats. In the test they run up the drive, open the door, go in, and come through the same door inside |
| Continuity check | new, in every `make_video.py check`: place jumps, teleports, sit/stand jumps, props appearing or vanishing, door states, early cuts, countdown speed. It flags exactly the jump Maki saw in the old readiness test |
| Countdown | ticks once a second on the video clock, follows the person, lands on "Three... two... one" (0:10 -> 0:00 across 5 beats) |
| Acting | automatic on every beat: blinks, listeners turn to the speaker, head moves with stressed words, idle glances; Washington restless, Ezutachan calmer |
| Cameras | furniture blocks cameras in the check; shots on someone carrying a flat thing go "raised"; new checks THROUGH (prop through a shut door) and CUT (someone half out of a group shot) |
| Objects | closed pizza box for carrying, steady grip while walking/acting, hand-overs turn after arriving, new `put` (set a prop on furniture) |
| Indoor light | neutral "home" look and grade; dining room less orange; no blown-out windows in the test frames |
| Inspection | 6 low-res previews + the final, every frame looked at; first-time-viewer notes in `ezutachan/direction_test/viewer_qc.md` |
| Final render | `bounce/clips/direction_test/Ezutachan_Direction_Test.mp4`: 21.83 s, 655 frames (= all 6 beats), 1080x1920, 30 fps, H.264 High yuv420p, AAC 48 kHz stereo, -14.1 LUFS, -1.8 dBTP, 0 black frames, captions = script (22 words), music 22.4 dB under the voice |

## Not installed (on purpose)

| item | why not |
|---|---|
| Node.js / npm / Remotion / Three.js / React Three Fiber | not used: Blender draws real Roblox R6 rigs with real Roblox animation data, and the engine already does the timeline, captions, mix and encode. Install only if a future caption style needs Remotion (`winget install OpenJS.NodeJS.LTS`). |
| ELEVENLABS_API_KEY in keys.env | empty; not needed while Claude makes voices through the connector |
| Whisper | not needed: the script is known, so forced alignment is more exact and free |

## Limits to know (measured on the old PC; the new laptop's numbers are in its own section above)

- A full-quality render takes about 2.1 hours per 60 s episode (1.6 h for 45 s, 3.2 h for 90 s) on this PC (16 samples, 2 jobs; changed 2026-12-14 from 3.2 h). A Blender job killed by a sleep restarts by itself from its last frame; if the whole render stops, running the same command again carries on and keeps every finished frame.
  Low-res previews are much faster. Renders keep about 1.5 GB of frames per 11 s, so about 8 GB per 60 s episode
  until the episode is packaged and its frames are cleaned up.
- Windows puts this PC to sleep after 30 min idle on mains power. Long renders need the PC awake: before a render Claude asks the
  Claude app to keep the PC awake (request_keep_awake), or Maki sets Sleep "when plugged in" to Never.
- Close heavy apps during a render: the 2 Blender jobs use about 2 GB RAM each.
- 2026-12-15: when the Claude app closes, its keep-awake ends and the PC can sleep in the middle of a render. Woken
  up again, Blender sometimes cannot start drawing (crash in GPU_fence_signal). Renders now wait and retry for up
  to 30 minutes instead of giving up. A resumed render also threw finished frames away, because the automatic
  acting drew its random glances from Python's per-process `hash()`: fixed (zlib.crc32), two bakes of the same
  beat are now byte-identical, so `--resume` keeps every finished frame again.
- The home interior (`home_living`) takes about 17 s per frame per job at final quality (outdoor sets about 9 s).

## Waiting on Maki

Nothing. Music rights confirmed by Maki 2026-12-15 (monetized videos OK).

## Decisions made

- 2026-12-12 Maki: look A (black zip hoodie), voice Luke, ElevenLabs limit 40,000 credits/month (only what each
  video needs), finals and character building on Maki's computer, repo stays public (fork), Roblox key in keys.env.
- 2026-12-14 Maki: benchmark v2 approved (settings locked). Washington added as recurring co-main character,
  Ezutachan's best friend; recurring line "My name is Ezutachan, and this is my friend Washington."
- 2026-12-31 Maki: clean direct cuts, about 60 s, ElevenLabs with no fallback, music 20-23 dB under speech, local
  rendering only, no demo or test videos, nothing published without Maki's yes. Work is on branch
  `claude/project-thread-ufxv7i`.
- Engine additions: Ezutachan face set + lip sync, 2-4 word captions (white, black outline, yellow active word,
  Montserrat ExtraBold) + SRT, 30 fps, voice track joiner, episode packager with measured report, free word aligner.
- Official clothing: black zip-up hoodie (sheets -2, -4, -6, -8, -10, -12 + the written brief agree). Navy jacket
  sheets (-1, -3, -5, -7, -9, -11) are not used, except -5 for face expressions.
- Architecture: Blender engine + ElevenLabs connector + engine post-production. Remotion and Three.js not needed.
- The Windows GPU setting: HKCU\Software\Microsoft\DirectX\UserGpuPreferences, value = full path of
  `C:\Program Files\Blender Foundation\Blender 5.1\blender.exe`, data `GpuPreference=1;` (delete it to undo).
  A new Blender version in a new folder needs the same setting again.
- Claude's desktop app redirects files written into AppData; install tools system-wide or under Downloads.
