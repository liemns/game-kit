# Character pipeline

## Library

- Preview page (public): `https://sgp1.digitaloceanspaces.com/gameflix/previews/character-library/index.html`. Publicly it loads only `assets/Character_default.glb`; the skin list comes from a local server (`START_LOCAL.bat`, endpoints `/api/categories`, `/api/library?category=<id>`), so the public page cannot list skins.
- Folder layout: `skins/<collection>/<skin>.glb` (category `character`) and `pets/<collection>/<pet>.glb` (category `pet`). One sub-folder is one collection. Game asset ids follow `<collection>.<skin>`, e.g. `soccer.coach`, `farm_life.farm_girl`, `sport_and_casual.sport`.
- `library.mjs index` reads the folder directly; `library.mjs api http://localhost:<port>` reads a running local server; `library.mjs fetch-base` downloads the base character.
- Rig `library-humanoid`: `Hip, Spine, Neck, Head, Left/Right UpLeg, Leg, Foot, Arm, ForeArm, Hand` (+ `_end` and `.001` leaf bones in some files). Skins in games have 16 joints; the base character has 23. Clips bind by bone name, so any library clip plays on any library skin (`anim-pack.mjs --target` drops tracks for missing leaf bones).
- Library meshes are mostly untextured: one flat-colour material per part (`Body1`, `Hair_tex`, `Shoes_4`, `Base_Red.001`…). Only some parts (hair, a few blocks) have UVs.

### Base animation set (Character_default.glb, 81 clips)

Locomotion: Idle, Walking, Running, Strut_Walking, Jump, Flying, Swimming, Climbing_Ladder, WalkCarry, Driving, Sitting_Idle.
Social: Waving, Talking, Emotion_Talking, Strong_Gesture, Shake_Fist, Banging_Fist, Victory, Chicken_Dance, Gaming.
Boxing: Boxing, Boxing_Idle, Boxing_Combo_Punch, Boxing_Hook, Boxing_Hook_2, Boxing_Head_Hit, Boxing_Defeat, Boxing_Taunt, Boxing_Speedbag.
Weapons: Sword_And_Shield_Death, AtkSword_And_Shield_Attack/Slash, Axe_* (Idle, Walk_Forward, Run_Forward, Jump, attacks, taunt, react), Bow_*, Archery_*, Rifle_* (Idle, Walking, Firing, Strafe, Backwards walk).
Magic: Magic_Standing_Idle, Magic_Standing_Walk_Forward, Magic_Standing_Jump, Magic_Standing_1H/2H attacks and cast, Magic_Standing_Block_Idle, Magic_Death.
Creature: Zombie_Idle, Zombie_Walk, Zombie_Run, Zombie_Running, Zombie_Attack, Mutant_Idle, Mutant_Walking, Mutant_Run, Mutant_Jumping, Mutant_Punch, Mutant_Punch_01, Mutant_Swiping, Mutant_Dying.
Run `anim-pack.mjs list <file>` for exact names and durations.

## Choosing a skin

Shapes are fixed, so the skin is the only way to change a silhouette: match on silhouette and role (hair shape, hat, body type, outfit cut) against the theme, then recolour. Render two or three candidates with `render-glb.mjs --views front,side,back` and pick before any concept is drawn; the colourway concept is an edit of the picked skin's render.

## Edit spec (`glb-edit.mjs apply <in.glb> <spec.json> <out.glb>`)

Run `glb-edit.mjs inspect <in.glb>` first: material names and colours, meshes, bone positions in model space (bind pose), bounds. Characters face +Z, Y up.

Default scope is `materials` only (colour, roughness, metalness, emissive). `remove`, `boneScale`, `accessories` and `textures` change the model beyond colour: use them only when the user asks for it in this run.

```json
{
  "materials": { "Body1": { "color": "#c0392b" }, "Hair_tex": { "color": "#f1c40f", "roughness": 0.7 } },
  "remove": { "materials": ["Hat2", "Hat3"], "nodes": [], "meshes": [] },
  "boneScale": { "Head": 1.1 },
  "accessories": [
    { "name": "crown", "bone": "Head", "shape": "cylinder", "params": [0.32, 0.28, 0.22],
      "position": [0, 3.05, 0], "rotation": [0, 0, 0], "color": "#f5c542" },
    { "name": "sword", "bone": "RightHand", "shape": "box", "params": [0.08, 0.9, 0.04],
      "position": [-0.74, 0.55, 0.12], "color": "#cfd8dc" }
  ],
  "textures": [ { "material": "Hair_tex", "image": "hair.png" } ]
}
```

