# HWARF intro — alpha.30 V1 (2026-12-21)

Private integration candidate, not qualified: [HWARF_INTRO_A30.asc](HWARF_INTRO_A30.asc).

One AGA 320x256x16 indexed-colour single playfield, double buffered. Reuses all three existing private scene banks from HWARF_SCENE_PREVIEW_V1_PRIVATE; no asset regeneration, library change, M21, AMCAF, Forbid/Permit or native API change.

## Test

1. Keep active alpha.30 (SHA256 `6f303b9c4d5d69f62b272a969d40b5a4cc9de8ae2574703b52d16f4d0829cac6`). LAST_GOOD alpha.28 stays untouched.
2. Place the new ASC and the three private files in the active AMOS working directory: HWARF_LOGO4.ABK (8186 bytes), HWARF_COMPOSITE.ABK (812 bytes), HWARF_SCROLL4.ABK (4504 bytes). Banks 20, 25, 26, 27 must be free; SYS: writable.
3. Merge ASCII in an empty AMOS program and run Runtime; then compile that same source and launch in the same working directory.
4. Use PAL A1200 68020 14 MHz cycle-exact, no JIT, same memory configuration. No mouse click required. The scene automatically finishes after 720 successful swaps (360 distinct poses). Ideal duration 14.4 s, real duration to measure.
5. Return SYS:HWARF_A30_RUNTIME.TXT and SYS:HWARF_A30_COMPILED.TXT plus visual observations. Interpreter has a separate log SYS:HWARF_A30_INTERPRETED.TXT.

Expected functional counts: RESULT 1, ERR 0, CLEAN_ERR 0, FRAMES 720, CUBE UPDATES 360, QUADS 828, LOGO DRAWS 2, CACHE CAPTURES 360, CACHE DRAWS 360, scroll offset 720 (no full atlas wrap in this short run). FPS_X100 and POSES_X100 assume PAL 50 Hz Timer; they measure the full loop, not a pure primitive benchmark. Goal: 5000 / 2500, not a measured result. Repeat on the same profile when comparing.

## Render loop

- Logo and strip background drawn once per physical page.
- Four rotations with opposite-vertex symmetry, eight perspective projections; next pose computed on the odd/copy frame.
- One clear and 1–3 native Quad calls on even frames, then capture to the reusable Chip CBlock. Odd frames copy the same pose to the other page.
- One AGAPIC Region per frame, one successful Swap per frame; bounded fast readiness retry then VBL waits. No file writes in the animation.
- No per-row rasterization, no prerecorded cube, no new command.

Host strict preflight passes. Integer model verifies 360 poses, all 2880 projected vertex coordinates identical to P1, all within the clear rectangle, 828 visible quads. Existing Gate A replays Quad through standalone MC68020 emulation; this is not an AMOS Runtime or Compiler run or real DMA timing. No claimed FPS until logs.

Scope limit: initial integrated comparison intentionally retains the slow Region route (historical alpha.28 scroll-only test ~16.4 FPS); evaluate the existing opaque Bob cache next, after this measurement. No palette transitions or music in V1. This is a simplified independently implemented scene using existing private resources, not the original source or a pixel-identical recreation.
