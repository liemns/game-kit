# 3D reskin (US market)

Turn `<Game>.html` into `reskin_vN_<Game>.html`: a new theme that fits the game's title and the US market, same models, same gameplay. Talk to the user in Vietnamese. Runs in Codex or Claude Code; no agent-specific tools are required.

The `<title>` in the HTML is the game's final name: never rename it. The theme must change; the core loop, positions, collision, HUD/UI, 2D icons and audio stay as they are.

Models are fixed: the character library and the game's meshes keep their shapes. A reskin is colour work (palette, surface finish, painted pixel textures, optionally sky and light colour) plus the choice of library skin per role. Art direction, audience, palette families, theme bank and ad-safety rules: [references/us-art-direction.md](references/us-art-direction.md).

## Rules

- Never modify the source HTML. All work goes in `reskin/vN/` beside it; the playable file is `reskin_vN_<source file name>.html` beside the source. Use the next free N.
- The user is asked once up front (intake, Step 0.5) and then approves at four gates, in this order: key art (Step 3), character concepts (Step 4, opens with "bắt đầu reskin"), the real recoloured characters (Step 6), the environment concept (Step 7). Characters are finished and locked before any environment work starts. Stop to ask only otherwise when the skill cannot continue (library path on first run, an `unknown` build). Finish with the report (Step 10).
- Concepts are edits of real images (screenshot or skin render), never free paintings: shapes in an approved image must match the game.
- Default edit scope: characters get material colours and roughness only; environments get material colours and painted pixel textures only. Removing parts, accessories, bone scale and added decoration happen only when the user asks for them in this run.
- Game code must stay byte-identical once asset payloads and injected hooks are masked; `build.cjs` enforces it.
- Budgets: output HTML at most +10% of the source; draw calls and triangles at most +20%.
- Scripts live in `<skill>/scripts/`. When setup is authorized, run `npm ci` from `<skill>`, the directory containing `package-lock.json`. For browser checks use a local Chrome or Edge supported by Playwright, or install its Chromium with `npx playwright install chromium`.

## Approval gates and new references

These rules override every other step, including "tự làm hết" / "tự chọn": those skip intake only, never a gate.

| Gate | Shown to the user | Opens with | Then |
|---|---|---|---|
| 1. Key art (Step 3) | three in-game images, numbered | the user names one ("chọn số 2") | Step 4 |
| 2. Character concepts (Step 4) | one review sheet per role | **"bắt đầu reskin"** or a plain confirmation | Steps 5-6 |
| 3. Characters locked (Step 6) | the real recoloured model per role in the review layout, under its concept, plus an in-game shot | a plain confirmation ("chốt nhân vật", "ok", "chốt", "duyệt") | Step 7 |
| 4. Environment concept (Step 7) | the new environment on clean shots that already show the locked characters | a plain confirmation | Steps 8-10 |

A gate opens only when your last message ended with its question and the user's reply is a plain confirmation ("bắt đầu reskin" / "bat dau reskin", "ok", "duyệt", "chốt", "làm đi", "bắt đầu", "yes", "go"), with no change request and no new image. Gate 1 needs a number instead: "ok" without one is not a pick; ask again which number. A confirmation that also asks for a change ("ok nhưng áo đổi sang đỏ") is a change request: apply it, show the result again and ask the same gate question again, as many rounds as the user wants. A confirmation given at one gate never opens a later one. End the message with the gate's question, in Vietnamese, and stop:
- Gate 1: "Bạn chọn concept số mấy (1/2/3)?"
- Gate 2: "Duyệt thì nói **bắt đầu reskin** (hoặc ok / duyệt / chốt / làm đi) để mình thực thi."
- Gate 3: "Nhân vật trong game đã giống concept chưa? Nói **chốt nhân vật** (hoặc ok / chốt) để mình làm môi trường, hoặc nói phần cần sửa."
- Gate 4: "Duyệt môi trường thì nói **ok / chốt / duyệt** để mình build bản cuối."

