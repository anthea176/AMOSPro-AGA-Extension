# HWARF cracktro — OCS to AGA port

**Status: independent workstream. CT01 host PASS with DATA envelope corrected; CT02 Runtime pixel oracle and direct palette PASS; single-playfield animated preview prepared. Not yet a distributable example.**

A classic 1990-style Amiga intro written in AMOS Professional by Aghnar in December 2026, generously provided as a real-world reference for the AMOSPro AGA Extension. The goal is a visually faithful single-playfield AGA port first, followed by an enhanced AGA edition.

## 2026-12-20 — integration on alpha.30

Author decision: single playfield retained; **Runtime and AMOS Compiler performance tests now required**, superseding earlier Runtime-only restrictions. No new native commands before measuring the integrated scene. Alpha.30 CPU baseline, P3 hybrid closed. Target PAL 68020 14 MHz no JIT: 50 presentations/s and 25 real-time cube poses/s. Cube-only combined benchmark 29.70 FPS; not a full-scene result. Integrate native quad drawing, compare region scrolling with the existing Bob-cache experiment, retain logo on both pages, then add original palette fades and AMCAF MOD playback using private assets. Measure each phase and cleanup in both modes. Potential future generic APIs only if measured need: batched 3D projection, regional scrolling, grouped polygons, nonblocking RGB24 fades. No M21 dependency. No private assets published.

## 2026-12-21 — first alpha.30 integrated candidate

[Simple private test source](../../tests/proto/hwarf_cracktro/HWARF_INTRO_A30.asc) · [Run instructions](../../tests/proto/hwarf_cracktro/INTRO_A30.md). Reuses the three private V1 scene banks; native Quad calls replace interpreted spans, four rotations exploit opposite symmetry, next pose computed on copy frame, 720 swaps with no click or per-frame logging. Runtime and Compiler performance pending; Region scroll kept as comparison baseline, Bob cache then fades/audio follow. Active Lib, LAST_GOOD and M21 unchanged.

## Original intro performance techniques — integration checklist (2026-12-20)

Based on the private Aghnar source review; do not publish the original ASC or assets. Preserve the single-playfield alpha.30 baseline.

- Original Execall offsets -132 and -138 correspond to Exec Forbid()/Permit(): task scheduling suppression, not interrupt disabling. Do not enable by default in AGA. Audit Intuition, Safe/Disp message delivery, Timer and audio dependencies first; any isolated experiment must balance Forbid/Permit on all exits and avoid blocking calls in the forbidden section.
- Evaluate Bob Update Off and Autoback 0 only where compatible with AMOS/AGA ownership and restore state on exit.
- Study the original 1024-entry Qsin/Qcos tables and opposite-vertex symmetry to reduce real-time projection arithmetic; compare geometry against the reference before timing.
- Spread projection/clear and quad rendering across two VBL periods where feasible; target 25 cube poses/s and 50 scroll presentations/s. Single-playfield composition still requires safe page ownership; original hardware Screen Offset and two-plane cube are not directly transferable to the four-plane scene.
- Retain AMCAF MOD playback and lightweight input where compatible. Compare Region and Bob-cache scrolling before requesting a new native API.
- Measure Runtime and Compiler on the same PAL 68020 14 MHz no-JIT profile; record swaps, poses, scroll steps, elapsed ticks, retries and cleanup. Compare standard compiled mode against compatible optimizations individually. No measured gain claimed yet.

Implementation order: native Quad integration, optimized projection, two-VBL scheduling, scrolling, then fades/audio. Forbid remains a separate optional safety-gated experiment. No library change or new native command authorized by this checklist.

## Credits and thanks

- **Aghnar (Sylvain)** — original AMOS code, demo design, graphical font and source material for the logo. A special thank you for taking the time to prepare this practical reference and for his feedback on the AGA extension.
- **Alex** — original ProTracker music, *A Sense of Chaos*. Many thanks for the soundtrack!
- **Claude** — AI-assisted logo generation, as credited by Aghnar in the original source.
- **Hwarf** — AMOSPro AGA Extension and planned AGA adaptation.

The original source incorporates code from Aghnar's *Back to the Pixelated World* intro.

The original ASC/AMOS files, icon bank and music are **not distributed in this repository at this stage**. No license for those contributions is asserted here. Publication of the original assets or derived versions will be agreed with their respective authors first.

## OCS reference

