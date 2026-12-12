# Ezutachan clothing (official look A, approved 2026-12-12)

- `shirt.png` - classic Roblox shirt template (585x559): black zip-up hoodie, white drawstrings, white tee.
  Recoloured from the bundled engine shirt used by `kai` (Roblox catalog 2072082108).
- `pants.png` - classic pants template: dark blue jeans + white sneakers.
  Darkened from the bundled engine pants used by `theo` (Roblox catalog 9343030936).
- Skin: light peach #F5CDB0.
- Hair: **Brown Fringed Hair, Roblox catalog 13379434904** (picked 2026-12-13 from 5 built candidates, see
  `hair_candidates.jpg`): messy, voluminous, dark-brown, fringe swept across the forehead, both eyes stay visible.
  Backup if a cleaner, less messy look is wanted: Brown Side-Swept Fringe Hair, 6323945641.
- Built character: `avatars_classic/ezutachan.json` (recipe) + `assets/avatars_classic/ezutachan/` (what the
  renderer uses). Pictures: `turnaround.jpg` (front, 3/4, side, back), `hair_candidates.jpg`.
- Rebuild (needs Roblox installed, run from the repo folder; the hair files are in `assets/cache`):
  `python new_character.py ezutachan --like ben --shirt ezutachan/characters/ezutachan/shirt.png --pants ezutachan/characters/ezutachan/pants.png --skin "#F5CDB0" --bald --hair 13379434904 --role "Ezutachan, the main character"`
  then set `shirt`/`pants` in `avatars_classic/ezutachan.json` back to these repo-relative paths.
- New turnaround: `python tools/turnaround.py ezutachan --out ezutachan/characters/ezutachan/turnaround.jpg`
