# Concept prompts

Shapes are fixed (see us-art-direction.md), so every concept is an **edit of a real image**, never a free painting: the key art and the environment sheet edit a clean game shot (3D only, no HUD), a character sheet edits a render of the chosen library skin. What the user approves is then something the pipeline can actually build.

Write prompts in English. Pass the image to edit as the FIRST reference (`gen-image.mjs --ref <base> ...`; in Codex attach it first).

Base images and sizes (the base's ratio must equal the output size, or the model pads and re-frames):
- Game scene: the clean shots from `qa.mjs --clean` (3D scene only, no HUD): `source-portrait-clean.png` (2:3, `--size 1024x1536`) and `source-landscape-clean.png` (3:2, `--size 1536x1024`). Never edit a screenshot with the HUD: the model redraws UI and text.
- Character: `render-glb.mjs <skin.glb> --layout review --aspect 3:2` (the review layout of `assets/character-review-format.webp`: larger 3/4 view, then front, side, back; no text), `--size 1536x1024`. Never attach the format image itself.
- Environment: the clean shots of the characters-only preview (`qa-characters/preview-characters-*-clean.png`), which already show the locked characters.

Every prompt keeps this block, verbatim:

```
Edit the attached image. Keep the camera, framing, composition, every object's shape, size, position and
silhouette, and the characters' proportions and poses exactly as they are. Do not add, remove or move any object,
character, prop or building. Change only colours, surface materials, lighting colour and sky.
Leave signs, numbers and bars that are already in the scene where they are; do not add any text, logo, UI or watermark.
```

and ends with the US safety line:

```
Original designs only: no resemblance to existing game or film characters, no brand or team logos, no real
firearms, no religious, political or military symbols.
```

## Theme brief (before prompting)

For each of the three directions, from the title, the core loop and us-art-direction.md:
- theme and setting in one line (at least one direction from the US theme bank);
- palette family (a different one per direction) and the hex roles: ground, walls, trim, sky/fog, hero, gameplay accent;
- surface materials as paintable patterns (planks, bricks, asphalt, sand, metal plates, turf…);
- target audience (from `intake.md`; default men 18-34 mid-core);
- the library skin picked for each role (Step 2) and its colourway in words.
Make the three clearly different in theme, palette and mood. With user reference images (`intake.md`), the three are variations of the references instead: e.g. the reference palette as is, a bolder one, a warmer or cooler one.

## Key art (gate 1): one per direction

Base image: the clean shot in the game's orientation (`qa-source/source-portrait-clean.png` for vertical games); attach the chosen skins' renders as later references.

```
<KEEP BLOCK>
Restyle it as "<TITLE>", <THEME/SETTING>, for a US mobile audience (<AUDIENCE>).
Palette (<FAMILY>): ground <HEX>, walls <HEX>, trim <HEX>, sky and fog <HEX>, gameplay objects <HEX>.
Surfaces: ground looks like <PATTERN>, walls like <PATTERN>.
Player character colours: <PART: COLOUR, ...>. NPC colours: <...>, with varied natural skin tones.
Lighting: <warm/cool split, time of day>. The player must stand out clearly from the background; gameplay
objects use the gameplay colour and nothing else does.
Stylised 3D game render, clean readable shapes, high contrast.
<SAFETY LINE>
```

### With user reference images

Attach the references last, after the clean shot and the skin renders (`--ref <clean shot> --ref <renders...> --ref refs/<image>`), and add this line after the keep block:

```
The last attached image(s) are style references only: take their colour palette, surface materials, lighting
and mood. Do not copy their characters, objects, shapes, layout, text or logos; every shape comes from the first image.
```

Fill the palette line with hexes read from the references (`palette.mjs refs/<image> --k 8`), shifted per variation. Before showing the key art, list anything in the references that needs a different shape (a hat, armour, a new prop) and tell the user it cannot carry over.

## Character colourway (gate 2): one per role

Base image: `render-glb.mjs <skin.glb> --layout review --aspect 3:2 --out base-<role>.png` of the chosen library skin.

Colour groups come from the materials, not from what the parts look like: one material is one colour in game. Before prompting, run `glb-edit.mjs inspect` and group its parts by material (e.g. `Body1` = jacket sleeves + trousers + lower legs, `Body_3` = jacket front + hood + shoe soles, `Shoes_4` = shoe uppers). Material names say nothing about the part: find the skin by its skin-like colour (`#ffb99d`, not a name such as `Material_4.002` or `Base_Red.001`) and keep it unless the role calls for another natural tone. Textured decals (numbers, logos on clothing) keep their pattern and only take the tint. Describe every group, and only groups, in the prompt:

```
<KEEP BLOCK>
This is a character sheet: one larger three-quarter view on the left, then front, side and back views of the same character. Keep this layout, the four views and their sizes exactly; add no text, labels or captions. It shows one character for "<TITLE>", <THEME>. Recolour it as <ROLE IN THEME>.
Parts that share a colour must stay one colour:
- <GROUP 1 parts, e.g. sleeves, trousers and lower legs>: <HEX>
- <GROUP 2 parts>: <HEX>
- hair: <HEX>; skin: unchanged (or <natural tone HEX>)
Flat clean colours with a slight matte or glossy finish per group; no patterns, no new clothing or accessories.
Keep the plain light background.
<SAFETY LINE>
```

Keep the group-to-material table beside the image: Step 6 writes the spec from it.

## Environment concept (gate 4)

Made only after the characters are locked (gate 3). Base image: the characters-only preview clean shot in the game orientation, then the other one (`--size` matching each). The characters in it are final: the prompt changes everything around them and nothing on them. Environment-only scope: the original clean shots.

```
<KEEP BLOCK>
Restyle the whole environment as the approved key art for "<TITLE>": <THEME>, palette <FAMILY> (<HEX roles>),
ground <PATTERN>, walls <PATTERN>, props <COLOURS>, sky <HEX>.
The characters are final: keep every character exactly as it is, same colours, materials, shape and position.
Recolour only the ground, walls, props, buildings and sky.
<SAFETY LINE>
```

Then `palette.mjs` on the result writes the swatch shown beside it.

## Iterating

Change one thing at a time ("same image, but the floor is darker asphalt"), edit the previous result instead of starting over, and keep the wording otherwise identical. If the model moved or reshaped objects, regenerate from the original base image and strengthen the keep block; never approve an image whose shapes differ from the game.
