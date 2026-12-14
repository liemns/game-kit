# Send Me Flying case study

Source: Send Me Flying repository commits `47d3936` and `8558f64`, with the December 13, 2026 session records `memory_bank/2026-12-13-1141-foundation-tiktok-perf-opt.md` and `memory_bank/2026-12-13-2202-antigravity-performance-audit.md`. The second record includes the December 14 repack.

The first Antigravity pass added host/frame scheduling work and adaptive 3D rendering. The user still saw Android lag and a blurry world, so the follow-up audited the pending changes against the Phaser port and the device evidence. High and Low could collapse to the same small FBO because graphics presets did not control the bridge; an Android screenshot showed a 270×585 world rendered into a 1080×2340 backing canvas. One apparent regression also involved a stale assembled bundle. The follow-up connected preset bounds to the live bridge and checked payload-to-assembly hashes.

Further device traces showed different bottlenecks in different builds. The follow-up indexed collision candidates, cached inventory-derived values, reduced rig updates, made phase timing more granular, and optimized the shared Phaser/Three texture handoff. Later work batched contact shadows, rejected off-screen course/cloud instances, reused a frame frustum, avoided unchanged leaderboard uploads, and cached static HUD plates and dynamic glyphs. It restored the original bundled font and startup art/progress after the user reported those gaps.

Examples of verified evidence from the follow-up:

- The collision index matched full scans over 10,416 simulated steps, including moving obstacles and callbacks.
- The HUD atlas reduced 20 measured WebGL draws per frame in a frozen Edge/SwiftShader A/B/A test. The course culling comparison went from 142 to 124 draws and 128,728 to 91,352 triangles at one fixed hub camera, with matching pixels.
- Local packaging verified generated payload and assembled bundle hashes. The owner supplied Android telemetry for intermediate builds. Native FPS for the final packaged revision was not retested in the session record.
- Official submission preflight was blocked by the missing real revisit reward server adapter. The verified recovery artifact was DevTools-only.

Use the measured comparisons as examples of the procedure. Keep preset bounds, budgets, gameplay choices and platform integrations specific to the game being optimized.