Scope (from `intake.md`): characters only: no gate 4; build and QA right after gate 3. Environment only: no gates 2-3; the environment concept edits the original clean shots, and gate 4 asks for **"bắt đầu reskin"**.

**New reference images.** Whenever the user sends reference images after intake (at any step, even if the same message says "ok" or "bắt đầu reskin"), the reference wins: stop the current step and do not build.
1. Move the current `concepts/` images into `concepts/round-<n>/` (next free n) so nothing is lost. Keep working in the same `reskin/vN/`.
2. Copy the images into `refs/` and update `intake.md`: the new references replace the old ones unless the user says to add or combine them ("thêm", "kết hợp"); keep the old paths in a history list. A theme the user gave in words still applies on top.
3. Characters not yet locked (gate 3 not open): every earlier pick and approval is void. Go back to Step 2 (themes from the references) and Step 3: three new in-game key-art images, each an edit of the clean shot that varies the new references; then gates 1-4 again.
4. Characters locked (gate 3 open): the reference applies to the environment only and the locked characters stay. Make three environment concepts from the references (Step 7, on the clean shots with the locked characters), numbered; the user names one, then gate 4. If the user says the reference is for the characters ("ref cho nhân vật"), reopen Step 4 for them and run gates 2-4 again.

## Step 0: Set up the work folder

1. `node <skill>/scripts/analyze-html.mjs <Game.html> --out reskin/vN/asset-map.json --extract reskin/vN/source-assets`
2. Read the summary: title, environment style (`procedural` / `glb-pack` / `unknown`), character skins and their rig, animation packs, hook points. Read [references/game-formats.md](references/game-formats.md) and pick the adapter. `unknown`: describe what you found and ask the user how to proceed.
3. `node <skill>/scripts/qa.mjs <Game.html> --inventory --clean --out reskin/vN/qa-source --seconds 8`: screenshots of the current game, `source-inventory.json` (live materials, colours, mesh names, positions), and the clean shots `source-portrait-clean.png` / `source-landscape-clean.png` (3D only, no HUD, 2:3 and 3:2) that the concepts edit. Note the original QA numbers for later comparison.
4. Work out the core loop (what the player does) from the code and screenshots, and note the orientation (portrait or landscape) for image sizes.
5. List every character role the game shows (player, NPCs, customers, enemies, pets) with its asset key. Names do not tell which skin plays which role: render every extracted skin (`render-glb.mjs <skin.glb> --views front,back --out reskin/vN/qa-source/skin-<key>.png`) and match each to the clean shot and screenshots by eye. A role you cannot match: say so and leave its skin alone.

Done when you can state the title, the core verb, the camera angle, the orientation and the character roles in one line each.

## Step 0.5: Intake

Ask what the user already has in mind before spending image generation on directions they may not want.

1. Collect what the user's first message already settles (e.g. "theme cowboy, chỉ đổi nhân vật", attached images). Ask only the questions still open. If every question is settled, or the user said to decide everything ("tự làm hết", "tự chọn"), skip the message and go on with the defaults. Skipping intake never skips Step 3, Step 4 or the reskin gate.
2. Send ONE message in Vietnamese: first the Step 0 summary (title, core verb, camera, orientation, roles, one line each), then each open question in this format, worded so "ok" accepts the suggestion:

   ```
   ❓ **Q1** - **Theme**: <question, with 2-3 theme ideas that fit the title and core loop>

   ➡️ <suggested answer>

   ---

   ❓ **Q2** - ...
   ```

   Questions (keep this order, drop settled ones):
   - **Theme**: a theme or direction already in mind? Suggest: none, the skill proposes three.
   - **Audience**: who the ad targets. Suggest: men 18-34 mid-core.
   - **Scope**: characters, environment or both; for characters, which roles (list them from Step 0). Suggest: both, every role.
   - **Reference images**: reuse suitable project or user references. If none are available, suggest attaching images or links for palette, materials and mood, and use web search as the fallback.
   - **Image tool**: record which service may receive the game's screenshots, renders and references (Codex, OpenAI API, Gemini), or choose prompts only. Default to Codex's built-in image generation when available in the current session, or prompts only.
