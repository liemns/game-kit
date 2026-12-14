# Game formats and adapters

All supported games are one HTML file: three.js for the 3D scene, usually Phaser for HUD/UI, every asset embedded as a base64 data URI. Builds are minified, so find things by asset key, material colour and runtime inventory, not by symbol names.

## What `analyze-html.mjs` reports

- `title`: the game's final name; theme source.
- `scripts`: top-level `<script>` blocks with their `/* label */` comment. Labels such as `world.js`, `toon.js` are injection markers.
- `hooks.threeDevtools`: three.js announces scenes and renderers to `window.__THREE_DEVTOOLS__`. `reskin-runtime.js` listens there; this is the generic hook and works without touching game code.
- `hooks.sfHooks`: Skyforge-family globals (`SF.defineWorld`, `SF.Backdrop`, `SF.makeMaterials`…). These hand over a full `THREE` namespace and are the precise hook points.
- `assets[]`: one entry per distinct payload (`sha256` of the base64 text, used by `build.cjs` swaps), its keys from the surrounding code (`soccer.coach#modelUrl`, `r004/food/tuna-nigiri`, `var:cB`), `occurrences` (one payload can be referenced many times), and for GLBs a summary: rig (`library-humanoid` / `other` / `none`), joints, animations, materials, triangles. `role` is a guess: `character-skin`, `character-animated`, `animation-pack`, `prop`.
- `environmentStyle`: `glb-pack` (8+ prop GLBs), `procedural` (geometry built in code), `unknown`.
- Tiny image payloads (a few bytes) are fragments the code concatenates, not real assets; ignore them.

## Known families

| Family | Example | Characters | Environment | Hook |
|---|---|---|---|---|
| Skyforge | `Skyforge_Playable_Toon_UI.html` | library skins (`modelUrl`) + one shared animation GLB (`animationUrl`, referenced once per character) | procedural (`SF.makeMaterials`, `SF.Backdrop`, `SF.Corridor`), toon materials | `SF.*` globals; inject after `world.js`, before `/* toon.js */` when wrapping `SF.defineWorld`; precedent: `D:\GameflixProject\LaserHeroLabReskin` |
| GLB pack | `sushi-harbor 3.html` | `library/characters/*` skins | 50+ prop GLBs keyed `r004/<category>/<name>` (environment, stations, guidance, props, vehicles, food, animals) | devtools hook; restyle GLBs and swap them |
| Hatch Drive | `hatch-drive-standalone.html` | player GLB with 4 clips, one vendor skin cloned and tinted per NPC by material name, 82-clip animation pack | procedural boxes, merged geometry, 32x32 grey pixel textures tinted per biome palette | devtools hook |

## Game constraints seen so far

- **Skyforge bakes library characters** (`LibrarySkinMerged`): when every mesh of a character is skinned, has a single non-array material with a colour, no texture, no transparency and no morph targets, the game merges all parts into one `MeshLambertMaterial` mesh with vertex colours from each part's base colour. Consequences: only base colours matter in game (roughness, metalness, emissive are dropped); a rigid accessory, a texture or a transparent part cancels the merge and multiplies draw calls. `glb-edit.mjs` therefore binds accessories as skinned by default. Hair is found by material names starting with `hair`; keep those names.
- **Culling rewrites `visible`**: Skyforge sets `Object3D.visible` every frame, so hide meshes through their material (`ReskinKit.retire`), as the Lab Escape reskin did.
- **Shared animation payloads**: Skyforge references the same animation GLB once per character; one swap replaces every occurrence.
- **Clip names are code**: the game asks for clips by name (Skyforge: `idle: "Idle", walk: "Walking", run: "Running"`; hatch: `"Idle"`). Rename clips in the pack instead of touching code.
- **Separate vertex buffers**: game code merges geometry by copying `attribute.array`; interleaved buffers overflow it (`RangeError: offset is out of bounds`) and the game stops loading. The skill's tools write one buffer view per attribute; keep it that way for any GLB from elsewhere.
- **Splash and loading art**: Sushi Harbor's splash shows a 2D portrait of the old chef. 2D art is out of scope: list it in the report for the user.
- **Vertex colour toon pipelines**: some games remap material colours by value (Skyforge `SF.RAW_COLORS`). Check new colours in the QA screenshots, not only in `render-glb.mjs`.

## Picking the adapter

1. `procedural` + `sfHooks` → Skyforge adapter: runtime kit plus hook files; use `ReskinKit.useThree(three)` inside a `SF.defineWorld` wrapper to get the full THREE namespace.
2. `procedural` without SF → devtools runtime kit only; rules keyed on inventory colours and names.
3. `glb-pack` → restyle prop GLBs offline (`glb-edit.mjs apply`, then swap by sha256); runtime rules for anything easier to change live (tints, retire, added decoration).
4. `unknown` or no `threeDevtools` → stop and describe the build to the user before going further.

Injection order: the runtime must run before the three.js bundle is evaluated (`"before": "first-script"`). Hook files that wrap game globals go right after the script that defines them.
