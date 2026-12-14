# Washington (co-main character, added 2026-12-14)

Ezutachan's best friend. Funny, loyal, friendly, slightly chaotic, curious, sometimes clueless, with big dramatic
reactions. He joins the plot, reacts and often makes things more complicated. Ezutachan stays the brand's lead.

Recurring intro line (Maki's): "My name is Ezutachan, and this is my friend Washington."

![turnaround](turnaround.jpg)

## Look (Maki's reference picture wins over this text)

- Classic R6 blocky body, solid rectangular hands, skin `#F7C9A3`.
- Messy golden-blond spiky hair: catalog 13344402340 "Blonde Spiky Hair", recoloured to `#F4CF88`
  (`accessory_colors` in the recipe; backup hair 13470517204, a bigger fluffier spiky style).
- Green pullover hoodie, white drawstrings, front pocket, white T-shirt at the neck and hem.
- Beige cargo pants with side flap pockets, black sneakers with white soles and laces.
- Reference: `ezutachan/assets/references/washington/washington_reference_01.png` (private, not in git).

## Files

| file | what |
|---|---|
| `avatars_classic/washington.json` | the recipe (skin, hair + colour, clothes, face) |
| `ezutachan/characters/washington/make_clothes.py` | paints `shirt.png` and `pants.png` (classic 585x559 templates) |
| `assets/avatars_classic/washington/` | the built character the renderer uses |
| `assets/faces_by_avatar/washington/` | his 27 expressions x 4 mouths (lip sync), from `ezutachan/tools/make_faces.py` |
| `turnaround.jpg` | front, 3/4, side, back |

## Rebuild (only if something changes)

```
python ezutachan/characters/washington/make_clothes.py
python -c "import build_avatar; build_avatar.build('avatars_classic/washington.json', out_root='assets/avatars_classic')"
python ezutachan/tools/make_faces.py washington
python tools/turnaround.py washington --out ezutachan/characters/washington/turnaround.jpg --res 900 --samples 32
```

## Acting

Faces: `neutral` (cheeky grin, his resting face), `wink` (his signature: intros and jokes), `happy` (open smile),
`laugh`, `confused`, `surprised`, `shock`, `terror`, `sad`, `angry`, `smug` and the rest of the Ezutachan set.

Verbs that suit him (plan.json): `wave` with `"face": "wink"`, `point`, `hop`, `confused` (scratches his head),
`scared` (cowers and shakes), `shock`, `celebrate` (hop, arms up, sparkle), `dance` (victory dance), `laugh`,
`look`, `turn` to face Ezutachan, `hug`, `high_five`.

Never cast `jax` next to him: same hair family and a hoodie. Background extras skip jax automatically.

## Voice

ElevenLabs "Sheldon - Quirky, Clever, Enthusiastic" `ujcXHLWtGPYXnqBoMBgg`, eleven_v4, one take per line.
Waiting for Maki's approval (see `ezutachan/config/voice-registry.json` for two alternatives).