3. Wait only for other decisions that still need the user's answer. Whenever suitable references are missing, including when intake is skipped, follow GameKit's shared reference rule before proposing themes. Record source links, what each reference informs and any browsing constraint.
4. Write `reskin/vN/intake.md` (theme, audience, scope with roles, reference paths and source links, allowed image tool, and which answers came from the user and which are defaults). Copy reference images into `reskin/vN/refs/`. Later steps read from this file.

How the answers apply:
- **Theme** given in words: it is one of the three directions in Step 2; the other two stay the skill's own.
- **Reference images** given: all three directions are variations of the references (e.g. the reference palette as is, a bolder one, a warmer or cooler one); a theme given in words is applied on top of them. References give colour, materials and mood only: shapes still come from the game. Anything in a reference that needs a different shape (a hat, armour, a new prop) is not drawn; tell the user at Step 3 that it cannot carry over.
- **Image tool**: use the recorded choice. For prompts only, write out the prompts for the user. If intake is skipped, use the default. An external provider requires authorization for the provider and references, including when the selected tool is unavailable.
- **Scope**: roles outside the scope keep their skin and colours (skip them in Steps 2-6). Characters only: skip Steps 7-8. Environment only: skip Steps 4-6 and leave every skin as it is. The gates per scope are in "Approval gates".

## Step 1: Library

Read [references/character-pipeline.md](references/character-pipeline.md).

- `node <skill>/scripts/library.mjs where`. If unset, look for a folder holding `START_LOCAL.bat` and `skins/`; if none is found, ask the user once for the library path and save it with `library.mjs set-path <dir>`. If the user has no library, keep the game's own GLBs and recolour them.
- `node <skill>/scripts/library.mjs index --out reskin/vN/catalog.json`
- `node <skill>/scripts/library.mjs fetch-base`: the public base character with 81 animations, the animation source.

## Step 2: Themes and skins

Read [references/us-art-direction.md](references/us-art-direction.md) and [references/concept-prompts.md](references/concept-prompts.md).

1. Write three theme briefs that fit the title and core loop: theme, palette family (a different one each, at least one theme from the US theme bank), target audience (from `intake.md`; default men 18-34 mid-core), surface patterns. Follow `intake.md`: a theme the user gave is one of the three; with reference images, all three are variations of them (palette family taken from the references, so the "different family" and "theme bank" rules give way).
2. For each role in scope and each direction, pick the library skin on the same rig whose silhouette fits (`catalog.json`: materials, meshes, thumbnail). Directions may share a skin. Rig not the library's: keep the game's GLB. Rigged animals and pets: try the library's `pet` category.
3. Render each picked skin in the review layout (Step 4): `render-glb.mjs <skin.glb> --layout review --aspect 3:2 --out reskin/vN/concepts/render-<role>-<skin>.png`, and `glb-edit.mjs inspect` it to group its parts by material (one material = one colour; see concept-prompts.md).

## Step 3: Key art (gate 1)

For each direction edit the clean shot in the game's orientation (key-art prompt in concept-prompts.md; clean shot first, skin renders after, reference images from `refs/` last). Size equals the clean shot's ratio: `1024x1536` portrait, `1536x1024` landscape. The key art fixes the theme and palette for both characters and environment; nothing is built from it directly.

Use the image tool recorded in `intake.md`. For the CLI helper, pass `--provider codex` or `--provider openai` explicitly to select the authorized provider. If the selected tool is unavailable, report it and provide prompts unless the user authorizes another provider. Tell the user which tool you used.

