---
name: ezutachan-episode
description: Make a full Ezutachan episode from a script (a message that is only a script means this). Covers voice lines on ElevenLabs within the credit budget, staging with Ezutachan and Washington, lip sync, grouped captions, the final render on Maki's computer and the Ezutachan_Episode_NNN delivery files with a measured report.
---

# Make an Ezutachan episode

Read first: `ezutachan/README.md`, `ezutachan/SETUP_STATUS.md`, `ezutachan/config/*.json`, `bounce/STORY_PIPELINE.md`.
Ezutachan's look, voice (Luke, `XwoZPZxbynR76suxXMHd`), music and caption style are locked. Washington's look and
voice (Sheldon, `ujcXHLWtGPYXnqBoMBgg`) are locked too (Maki approved them 2026-12-14). Never swap any of them, or
the voice provider, without Maki saying so. Setup is done (`ezutachan/SETUP_STATUS.md`): do not redo it and never make
demo, benchmark or practice videos; start producing. Use this repo's engine only, not the installed Remotion,
`blocky-3d-story-video` or `in-this-town-producer` skills: they build a different look.

Washington (co-main, Ezutachan's best friend) is in the cast of every episode by default:
`"cast": {"ezutachan": "ezutachan", "washington": "washington"}`. Maki's words stay exact: never write lines for
him into Maki's script. Stage him beside Ezutachan, reacting and complicating things (`wink`, `confused`, `scared`,
`shock`, `celebrate`, `dance`, `laugh`). Lines the script gives to "Washington" (or "W:", "Wash:") are his
dialogue. Never cast `jax` with him.

The whole run, start to finish, is below. The worked example is `ezutachan/readiness_test/` (lines.json, plan.json):
copy its patterns (its cuts between places are older than the direct-cut rule).

```
python ezutachan/tools/episode.py new --script script.txt --title "..."   next number, source folder, lines, voices
python ezutachan/tools/episode.py voices <n>     which lines still need a voice, and the credits
python ezutachan/tools/episode.py store <n>      after downloading them: word times + voice cache
python ezutachan/tools/episode.py check <n>      preflight + staging + continuity, no drawing
python ezutachan/tools/episode.py preview <n>    540x960 + contact sheets
python ezutachan/tools/episode.py final <n>      1080x1920, then packages and measures; the same command resumes
python ezutachan/tools/episode.py status         where every episode stands
```

## 0. Machine

- Everything is made and rendered on Maki's two laptops. No cloud or paid rendering without Maki's clear yes.
- **Laptop 2** ("machine_role": "production") does steps 1-3: lines, voices, staging, checks, previews. **Laptop 1**
  ("final") does steps 4-5: final render, package, delivery. Hand-over when the preview is clean:
  1. laptop 2: commit any engine change (it has no GitHub sign-in: send it as a `git bundle` through the library; laptop 1
     reviews, merges and pushes it, laptop 2 can `git pull` the public branch), `python ezutachan/tools/share.py pack <n>`, send the zip with
     SendUserFile (it lands in the private project library), and name the zip and the branch in the thread;
  2. laptop 1: get the zip with `read_project_file`, `git pull` that branch, `share.py unpack <zip>`,
     `episode.py check <n>`, then `episode.py final <n>`.
  Only one laptop works on an episode at a time. If laptop 2 is off, laptop 1 can do every step.
- Source folder: `ezutachan/episodes/Ezutachan_Episode_NNN/` (private, not in git), clip: `bounce/clips/episode_NNN/`.
  `episode.py new` takes the next free number and never touches a finished episode.
- New thread, episode half done? `episode.py status` first, then continue at the step it stopped.

## 1. Script -> lines

- Save Maki's message as a text file (scratchpad) and run `episode.py new --script <file>`. It keeps `script.txt`
  untouched, writes the spoken words to `spoken.txt`, and makes `lines.json` and an empty `plan.json`. Speaker labels
  and [directions] are kept as production notes ("direction") and never spoken.
- READ the printed list: right speaker, right kind, no direction spoken, no word lost. Fix `lines.json` (and
  `spoken.txt`, only if the reader made a mistake). Maki's words stay exact: no added lines, no calls to action. The
  preflight stops everything when lines, plan and script differ by one word.
