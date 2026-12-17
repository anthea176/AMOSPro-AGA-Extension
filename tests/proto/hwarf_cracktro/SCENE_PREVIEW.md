# HWARF — single-playfield animated scene V2

**Runtime only; one AGA screen; no dual playfield or M21. No library change.** V2 is unqualified pending WinUAE visual and performance retest.

## Profile result — Runtime, 2026-12-17

The four phases completed, 200 swaps, RESULT 1, CLEAN_ERR 0, zero memory deltas. Journal SHA256 `a876362e7fc529a83d18be5b41bcd9ee288efadcd03035cdac484997d83d1981`. Machine settings are not emitted in the log; associated user reference is 68020 14 MHz, PAL/JIT off, not independently attested.

| Phase | Frames | Total ticks | Approx. FPS at 50 Hz | Projection | Fill | CBlock capture | Scroll | Safe/ready | Swap |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Base | 50 | 51 | 49.0 | 0 | 0 | 0 | 0 | 1 | 50 |
| Scroll | 50 | 152 | 16.4 | 0 | 0 | 0 | 103 | 45 | 4 |
| Cube | 50 | 402 | 6.2 | 1 | 344 | 9 | 0 | 22 | 26 |
| Full | 50 | 521 | 4.8 | 1 | 345 | 6 | 128 | 25 | 14 |

Cube and Full made 2974 fill calls each for 25 poses. The fill section includes AMOS edge walking and native calls; it is not a measurement of Blitter DMA alone. Projection is not the bottleneck. The full phase spends about 66% in fill and 25% in AGAPIC region drawing. Native filled polygon (or line mode + area fill) should be a separate explicitly authorized extension project. No library change and no pre-rendered cube.

### Existing alpha.28 scroller experiment

[HWARF_SCROLL_BOB.asc](HWARF_SCROLL_BOB.asc), SHA256 `9e48119458d290d533c9e24f5082df19082533080fe40e2f6b7a34f3706048db`. Same three private ABKs, banks 20/25/26/28/29/30 free. Initializes 7 opaque 320×8 AGBO Bobs from the original atlas once, then selects the cache. Max two clipped `Aga Bob Blit` calls per frame; no AGAPIC decode in Bob timing loop. No new asset or library. Host tile-index model checked all 1685 offsets.

Before timing, compares the AGAPIC capture payloads from Region and Bob paths for 8 offsets including tile boundaries and wrap edge; mismatches stop at ERR 56 (strict byte comparison may reject a noncanonical encoding even if pixels match). Then 200 presented frames with Region and 200 with Bobs through identical offsets including wrap. Output `SYS:HWARF_SCROLL_BOB_R.TXT`, expected CHECKS 8, PHASES 2, TOTAL 400, RESULT 1, CLEAN_ERR 0. No click until completion. Static preflight PASS only, actual Runtime/blitter clipping/performance pending.

---

## V2 Runtime result — 2026-12-17

**Performance FAIL on user-reported 68020 14 MHz.** Log: 39 presented frames / 426 Timer ticks (~4.58 FPS if 50 Hz PAL), 20 cube updates, 1917 fill rectangles, 3270 rows, 20 captures/19 cache draws, 26 retries, clean close and zero memory deltas. First three projected vertex sets match the host model exactly. This verifies projection for those poses, not the shape or performance of the rasterizer. User reports 68030 50 MHz without JIT improves speed only somewhat; compiled result also reported somewhat better but not acceptable, no corresponding measured Compiler log. No qualification in Compiler is planned for this example.

### Isolate before changing the implementation

[HWARF_PROFILE.asc](HWARF_PROFILE.asc), SHA256 `ff041cc3d969767657967231712589b8360529bb36ce17b40558e59e31804088` — same alpha.28 and same three private ABKs, bank 27 free. One run initializes both pages then automatically measures 50 frames each of BASE (Safe acquisition + swap), SCROLL (current AGAPIC region), CUBE (current real-time projection, rectangle fill and CBlock reuse), FULL (both). No additional assets, no Compiler, no DPF. Do not click until return; a click aborts with ERR 60. Log `SYS:HWARF_PROFILE_R.TXT`. Timer intervals are coarse elapsed PAL ticks, including any waits within the measured operations; odd-frame cache draw is counted in READY, capture in CAPTURE. Compare total phase timings on 68020 14 MHz and optionally 68030 50 MHz JIT OFF. Strict ASC preflight PASS, actual Runtime pending.

Next architecture to evaluate: a native filled convex-polygon path (few calls from AMOS, no interpreted per-row loop), plus a pre-staged planar scroll source / native region blit if the profiler identifies AGAPIC CPU drawing as another bottleneck. This would require explicitly authorized separate extension work, not an alpha.28 replacement here. Target 50 presented frames/s and 25 or more computed cube poses/s on PAL 14 MHz; targets only, not measured. No prerecorded cube offered as a real-time solution.

---

## V1 evidence (2026-12-17)

The user supplied a Runtime log and screenshot: PRG_STATE 1, 602 presented/swapped frames, 1214 Timer ticks, 301 cube updates, 49112 Draw calls, 13 safe retries, result 1, clean errors 0 and zero Chip/Fast delta. About 24.8 frames/s if Timer is 50 Hz (PAL). The rendered cube is visibly malformed and animation was reported slow; **V1 visual/performance FAIL** despite the successful functional return. Logo and scroll are visible. V1 source is frozen in commit fa2062513a0afbab9e1f57f6eacb658d649bfc5f. The reason for the malformed geometry is not established by the V1 trace.

## V2 changes

