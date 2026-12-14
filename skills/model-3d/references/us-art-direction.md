# US art direction

Reskins ship to the US, as playable ads and as games on TikTok Mini Games (vertical 9:16). The 3D models are fixed: the character library and the game's own meshes do not change shape. Art direction is therefore colour work: palette, surface finish, painted pixel textures, sky/fog and light colour where the game allows it, and which library skin plays each role. Everything below is expressed in those terms.

## Target audience

Default: **men 18-34, mid-core** (wants power, skill, competition, a bit of edge). Each key-art pitch names its audience in one line. If the title or core loop clearly fits another group, say so in the pitch and propose it; the user can switch the audience when choosing a direction. Other groups the user may pick:

| Audience | Colour language |
|---|---|
| Men 18-34 mid-core (default) | dark-to-mid backgrounds, saturated accents, strong value contrast, warm/cool split (orange vs teal, magenta vs cyan) |
| Casual 25-45, mostly women | warm light backgrounds, candy accents, soft contrast, no near-black |
| Broad / family | bright daylight, primary colours, high key, friendly |

## Palette families (pick one per direction; the three directions use three different families)

Hex values are starting points; `palette.mjs` on the approved art gives the final ones.

| Family | Ground / walls | Sky / fog | Hero / accent | Gameplay accent | Fits |
|---|---|---|---|---|---|
| Neon Night | `#1b1530` `#2b2250` | `#120e24` | `#ff3fa4` `#2ee6ff` | `#f9f871` | city, arcade, cyber, racing |
| Desert Sunset Western | `#c8743a` `#8a3f24` | `#ffb36b` -> `#5a7bd6` | `#2f5d8a` `#f2e3c6` | `#ffd23f` | western, frontier, desert, road trip |
| Steel & Ember | `#3a3f47` `#5c636e` | `#24282e` | `#ff6a1a` `#d9dde3` | `#ffc800` | forge, military-free combat, mechs, industry |
| Arcade Pop | `#22223b` `#3d3d6b` | `#141428` | `#ef233c` `#06d6a0` `#118ab2` | `#ffd166` | sports, party, puzzles, collect-a-thon |
| Varsity | `#2d6a3e` `#e9e4d8` | `#9cc7ff` | `#b3202b` `#1d2f6f` `#ffffff` | `#ffb703` | school sports, football, baseball, Americana |
| Toxic Lab | `#1e2a24` `#33463c` | `#0f1713` | `#7cff4f` `#141414` | `#ff4fd8` | lab, zombies, sci-fi, mutants |

Rules for every direction:
- The player character is at least one value step lighter (or more saturated) than the ground behind it.
- One gameplay accent colour is reserved for gameplay objects (collectibles, targets, upgrade tiles) and appears nowhere in the scenery.
- No pastel-only palettes and no flat grey scenes for the default audience; keep one warm and one cool family colour.
- Keep the original floor/wall value contrast so gameplay reads the same.
- Toon games without an environment map: metalness ≤ 0.3; use roughness to separate matte cloth from shiny armour.

## Theme bank

A theme is carried by colour, surface texture (painted pixel patterns: planks, bricks, asphalt, sand, metal plates, turf), sky colour and the choice of library skin, never by new shapes.

- Americana: diner, gas station, small-town main street, suburb, Midwest farm, county fair.
- Frontier: western town, desert canyon, gold rush, rodeo.
- Coasts and cities: California beach, boardwalk, New York rooftops, Vegas neon, Miami night.
- Sports: football field, baseball diamond, basketball court, monster-truck arena, skate park.
- Action fantasy (original only): superhero city, robot battle, zombie outbreak, space marines without real-world insignia.
- Seasonal, only when the user asks: Halloween, Thanksgiving, Christmas, Fourth of July, Super Bowl season.

Of the three key-art directions at least one uses a theme from this bank; the other two only need to fit the title and core loop.

## Characters

- Pick the library skin by silhouette and role first (see character-pipeline.md); colour carries the theme.
- NPC crowds show a mix of skin tones and genders: tint the skin-tone material per instance (`ReskinKit.tint`) from a set of at least four natural tones. Find that material by its skin-like colour in `glb-edit.mjs inspect`, never by name (names such as `Material_4.002` or `Base_Red.001` say nothing). Games that bake characters (Skyforge) cannot be tinted per instance: vary tones across the roles' own GLBs instead.
- Hero colours come from the family's hero/accent column; NPCs use quieter versions so the player stays the focus.

## US ad safety (check at every gate and in the report)

- No realistic firearms. Weapons read as toys, magic, sci-fi blasters or cartoon melee; avoid black/gunmetal recolours on held items that look like real guns.
- No real-world religious, political, military or extremist symbols or uniforms; no national flags as costume; no police or army insignia.
- No look-alikes of famous characters or games (Mario, Sonic, Fortnite, Roblox, Minecraft, Pokémon, Marvel/DC heroes) and no real sports team colours plus emblem combinations, brands or logos.
- No blood or gore colours on characters; no sexualised outfits; no alcohol, tobacco or gambling props in focus.
- No text in images.

Report each item as pass or fix in `report.md`.

## Pitch format (one per direction, shown with its key art)

```
Hướng A: <theme name> (<palette family>)
Người chơi mục tiêu: <audience>
<one sentence: setting and mood; one sentence: hero colourway and what makes gameplay objects pop>
```