Reject and regenerate any image whose objects moved, changed shape or were added. Check it against the ad-safety list. Save to `reskin/vN/concepts/` (Codex's own tool writes to `~/.codex/generated_images/<session>/`; copy from there). Show the three, numbered 1-3, each with the pitch from us-art-direction.md (theme, palette family, audience), and end with the gate 1 question. The user names one, switches the audience, asks for new ones, or mixes. Repeat until one is named, then go to Step 4.

## Step 4: Character concepts (gate 2)

Review layout for every character image the user sees, concept or real render: [assets/character-review-format.webp](assets/character-review-format.webp). A larger 3/4 view on the left, then front, side and back, on a plain light grey background, **no text or labels anywhere**. The format image is a layout guide only: never attach it to the image model (it would copy that character).

For each role in scope, from the chosen direction:
1. Base: `render-glb.mjs <skin.glb> --layout review --aspect 3:2 --out reskin/vN/concepts/base-<role>.png`.
2. Edit it with the character-colourway prompt in concept-prompts.md (`--size 1536x1024`), one colour per material group. Reject any result with text, a changed shape or a changed layout.
3. Save as `concepts/char-<role>.png` and keep its group-to-material table.

Show every role's sheet with its group list (part → colour), and end with the gate 2 question. Changes: edit the sheet and show it again. No environment image is made in this step.

## Step 5: Animations

Only after gate 2 opened.

List the clip names the game requests (asset map and code around the animation pack) and keep those names. Map each role's motion to the best of the 81 library clips; keep the game's own clip when nothing fits better. Missing motion: author a keyed clip (`anim-pack.mjs --clip`). Build the pack with `anim-pack.mjs build ... --target <skin> --strip-meshes` only if the game does not use the pack's meshes (check in QA).

## Step 6: Characters, match the colourway (gate 3)

Write a checklist per character from its sheet: the colour of each part (hair, skin, top, trim, bottom, shoes, hat…) mapped to its material, and its finish (matte or glossy). Then loop:

1. Write or update `characters/<role>.spec.json` (`materials` only by default) and run `glb-edit.mjs apply`. Take each hex from the approved prompt's group list, not by sampling the image: image models drift colours, and lighting shifts what a pixel reads.
2. `render-glb.mjs <out.glb> --anim <pack> --layout review --ref concepts/char-<role>.png --out characters/review-<role>.png`: the concept on top, the real model below, same layout.
3. Score the checklist. All items pass: done. Otherwise fix and repeat, at most 6 rounds; log what still differs and why in the report.

Two parts sharing one material cannot get two colours: pick the colour of the larger part and log it. Check the game constraints in [references/game-formats.md](references/game-formats.md): some games bake characters to vertex colours, so only base colours count.

NPC variety: one skin per role, recoloured per instance by material name with a runtime rule (`ReskinKit.tint`, in `hooks/characters.js`), including varied skin tones. Games that bake characters on load cannot be tinted from a hook; give those roles their own recoloured GLB within the size budget.

Then build a characters-only preview so the user sees them in the game:
1. Set up the build as in Step 9.1, but write `reskin/vN/reskin-characters.json` with only the runtime, `hooks/characters.js` and the character swaps, and `"output": "preview-characters.html"` (inside `reskin/vN/`, not the playable file).
2. `node reskin/vN/build.cjs reskin/vN/reskin-characters.json`
3. `node <skill>/scripts/qa.mjs reskin/vN/preview-characters.html --label preview-characters --clean --out reskin/vN/qa-characters --seconds 8`

Show each `characters/review-<role>.png` and the clean in-game shot from `qa-characters/`, list any checklist item that still differs, and end with the gate 3 question. Change requests: back to step 1 of the loop, rebuild the preview, show again; no round limit here. Once gate 3 opens the characters are locked: Step 7 onwards never edits their GLBs, specs or tint rules. Characters-only scope: go to Step 9.

## Step 7: Environment concept (gate 4)

Only after gate 3 opened (or, environment-only scope, after Step 3).

Base images: the clean shots of the characters-only preview, `qa-characters/preview-characters-portrait-clean.png` and `-landscape-clean.png` (environment-only scope: the original clean shots in `qa-source/`). They show the locked characters in the old environment.

Edit the shot in the game's orientation with the environment prompt in concept-prompts.md: the whole environment (ground, walls, props, sky) takes the new theme from the chosen key art, and the characters stay exactly as in the base image. Then the other shot the same way. Reject any result where a character changed colour, shape or position, or where objects moved. Save as `concepts/env-<orientation>.png` and run `palette.mjs` on it for the swatch.

Show the image(s) with the swatch and end with the gate 4 question. After new references (see "New reference images"), make three such concepts, numbered, and ask which one first.

## Step 8: Environment build

Only after gate 4 opened. Read [references/environment-pipeline.md](references/environment-pipeline.md).

1. `palette.mjs <environment concept> --k 8` (and `--region` for ground/sky) → palette per zone; keep the family's roles (ground, walls, trim, sky/fog, gameplay accent).
2. Probe the inventory colours you plan to change: `qa.mjs <Game.html> --label source --probe "#hex1,#hex2,..." --out reskin/vN/probe`. Each `probe-<n>-<hex>.png` paints one colour magenta: it shows which surface the colour is, and the printed percentage says whether changing it reaches the screen. A colour with materials but ~0% visible is either off-screen in this view (check the screenshots from later in play; probing only sees the start view) or drawn some other way (vertex colours, baked textures, a game layer). Off-screen is fine to rule on; for one that is on screen but does not change, do not write a colour rule: use the game's own hook (Skyforge `SF.*`, see game-formats.md) or list it in the report as unchanged.
3. Write grey pixel texture painters for the theme's surfaces and tint them with the palette.
4. Write `hooks/environment.js` with `ReskinKit` rules keyed on the probed colours (material colour, name, mesh name): colours and textures. Never key a rule on a colour or material the locked characters use. Sky, fog and light colour are optional: change them only where the game makes it easy (a plain `scene.background` colour or fog in an `onScene` hook, or the game's own sky hook such as Skyforge's `SF.makeSky`); otherwise leave them and note it in the report.
5. GLB-pack games: also recolour prop GLBs with `glb-edit.mjs apply` (`materials`) and swap them.

Never move gameplay objects, colliders or hit boxes, and add no geometry unless the user asked for decoration.

## Step 9: Build and QA

1. Copy `<skill>/scripts/build-reskin.cjs` to `reskin/vN/build.cjs` and `<skill>/assets/reskin-runtime.js` to `reskin/vN/runtime/` (already done if Step 6 built the preview). Write `reskin/vN/reskin.json` (format in the build script header): runtime first (`"before": "first-script"`), `hooks/characters.js` and `hooks/environment.js`, swaps by payload SHA-256 from the asset map: the locked character GLBs unchanged, plus prop GLBs.
2. `node reskin/vN/build.cjs`. It fails if code changed or a swap missed.
3. `node <skill>/scripts/qa.mjs reskin_vN_<Game>.html --original <Game.html> --concept <environment concept, or key art for characters-only scope> --out reskin/vN/qa --seconds 10`
4. Look at every screenshot, compare sheet and `visible-change.png` (magenta = pixels that differ from the original). "visible change from original" warns (WARN, not FAIL) below 15% of the 3D view: rules or swaps may report success but change little on screen. On a warning, look at `visible-change.png`, probe the colours again and fix what should have changed; if the game really allows only a few surfaces to change, say so with the percentage in the report. Budgets are measured on a fixed pre-input view, so they compare like for like.
5. Fix and rebuild until all checks pass and the game reads like the concept: the player stands out from the ground, gameplay objects carry the gameplay accent, and the characters still look as they did at gate 3 (an environment rule that changed them is a bug: narrow the rule). A failed budget: drop textures from minor surfaces, trim clips.

## Step 10: Report

Write `reskin/vN/report.md` from [references/report-template.md](references/report-template.md): intake answers, direction, palette family and audience, chosen skins and clips, checklist results with remaining differences, environment changes, ad-safety checklist, build and QA numbers, and anything left to the user (e.g. title text baked into PNGs). Reply in Vietnamese with the playable file path, the compare images and the report path. Changes after this go into `reskin_v(N+1)`.
