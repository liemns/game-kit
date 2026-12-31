---
name: ui-reskin
description: Reskin scoped UI in an existing VGAMES game from Artist references, maintain its design system, verify source and runtime behavior, and prepare real game UI for Artist approval in the UI Preview Gallery. Use when the user asks to reskin or restyle game UI (HUD, popups, buttons, icons, frames, panels, fonts), apply Artist reference images or a UI design system to a game, build or update the UI Preview Gallery, or mentions ui-reskin.
---

Read ../../core/contract.md once per session. Each invocation run python "<plugin-root>/tools/gamekit.py" preflight --project "<game-root>" --skill ui-reskin --phase <phase> --guide --brief. Add --task <id> for tasks. Stop dependent edits on BLOCKED or RELOAD_REQUIRED. Root is two levels up.

Follow [workflow.md](workflow.md) including both concept gates and all eight steps. Only Artist Approve in Gallery grants durable approval. Preserve gameplay, purchases, saves, analytics, navigation and callbacks. Map states and tokens first. Separate mockup from runtime evidence. Report gaps.

Combine phases with repeated --phase. Use start for 1–3, design for 4, assets for 5, layout/buttons/tabs for 6, feedback for revisions, qa for 7 and delivery for 8. Use full if uncertain. Read only listed context. Reuse visible guidance via --seen <guideKey>. For --master/--component family previews or tools/context_ui.py geometry summaries, read ../../core/context-ui.md. Never replace QA inputs. Check input, states, text overflow, hit areas and engine behavior. Always run applicable QA. Return concise results, checks and blockers.