- `materials`: `color`, `opacity`, `roughness`, `metalness`, `emissive`, `name`. Keep names (games key on them, e.g. `hair*`).
- `remove`: by node name, mesh name, or every part that uses a material.
- `boneScale`: uniform number or `[x, y, z]`; children inherit; stay within 0.8–1.2. The tool warns when a clip in the same file keys that bone's scale.
- `accessories`: `shape` is `box [w,h,d]`, `sphere [r]`, `cylinder [rTop,rBottom,h]`, `cone [r,h]`, `torus [R,r]`, `lathe [[r,y],...]` (bottom to top: hats, pots, helmets). `position`/`rotation` (degrees, XYZ)/`scale` are model space in the bind pose (the A-pose: hands hang near the hips; read hand positions from `inspect`). Default `mode` is `skinned` (every vertex weighted to that bone), which keeps the character mergeable; `"mode": "rigid"` parents a plain mesh to the bone. Several primitives make one accessory (brim + crown = hat).
- `textures`: PNG on a material whose parts have UVs; skipped otherwise. Avoid in games that bake vertex colours.
- Metalness renders dark without an environment map; keep it ≤ 0.3 in toon games.

## Checklist and loop

Per character, from its concept sheet, before editing:

```
hero (sport_and_casual.sport, Neon Night)
[ ] hair (Hair_tex): #2ee6ff, matte
[ ] skin (Body1): unchanged
[ ] top (Shirt_2): #ff3fa4
[ ] trim (Base_Red.001): #f9f871, slight gloss
[ ] bottom (Pants_1): #1b1530
[ ] shoes (Shoes_4): #ffffff
```

Loop: edit → `render-glb.mjs out.glb --anim pack.glb --clip Idle --layout review --ref sheet.png --out render.png` (review layout: the concept on top, the model below) → view → tick items. When accessories were requested, also render one moving clip (`--clip Running --time 0.3`) to see that they follow the bones. Stop when all items pass or after 6 rounds; record misses with the reason (e.g. "top and trim share one material").

## Animation pack (`anim-pack.mjs`)

```
node anim-pack.mjs build <base.glb> characters/anim.glb \
  --keep "Idle,Walking,Zombie_Run=Running,Jump,Victory,Sword_And_Shield_Death=Death" \
  --target characters/hero.glb --clip characters/wave.clip.json --strip-meshes
```

- `--keep A=B` stores clip A under the name B the game asks for. Keep every name the original pack had (`anim-pack.mjs list` on the extracted pack) unless the game never plays it.
- `--strip-meshes` leaves skeleton and clips only; use it when the game only reads `animations` from the pack (QA shows characters still animate).
- Output is resampled; expect a few hundred KB for ~10 clips.

Hand-keyed clip (`--clip`), when no library clip fits:

```json
{ "name": "WaveBig", "base": "Idle", "duration": 0.8, "keys": [
  { "bone": "RightArm", "times": [0, 0.4, 0.8], "rotation": [[0,0,-60],[0,0,-80],[0,0,-60]] },
  { "bone": "Hip", "times": [0, 0.4, 0.8], "translation": [[0,0,0],[0,0.03,0],[0,0,0]] } ] }
```

Rotations are degree deltas on the bone's pose (the base clip at t=0, else the rest pose); translations add to the rest position. Unkeyed bones copy the base clip, cut to `duration`. Make loops start and end on the same key. Report every authored clip.

## NPC variety

One skin per NPC role; vary instances at runtime by material name (hatch-drive pattern), including varied natural skin tones on the skin material (at least four tones across a crowd):

```js
ReskinKit.onScene(function (scene, K) {
  var palette = [{ Body1: '#e76f51' }, { Body1: '#2a9d8f' }, { Body1: '#e9c46a' }], i = 0;
  scene.traverse(function (o) { if (o.isSkinnedMesh && /npc/i.test(o.parent && o.parent.name)) K.tint(o, palette[i++ % palette.length]); });
});
```

In vertex-colour games (Skyforge) tint before the bake is impossible from a hook; give each NPC role its own recoloured GLB instead, and watch the size budget.
