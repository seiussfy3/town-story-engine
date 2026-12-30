---
name: ezutachan-episode
description: Make a full Ezutachan episode from a script (a message that is only a script means this). Covers voice lines on ElevenLabs within the credit budget, staging with Ezutachan and Washington, lip sync, grouped captions, the final render on Maki's computer and the Ezutachan_Episode_NNN delivery files with a measured report.
---

# Make an Ezutachan episode

Read first: `ezutachan/README.md`, `ezutachan/SETUP_STATUS.md`, `ezutachan/config/*.json`, `bounce/STORY_PIPELINE.md`.
Ezutachan's look, voice (Luke, `XwoZPZxbynR76suxXMHd`), music and caption style are locked. Washington's look and
voice (Sheldon, `ujcXHLWtGPYXnqBoMBgg`) are locked too (Maki approved them 2026-12-14). Never swap any of them, or
the voice provider, without Maki saying so. Setup is done and verified (production readiness 2026-12-14): do not
redo it; start producing.

Washington (co-main, Ezutachan's best friend) is in the cast of every episode by default:
`"cast": {"ezutachan": "ezutachan", "washington": "washington"}`. Maki's words stay exact: never write lines for
him into Maki's script. Stage him beside Ezutachan, reacting and complicating things (`wink`, `confused`, `scared`,
`shock`, `celebrate`, `dance`, `laugh`). Lines the script gives to "Washington" (or "W:", "Wash:") are his
dialogue. Never cast `jax` with him.

The whole run, start to finish, is below. The worked example is `ezutachan/readiness_test/` (lines.json, plan.json):
copy its patterns.

## 0. Machine

- Finals (1080x1920) and character building run on Maki's computer. Cloud: `bash ezutachan/scripts/cloud_setup.sh`
  then `bash ezutachan/scripts/sync_assets.sh`; the cloud has no graphics card, so use it for staging, checks and
  low-res stills only.
- Episode source folder: `ezutachan/episodes/Ezutachan_Episode_NNN/` (private, not in git). NNN = the next free
  number (`ls ezutachan/episodes`); never reuse a finished one.

## 1. Script -> lines

- Use Maki's words exactly. No added lines, no calls to action.
- Split into lines in `<source>/lines.json` (format: `ezutachan/readiness_test/lines.json`): `id`, `speaker`,
  `kind` (`narration` | `dialogue` | `thought`), `text`, `voice_id`, `file`, optional `gap` (silence before the line,
  s), top-level `tail` (silence after the last line, about 1.2 s) and `credits_used`. Narration is Ezutachan's voice
  and never moves a mouth; only `dialogue` lines get lip sync.
- Delivery tags (eleven_v4, one word in brackets at the start) are fine and help a lot: `[excited]`, `[nervous]`,
  `[shouting]`, `[whispers]`, `[sarcastic]`. Captions and timings drop them.
- Supporting voices: reuse the one in `voice-registry.json` for that character; for a new character pick one from
  `creative_list_voices` and add it to the registry.

## 2. Budget, then voices

- About 0.5 credits per character (eleven_v4). Target 1,500 credits or less per 60-90 s episode. Check
  `account_get_usage` first; stop and ask Maki if the episode would pass the monthly 40,000.
- One take per line (`generations_count` 1). Never regenerate an unchanged line. At most one retake for a clearly
  broken line.
