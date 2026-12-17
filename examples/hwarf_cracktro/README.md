# HWARF cracktro — OCS to AGA port

**Status: planned example / independent workstream. Not yet runnable.**

A classic 1990-style Amiga intro written in AMOS Professional by Aghnar in December 2026, generously provided as a real-world reference for the AMOSPro AGA Extension. The goal is a faithful AGA port first, followed by an enhanced AGA edition.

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

## Parallel porting roadmap

| Milestone | Work | Acceptance criterion |
| --- | --- | --- |
| CT01 | Resource converter and format selection | Pixel-exact logo and glyphs; ID and palette mapping verified |
| CT02 | Logo and glyph drawing on the existing AGA API | Correct positions, pen indices, clipping and 5-pixel glyph advance in isolated checks |
| CT03 | Connect to the qualified M21 dual-playfield API | Hardware DPF with foreground/background priority, transparent pen 0, independent palettes and background swaps; 4+4 target, reference 3+2 if supported |
| CT04 | Cube primitives | Plane-selective clear, fill-mode-compatible Blitter line drawing and contour fill; verify against the original face masks, not just rectangular fills |
| CT05 | Independent horizontal scroll strip | 320 × 16 window over a larger backing surface, smooth one-pixel step and seamless wrap at 50 Hz; no visible left-edge artefact |
| CT06 | Faithful AGA port | Same scene, animation, text and palette transitions; compiled 25 FPS cube and 50 FPS scroll on the A1200 target (measure, do not assume) |
| CT07 | AGA-enhanced edition | 4+4 plane artwork, RGB24 palette/fades; pursue a 50 FPS cube without compromising scroll |
| CT08 | Qualification and distributable example | Interpreter and actual AMOS Compiler tests, WinUAE cycle-exact A1200, then physical hardware; repeatable cleanup and performance notes |

## API mapping and outstanding dependencies

| Original AMOS / AMCAF | AGA route |
| --- | --- |
| `Paste Icon` | `Aga Bank Image Draw` / AGBO for the logo; glyph path to be tested |
| `Dual Playfield`, `Double Buffer`, `Screen Swap` | M21, explicit playfield selection and independent swap contract; not yet available as a qualified DPF API |
| `Blitter Clear` | Plane-selective clear; existing AGA rectangle clear is not equivalent |
| `Turbo Draw` | Blitter line / fill-mode edge drawing with plane masks; existing indexed line draw is not equivalent |
| `Blitter Fill` | Contour fill on individual bitplanes; existing `Aga Blit Fill` fills rectangles only |
| `Screen Display`, `Screen Offset` | Independent visible strip and hardware scroll or a verified equivalent |
| `Fade`, `Colour` | RGB24 palette operations, including DPF-local palette routing and non-blocking timing where needed |
| `Pt Play` | Preserve AMCAF music playback initially |

## Development boundaries

This is a **parallel example project**, not the M21 implementation or the active qualification campaign. Work on resource conversion and single-screen rendering can proceed independently; DPF integration waits for M21's qualified API. The active library and LAST_GOOD stay protected. No experimental native source or diagnostic ASC belongs in the public examples area; use the repository's existing prototype/test workflow for those. Add only distributable, appropriately authorised and qualified demo files here.

Baseline at creation (2026-12-17): internal `0.15.0-alpha.28` LAST_GOOD; M21 is still being qualified. No AGA demo code, assets, runtime or compiled test results are included yet.

## Remerciements

Un grand merci à **Aghnar (Sylvain)** pour ce superbe cas concret, pour le code AMOS et le temps consacré à nous aider à faire évoluer l'extension. Merci également à **Alex** pour la musique ! Cette intro est un excellent point de départ pour retrouver l'esprit des cracktros Amiga de 1990 tout en exploitant les possibilités de l'AGA.