| Component | Original configuration |
| --- | --- |
| Display | PAL Lowres 320 × 256, dual playfield |
| Foreground | 3 bitplanes (8 colours), static logo |
| Background | 2 bitplanes (4 colours), double-buffered flat-shaded 3D cube |
| Text scroll | Separate 672 × 16, 1-bitplane screen, 320 × 16 visible window |
| Animation | Cube 25 FPS, text scroll 50 FPS (author's target for a compiled stock A500) |
| Audio | ProTracker module via AMCAF |

The reference maintains its 3D mathematics, face selection and alternating update schedule. The AGA port should change rendering and resource access, not rewrite the animation unnecessarily.

## Resource conversion (CT01)

The original `icons.abk` is an AMOS icon bank (`AmIc`, 7,384 bytes, 60 slots). Offline inspection found:

- Logo: icon 60, **224 × 71**, 3 planes.
- Font: 45 populated one-plane 16 × 8 slots, with active glyph pixels fitting within a 5-pixel-wide cell.
- The alphabet mapping includes 50 entries; empty slots and the spacing glyph must retain their intended meaning.
- Original RGB12 palette: 32 entries. Actual demo colours and fades are set by the source, so the bank palette alone is not the final visual reference.

Plan a reusable offline AMOS icon-bank converter rather than a demo-specific hard-coded extractor. Preserve original IDs, indices, geometry and masks/opaque semantics; validate headers, empty slots, lengths and pixel round-trips. Proposed outputs: AGAPIC or AGBO for the logo, FICON8 or a suitable BankFont representation for the glyphs, AGAPAL for the palette. The logo's source depth must match the eventual target playfield format. The 5-pixel glyph advance and opaque background behaviour must be preserved; padded 16 × 16 icons must not overwrite neighbouring glyphs. Do not invent a new bank format if an existing one meets the contract. The original module needs no format conversion.

### CT01 — host conversion implemented (2026-12-17)

The generic [AmIc converter](../../tools/amos_icon_convert.py) and [synthetic regression tests](../../tools/test_amos_icon_convert.py) reuse the repository's existing AGAPIC v1 codec. They run on the host without an Amiga, extra dependency, or change to the library. Format references: [AMOS file formats](https://alvyn.sourceforge.net/amos_file_formats.html) and [Deark AmIc decoder](https://github.com/jsummers/deark/blob/master/modules/abk.c) (plane-major layout). The supported input is a standalone classic AmIc file with 1–5 planes, 32 RGB12 entries and optional empty slots; AmSp, AmBs, malformed and unsupported banks are rejected.

Run from repository root with a private copy of the original bank and an existing private output directory (use fresh output names; no overwrite):

```sh
python tools/amos_icon_convert.py /private/icons.abk inspect
python tools/amos_icon_convert.py /private/icons.abk image 60 /private/HWARF_LOGO4.ABK --bank 20 --depth 4
python tools/amos_icon_convert.py /private/icons.abk atlas 1 50 5 8 /private/HWARF_FONT1.ABK --bank 21 --allow-empty
python tools/amos_icon_convert.py /private/icons.abk palette /private/HWARF_PALETTE.ABK --bank 22
python tools/test_amos_icon_convert.py -v
```

| Private output | Bank | Format | Size |
| --- | ---: | --- | ---: |
| HWARF_LOGO4.ABK | 20 | AGAPIC v1, 224 × 71 × 4 planes, opaque | 8186 bytes |
| HWARF_FONT1.ABK | 21 | AGAPIC v1, 250 × 8 × 1 plane, opaque | 315 bytes |
| HWARF_PALETTE.ABK | 22 | AGAPAL v1, one 32-colour RGB24 slot | 812 bytes |

A 3-plane logo can instead be generated with `--depth 3`. Output depth must match the eventual rendering destination. Logo pen zero is stored as opaque; hardware DPF pen-zero transparency is a separate display property. Explicit mask creation is available with `--transparent INDEX` for image export, not the opaque font atlas.

The atlas retains IDs 1–50 in order. For glyph ID i, source rectangle = ((i−1)×5, 0, 5, 8). Missing slots remain blank, and nonzero pixels outside a selected cell are rejected. This is intentionally AGAPIC rather than FICON8: the existing 16×16 FICON8 draw would write beyond the 5-pixel glyph cell. Use the existing Aga Image Region API on a matching-depth destination; its native renderer and eventual DPF routing still require qualification. The palette is the original bank palette, not the demo's programmed fades; the actual fade colours will be ported separately.

**Host validation:** seven synthetic test methods PASS; original private bank converted locally with independent word-by-word comparison of all 15,904 logo pixels, 2,000 atlas pixels and 32 RGB24 entries. Serialized AGAPIC banks were parsed and decoded back to exact indices. No generated banks or original assets are committed. This evidence does not establish AMOS Load, Runtime, Compiler, M21 routing, visual or speed qualification; CT02 will cover rendering on the existing single-screen API.

## CT02 — resource rendering prototype (2026-12-17)

[CT02 test and instructions](../../tests/proto/hwarf_cracktro/README.md) · [ASC](../../tests/proto/hwarf_cracktro/HWARF_CT02.asc) · [capture pixel verifier](../../tools/verify_hwarf_ct02.py).

The prototype uses the three private CT01 banks and existing alpha.28 commands: 32-colour palette check, 4-plane logo and 1-plane atlas with 5-pixel glyphs and clipping. The ASC passes strict host preflight; the pixel oracle passes synthetic self-test. V2 Runtime completed the rendering path; all 35,840 captured pixels match the resources exactly. The old ABK envelope loaded as WORK (flags 0), so direct palette apply failed while an initialized DATA copy succeeded. The converter now emits the native DATA length marker for all three ABKs; the corrected banks passed direct palette apply in Runtime (RESULT 1). The V2 screenshot confirmed a palette discrepancy caused by using the raw icon-bank palette. V3 uses a separate private AGAPAL scene bank derived from the source's Fade and Colour instructions. Runtime/visual validation of V3 is pending. It is isolated under `tests/proto/` per the distribution policy and does not touch the M21/current campaign or library. No private assets are included.

## CT03 — single-playfield animated preview (2026-12-17)

[Scene preview ASC](../../tests/proto/hwarf_cracktro/HWARF_SCENE_PREVIEW.asc) · [Runtime instructions](../../tests/proto/hwarf_cracktro/SCENE_PREVIEW.md). Author explicitly requests **no dual playfield for this entire cracktro project**.

The preview combines the existing 4-plane logo with an independent filled 3D cube and the original scrolling text on **one 320 × 256, 16-colour screen**. The private scene assets remap palette indices into a shared palette; the scroll text is a prepared 4-plane strip and advances one pixel per presented frame. Cube faces are filled with indexed horizontal line spans rather than AMCAF contour fill; its angle updates every other frame. Strict preflight and independent 360-state geometry simulation passed; actual Runtime, visual quality and performance pending. No new library. No private art, text or palette files are committed.

## Parallel porting roadmap

| Milestone | Work | Acceptance criterion |
| --- | --- | --- |
| CT01 | Resource converter and format selection — **host PASS** | Pixel-exact logo and glyphs; ID and palette mapping verified |
| CT02 | Logo and glyph drawing on the existing AGA API — **Runtime pixel and direct palette PASS; V3 scene colour replay pending** | Correct positions, pen indices, clipping and 5-pixel glyph advance in isolated checks |
| CT03 | Single-playfield composition — **animated preview prepared** | One 16-colour screen with static logo, solid rotating cube and scroll strip, no DPF or M21 dependency |
| CT04 | Cube rendering and optimization | Validate software face fill, then optimize span rendering / native contour fill if useful on a single screen; no DPF dependency |
| CT05 | Composited horizontal scroll strip | 320 × 16 strip within the single framebuffer, smooth one-pixel step and seamless wrap; measure actual presentation rate |
| CT06 | Faithful AGA port | Same scene, animation, text and palette transitions; measure Runtime FPS on the A1200 target against the original 25/50 FPS compiled OCS reference (Runtime and Compiler) |
| CT07 | AGA-enhanced edition | optional higher-depth single-playfield artwork, RGB24 palette/fades; pursue a smoother cube without compromising scroll |
| CT08 | Qualification and distributable example | Runtime and visual/pixel tests, WinUAE cycle-exact A1200; physical hardware if available; repeatable cleanup and performance notes (Runtime and Compiler required) |

## API mapping and outstanding dependencies

| Original AMOS / AMCAF | AGA route |
| --- | --- |
| `Paste Icon` | `Aga Bank Image Draw` / AGBO for the logo; glyph path to be tested |
| `Dual Playfield`, `Double Buffer`, `Screen Swap` | Single-screen composition, `Aga Double Buffer` and `Aga Swap`; DPF deliberately omitted |
| `Blitter Clear` | Clear isolated cube rectangle using existing AGA fill/clear; selective-plane behavior not required for this composition |
| `Turbo Draw` | Use indexed `Aga Draw` for software scanline spans initially; may later optimize with native fill-mode line drawing |
| `Blitter Fill` | Software convex face scanline fill; native contour fill optional future optimization |
| `Screen Display`, `Screen Offset` | Draw a moving source region into the fixed single-screen strip |
| `Fade`, `Colour` | RGB24 palette operations, shared palette, with non-blocking timing where needed |
| `Pt Play` | Preserve AMCAF music playback initially |

## Development boundaries

**Author decision (2026-12-17): single playfield only, Runtime and Compiler for this example project (updated 2026-12-20); dual playfield is excluded.** This does not alter library qualification gates or the M21 workstream.

This is a **parallel example project**, not the M21 implementation or the active qualification campaign. Work on resource conversion and single-screen rendering is independent. M21 is not a dependency, and no DPF integration is planned for this cracktro. The active library and LAST_GOOD stay protected. No experimental native source or diagnostic ASC belongs in the public examples area; use the repository's existing prototype/test workflow for those. Add only distributable, appropriately authorised and qualified demo files here.

Baseline at creation (2026-12-17): internal `0.15.0-alpha.28` LAST_GOOD; M21 is still being qualified. No private assets or capture files are included; Runtime results are summarised and the generic CT02 prototype is linked above.

## Remerciements

Un grand merci à **Aghnar (Sylvain)** pour ce superbe cas concret, pour le code AMOS et le temps consacré à nous aider à faire évoluer l'extension. Merci également à **Alex** pour la musique ! Cette intro est un excellent point de départ pour retrouver l'esprit des cracktros Amiga de 1990 tout en exploitant les possibilités de l'AGA.