- `creative_get_generations` gives a `full_res_url`; download each line next to lines.json:
  `curl -s -f -o <source>/audio/<id>_<speaker>.mp3 "<url>"` (works on Maki's PC).
- Word times: `python ezutachan/tools/align_lines.py <source>/lines.json` (free, offline). Every line should say
  `missed 0`. Shouted, whispered or very short lines may say "timed from the speech bursts": that is the built-in
  fallback, fine for lines of up to 6 words. A line it still FAILS: fix the times by hand from the speech envelope
  (see `ezutachan/washington_test/lines.json` "words_note") or use Scribe on the connector (costs credits).

## 3. Stage

**Director's pass first (Maki 2026-12-15, every video).** Before writing plan.json, read the script as a viewer who
has never seen it and write a short scene timeline in `<source>/director.md`:
- Where each line happens, and how the characters get from each place to the next (walk/run path, the door they
  open, entrance and exit). Every change of place is SHOWN: approach, door, through, arrive. Use a bridge beat
  (wordless, 1.5-3 s) for the move and give the next line a matching `"gap"` in lines.json (silence only: no
  new credits).
- For every line: what Ezutachan and Washington DO (a gesture, a reaction, a look), not just stand. Washington
  never gets lines Maki did not write; he gets acting. Washington restless and loud, Ezutachan calmer and dry.
- Every object: who holds it, when it is picked up, handed over, put down. Story effects (countdowns, notifications,
  numbers) follow the script exactly: a countdown ticks once a second and hits the spoken numbers.
- Camera plan: open each new place on a wide, close-ups for reactions, follow shots for movement, reveals on cuts.
  A new visual every 2-3 s, but hold a reveal long enough to read. End on a clear payoff shot.
- Then stage it (full kit and rules: `bounce/STORY_PIPELINE.md`, "Direction kit").

- Write `<source>/plan.json`: `"fps": 30, "face_style": "classic", "caption_style": "group"`, the cast, one beat
  per line (or per sentence). Format: `bounce/tools/plan_story.py` docstring; rules: `bounce/STORY_PIPELINE.md`.
- `bash ezutachan/tools/make_clip.sh <source> <clip name> check` builds the voice track (`audio/vo.wav`,
  `timings.json`), copies the official music and runs the staging check plus the continuity check (place jumps,
  teleports, sit/stand jumps, vanished props, door states, countdown speed). It must say `0 problem(s)`; read the
  notes too (STATIC = a main character with nothing to do).
- Hook: Ezutachan big in frame and moving in the first second.
- Duo staging that works (tested 2026-12-14):
  - Side by side two-shot: about 4 studs apart (x = +-2.05), shot `"size": "medium", "width": 1.05`. `width` is the
    share of the frame the pair fills: only go above 1.0 when they stand close; farther apart, leave the default
    (0.9) or the check reports CUT (someone half out of the frame).
  - Talking to each other: turn them 35-50 deg toward each other, never full profile (check flags BACK).
  - Singles of Washington: `"size": 0.62-0.7` (plain "medium" reads small).
  - Walking together: walk toward the camera side by side (camera in front, `az` = their facing), not across.
  - Going into a house: `enter` the `driveway` front door (it opens, they run in, it shuts), then a bridge beat in
    `home_living` with `come_in` (they burst in and run to the sofa or wherever the next line plays). Tested in
    `ezutachan/direction_test` (2026-12-15).
  - Running across a room: approach the target from the side the camera is on (`via` points), so faces stay
    toward the lens; the sofa in home_living is approached along its front (`via` [-6.6, -6.3]).
  - Someone at the door: they wait on the porch (`home_living`, y about -16) behind the shut door; the person
    inside runs to the knob side (about [-8.2, -12.4]) and `open`s it; the visitor walks in two steps; hand over
    with `"cheat": 30` and a front camera.
  - Held items are framed with the person holding them (`"on": "washington"`); `"prop:<name>"` is for placed props.
  - Extras walking through each other: change the beat's `"seed"`.
- Two people facing each other with raised held items cover faces: give the one not showing the item
  `"arm": "down"`. A `hop` keeps a held item up.
- Flat held items (pizza box, tray, plate) only read from above: shoot that person with `"height": "high"` and
  `"size": 0.45` so the raised item stays in frame.
- A pizza being carried or delivered is `pizza_box_closed` (lid shut, below the face). The open `pizza_box` has a
  tall lid that hides the holder's face: only for a box lying on a table or opened on purpose.
- Walking while holding a prop switches to a two-hand carry and the prop never swings (automatic). Someone waiting
  behind a shut door with a held pizza box must stand 5+ studs back, or the check reports THROUGH.
- Shots on someone carrying a flat item go "raised" (20 deg down) automatically. Before they laugh, hug or gesture, have them
  `put` it down on furniture (`{"do": "put", "on": "coffee_table", "x", "y"}`) so it does not hide their face.
- Floating signs (`"signs"`) always turn to the camera. Over a person in a two-shot use `"size": 0.6`; a lone
  countdown number can be `1.0`. A running countdown is a plan-level `"countdowns"` entry (ticks by itself),
  `"size": 0.5, "z": 6.4` over a person so it stays inside close-ups.
- Dining table: seat two people two chairs apart (`chair2` + `chair4`) and shoot across the table at `"az": 0`,
  `"height": "shoulder"` (lower puts the table edge across the picture; at an angle the ham hides a face).
- Then `bash ezutachan/tools/make_clip.sh <source> <clip name> preview` (first time: about 18 min for 12 s on the new laptop, about 8 min for 18 s on the old PC;
  after a fix only the beats that changed are drawn again): low-res render, contact sheets and the empty-frame
  check. LOOK at sheets of every 6th frame and at full frames of each shot: faces visible, nobody tiny, props in
  hands and readable, signs readable and inside the frame, no wall, post or table dressing in front of a face,
  captions not over faces, mouths moving only on dialogue. Fix and repeat until clean. The check cannot see
  everything (it missed edge-on signs and a cut-off pizza box in the readiness test): the frames decide.
- **First-time viewer pass** on the preview sheets: for each shot, where are they, what are they doing, why, what
  changed? Anything unclear is a problem (sudden place, someone teleported, object appeared, a stuck number, a face
  behind furniture, someone frozen). Write the answers per beat in `bounce/clips/<name>/viewer_qc.md` (it goes into
  the episode report) and fix before the final render.

## 4. Render (Maki's computer)

Time per 60 s at final quality: about 2.8 h (outdoors) to 4.3 h (indoors) on the new laptop (4 GB of memory, 8 samples:
Maki's choice for this laptop, 2026-12-25), about 2.1 h on the old PC (16 samples). The number of samples comes from
`"final_samples"` in that computer's `settings.json`; do not pass `--samples` by hand. Tell Maki the expected time before
starting. The render keeps Windows from idle sleep by itself (since 2026-12-30); closing the lid or choosing Sleep
still pauses it, and it carries on after waking up. Run it in the background, and if it prints a battery WARNING, ask
Maki to plug the laptop in.

The new laptop has 4 GB of memory: one Blender job at a time (the scripts see to it), never a second render or other
heavy work next to it. Ask Maki to close Chrome and Telegram, keep it plugged in and leave the lid open.

`bash ezutachan/tools/make_clip.sh <source> <clip name> final` -> `bounce/clips/<name>/out.mp4` + `out.srt`. It
refuses to start while the staging check has problems. The mix ducks the music 21 dB under the voice, fades it
out at the end and masters to -14 LUFS (two-pass), true peak under -1 dBTP.

A Blender job that dies mid-beat (it happens when Windows sleeps: seen 2026-12-14) is restarted by itself up to
twice and continues from its last frame. If the whole render stops (power, app closed), or after fixing one beat:
`bash ezutachan/tools/make_clip.sh <source> <clip name> resume` keeps every finished beat whose animation did not
change and continues a half-done one from its last frame. Check `tasklist` for blender.exe first: a render started
earlier may still be running. After changing a character's look or anything in `assets/`, use `final` instead.

## 5. Package and report

`python ezutachan/tools/package_episode.py bounce/clips/<name> next --title "..." --lines <source>/lines.json`
writes the seven `Ezutachan_Episode_NNN*` files (MP4, SRT, clean thumbnail without captions, voiceover MP3, script,
timeline, report). It refuses to overwrite a finished episode. The report measures resolution, fps, codecs,
loudness, true peak, black frames, captions against the script and the music level: fix every **FIX** row.

Before sending: look at frames from every shot of the final MP4 (not only the preview). Say plainly that you cannot
watch or listen, and ask Maki to check the voices, music level and lip sync. Send the MP4 and thumbnail with
SendUserFile, report credits used, and keep the thread open until Maki approves.