- Kinds: `narration` (Ezutachan's voice, never moves a mouth), `dialogue` (lip sync), `thought`. Optional per line:
  `gap` (silence before it, s). Top level: `tail` (silence after the last line, about 1.2 s), `credits_used`.
- Length: about 60 s. If the script reads much shorter or longer, make it at its natural length and tell Maki; never pad.
- Delivery tags (eleven_v4, one word in brackets at the start) are fine and help a lot: `[excited]`, `[nervous]`,
  `[shouting]`, `[whispers]`, `[sarcastic]`. Captions and timings drop them.
- Supporting voices: reuse the one in `voice-registry.json` for that character; for a new character pick one from
  `creative_list_voices` and add it to the registry.

## 2. Budget, then voices

- `episode.py voices <n>` lists the lines to make and the credits (about 0.5 per character, eleven_v4). Cached lines
  cost nothing. Check `account_get_usage` first; stop and ask Maki if the episode would pass the monthly 40,000.
- `creative_generate_speech` with exactly the printed voice id and model, one take per line (`generations_count` 1).
  Never regenerate an unchanged line; at most one retake for a clearly broken line. If ElevenLabs is not reachable:
  stop and tell Maki. Never use another provider or voice.
- `creative_get_generations` gives a `full_res_url`; download each line to the printed file:
  `curl -s -f -o <source>/audio/<id>_<speaker>.mp3 "<url>"`. Then `episode.py store <n>` and write `credits_used`.
- `store` runs the word timing (`align_lines.py`, free, offline). Every line should say
  `missed 0`. Shouted, whispered or very short lines may say "timed from the speech bursts": that is the built-in
  fallback, fine for lines of up to 6 words. A line it still FAILS: fix the times by hand from the speech envelope
  (see `ezutachan/washington_test/lines.json` "words_note") or use Scribe on the connector (costs credits).

## 3. Stage

**Director's pass first (every video).** Before writing plan.json, read the script as a viewer who has never seen it
and write a short scene timeline in `<source>/director.md`:
- Where each line happens. **Change of place = a clean, direct cut** (Maki 2026-12-31): the new scene opens with the
  characters already there and already doing what the line says, wide or medium so the place reads at once. No
  connecting walks, entrances, exits, door sequences or wordless filler, unless the script tells that moment.
- For every line: what Ezutachan and Washington DO (a gesture, a reaction, a look), not just stand. Washington
  never gets lines Maki did not write; he gets acting. Washington restless and loud, Ezutachan calmer and dry.
- Every object: who holds it, when it is picked up, handed over, put down. Story effects (countdowns, notifications,
  numbers) follow the script exactly: a countdown ticks once a second and hits the spoken numbers.
- Camera plan: open each new place on a wide or medium, close-ups for reactions, follow shots for movement, reveals on
  cuts. A new visual every 1.5-3 s, but hold a reveal long enough to read. End on a clear payoff shot. Maki's style
  reference (private): `ezutachan/assets/references/animation-style/animation-style-reference.mp4`, about 1.5 s per
  shot with straight cuts.
- Then stage it (full kit and rules: `bounce/STORY_PIPELINE.md`, "Direction kit").

- Write `<source>/plan.json`: `"fps": 30, "face_style": "classic", "caption_style": "group"`, the cast, one beat
  per line (or per sentence). Format: `bounce/tools/plan_story.py` docstring; rules: `bounce/STORY_PIPELINE.md`.
- `episode.py check <n>` runs the preflight (exact words, registered voices, faces, props, sounds, sets, output
  settings), builds the voice track, copies the official music and runs the staging and continuity checks (teleports,
  sit/stand jumps, vanished props and door states inside one place, countdown speed). It must say `0 problem(s)`; read
  the notes too (STATIC = a main character with nothing to do, OPENING = a new place opens too tight).
- Hook: Ezutachan big in frame and moving in the first second.
- Duo staging that works (tested 2026-12-14):
  - Side by side two-shot: about 4 studs apart (x = +-2.05), shot `"size": "medium", "width": 1.05`. `width` is the
    share of the frame the pair fills: only go above 1.0 when they stand close; farther apart, leave the default
    (0.9) or the check reports CUT (someone half out of the frame).
  - Talking to each other: turn them 35-50 deg toward each other, never full profile (check flags BACK).
  - Singles of Washington: `"size": 0.62-0.7` (plain "medium" reads small).
  - Walking together: walk toward the camera side by side (camera in front, `az` = their facing), not across.
  - Going into a house, only when the script itself tells it: `enter` the `driveway` front door (it opens, they
    run in, it shuts), then a bridge beat in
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
- Then `episode.py preview <n>` (first time: about 18 min for 12 s on the 4 GB laptop, about 8 min for 18 s on the Ryzen laptop;
  after a fix only the beats that changed are drawn again): low-res render, contact sheets and the empty-frame
  check. LOOK at sheets of every 6th frame and at full frames of each shot: faces visible, nobody tiny, props in
  hands and readable, signs readable and inside the frame, no wall, post or table dressing in front of a face,
  captions not over faces, mouths moving only on dialogue. Fix and repeat until clean. The check cannot see
  everything (it missed edge-on signs and a cut-off pizza box in the readiness test): the frames decide.
- **First-time viewer pass** on the preview sheets: for each shot, where are they, what are they doing, why, what
  changed? Anything unclear is a problem (a new place that does not read at once, someone teleported inside a room,
  object appeared, a stuck number, a face behind furniture, someone frozen). Write the answers per beat in
  `<source>/viewer_qc.md` (it goes into the episode report) and fix before the final render.

## 4. Render (Maki's computer)

Maki has two laptops (2026-12-31). `DESKTOP-FHKOHCV` (Ryzen 5 2500U, 15 GB) makes the finals; `DESKTOP-VKRMBR2`
(i5-10310U, 4 GB) does the other work: voices, staging, checks and previews. Look at the computer name first.

Time per 60 s at final quality: about 2.1 h on the Ryzen laptop (16 samples, 2 jobs: measured 2026-12-14). If a final
ever has to run on the 4 GB laptop: 2.8 h (outdoors) to 4.3 h (indoors) at 8 samples, Maki's choice for that laptop
(2026-12-25), set by `"final_samples"` in its private `settings.json`; do not pass `--samples` by hand. Tell Maki the
expected time and to keep the laptop plugged in with the lid open. The render keeps Windows from idle sleep by itself
(also ask the Claude app: `request_keep_awake`); closing the lid or choosing Sleep pauses it. Run it in the background,
and if it prints a battery WARNING, ask Maki to plug the laptop in.

The 4 GB laptop draws one beat at a time (the scripts see to it): never a second render or other heavy work next to
it, and ask Maki to close Chrome and other apps first.

`python ezutachan/tools/episode.py final <n> --title "..."` -> `bounce/clips/episode_NNN/out.mp4` + `out.srt`, then the
package. It refuses to start while a check has problems. The mix ducks the music 21 dB under the voice, fades it out at
the end and masters to -14 LUFS, true peak under -1 dBTP.

**Stopped (sleep, crash, power, restart) or one beat fixed? Run the same command again.** Every good finished frame is
kept, half-written ones are drawn again, and only beats whose animation, cast or assets changed are redrawn. A Blender
job that dies mid-beat restarts by itself. A second render of the same clip is refused while one is running.

## 5. Package and report

`final` packages by itself: seven `Ezutachan_Episode_NNN*` files in the episode folder (MP4, SRT, clean thumbnail
without captions, voiceover MP3, script, timeline, report). It refuses to overwrite a finished episode (`--replace` only
for a redo Maki asked for). The report measures resolution, fps, codecs, loudness, true peak, black frames, captions
against the script and the music level: fix every **FIX** row.

Before sending: look at frames from every shot of the final MP4 (not only the preview). Say plainly that you cannot
watch or listen, and ask Maki to check the voices, music level and lip sync. Send the MP4 and thumbnail with
SendUserFile, report credits used, and keep the thread open until Maki approves.
