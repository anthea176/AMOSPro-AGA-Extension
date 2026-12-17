# HWARF — single-playfield animated scene V1

**Author decision, 2026-12-17: this entire example project uses a single playfield. No dual playfield or M21 dependency. Runtime only, no Compiler requirement.** This does not change library qualification or the separate M21 project.

**Prepared / host preflight PASS. Actual WinUAE Runtime + visual acceptance pending.** No native changes. The preview is a software composition, not the original hardware scene and not a performance result.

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
- Actual Runtime pending. Capture/log the logo, rotating solid cube, scrolling text and clean return. Report observed fluency on fast and cycle-exact configurations separately.

Expected: RESULT 1 ERR 0 CLEAN_ERR 0, FRAMES=SWAPS, LOGO DRAWS 2, CUBE UPDATES approximately half of presented frames, SPANS >0. If allowed to run full 1800 frames, SCROLL WRAPS 1. SAFE RETRIES and memory deltas are diagnostics. TICKS is the AMOS Timer reading for animation duration, not a measured native CPU cost or a claimed FPS.

No dual playfield, M21, AMCAF, Turbo or Compiler dependency in this prototype. The original source, module, rendered scroll text and palettes stay private.