- [Current ASC](HWARF_SCENE_PREVIEW.asc), SHA256 `90b9ea845cc9e7433efa01845b4030122649d5b2978c3aebc227698dd1468efd`.
- Retains real-time projected vertices; explicit intermediate arithmetic and first three sets of projected coordinates logged. First pose (angle 0,0) expected nearest face approximately (122,98)..(198,174).
- Convex face bands use two active edge slopes, incremental fixed-point x, coalesced equal scanlines, `Aga Blit Fill` rectangles instead of `Aga Draw` per span.
- An opaque 128x132 CBlock at (96,76) is captured after rendering on even frames; odd frames reuse it via Blitter method 2. Bank **27 must also be free**. Every frame still draws the scroller and presents the prepared page; no extra unconditional Wait Vbl after successful Swap, existing Safe/Swap retry waits remain.
- Strict static preflight PASS. Independent 360-pose host model used the same integer geometry, with no gaps inside any occupied horizontal row, 98.6 fill rectangles per recomputed pose on average (49.3 per displayed frame), max 215. This is a geometric/model count, not measured speed or native pixels.
- Same three private ABKs as V1 (no new assets). Use alpha.28, Runtime, Merge ASCII. New journal: `SYS:HWARF_SCENE_V2_R.TXT`. `SPANS` now counts Blitter Fill rectangle calls; ROWS counts processed scanlines. Check RESULT 1, ERR 0, CLEAN_ERR 0, CACHE CAPTURES + CACHE DRAWS = FRAMES, and visually inspect the cube. Compare Timer/frames on the same machine settings. Actual performance and geometry still require WinUAE confirmation.

---

## V1 historical protocol

**Author decision, 2026-12-17: this entire example project uses a single playfield. No dual playfield or M21 dependency. Runtime only, no Compiler requirement.** This does not change library qualification or the separate M21 project.

**Historical V1 preparation protocol; visual/performance FAIL as recorded above.** No native changes. The preview is a software composition, not the original hardware scene and not a performance result.

## Run

- Use [HWARF_SCENE_PREVIEW.asc](HWARF_SCENE_PREVIEW.asc), SHA256 `4e7e7c2bb600545e11754fb2ed1ef9ccff6484977c13bb026b95e959e0317f5`.
- Retain the already installed AMOSPro AGA 0.15.0-alpha.28, SHA256 `393aed699fdb802e1994b68b6e2b929a9b50619cc3f4d4965393813c75cd3fb9`. No new library.
- Put these three **private** resources beside the ASC (active AMOS working dir). No original or derived artwork or text is distributed on GitHub.

| File | Bank | Format | Size |
| --- | ---: | --- | ---: |
| HWARF_LOGO4.ABK | 20 | AGAPIC v1, 224 × 71 × 4 | 8186 |
| HWARF_COMPOSITE.ABK | 25 | AGAPAL DATA v1, 16 colours | 812 |
| HWARF_SCROLL4.ABK | 26 | AGAPIC v1, 2005 × 8 × 4 | 4504 |

Banks 20, 25, 26 must be free. SYS: must be writable. Merge ASCII into an empty AMOS program and run Runtime. The scene animates until a mouse click or 1800 presented frames, whichever occurs first. Log: `SYS:HWARF_SCENE_R.TXT`. Archive previous logs if required.

## Scene

- Single AGA PAL 320 × 256, 16 indexed colours. Double buffered.
- Logo at original position (53,4), drawn once into each of the two physical pages. Cube area is cleared and redrawn below it, so no dependence on foreground transparency or DPF.
- Generic, newly implemented fixed-point 3D cube: perspective projection with two rotating axes and visible-face culling. Filled by horizontal indexed Draw spans. Center (160,136), provisional size chosen to prevent overlap with logo. Projection updates every other presented frame; both pages render the corresponding projected cube. This is not a port of the original AMCAF fill implementation.
- Scroll text: private atlas generated from the supplied source text and font, 5-pixel glyphs. Palette index 12 background, 13 foreground; preserved source logo/cube RGB values. A duplicated 320-pixel prefix provides seamless wrap; period 1685 pixels. The 320 × 16 strip occupies y=224..239; text y=228..235. Position is an approximation to the original separate hardware viewport.
- Only a single region draw for the text per frame. Offset advances by one pixel per successful presentation. Scanline filling may be expensive under Runtime on an A1200; no 50 FPS claim. No music, palette cycling or timed fades yet. These will be added to the single-playfield scene after rendering acceptance.

## Host checks

- Strict ASC preflight PASS. This is not an AMOS parser/Runtime test.
- Independent integer geometry model tested all 360 distinct angle-pair states: 1–3 visible faces, projected y range 82..190 within isolated cube area, positive span count, max 215 spans/frame. This checks geometry, not native timing/painting.
- Scroll AGAPIC serialized and decoded back exactly; all cells are mapped from the private original font and pen indices 12/13; wrap prefix duplicated. Source palette RGB12 expanded exactly to RGB24. DATA envelope length bit 31 is set.
- Historical V1 instructions: capture/log the logo, rotating solid cube, scrolling text and clean return. Report observed fluency on fast and cycle-exact configurations separately.

Expected: RESULT 1 ERR 0 CLEAN_ERR 0, FRAMES=SWAPS, LOGO DRAWS 2, CUBE UPDATES approximately half of presented frames, SPANS >0. If allowed to run full 1800 frames, SCROLL WRAPS 1. SAFE RETRIES and memory deltas are diagnostics. TICKS is the AMOS Timer reading for animation duration, not a measured native CPU cost or a claimed FPS.

No dual playfield, M21, AMCAF, Turbo or Compiler dependency in this prototype. The original source, module, rendered scroll text and palettes stay private.
