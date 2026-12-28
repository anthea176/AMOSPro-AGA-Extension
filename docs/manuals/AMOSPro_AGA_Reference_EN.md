---
title: "AMOSPro AGA Extension — 126-command reference manual — version 0.15"
subtitle: "AMOS Professional reference • 0.15.0-alpha.38SCROLL50R2 • active candidate • 68020+"
author: "AMOSPro-AGA-Extension — API reference"
date: "28 December 2026"
lang: en-GB
colorlinks: true
linkcolor: NavyBlue
urlcolor: NavyBlue
toc-title: "Contents"
---

> **Document revision :** 2026-12-28 • **Library :** `0.15.0-alpha.38SCROLL50R2` • **API :** `126` commands / `127` signatures / `283` AP20 entries • **Minimum CPU :** `MC68020 / 68EC020` • **Chipset :** `AGA`.
> **Library SHA256 :**  
> `7997d863911f71294eed797669f59d94b9bf54008233539ed0147bf286d3b49e`  
> **Qualified source revision:** [9cb4b42a9373](https://github.com/anthea176/AMOSPro-AGA-Extension/commit/9cb4b42a9373c33d625773a30dc213a5c79bbdb8) (`main`).

This manual documents the **API actually exposed by active library 0.15.0-alpha.38SCROLL50R2**. It adds no proposed commands. It is not a replacement for the AMOS Professional manual: `Aga` calls manage a private Intuition screen and are not aliases of native AMOS instructions.

## How to use this manual
Every entry specifies the **exact token name**, **AMOS form** (function or statement), **parameters**, **behaviour and limits**, **an isolated call** and **preconditions**. Individual snippets assume the screen, banks and resources are ready. Only the full appendix listings are complete programs.
Listings use **AMOS Professional** syntax, not generic BASIC: block `If … End If` has no `Then`, and procedures return via `End Proc[...]`. Import `.asc` using `Project → Merge ASCII` into a blank program.

### Validation scope

The active library described here is **0.15.0-alpha.38SCROLL50R2**, 244,920 bytes. Auditing its actual bytes gives **126 commands, 127 signatures and 283 AP20 entries**, including two final empty entries reserved for the Compiler. Aga Sprite has two signatures. **LAST_GOOD remains alpha.28**; R2 active with author approval; no public release. The 18 Sprite commands (101–118) are experimental and excluded from the 0.14.1 package; Copper RGB (119), Line/Quad (120–121) and Dual Playfield (122–123) also belong to the 0.15 test series. Historical evidence below applies to the stated versions.

| Qualification | Result and scope |
|---|---|
| CPU/source alpha.26 | 118/120 signatures (117/119 names) with targeted A/S evidence; 2 historical diagnostics considered separately. 13,630 counted cases/cycles PASS. AMOS/OS/DMA services modelled, not exhaustive qualification. |
| WinUAE alpha.26 | Runtime B and actual Compiler C: PASS, visual confirmation, 64 Bobs + two simple sprites + RGB24, 320×256 and 352×288 at 256 colours; six Swaps, stable Chip/Fast at measurement points. |
| CPU/source alpha.27 | Targeted CI 8/8 PASS: End/font cleanup fix, sixteen modelled cleanup cycles, four coexistence cycles with 64 Bobs, screen/Sprite/mixed regressions and 2,504 Copper cases. Strict preflight PASS. |
| WinUAE alpha.27 | Functional B with End exception; C and visual PASS. 1/4/8-plane modes, Batch 513, 64 Bobs, two Bank Swap operations with re-registration, expected refusals and five successful explicit Close operations. End alone: FAIL in Runtime (screen remains open), PASS in Compiler. READY_FOR_END does not prove return. |
| CPU/source alpha.28 | 2,612 targeted checks PASS: 856 AGPC, 1,632 variable Playfield, 124 historical Playfield regressions. Modelled OS/AMOS/DMA, not native execution. |
| WinUAE alpha.28 V2 | Runtime B and actual Compiler C: functional PASS. Each: 3 caches staged in Chip, 55 Playfield settings, 76 pixel-exact captures, 78 Cache Blit successes and 16 expected refusals, 20 Swaps, 11/11 Close, Chip/Fast Δ0, RESULT 1 ERR 0 CLEAN_ERR 0. Two Sprite sequences executed; no independent detailed visual report. |
| Alpha.30–.32 | Line/Quad: historical functional B/C, 4- and 8-plane profiles. [Line / Quad](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/b710eedc774d2de7d6acad1c6e957e4bc3f7649c/docs/P3A_QUAD_HYBRID_ALPHA31.md) |
| Alpha.34–.35 | Mixed Depth B/C PASS, 18 probes, six closes; author-confirmed Compiler fix without error messages on Quad (targeted C). [Mixed Depth](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/b710eedc774d2de7d6acad1c6e957e4bc3f7649c/docs/MIXED_DEPTH_ALPHA34_BC_2026-12-22.md) · [AP20 alpha.35](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/b710eedc774d2de7d6acad1c6e957e4bc3f7649c/docs/QUAD_COMPILER_AP20_ALPHA35.md) |
| Alpha.36R3 | A CI, functional B/C PASS; 16 colour pairs at 320×200, 16+16 at 320×256 and 640×256; 704 swaps, 19 Close returns including single PF. Fast −1040 bytes in one case, cause not established. [M21 R3](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/b710eedc774d2de7d6acad1c6e957e4bc3f7649c/docs/M21_ALPHA36_R3_2026-12-27.md) |
| DPF2G | Local A and CI 4/4 PASS; partial HWARF B/C author-reported PASS, no reported corruption, 700 iterations per mode, ERR 0 / RESULT 1. PAL: static 49.83/s, scroll 49.75/s, quad+scroll 18.69/s Runtime and 24.45/s Compiler. Full V8-DPF qualification separate from benchmark. [DPF2G](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/b710eedc774d2de7d6acad1c6e957e4bc3f7649c/docs/HWARF_DUAL_PLAYFIELD_REPRISE_2026-12-27.md) |
| HWARF V9 R2 | A/CI and Compiler C PASS, visual no corruption. Scroll 49.96 FPS, cube 23.07 FPS. R2 B and D untested. [Evidence](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/main/docs/HWARF_DPF_V9_SCROLL50_R2_2026-12-28.md) |
| Physical hardware | Gate D, strict interpreter Prg State 0, 68020 performance and general endurance are not qualified by this evidence. |

[API matrix alpha.26](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/d364b5347074601fc27ddaa016fbaad2f6c65826/docs/G015_ALPHA26_API_MATRIX_2026-12-14.md) · [G0–G6 source coverage](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/d364b5347074601fc27ddaa016fbaad2f6c65826/docs/G015_ALPHA26_SOURCE_COVERAGE_AND_BC_PLAN_2026-12-14.md) · [G5/G6 B/C alpha.26](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/d364b5347074601fc27ddaa016fbaad2f6c65826/docs/M19_G5G6_ALPHA26_NATIVE_BC_2026-12-14.md) · [CI alpha.27](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49403443493) · [Preflight alpha.27](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49405794074) · [G0–G6 alpha.27](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/d364b5347074601fc27ddaa016fbaad2f6c65826/tests/current/README.md).

**Internal LAST_GOOD since 15 Dec 2026.** The file `dist/AMOSPro_AGA_LAST_GOOD.Lib` remains alpha.28 (203,680 bytes, SHA256 `393aed699fdb802e1994b68b6e2b929a9b50619cc3f4d4965393813c75cd3fb9`), distinct from the active candidate. Promotion authorized after both V2 PASS results, without rebuilding the binary. The first V1 Runtime test failed; V2 corrected AGPC Chip staging and logging without changing the library. V2 Chip/Fast deltas are zero at measurement points after explicit closures, not an endurance proof. The alpha.27 Runtime End caveat still applies: call **Aga Screen Close, then Amos To Front, then End**. Alpha.27 Fast delta −17,024 bytes before End remains a historical observation, not a demonstrated leak. Internal promotion is not a public release or exhaustive certification. [Promotion report, B/C logs and limitations](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/ab9c8a0569587ae864a8d3c04a7677651c862b7c/docs/G015_ALPHA28_LAST_GOOD_PROMOTION_2026-12-15.md) · [Both corrections](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/ab9c8a0569587ae864a8d3c04a7677651c862b7c/docs/G015_RESIDUAL_AGPC_PLAYFIELD_2026-12-15.md) · [V2 protocol](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/ab9c8a0569587ae864a8d3c04a7677651c862b7c/tests/current/README.md).

## Installation and runtime environment
1. Use an **AGA A1200/A4000** or WinUAE configured for AGA and a **68020/68EC020 or later**. AMOS Professional must already be installed. Check free Chip RAM.
2. Install the sole `dist/AMOSPro_AGA.Lib` into `APSystem` as `AMOSPro_AGA.Lib`; back up the prior version, then register it in a free AMOS extension slot (**14** was used by historical tests, only if free). Keep the slot stable across upgrades; save configuration and restart AMOS.
3. Confirm the installed version, `About Loaded Extensions` and SHA256. Do not install `LAST_GOOD` as a second extension or change the slot casually: already-tokenised AMOS programs depend on it.
4. **C2P only:** install AmigaOS `c2p.library` separately in `LIBS:`; it is **not** an AMOS extension. Standalone `Aga Iff To Chunky` does not require it. AMCAF-format BankFonts are supported without necessarily installing the entire AMCAF extension.
[Full installation guide](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/7ea7234c7723d9d5afa317659b47c812628c1fa8/INSTALL.md).

## Execution model and common traps
| Topic | Rule |
|---|---|
| **Private screen** | `Aga Screen Open` owns one Intuition AGA screen; it is not native `Screen Open`. Close before changing modes. |
| **Buffer state** | Draw to a Safe back buffer; return `0` may require bounded VBL retries before `Aga Swap`. Never present a partial frame. |
| **Synchronization** | `Aga Swap` is a **status function**, not native `Screen Swap`. `Aga Wait Vbl` is a **statement**. |
| **Rectangles** | Blit, Hotspot and Capture use width/height; `Aga Box` and `Get AGA Bob` use inclusive corners. |
| **Colours** | Pen 0 need not be black or transparent. `Aga Copper Move` takes a register and RGB4; `Aga Copper RGB` takes an index 0..255 and RGB24. Do not mix the two in one list. |
| **AMOS banks** | Check existence using `Length(n)` before `Start(n)`; never assume banks 10, 24, 27 or 28 are available. |
| **Compiler** | Runtime PASS does not prove Compiler. Use the same ASC and identify the loaded binary in both runs. |
| **Hardware sprites** | AGSP, 6 classic channels + 1 conditional, channel 0 OS-reserved. Test `Aga Sprite` =1, not nonzero. See Sprite chapter. |

## Bank-format quick reference
| Format | Contents and notes |
|---|---|
| `AGAPAL v1` | RGB24 palettes: 16-byte header plus 776 bytes per slot; zero-based slot indices. |
| `AGAPIC v1/v2` | Packed images; v1 has no embedded palette; v2 may include RGB24 + ModeID. API compatibility differs. |
| `AGBO v1` | DATA image bank for software Bobs, selected by `Aga Bob Bank`; image and transparency mask differ. |
| `AGSP v1` | AGASPRT DATA bank, hardware images, 2/4 planes, RGB24 palette and hotspot per image; incompatible with AGBO/OCS. |
| `FICON8` | 16×16×8-plane icons in an AMOS bank (Fast/Chip as appropriate), IDs starting at 1. |
| `FICHIP8` | Icon cache physically staged in Chip RAM for the Blitter. |
| `AGPC v1/v2` | One planar 16×16×8 cache, independent mask, 360-byte payload (380-byte ABK); AGPCACHE name, genuine Chip RAM. Destination 1..8 planes if all indices fit; v2 ModeID checked. |
| `AGACBLK` | Temporary planar background capture in Chip RAM, with saved restore coordinates. |
| `C2P chunky` | DATA/WORK of 8-bit indices: at least W×H bytes, based on actual geometry. C2P: at most 2,097,152 pixels; 320×256 = 81,920 bytes as an example. |

## Common conventions — numbers, positions and budgets

| Concept | Convention |
|---|---|
| Bank number | DATA/WORK 5..65535 for APIs documenting that domain; check installed AMOS capabilities and free banks. Example banks are not reserved. |
| Address / offset | `Start(B)` = address, `Length(B)` = byte length; check B before Start. ByteOffset = byte position from Start(B), zero-based, not an image ID. |
| Image ID | AGBO/AGSP 1..4096; FICON/FICHIP 1..Count. AGAPIC and CBlock: one image/block per bank. |
| Active object | Bob 1..64; logical Sprite 1..64, but 6+1 simple or 3 attached + 1 conditional simple simultaneously. Distinct ID namespaces. |
| Palette slot | AGAPAL 0..N-1 (N<=256); AGAPIC v2 index 0. |
| Coordinates | X/Y and W/H: rectangle; Get AGA Bob/Sprite and Box: inclusive corners. Bounds depend on family. |
| Size / memory | Maxima cannot be combined arbitrarily: area, stride, actual length, cache budgets, mode and physical memory remain constraints. |

Do not modify, load or erase a bank while a routine holds a reference. Fast source if permitted by format/consumer; DMA resources genuinely Chip. The range 5..65535 is not a promise of the total allocatable banks. For AGBO, additionally obey the 256 prepared-bank ceiling.

## Index of all 126 commands

Original reference numbers 001–119 and anchors retained; thematic reading order; new entries 120–126.

### 1. AGA screens, buffers and synchronization
[Open chapter](#ch-01) · 12 commands

[001 Aga Detect](#cmd-001) · [002 Aga Screen Open](#cmd-002)
[003 Aga Screen Close](#cmd-003) · [004 Aga Double Buffer](#cmd-004)
[005 Aga Swap](#cmd-005) · [021 Aga Wait Vbl](#cmd-021)
[093 Aga Back Fill](#cmd-093)
[122 Aga Dual Playfield Open](#cmd-122) · [123 Aga Playfield Select](#cmd-123)

[124 Aga Scroll Start](#cmd-124) · [125 Aga Scroll Position](#cmd-125) · [126 Aga Scroll Stop](#cmd-126)

### 2. IFF/ILBM images and AGAPIC banks
[Open chapter](#ch-02) · 8 commands

[006 Aga Pic Info](#cmd-006) · [007 Aga Iff Load](#cmd-007)
[046 Aga Bank Image Draw](#cmd-046) · [047 Aga Image Region](#cmd-047)
[058 Aga Bank Image Info](#cmd-058) · [059 Aga Bank Image Capture](#cmd-059)
[098 Aga Image Draw](#cmd-098) · [099 Aga Image Capture](#cmd-099)

### 3. RGB24 palettes, banks and transitions
[Open chapter](#ch-03) · 15 commands

[008 Aga Palette Load](#cmd-008) · [009 Aga Palette Set](#cmd-009)
[010 Aga Palette Get](#cmd-010) · [011 Aga Palette Save](#cmd-011)
[012 Aga Bank Palette Init](#cmd-012) · [013 Aga Bank Palette Capture](#cmd-013)
[014 Aga Bank Palette Apply](#cmd-014) · [015 Aga Bank Palette Fade](#cmd-015)
[016 Aga Fade To Black](#cmd-016) · [017 Aga Fade To White](#cmd-017)
[018 Aga Palette Cycle](#cmd-018) · [094 Aga Palette Bank Init](#cmd-094)
[095 Aga Palette Bank Capture](#cmd-095) · [096 Aga Palette Bank Apply](#cmd-096)
[097 Aga Fade To Bank](#cmd-097)

### 4. 2D drawing and Blitter
[Open chapter](#ch-04) · 9 commands

[022 Aga Blit Copy](#cmd-022) · [023 Aga Blit Fill](#cmd-023)
[024 Aga Blit Clear](#cmd-024) · [041 Aga Plot](#cmd-041)
[042 Aga Draw](#cmd-042) · [043 Aga Box](#cmd-043)
[044 Aga Circle](#cmd-044)
[120 Aga Blit Line](#cmd-120) · [121 Aga Blit Quad](#cmd-121)

### 5. Copper and raster effects
[Open chapter](#ch-05) · 7 commands

[025 Aga Copper Clear](#cmd-025) · [026 Aga Copper Wait](#cmd-026)
[119 Aga Copper RGB](#cmd-119)
[027 Aga Copper Move](#cmd-027) · [028 Aga Copper End](#cmd-028)
[029 Aga Copper On](#cmd-029) · [030 Aga Copper Off](#cmd-030)

### 6. Keyboard, mouse, hotspots and geometric collisions
[Open chapter](#ch-06) · 10 commands

[019 Aga Key](#cmd-019) · [020 Aga Wait Key](#cmd-020)
[031 Aga Mouse X](#cmd-031) · [032 Aga Mouse Y](#cmd-032)
[033 Aga Mouse Buttons](#cmd-033) · [034 Aga Mouse Pressed](#cmd-034)
[035 Aga Mouse Released](#cmd-035) · [036 Aga Hotspot Hit](#cmd-036)
[037 Aga Rect Overlap](#cmd-037) · [045 Aga Mouse Cursor](#cmd-045)

### 7. Text and fonts
[Open chapter](#ch-07) · 4 commands

[038 Aga Text](#cmd-038) · [039 Aga Font Select](#cmd-039)
[040 Aga Bank Font Select](#cmd-040) · [100 Aga Font Bank Select](#cmd-100)

### 8. Fast Icons, FICON/FICHIP and AGPC caches
[Open chapter](#ch-08) · 8 commands

[048 Aga F Icon](#cmd-048) · [049 Aga F Blit](#cmd-049)
[050 Aga F Icon Bank Create](#cmd-050) · [051 Aga F Icon Bank Put](#cmd-051)
[052 Aga F Chip Bank Create](#cmd-052) · [053 Aga F Chip Stage](#cmd-053)
[054 Aga F Icon Capture](#cmd-054) · [061 Aga Cache Blit](#cmd-061)

### 9. CBlocks and background restoration
[Open chapter](#ch-09) · 3 commands

[055 Aga C Block Capture](#cmd-055) · [056 Aga C Block Draw](#cmd-056)
[057 Aga C Block Restore](#cmd-057)

### 10. AGA software Bobs and Batch drawing
[Open chapter](#ch-10) · 23 commands

[062 Aga Bob Bank](#cmd-062) · [063 Aga Bob Bank Free](#cmd-063)
[064 Get AGA Bob](#cmd-064) · [065 Make AGA Bob Mask](#cmd-065)
[066 No AGA Bob Mask](#cmd-066) · [067 Aga Bob Blit](#cmd-067)
[068 Aga Bob](#cmd-068) · [069 Aga Bob Off](#cmd-069)
[070 Aga Bob Draw](#cmd-070) · [071 Aga Bob Clear](#cmd-071)
[072 Aga Bob Update](#cmd-072) · [073 Aga Bob Priority](#cmd-073)
[074 Aga Limit Bob](#cmd-074) · [075 Aga Del Bob](#cmd-075)
[076 Aga Ins Bob](#cmd-076) · [077 Aga Bob Col](#cmd-077)
[078 Aga Bob Flip](#cmd-078) · [079 Aga Bob Planes](#cmd-079)
[080 Aga Bob Auto Update](#cmd-080) · [081 Aga X Bob](#cmd-081)
[082 Aga Y Bob](#cmd-082) · [083 Aga I Bob](#cmd-083)
[060 Aga Bob Batch](#cmd-060)

### 11. AGA hardware sprites
[Open chapter](#ch-11) · 18 commands

[101 Aga Sprite Bank](#cmd-101) · [102 Get AGA Sprite](#cmd-102)
[103 Aga Sprite](#cmd-103) · [104 Aga Sprite Playfield](#cmd-104)
[105 Aga X Sprite](#cmd-105) · [106 Aga Y Sprite](#cmd-106)
[107 Aga I Sprite](#cmd-107) · [108 Aga Sprite Layer](#cmd-108)
[109 Aga Sprite Hotspot](#cmd-109) · [110 Aga Del Sprite](#cmd-110)
[111 Aga Ins Sprite](#cmd-111) · [112 Aga Sprite Palette](#cmd-112)
[113 Aga Sprite Flip](#cmd-113) · [114 Aga Limit Sprite](#cmd-114)
[115 Aga Sprite Col](#cmd-115) · [116 Aga Sprite Bob Col](#cmd-116)
[117 Aga Sprite Off](#cmd-117) · [118 Aga Sprite Bank Free](#cmd-118)

### 12. Chunky-to-planar (C2P) and chunky operations
[Open chapter](#ch-12) · 6 commands

[084 Aga Iff To Chunky](#cmd-084) · [085 Aga C2P Open](#cmd-085)
[086 Aga C2P Blit](#cmd-086) · [087 Aga C2P Zoom](#cmd-087)
[088 Aga C2P Convert](#cmd-088) · [089 Aga C2P Close](#cmd-089)

### 13. Diagnostics and visual checks
[Open chapter](#ch-13) · 3 commands

[090 Aga Probe](#cmd-090) · [091 Aga Demo](#cmd-091)
[092 Aga Screen Pattern](#cmd-092)

# Reference by major themes

## 1. AGA screens, buffers and synchronization {#ch-01}

### Capabilities and limits

| Area | Capability / limit of API 0.15 |
|---|---|
| Screens / pages | One private Intuition screen; two pages with double buffering. |
| Dimensions | Screen Open guard: 1..32767 px per axis; actual ModeID, dimensions and memory validated by the OS. Not a guarantee of a 32767×32767 mode. |
| Depth | 1..8 indexed planes; argument 2/4/8/16/32/64/128/256 colours. HAM/EHB/dual playfield outside this contract. |
| Memory | DMA pages in Chip; estimated minimum per page 2×ceil(W/16)×H×Depth bytes, excluding extra OS stride and auxiliary allocations. |
| Synchronization | Only Swap=1 confirms success; obey Safe/Disp and CLEAN/READY/DIRTY. VBL alone does not establish a Safe page. |
| Compatibility | AGA, 68020/68EC020 minimum; OS V39 minimum for the AGA contract. Some families impose tighter geometry. |

**Usage guidance —** Open, check, enable DB if needed, prepare the full frame and check returns, then Swap. Do not present a partial frame after a drawing failure.

**Sources for limits :** [M19_UNIT142_LEGACY_OPEN_HEAD_MC68020.s](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/7ea7234c7723d9d5afa317659b47c812628c1fa8/src/native/m19_p2d/M19_UNIT142_LEGACY_OPEN_HEAD_MC68020.s) · [FUTURE_LIMITS_OS_COMPATIBILITY.md](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/7ea7234c7723d9d5afa317659b47c812628c1fa8/docs/FUTURE_LIMITS_OS_COMPATIBILITY.md)

**Dual Playfield (DPF2G candidate) —** See entries 122–123. Routed calls in an open DPF context are limited:

| Family | Commands |
|---|---|
| Screen | Aga Playfield Select, Aga Double Buffer, Aga Swap, Aga Wait Vbl, Aga Screen Close |
| Primitives | Aga Blit Fill, Aga Blit Clear, Aga Blit Line, Aga Blit Quad |
| Palette | Aga Palette Set/Get (local pens, PF1 base 0 / PF2 base 16) |
| Images | Aga Bank Image Draw, Aga Image Region |
| One-shot Bob | Aga Bob Bank, Get AGA Bob, Make AGA Bob Mask, Aga Bob Blit |

Other historical routes refused in DPF, notably IFF, AGAPIC capture, pointer Aga Image Draw, bank palettes/fades, Blit Copy, text, Copper, sprites, persistent Bobs and C2P. Read AGAPIC metadata before Open. Prepare PF2 before first Swap; then fixed PF2, PF1-only publication. No atomic two-PF Swap or independent scroll command. Palettes editable via Set; invalid Get = −1. Safe/Disp and Copper verification take precedence over VBL; do not force an uncertain close. DPF2G conservatively copies changed PF1 areas with full-copy fallback. [M21 API](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/b710eedc774d2de7d6acad1c6e957e4bc3f7649c/docs/M21_ALPHA36_INTEGRATION_2026-12-26.md) · [DPF2G](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/b710eedc774d2de7d6acad1c6e957e4bc3f7649c/docs/HWARF_DUAL_PLAYFIELD_REPRISE_2026-12-27.md) · [HWARF_DPF2G_TEST.asc](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/b710eedc774d2de7d6acad1c6e957e4bc3f7649c/tests/proto/hwarf_dpf2g/HWARF_DPF2G_TEST.asc).

**Command entries (9)**

### 001. Aga Detect {#cmd-001}

**AMOS form :** Numeric function (assign result)

```amos
_AGA=Aga Detect
```

**Purpose and behaviour —** Detects an AGA chipset. A nonzero result means available; do not assume true is always 1.

**Return / effect —** nonzero = AGA detected; 0 = absent.

**Sample call :**
```amos
_AGA=Aga Detect
```

### 002. Aga Screen Open {#cmd-002}

**AMOS form :** Numeric function (assign result)

```amos
_OK=Aga Screen Open(largeur,hauteur,nbCouleurs,modeID)
```

**Purpose and behaviour —** Opens the extension's private Intuition screen, separate from native AMOS screens. The colour argument is a number of entries (2–256, powers of two), not bitplanes. Requires an AmigaOS ModeID; returns 1/0.

**Parameters :**
- `largeur` — screen width in pixels.
- `hauteur` — screen height in pixels.
- `nbCouleurs` — number of indexed colours, not bitplanes.
- `modeID` — AmigaOS display ModeID (`$00021000` = PAL LowRes).

**Return / effect —** Numeric function. For status commands, `1` indicates success and `0` a failed/rejected call; use the description for data getters and special cases.

**Important note —** Dimensions in pixels

**Sample call :**
```amos
_OK=Aga Screen Open(320,256,256,$00021000)
```
*Isolated fragment: create the required screen/bank and check status before continuing.*
[Public contract and further details](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/ab9c8a0569587ae864a8d3c04a7677651c862b7c/README.md).

### 003. Aga Screen Close {#cmd-003}

**AMOS form :** Statement (no assignment)

```amos
Aga Screen Close
```

**Purpose and behaviour —** Closes the private AGA screen after Safe/Disp acknowledgements; releases resources confirmed no longer in use, including selected fonts. Statement without a return value; not native AMOS Screen Close. Explicitly close on every exit path, before `End` and `Amos To Front`. Do not rely on End alone to restore the screen in Runtime.

**Return / effect —** Statement with no result; do not assign it to a variable.

**Sample call :**
```amos
Aga Screen Close
```

### 004. Aga Double Buffer {#cmd-004}

**DPF: enables PF1 double buffering and PF2 staging; no drawing before success.**

**AMOS form :** Numeric function (assign result)

```amos
_DB=Aga Double Buffer
```

**Purpose and behaviour —** Enables double buffering for the private screen; returns 1 on success, 0 on failure.

**Return / effect —** Numeric function. For status commands, `1` indicates success and `0` a failed/rejected call; use the description for data getters and special cases.

**Sample call :**
```amos
_DB=Aga Double Buffer
```
*Isolated fragment: create the required screen/bank and check status before continuing.*
[Public contract and further details](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/ab9c8a0569587ae864a8d3c04a7677651c862b7c/README.md).

### 005. Aga Swap {#cmd-005}

**DPF: one-time PF2 publication then PF1 only.**

**AMOS form :** Numeric function (assign result)

```amos
_SW=Aga Swap
```

**Purpose and behaviour —** Presents the prepared back buffer. Returns 1 on success, 0 when buffer state forbids presentation; an unvalidated DIRTY frame may be rejected.

**Return / effect —** Numeric function. For status commands, `1` indicates success and `0` a failed/rejected call; use the description for data getters and special cases.

**Sample call :**
```amos
_SW=Aga Swap
```
*Isolated fragment: create the required screen/bank and check status before continuing.*
[Public contract and further details](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/ab9c8a0569587ae864a8d3c04a7677651c862b7c/README.md).

### 021. Aga Wait Vbl {#cmd-021}

**AMOS form :** Statement (no assignment)

```amos
Aga Wait Vbl
```

**Purpose and behaviour —** Waits for one vertical blank using WaitTOF; does nothing if no AGA screen is open.

**Return / effect —** Statement with no result; do not assign it to a variable.

**Sample call :**
```amos
Aga Wait Vbl
```

### 093. Aga Back Fill {#cmd-093}

**AMOS form :** Statement (no assignment)

```amos
Aga Back Fill couleur
```

**Purpose and behaviour —** Fills the entire back buffer with a palette index (for example 255 in eight-plane mode). Statement without a return value.

**Parameters :**
- `couleur` — colour index written to the entire back buffer.

**Return / effect —** Statement with no result; do not assign it to a variable.

**Sample call :**
```amos
Aga Back Fill 0
```

### 122. Aga Dual Playfield Open {#cmd-122}

**Status: experimental — 0.15 test API.**

**AMOS form :** Numeric function (assign result)

```amos
_OK=Aga Dual Playfield Open(_W,_H,_COL1,_COL2,_MODEID)
```

**Purpose and behaviour —** Opens a private AGA Dual Playfield screen: PF1 behind, PF2 in front (pen 0 transparent). PF1 double-buffered, PF2 writable staging before first publication, immutable afterwards. No drawing before Double Buffer; PF1 initially selected.

**Parameters :**
- `_W,_H` — positive pixel dimensions, max 32767 per axis and OS/mode/DMA limits.
- `_COL1,_COL2` — 2/4/8/16 colours per PF; asymmetric modes use max(d1,d2) physical planes per PF, padding zeroed.
- `_MODEID` — OS-validated DPF mode, high word zero; $440 example PAL LowRes, $8440 HiRes. Alice/Lisa required.

**Return / effect —** 1 / 0.

**Sample call :**
```amos
_OK=Aga Dual Playfield Open(320,256,16,16,$440)
```
*Isolated fragment: check return and preconditions.*
[M21 API](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/b710eedc774d2de7d6acad1c6e957e4bc3f7649c/docs/M21_ALPHA36_INTEGRATION_2026-12-26.md) · [M21 R3](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/b710eedc774d2de7d6acad1c6e957e4bc3f7649c/docs/M21_ALPHA36_R3_2026-12-27.md) · [DPF2G](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/b710eedc774d2de7d6acad1c6e957e4bc3f7649c/docs/HWARF_DUAL_PLAYFIELD_REPRISE_2026-12-27.md).

### 123. Aga Playfield Select {#cmd-123}

**Status: experimental — 0.15 test API.**

**AMOS form :** Numeric function (assign result)

```amos
_OK=Aga Playfield Select(_PF)
```

**Purpose and behaviour —** Selects the PF for routed calls, without drawing or Swap. Selecting PF2 after publication is permitted for palette access; does not restore bitmap write rights.

**Parameters :**
- `_PF` — 1 or 2; other values refused.

**Return / effect —** 1 / 0.

**Sample call :**
```amos
_OK=Aga Playfield Select(2)
```
*Isolated fragment: check return and preconditions.*
[M21 API](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/b710eedc774d2de7d6acad1c6e957e4bc3f7649c/docs/M21_ALPHA36_INTEGRATION_2026-12-26.md) · [DPF2G](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/b710eedc774d2de7d6acad1c6e957e4bc3f7649c/docs/HWARF_DUAL_PLAYFIELD_REPRISE_2026-12-27.md).


### 124. Aga Scroll Start {#cmd-124}

**Status: experimental — 0.15 test API, HWARF Compiler C validated.**

**AMOS form:** Numeric function.

```amos
_OK=Aga Scroll Start(_BANK,_Y,_PERIOD)
```

Prepares an owned snapshot of opaque AGBO pages and reserves a PF1 band for the VBL server. Pages must share the screen width, height and logical depth; `_BANK` (5..65535), `_Y` (PF1 row), `_PERIOD` (positive pixel period covered by pages). Requires progressive DPF, active double buffer, PF2 already published, width multiple of 16. Band must fit PF1 with raster margin: Y ≥ 96 + floor(planar band bytes / 16). Snapshot ≤16 MiB. 1 success, 0 refusal. No concurrent drawing of this band.

[Contract and evidence](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/main/docs/HWARF_DPF_V9_SCROLL50_R2_2026-12-28.md).

### 125. Aga Scroll Position {#cmd-125}

**Status: experimental — 0.15 test API, HWARF Compiler C validated.**

**AMOS form:** Numeric function.

```amos
_POS=Aga Scroll Position
```

Returns last published offset modulo the period, 0 before first tick, -1 when inactive. No wait or extra publication.

[Contract and evidence](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/main/docs/HWARF_DPF_V9_SCROLL50_R2_2026-12-28.md).

### 126. Aga Scroll Stop {#cmd-126}

**Status: experimental — 0.15 test API, HWARF Compiler C validated.**

**AMOS form:** Numeric function.

```amos
_OK=Aga Scroll Stop
```

Disarms the server before freeing the snapshot and restores normal PF1 publication. Returns 1 with an existing context, also if already stopped, 0 without context. Close/End and failed Swap also disarm.

[Contract and evidence](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/main/docs/HWARF_DPF_V9_SCROLL50_R2_2026-12-28.md).

## 2. IFF/ILBM images and AGAPIC banks {#ch-02}

### Capabilities and limits

| Area | Capability / limit of API 0.15 |
|---|---|
| IFF | Compatible indexed FORM ILBM; BMHD/CMAP/BODY, RAW or ByteRun1 per decoder. Pic Info: fields 0..7. |
| AGAPIC v1/v2 | One image per DATA bank 5..65535. Loaded image axes 1..65535 px; capture/screen 1..32767. Area ≤4,194,304 pixels and payload ≤16 MiB; cumulative limits. |
| Planes / palette | 1..8 planes, drawing-compatible depth; v1 no palette, v2 full RGB24 and ModeID. Draw/Region do not apply the palette. |
| Positions | Draw/Region signed destination -32768..32767 with clipping. Region source fully contained; capture nonnegative X/Y and positive W/H entirely in Safe page, without clipping. |
| Mask | Mode 0 opaque, 1 independent mask; capture TransparentIndex=-1 opaque, or 0..2^Depth-1. |
| Info / versions | Bank Image Info: 1..5; 4/5 return 0 for v1; -1 error. Bank Image Capture version 1/2; Image Capture = v1. |

**Usage guidance —** Prefer Bank forms. Capture creates a free bank; pointer forms require a live bank and its length. Check mode, depth and dimensions before load/draw.

**Qualification —** G5-P2 integrated, axes and limits CPU-tested; alpha.20 transversal image B/C. The theoretical axes ceiling does not guarantee memory or native validation at those sizes.

**Sources for limits :** [M16_AGAPIC_FORMAT_DESIGN.md](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/7ea7234c7723d9d5afa317659b47c812628c1fa8/docs/M16_AGAPIC_FORMAT_DESIGN.md) · [AGAPIC_R84_V1_V2_CONTRACT_2026-11-14.md](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/7ea7234c7723d9d5afa317659b47c812628c1fa8/docs/AGAPIC_R84_V1_V2_CONTRACT_2026-11-14.md) · [G5_AGAPIC_GEOMETRY_2026-12-07.md](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/7ea7234c7723d9d5afa317659b47c812628c1fa8/docs/G5_AGAPIC_GEOMETRY_2026-12-07.md)

**Command entries (8)**

### 006. Aga Pic Info {#cmd-006}

**AMOS form :** Numeric function (assign result)

```amos
_V=Aga Pic Info(fichier$,champ)
```

**Purpose and behaviour —** Reads an IFF/ILBM metadata field by index 0–7; returns its value or -1 on error.

**Parameters :**
- `fichier$` — AmigaDOS file path, AMOS string.
- `champ` — field index: see metadata table.

**Return / effect —** requested field value; −1 on error.

**Sample call :**
```amos
_W=Aga Pic Info(_FILE$,0)
```
*Isolated fragment: create the required screen/bank and check status before continuing.*

### 007. Aga Iff Load {#cmd-007}

**AMOS form :** Numeric function (assign result)

```amos
_OK=Aga Iff Load(fichier$)
```

**Purpose and behaviour —** Loads pixels and palette from a compatible IFF/ILBM into the active AGA screen. Returns 1/0; first open a screen of matching dimensions and mode.

**Parameters :**
- `fichier$` — AmigaDOS file path, AMOS string.

**Return / effect —** Numeric function. For status commands, `1` indicates success and `0` a failed/rejected call; use the description for data getters and special cases.

**Sample call :**
```amos
_OK=Aga Iff Load(_FILE$)
```
*Isolated fragment: create the required screen/bank and check status before continuing.*
[Public contract and further details](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/ab9c8a0569587ae864a8d3c04a7677651c862b7c/README.md).

### 046. Aga Bank Image Draw {#cmd-046}

**DPF2G: AGAPIC source 1..4 planes ≤ PF logical depth; v2 accepts requested standard ModeID or exact verified DPF. DB/Safe required, PF2 refused after publication; independent mask, clipping, RLE validation.**

**AMOS form :** Numeric function (assign result)

```amos
_OK=Aga Bank Image Draw(Bank,X,Y,Mode)
```

**Purpose and behaviour —** Draws AGAPIC v1/v2 RLE from a live DATA bank by number; loaded axes 1..65535, area ≤4,194,304 pixels and payload ≤16 MiB, compatible 1..8 depth. Safe inactive destination, clipping. Mode 0 opaque, 1 independent mask; returns 1/0.

**Parameters :**
- `Bank` — live AMOS bank number unless pointer form is specified.
- `X` — pixel coordinate (source/destination per its name).
- `Y` — pixel coordinate (source/destination per its name).
- `Mode` — command-specific integer mode.

**Return / effect —** Numeric function. For status commands, `1` indicates success and `0` a failed/rejected call; use the description for data getters and special cases.

**Sample call :**
```amos
_OK=Aga Bank Image Draw(10,32,32,0)
```
*Isolated fragment: create the required screen/bank and check status before continuing.*
[Public contract and further details](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/ab9c8a0569587ae864a8d3c04a7677651c862b7c/README.md).

### 047. Aga Image Region {#cmd-047}

**DPF2G: AGAPIC source 1..4 planes ≤ PF logical depth; v2 accepts requested standard ModeID or exact verified DPF. DB/Safe required, PF2 refused after publication; independent mask, clipping, RLE validation.**

**AMOS form :** Numeric function (assign result)

```amos
_OK=Aga Image Region(Bank,SrcX,SrcY,Width,Height,X,Y,Mode)
```

**Purpose and behaviour —** Draws a fully included source rectangle of AGAPIC v1/v2 with the same axis/area/payload/depth limits as Bank Image Draw. Separate destination, four-edge clipping, mode 0 opaque/1 masked; returns 1/0.

**Parameters :**
- `Bank` — live AMOS bank number unless pointer form is specified.
- `SrcX` — pixel coordinate (source/destination per its name).
- `SrcY` — pixel coordinate (source/destination per its name).
- `Width` — positive pixel width.
- `Height` — positive pixel height.
- `X` — pixel coordinate (source/destination per its name).
- `Y` — pixel coordinate (source/destination per its name).
- `Mode` — command-specific integer mode.

**Return / effect —** Numeric function. For status commands, `1` indicates success and `0` a failed/rejected call; use the description for data getters and special cases.

**Sample call :**
```amos
_OK=Aga Image Region(10,0,0,16,16,64,32,0)
```
*Isolated fragment: create the required screen/bank and check status before continuing.*
[Public contract and further details](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/ab9c8a0569587ae864a8d3c04a7677651c862b7c/README.md).

### 058. Aga Bank Image Info {#cmd-058}

**AMOS form :** Numeric function (assign result)

```amos
_VALEUR=Aga Bank Image Info(Bank,Champ)
```

**Purpose and behaviour —** Reads metadata without changing bank or pixels. Fields 1 width, 2 height, 3 depth, 4 embedded colour count, 5 DisplayModeID; 4/5 return 0 for v1. Returns -1 on refusal.

**Parameters :**
- `Bank` — live AMOS bank number unless pointer form is specified.
- `Champ` — metadata field selector.

**Return / effect —** requested metadata field; see the AGAPIC field contract.

**Sample call :**
```amos
_W=Aga Bank Image Info(10,1)
```
*Isolated fragment: create the required screen/bank and check status before continuing.*
[Public contract and further details](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/ab9c8a0569587ae864a8d3c04a7677651c862b7c/README.md).

### 059. Aga Bank Image Capture {#cmd-059}

**AMOS form :** Numeric function (assign result)

```amos
_OK=Aga Bank Image Capture(Bank,X,Y,Width,Height,TransparentIndex,Version)
```

**Purpose and behaviour —** Captures a fully included Safe-page region into a free AGAPIC v1/v2 DATA bank. Capture axes 1..32767, area/payload budgets retained; v2 adds RGB24 and ModeID. Returns 1/0.

**Parameters :**
- `Bank` — live AMOS bank number unless pointer form is specified.
- `X` — pixel coordinate (source/destination per its name).
- `Y` — pixel coordinate (source/destination per its name).
- `Width` — positive pixel width.
- `Height` — positive pixel height.
- `TransparentIndex` — -1 opaque; otherwise pen 0..2^Depth-1 to create independent mask.
- `Version` — integer or address according to the description below.

**Return / effect —** Numeric function. For status commands, `1` indicates success and `0` a failed/rejected call; use the description for data getters and special cases.

**Sample call :**
```amos
_OK=Aga Bank Image Capture(10,0,0,32,32,0,2)
```
*Isolated fragment: create the required screen/bank and check status before continuing.*
[Public contract and further details](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/ab9c8a0569587ae864a8d3c04a7677651c862b7c/README.md).

### 098. Aga Image Draw {#cmd-098}

**AMOS form :** Numeric function (assign result)

```amos
_OK=Aga Image Draw(Start(_B),Length(_B),_X,_Y,_MODE)
```

**Purpose and behaviour —** Low-level pointer-and-length form for an AGAPIC v1/v2 RLE image in a live DATA bank. Draws into the back buffer; returns 1/0.

**Parameters :**
- `Start(_B)` — existing DATA bank address (`Start`), never requested from a missing bank.
- `Length(_B)` — byte length of the existing bank.
- `_X` — pixel coordinate (source/destination per its name).
- `_Y` — pixel coordinate (source/destination per its name).
- `_MODE` — command-specific mode.

**Return / effect —** Numeric function. For status commands, `1` indicates success and `0` a failed/rejected call; use the description for data getters and special cases.

**Sample call :**
```amos
_OK=Aga Image Draw(Start(10),Length(10),32,32,0)
```
*Isolated fragment: create the required screen/bank and check status before continuing.*
[Public contract and further details](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/ab9c8a0569587ae864a8d3c04a7677651c862b7c/README.md).

### 099. Aga Image Capture {#cmd-099}

**AMOS form :** Numeric function (assign result)

```amos
_OK=Aga Image Capture(Bank,X,Y,Width,Height,TransparentIndex)
```

**Purpose and behaviour —** Creates a free AGAPIC v1 bank by capturing a wholly contained Safe back-buffer rectangle. Axes 1..32767, area/payload budgets retained. Returns 1/0.

**Parameters :**
- `Bank` — live AMOS bank number unless pointer form is specified.
- `X` — pixel coordinate (source/destination per its name).
- `Y` — pixel coordinate (source/destination per its name).
- `Width` — positive pixel width.
- `Height` — positive pixel height.
- `TransparentIndex` — -1 opaque; otherwise pen 0..2^Depth-1 to create independent mask.

**Return / effect —** Numeric function. For status commands, `1` indicates success and `0` a failed/rejected call; use the description for data getters and special cases.

**Important note —** Capture produces AGAPIC v1; use the bank-number versioned variant to request v2.

**Sample call :**
```amos
_OK=Aga Image Capture(10,0,0,32,32,0)
```
*Isolated fragment: create the required screen/bank and check status before continuing.*

## 3. RGB24 palettes, banks and transitions {#ch-03}

### Capabilities and limits

| Area | Capability / limit of API 0.15 |
|---|---|
| Pens / RGB | 0..2^Depth-1 (max 255), limited by ColorMap; R/G/B 0..255. Get: $00RRGGBB, -1 error. |
| AGAPAL v1 | DATA 5..65535, 1..256 slots, index 0..N-1. Exact length 16+776×N bytes (max 198,672 bytes). |
| AGAPIC v2 | Embedded palette at index 0 only; matching ModeID, sufficient colour capacity. Palette capture to AGAPAL only. |
| Transitions | Fade 1..255 VBL, blocking, exact final step. Cycle: First<Last, inclusive bounds, direction +1/-1; one step per call. |
| Files | IFF FORM ILBM CMAP, palette-only accepted; Palette Save path 1..255 bytes, overwrites file. |
| Restrictions | No HAM/EHB; in DPF, only Palette Set/Get are routed. Do not modify hardware pens used by active sprites. |

**Usage guidance —** Distinguish bank number, slot index and pen. Pointer forms are grouped here with Bank forms; size AGAPAL before Init.

**Sources for limits :** [README.md](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/ab9c8a0569587ae864a8d3c04a7677651c862b7c/README.md) · [FUTURE_LIMITS_OS_COMPATIBILITY.md](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/7ea7234c7723d9d5afa317659b47c812628c1fa8/docs/FUTURE_LIMITS_OS_COMPATIBILITY.md)

**Command entries (15)**

### 008. Aga Palette Load {#cmd-008}

**AMOS form :** Numeric function (assign result)

```amos
_OK=Aga Palette Load(_FILE$)
```

**Purpose and behaviour —** Imports only the CMAP from an IFF FORM ILBM, including palette-only files without BODY or BMHD. Does not write pixels; returns 1/0.

**Parameters :**
- `_FILE$` — AmigaDOS path, AMOS string.

**Return / effect —** Numeric function. For status commands, `1` indicates success and `0` a failed/rejected call; use the description for data getters and special cases.

**Sample call :**
```amos
_OK=Aga Palette Load(_FILE$)
```
*Isolated fragment: create the required screen/bank and check status before continuing.*

### 009. Aga Palette Set {#cmd-009}

**AMOS form :** Numeric function (assign result)

```amos
_OK=Aga Palette Set(_PEN,_R,_G,_B)
```

**Purpose and behaviour —** Sets one indexed ColorMap entry with 8-bit RGB components (0–255), using LoadRGB32. No implicit VBL wait. HAM, EHB and dual-playfield modes are unsupported; returns 1/0.

**Parameters :**
- `_PEN` — private-screen palette index.
- `_R` — 8-bit red channel (0..255).
- `_G` — 8-bit green channel (0..255).
- `_B` — 8-bit blue channel (0..255).

**Return / effect —** Numeric function. For status commands, `1` indicates success and `0` a failed/rejected call; use the description for data getters and special cases.

**Sample call :**
```amos
_OK=Aga Palette Set(1,255,0,0)
```
*Isolated fragment: create the required screen/bank and check status before continuing.*

### 010. Aga Palette Get {#cmd-010}

**DPF: local pen of selected PF; −1 if invalid.**

**AMOS form :** Numeric function (assign result)

```amos
_RGB=Aga Palette Get(_PEN)
```

**Purpose and behaviour —** Reads a palette entry using GetRGB32. Returns packed $00RRGGBB or -1 on failure; black is 0 and is not an error.

**Parameters :**
- `_PEN` — private-screen palette index.

**Return / effect —** packed RGB24 `$00RRGGBB`; −1 on error.

**Sample call :**
```amos
_RGB=Aga Palette Get(1)
```
*Isolated fragment: create the required screen/bank and check status before continuing.*

### 011. Aga Palette Save {#cmd-011}

**AMOS form :** Numeric function (assign result)

```amos
_OK=Aga Palette Save(_FILE$)
```

**Purpose and behaviour —** Writes the ColorMap as IFF FORM ILBM containing BMHD and CMAP without BODY. AmigaDOS path length is 1–255 bytes. Overwrites an existing file even if a later write fails; returns 1/0.

**Parameters :**
- `_FILE$` — AmigaDOS path, AMOS string.

**Return / effect —** Numeric function. For status commands, `1` indicates success and `0` a failed/rejected call; use the description for data getters and special cases.

**Important note —** Warning: existing file is overwritten.

**Sample call :**
```amos
_OK=Aga Palette Save("RAM:aga_palette.iff")
```
*Isolated fragment: create the required screen/bank and check status before continuing.*

### 012. Aga Bank Palette Init {#cmd-012}

**AMOS form :** Numeric function (assign result)

```amos
_OK=Aga Bank Palette Init(_B,_N)
```

**Purpose and behaviour —** Initializes an existing AMOS DATA bank as AGAPAL v1 with N slots (1–256), exact size 16+776×N bytes. Bank number 5–65535; returns 1/0.

**Parameters :**
- `_B` — number of an existing AMOS DATA bank.
- `_N` — number of palette slots, 1–256.

**Return / effect —** Numeric function. For status commands, `1` indicates success and `0` a failed/rejected call; use the description for data getters and special cases.

**Important note —** AGAPAL bank must already exist, exactly `16 + 776 × N` bytes.

**Sample call :**
```amos
_OK=Aga Bank Palette Init(10,2)
```
*Isolated fragment: create the required screen/bank and check status before continuing.*

### 013. Aga Bank Palette Capture {#cmd-013}

**AMOS form :** Numeric function (assign result)

```amos
_OK=Aga Bank Palette Capture(_B,_INDEX)
```

**Purpose and behaviour —** Copies current screen colours to a zero-based slot in an AGAPAL v1 DATA bank. Does not modify the screen; returns 1/0.

**Parameters :**
- `_B` — number of an existing AMOS DATA bank.
- `_INDEX` — zero-based slot index.

**Return / effect —** Numeric function. For status commands, `1` indicates success and `0` a failed/rejected call; use the description for data getters and special cases.

**Sample call :**
```amos
_OK=Aga Bank Palette Capture(10,0)
```
*Isolated fragment: create the required screen/bank and check status before continuing.*

### 014. Aga Bank Palette Apply {#cmd-014}

**AMOS form :** Numeric function (assign result)

```amos
_OK=Aga Bank Palette Apply(_B,_INDEX)
```

**Purpose and behaviour —** Immediately applies a populated AGAPAL v1 slot, or an AGAPIC v2 palette at index 0. AGAPIC v2 requires a matching ModeID; no drawing or VBL wait; returns 1/0.

**Parameters :**
- `_B` — number of an existing AMOS DATA bank.
- `_INDEX` — zero-based slot index.

**Return / effect —** Numeric function. For status commands, `1` indicates success and `0` a failed/rejected call; use the description for data getters and special cases.

**Sample call :**
```amos
_OK=Aga Bank Palette Apply(10,0)
```
*Isolated fragment: create the required screen/bank and check status before continuing.*
[Public contract and further details](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/ab9c8a0569587ae864a8d3c04a7677651c862b7c/README.md).

### 015. Aga Bank Palette Fade {#cmd-015}

**AMOS form :** Numeric function (assign result)

```amos
_OK=Aga Bank Palette Fade(_B,_INDEX,_VBL)
```

**Purpose and behaviour —** Blocking fade to AGAPAL v1 or AGAPIC v2 (index 0), lasting 1–255 VBL. The last step produces the exact target palette. Returns 1/0.

**Parameters :**
- `_B` — number of an existing AMOS DATA bank.
- `_INDEX` — zero-based slot index.
- `_VBL` — blocking duration of 1–255 VBL.

**Return / effect —** Numeric function. For status commands, `1` indicates success and `0` a failed/rejected call; use the description for data getters and special cases.

**Sample call :**
```amos
_OK=Aga Bank Palette Fade(10,0,32)
```
*Isolated fragment: create the required screen/bank and check status before continuing.*

### 016. Aga Fade To Black {#cmd-016}

**AMOS form :** Numeric function (assign result)

```amos
_OK=Aga Fade To Black(_VBL)
```

**Purpose and behaviour —** Blocking fade of every logical palette entry to exact black over 1–255 VBL. Pixels remain unchanged; returns 1/0.

**Parameters :**
- `_VBL` — blocking duration of 1–255 VBL.

**Return / effect —** Numeric function. For status commands, `1` indicates success and `0` a failed/rejected call; use the description for data getters and special cases.

**Sample call :**
```amos
_OK=Aga Fade To Black(32)
```
*Isolated fragment: create the required screen/bank and check status before continuing.*

### 017. Aga Fade To White {#cmd-017}

**AMOS form :** Numeric function (assign result)

```amos
_OK=Aga Fade To White(_VBL)
```

**Purpose and behaviour —** Blocking fade of all logical palette entries to exact white over 1–255 VBL. Pixels remain unchanged; returns 1/0.

**Parameters :**
- `_VBL` — blocking duration of 1–255 VBL.

**Return / effect —** Numeric function. For status commands, `1` indicates success and `0` a failed/rejected call; use the description for data getters and special cases.

**Sample call :**
```amos
_OK=Aga Fade To White(32)
```
*Isolated fragment: create the required screen/bank and check status before continuing.*

### 018. Aga Palette Cycle {#cmd-018}

**AMOS form :** Numeric function (assign result)

```amos
_OK=Aga Palette Cycle(First,Last,Direction)
```

**Purpose and behaviour —** Rotates an inclusive colour range once: 0 ≤ First < Last < 256. Direction 1 moves the last entry to First, -1 reverses. Preserves full RGB32 values; no automatic VBL; returns 1/0.

**Parameters :**
- `First` — inclusive first palette index.
- `Last` — inclusive last palette index.
- `Direction` — rotation direction: 1 or −1.

**Return / effect —** Numeric function. For status commands, `1` indicates success and `0` a failed/rejected call; use the description for data getters and special cases.

**Important note —** One rotation per call; no implicit VBL wait.

**Sample call :**
```amos
_OK=Aga Palette Cycle(1,15,1)
```
*Isolated fragment: create the required screen/bank and check status before continuing.*

### 094. Aga Palette Bank Init {#cmd-094}

**AMOS form :** Numeric function (assign result)

```amos
_OK=Aga Palette Bank Init(Start(_B),_N)
```

**Purpose and behaviour —** Low-level AGAPAL form: Start address of an already reserved DATA bank of exact size 16+776×N (N=1–256). Returns 1/0; check bank existence before Start.

**Parameters :**
- `Start(_B)` — existing DATA bank address (`Start`), never requested from a missing bank.
- `_N` — object ID or count as defined by the command.

**Return / effect —** Numeric function. For status commands, `1` indicates success and `0` a failed/rejected call; use the description for data getters and special cases.

**Sample call :**
```amos
_OK=Aga Palette Bank Init(Start(10),2)
```
*Isolated fragment: create the required screen/bank and check status before continuing.*
[Public contract and further details](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/ab9c8a0569587ae864a8d3c04a7677651c862b7c/README.md).

### 095. Aga Palette Bank Capture {#cmd-095}

**AMOS form :** Numeric function (assign result)

```amos
_OK=Aga Palette Bank Capture(Start(_B),_INDEX)
```

**Purpose and behaviour —** Low-level pointer form: captures ColorMap into a zero-based AGAPAL slot of an allocated bank. Returns 1/0.

**Parameters :**
- `Start(_B)` — existing DATA bank address (`Start`), never requested from a missing bank.
- `_INDEX` — zero-based slot index.

**Return / effect —** Numeric function. For status commands, `1` indicates success and `0` a failed/rejected call; use the description for data getters and special cases.

**Sample call :**
```amos
_OK=Aga Palette Bank Capture(Start(10),0)
```
*Isolated fragment: create the required screen/bank and check status before continuing.*

### 096. Aga Palette Bank Apply {#cmd-096}

**AMOS form :** Numeric function (assign result)

```amos
_OK=Aga Palette Bank Apply(Start(_B),_INDEX)
```

**Purpose and behaviour —** Low-level pointer form: applies a populated AGAPAL slot to the private palette. Does not write pixels; returns 1/0.

**Parameters :**
- `Start(_B)` — existing DATA bank address (`Start`), never requested from a missing bank.
- `_INDEX` — zero-based slot index.

**Return / effect —** Numeric function. For status commands, `1` indicates success and `0` a failed/rejected call; use the description for data getters and special cases.

**Sample call :**
```amos
_OK=Aga Palette Bank Apply(Start(10),0)
```
*Isolated fragment: create the required screen/bank and check status before continuing.*

### 097. Aga Fade To Bank {#cmd-097}

**AMOS form :** Numeric function (assign result)

```amos
_OK=Aga Fade To Bank(Start(_B),_INDEX,_VBL)
```

**Purpose and behaviour —** Blocking fade to an AGAPAL slot referenced by Start(_B), lasting 1–255 VBL with exact final colours. Returns 1/0.

**Parameters :**
- `Start(_B)` — existing DATA bank address (`Start`), never requested from a missing bank.
- `_INDEX` — zero-based slot index.
- `_VBL` — blocking duration of 1–255 VBL.

**Return / effect —** Numeric function. For status commands, `1` indicates success and `0` a failed/rejected call; use the description for data getters and special cases.

**Sample call :**
```amos
_OK=Aga Fade To Bank(Start(10),0,32)
```
*Isolated fragment: create the required screen/bank and check status before continuing.*

## 4. 2D drawing and Blitter {#ch-04}

### Capabilities and limits

| Area | Capability / limit of API 0.15 |
|---|---|
| Blit Copy/Fill/Clear | X/Y and W/H in pixels, positive W/H; source/destination rectangles within page. Do not assume implicit clipping. |
| Plot | X=0..W-1, Y=0..H-1; no off-screen clipping. |
| Draw/Box | Signed 16-bit coordinates -32768..32767, inclusive corners; original outlines clipped. |
| Circle | Signed 16-bit CX/CY, radius 0..32767; 0 plots one pixel; clipped outline only. |
| Colours / page | Pen 0..2^Depth-1; Clear writes index 0, not necessarily black. Safe page required; no implicit Swap. |

**Usage guidance —** W/H for Blit, two inclusive corners for Box. Check return before presentation; 0 can mean refusal or no pixels painted depending on function.

**Sources for limits :** [README.md](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/ab9c8a0569587ae864a8d3c04a7677651c862b7c/README.md) · [FUTURE_LIMITS_OS_COMPATIBILITY.md](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/7ea7234c7723d9d5afa317659b47c812628c1fa8/docs/FUTURE_LIMITS_OS_COMPATIBILITY.md)

**Command entries (9)**

### 022. Aga Blit Copy {#cmd-022}

**AMOS form :** Numeric function (assign result)

```amos
_OK=Aga Blit Copy(sourceX,sourceY,destX,destY,largeur,hauteur)
```

**Purpose and behaviour —** Copies a rectangle within the same back buffer. Width and height are dimensions, not ending coordinates. Non-blocking Safe check before DMA; returns 1/0.

**Parameters :**
- `sourceX` — pixel coordinate (source/destination per its name).
- `sourceY` — pixel coordinate (source/destination per its name).
- `destX` — pixel coordinate (source/destination per its name).
- `destY` — pixel coordinate (source/destination per its name).
- `largeur` — screen width in pixels.
- `hauteur` — screen height in pixels.

**Return / effect —** Numeric function. For status commands, `1` indicates success and `0` a failed/rejected call; use the description for data getters and special cases.

**Important note —** Both rectangles are in the same back buffer; width/height, not ending corners.

**Sample call :**
```amos
_OK=Aga Blit Copy(16,24,152,24,104,68)
```
*Isolated fragment: create the required screen/bank and check status before continuing.*
[Public contract and further details](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/ab9c8a0569587ae864a8d3c04a7677651c862b7c/README.md).

### 023. Aga Blit Fill {#cmd-023}

**DPF: selected PF; PF2 cannot be written after publication.**

**AMOS form :** Numeric function (assign result)

```amos
_OK=Aga Blit Fill(x,y,largeur,hauteur,indexCouleur)
```

**Purpose and behaviour —** Fills a rectangle of the back buffer with a palette index. Non-blocking Safe check before DMA; returns 1/0 and draws nothing if the buffer is unavailable.

**Parameters :**
- `x` — integer or address according to the description below.
- `y` — integer or address according to the description below.
- `largeur` — screen width in pixels.
- `hauteur` — screen height in pixels.
- `indexCouleur` — integer or address according to the description below.

**Return / effect —** Numeric function. For status commands, `1` indicates success and `0` a failed/rejected call; use the description for data getters and special cases.

**Important note —** Final argument is a colour index, not RGB24.

**Sample call :**
```amos
_OK=Aga Blit Fill(16,24,104,68,63)
```
*Isolated fragment: create the required screen/bank and check status before continuing.*
[Public contract and further details](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/ab9c8a0569587ae864a8d3c04a7677651c862b7c/README.md).

### 024. Aga Blit Clear {#cmd-024}

**DPF: local pen 0, transparent on PF2; PF2 cannot be written after publication.**

**AMOS form :** Numeric function (assign result)

```amos
_OK=Aga Blit Clear(x,y,largeur,hauteur)
```

**Purpose and behaviour —** Fills a back-buffer rectangle with palette index 0 (not necessarily black). Safe-guarded; returns 1/0.

**Parameters :**
- `x` — integer or address according to the description below.
- `y` — integer or address according to the description below.
- `largeur` — screen width in pixels.
- `hauteur` — screen height in pixels.

**Return / effect —** Numeric function. For status commands, `1` indicates success and `0` a failed/rejected call; use the description for data getters and special cases.

**Important note —** Clearing writes palette index 0, which need not be black.

**Sample call :**
```amos
_OK=Aga Blit Clear(32,40,72,36)
```
*Isolated fragment: create the required screen/bank and check status before continuing.*
[Public contract and further details](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/ab9c8a0569587ae864a8d3c04a7677651c862b7c/README.md).

### 041. Aga Plot {#cmd-041}

**AMOS form :** Numeric function (assign result)

```amos
_OK=Aga Plot(X,Y,Pen)
```

**Purpose and behaviour —** Plots one pixel in the back buffer at X/Y using a palette index supported by the active depth. Returns 1/0.

**Parameters :**
- `X` — pixel X coordinate.
- `Y` — pixel Y coordinate.
- `Pen` — current indexed palette entry.

**Return / effect —** Numeric function. For status commands, `1` indicates success and `0` a failed/rejected call; use the description for data getters and special cases.

**Sample call :**
```amos
_OK=Aga Plot(24,40,1)
```
*Isolated fragment: create the required screen/bank and check status before continuing.*

### 042. Aga Draw {#cmd-042}

**AMOS form :** Numeric function (assign result)

```amos
_OK=Aga Draw(X1,Y1,X2,Y2,Pen)
```

**Purpose and behaviour —** Draws a one-pixel-wide line between two endpoints (both included), with clipping for partially off-screen lines. Returns 1/0.

**Parameters :**
- `X1` — pixel coordinate (source/destination per its name).
- `Y1` — pixel coordinate (source/destination per its name).
- `X2` — pixel coordinate (source/destination per its name).
- `Y2` — pixel coordinate (source/destination per its name).
- `Pen` — current indexed palette entry.

**Return / effect —** Numeric function. For status commands, `1` indicates success and `0` a failed/rejected call; use the description for data getters and special cases.

**Sample call :**
```amos
_OK=Aga Draw(10,20,80,100,2)
```
*Isolated fragment: create the required screen/bank and check status before continuing.*

### 043. Aga Box {#cmd-043}

**AMOS form :** Numeric function (assign result)

```amos
_OK=Aga Box(X1,Y1,X2,Y2,Pen)
```

**Purpose and behaviour —** Draws a rectangle outline from two inclusive corners. The four coordinates are not width/height parameters; returns 1/0.

**Parameters :**
- `X1` — pixel coordinate (source/destination per its name).
- `Y1` — pixel coordinate (source/destination per its name).
- `X2` — pixel coordinate (source/destination per its name).
- `Y2` — pixel coordinate (source/destination per its name).
- `Pen` — current indexed palette entry.

**Return / effect —** Numeric function. For status commands, `1` indicates success and `0` a failed/rejected call; use the description for data getters and special cases.

**Important note —** Both corners are inclusive; do not confuse with Blitter dimensions.

**Sample call :**
```amos
_OK=Aga Box(10,20,90,90,3)
```
*Isolated fragment: create the required screen/bank and check status before continuing.*

### 044. Aga Circle {#cmd-044}

**AMOS form :** Numeric function (assign result)

```amos
_OK=Aga Circle(CX,CY,Radius,Pen)
```

**Purpose and behaviour —** Draws an outline circle centred at CX/CY with integer radius 0–32767 and a palette index. Radius zero means one pixel; returns 1/0.

**Parameters :**
- `CX` — circle centre X.
- `CY` — circle centre Y.
- `Radius` — nonnegative integer radius (0..32767).
- `Pen` — current indexed palette entry.

**Return / effect —** Numeric function. For status commands, `1` indicates success and `0` a failed/rejected call; use the description for data getters and special cases.

**Sample call :**
```amos
_OK=Aga Circle(80,80,24,4)
```
*Isolated fragment: create the required screen/bank and check status before continuing.*

### 120. Aga Blit Line {#cmd-120}

**Status: experimental — 0.15 test API.**

**AMOS form :** Numeric function (assign result)

```amos
_OK=Aga Blit Line(X1,Y1,X2,Y2,Pen)
```

**Purpose and behaviour —** One-pixel segment, endpoints included, clipped to actual geometry, Safe page/selected PF. No implicit Swap/VBL. Returns 0 if invisible, invalid or not Safe.

**Parameters :**
- `X1,Y1,X2,Y2` — endpoint coordinates in pixels.
- `Pen` — colour index 0..2^logical depth−1.

**Return / effect —** 1 / 0.

**Sample call :**
```amos
_OK=Aga Blit Line(10,10,80,40,1)
```
*Isolated fragment: check return and preconditions.*
[Line / Quad](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/b710eedc774d2de7d6acad1c6e957e4bc3f7649c/docs/P3A_QUAD_HYBRID_ALPHA31.md) · [DPF2G](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/b710eedc774d2de7d6acad1c6e957e4bc3f7649c/docs/HWARF_DUAL_PLAYFIELD_REPRISE_2026-12-27.md).

### 121. Aga Blit Quad {#cmd-121}

**Status: experimental — 0.15 test API.**

**AMOS form :** Numeric function (assign result)

```amos
_OK=Aga Blit Quad(X1,Y1,X2,Y2,X3,Y3,X4,Y4,Pen)
```

**Purpose and behaviour —** Opaque convex face, vertices in perimeter order; no self-crossing, concave or degenerate polygon. Clipping, half-open coverage (top inclusive, bottom exclusive; ceil left inclusive, ceil right exclusive). Local pen, no implicit Swap/VBL. 0 if invisible/invalid/not Safe. DPF2G optimizes interior writes of wide spans on four physical planes without changing coverage.

**Parameters :**
- `X1,Y1,...,X4,Y4` — four pixel-coordinate pairs, in perimeter order.
- `Pen` — colour index 0..2^logical depth−1.

**Return / effect —** 1 / 0.

**Sample call :**
```amos
_OK=Aga Blit Quad(30,12,160,40,145,142,38,112,12)
```
*Isolated fragment: check return and preconditions.*
[Line / Quad](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/b710eedc774d2de7d6acad1c6e957e4bc3f7649c/docs/P3A_QUAD_HYBRID_ALPHA31.md) · [AP20 alpha.35](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/b710eedc774d2de7d6acad1c6e957e4bc3f7649c/docs/QUAD_COMPILER_AP20_ALPHA35.md) · [DPF2G](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/b710eedc774d2de7d6acad1c6e957e4bc3f7649c/docs/HWARF_DUAL_PLAYFIELD_REPRISE_2026-12-27.md).


## 5. Copper and raster effects {#ch-05}

### Capabilities and limits

Two distinct raster APIs coexist: historical **RGB4 (Aga Copper Move)** and **RGB24 (Aga Copper RGB)**, the experimental function integrated since alpha.23 and qualified in the alpha.25 campaign. RGB24 does not turn the indexed screen into a true-colour framebuffer: it changes an AGA palette entry during scanning.

| Area | Capability / limit of API 0.15 |
|---|---|
| List | One private list, 1,024 entries: 1,022 useful + CEND + one spare. No automatic reallocation. |
| WAIT | V=0..DHeight-1 of actual ViewPort, H=0..222; strictly increasing positions. |
| RGB4 | `Aga Copper Move(register,rgb4)`: even offsets $180..$1BE, COLOR00..31, $000..$FFF. One WAIT/MOVE pair = 2 entries; arithmetic ceiling 511 pairs, not a throughput guarantee. |
| RGB24 | `Aga Copper RGB(index,rgb24)`: index 0..255, $000000..$FFFFFF. One transition per WAIT, H=0, five contiguous MOVEs restoring BPLCON3: 6 entries, arithmetic ceiling 170 isolated transitions. |
| RGB24 position | Strictly increasing ViewPort-relative lines; physical line = V + origin, ≤511, one 255/256 crossing. Compatible progressive context required. |
| Reserved pens | BPLCON4=$0011 context: indices 17..19, 21..23, 25..27, 29..31 forbidden in RGB24 even without a visible sprite. Includes pointer. Do not alter BPLCON3/4 yourself. |
| Coexistence | G6 allows Copper + simple sprites + Bobs + Swap in the guarded profile; attached sprites outside simultaneous contract. Prepare priority/palette, build/enable Copper before Show. Sprites Off before Copper Off. |
| Restrictions | Do not mix RGB4 and RGB24 in a list; no arbitrary DMA/FMODE MOVE, raster multiplexing or exclusive mode. Guards can refuse a different OS context or merge. |

### Usage and safety

- Prepare the Safe page, sprite colours and optional `Aga Sprite Playfield` before DB/Show. Build Clear → Wait → RGB (or Move, separate list) → End → On. Test every return for 1. Successful RGB only means the group was appended; On must also succeed.
- For RGB24, call RGB exactly once immediately after each Wait(V,0). The engine selects the AGA colour bank and writes high/low nibbles automatically; it restores BPLCON3, but the raster colour stays changed until another change. To restore the original colour further down, append a transition with its value.
- Coexistence requires an owned, verified list; verification occurs after Intuition merge, not a proof of absolute DMA safety. A context/list change can revoke the witness. Do not modify lists or registers from other code. On refusal stop the sequence, retire sprites, disable Copper and close cleanly.
- `Aga Copper Off` with active sprites under the coexistence profile returns 0; this is expected. Retire sprites first, then Copper Off, then close the screen. Never present a failed frame.

**Qualification —** Alpha.25 B/C and visual PASS for six RGB24 transitions at 320×256, seven at 352×288 (additional local line 256), all on index 0, two simple sprites, one Bob and three Swaps per screen. Alpha.26 B/C and visual PASS on the same geometries with **64 persistent Bobs**, stable Chip/Fast at measurement points. Indices 32/255 and guards also have targeted CPU evidence; the theoretical 170 transitions, all ROMs/modes and physical hardware are not qualified. The observed crossing WAIT in merged lists is $FFD9FFFE; the extension checks it without manual insertion. [G6 B/C alpha.25](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/d364b5347074601fc27ddaa016fbaad2f6c65826/docs/M19_G6_ALPHA25_NATIVE_BC_2026-12-13.md) · [G5/G6 B/C alpha.26](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/d364b5347074601fc27ddaa016fbaad2f6c65826/docs/M19_G5G6_ALPHA26_NATIVE_BC_2026-12-14.md).

**Sources for limits:** [Contrat G6 RGB24 / G6 RGB24 contract](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/64c2be71457130c91ef529fe1768ef94feab76b4/tests/proto/g6_rgb24/README.md) · [G6 B/C](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/64c2be71457130c91ef529fe1768ef94feab76b4/docs/M19_G6_ALPHA25_NATIVE_BC_2026-12-13.md) · [G2–G6](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/64c2be71457130c91ef529fe1768ef94feab76b4/docs/GENERALISATION_API_0_15.md).

**Command entries (7)**

### 025. Aga Copper Clear {#cmd-025}

**AMOS form :** Numeric function (assign result)

```amos
_OK=Aga Copper Clear
```

**Purpose and behaviour —** Creates an empty terminated private Copper list, 1,024 entries including 1,022 useful. Before Wait/Move/RGB; no automatic reallocation. Returns 1/0.

**Return / effect —** Numeric function. For status commands, `1` indicates success and `0` a failed/rejected call; use the description for data getters and special cases.

**Sample call :**
```amos
_OK=Aga Copper Clear
```
*Isolated fragment: create the required screen/bank and check status before continuing.*
[Public contract and further details](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/ab9c8a0569587ae864a8d3c04a7677651c862b7c/README.md).

### 026. Aga Copper Wait {#cmd-026}

**AMOS form :** Numeric function (assign result)

```amos
_OK=Aga Copper Wait(v,h)
```

**Purpose and behaviour —** Appends a WAIT at ViewPort-relative V (0..DHeight-1), H 0..222, strictly increasing. For RGB24, H=0 and exactly one transition per WAIT, physical line ≤511. Returns 1/0.

**Parameters :**
- `v` — ViewPort-relative vertical line, 0..DHeight-1.
- `h` — horizontal position 0..222.

**Return / effect —** Numeric function. For status commands, `1` indicates success and `0` a failed/rejected call; use the description for data getters and special cases.

**Sample call :**
```amos
_OK=Aga Copper Wait(20,0)
```
*Isolated fragment: create the required screen/bank and check status before continuing.*

### 119. Aga Copper RGB {#cmd-119}

**Status: experimental — 0.15 test API.**

**AMOS form :** Numeric function (assign result)

```amos
_OK=Aga Copper RGB(index,rgb24)
```

**Purpose and behaviour —** Appends an AGA RGB24 palette change after a valid WAIT in a list under construction. The five-MOVE group selects the bank, writes high/low components and restores BPLCON3. The list is then finalized with End and checked at On.

**Parameters :**
- `index` — palette index 0..255; exclusions 17..19, 21..23, 25..27, 29..31 in BPLCON4=$0011 context.
- `rgb24` — integer $000000..$FFFFFF, $RRGGBB format (8 bits per component).

**Return / effect —** 1 when the group is appended, 0 on refusal. Success does not guarantee merge or rendering. On must return 1. No direct ColorMap change by this call.

**Important note —** After Wait(V,0), one RGB transition per WAIT, no RGB4 mixing. Obey capacity, physical lines ≤511 and progressive context. Foreign lists, reserved sprite colours and incompatible states are rejected. See coexistence limits above.

**Sample call (fragment) :**
```amos
_RC=Aga Copper RGB(0,$E72539)
```
Value used in G6 alpha.25 campaign. Call after successful Clear and Wait(V,0). Check _RC=1 before End and On. [G6 B/C](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/64c2be71457130c91ef529fe1768ef94feab76b4/docs/M19_G6_ALPHA25_NATIVE_BC_2026-12-13.md) · [Contrat G6 RGB24 / G6 RGB24 contract](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/64c2be71457130c91ef529fe1768ef94feab76b4/tests/proto/g6_rgb24/README.md).

### 027. Aga Copper Move {#cmd-027}

**AMOS form :** Numeric function (assign result)

```amos
_OK=Aga Copper Move(registre,rgb4)
```

**Purpose and behaviour —** Appends an RGB4 colour-register write: even offset $180..$1BE for COLOR00–COLOR31 and 12-bit value $000..$FFF. This is not a palette index; returns 1/0.

**Parameters :**
- `registre` — even colour register from `$180` to `$1BE`.
- `rgb4` — 12-bit RGB4 value, not a palette index.

**Return / effect —** Numeric function. For status commands, `1` indicates success and `0` a failed/rejected call; use the description for data getters and special cases.

**Important note —** `$180` selects COLOR00; `$F00` = RGB4 red. For RGB24 and a palette index, use Aga Copper RGB in a separate list.

**Sample call :**
```amos
_OK=Aga Copper Move($180,$F00)
```
*Isolated fragment: create the required screen/bank and check status before continuing.*

### 028. Aga Copper End {#cmd-028}

**AMOS form :** Numeric function (assign result)

```amos
_OK=Aga Copper End
```

**Purpose and behaviour —** Seals a non-empty Copper list. A second End or an append after End is rejected; returns 1/0.

**Return / effect —** Numeric function. For status commands, `1` indicates success and `0` a failed/rejected call; use the description for data getters and special cases.

**Sample call :**
```amos
_OK=Aga Copper End
```
*Isolated fragment: create the required screen/bank and check status before continuing.*

### 029. Aga Copper On {#cmd-029}

**AMOS form :** Numeric function (assign result)

```amos
_OK=Aga Copper On
```

**Purpose and behaviour —** Installs the finalized list through Intuition and verifies RGB24 context/merge; mismatch leads to refusal and removal. Check 1 before showing or moving sprites. Returns 1/0.

**Return / effect —** Numeric function. For status commands, `1` indicates success and `0` a failed/rejected call; use the description for data getters and special cases.

**Sample call :**
```amos
_OK=Aga Copper On
```
*Isolated fragment: create the required screen/bank and check status before continuing.*

### 030. Aga Copper Off {#cmd-030}

**AMOS form :** Numeric function (assign result)

```amos
_OK=Aga Copper Off
```

**Purpose and behaviour —** Removes the list, restores display and releases owned resources. If sprites are active under G6 coexistence, expected return 0: retire sprites then retry. Returns 1/0; repeated Off accepted when unblocked.

**Return / effect —** Numeric function. For status commands, `1` indicates success and `0` a failed/rejected call; use the description for data getters and special cases.

**Sample call :**
```amos
_OK=Aga Copper Off
```
*Isolated fragment: create the required screen/bank and check status before continuing.*
[Public contract and further details](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/ab9c8a0569587ae864a8d3c04a7677651c862b7c/README.md).

## 6. Keyboard, mouse, hotspots and geometric collisions {#ch-06}

### Capabilities and limits

| Area | Capability / limit of API 0.15 |
|---|---|
| Keyboard | 16-entry RAWKEY FIFO shared with IDCMP; RAWKEY is not ASCII, retention is not unlimited. |
| Mouse | X/Y in 0..W-1 / 0..H-1, -1 outside/unavailable. Mask 0..7: 1 left, 2 right, 4 middle. |
| Events | Pressed/Released store independent bits until read; repeated edges merged, not counted. |
| Cursor | 0 hidden, 1 normal, private window only; does not release reserved Sprite channels. |
| Geometric tests | Origin and dimensions, right/bottom excluded; positive area for Overlap. Signed origins, 32-bit overflow rejected by Rect Overlap. No persistent zone table. |

**Usage guidance —** Distinguish held state (Buttons) and consumed events (Pressed/Released). Hotspots are program-run tests, not reserved objects.

**Sources for limits :** [README.md](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/ab9c8a0569587ae864a8d3c04a7677651c862b7c/README.md) · [FUTURE_LIMITS_OS_COMPATIBILITY.md](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/7ea7234c7723d9d5afa317659b47c812628c1fa8/docs/FUTURE_LIMITS_OS_COMPATIBILITY.md)

**Command entries (10)**

### 019. Aga Key {#cmd-019}

**AMOS form :** Numeric function (assign result)

```amos
_K=Aga Key
```

**Purpose and behaviour —** Non-blocking keyboard read from a 16-entry RAWKEY FIFO shared with the mouse-event dispatcher. The code is not ASCII.

**Return / effect —** available RAWKEY code / status sentinel.

**Sample call :**
```amos
_K=Aga Key
```

### 020. Aga Wait Key {#cmd-020}

**AMOS form :** Numeric function (assign result)

```amos
_K=Aga Wait Key
```

**Purpose and behaviour —** Waits for a keyboard event from the AGA Intuition window and returns its RAWKEY code, not an ASCII character.

**Return / effect —** RAWKEY code; ASCII not guaranteed.

**Sample call :**
```amos
_K=Aga Wait Key
```

### 031. Aga Mouse X {#cmd-031}

**AMOS form :** Numeric function (assign result)

```amos
_MX=Aga Mouse X
```

**Purpose and behaviour —** Reads the pointer's horizontal position in logical screen pixels; returns -1 if outside the screen or the screen is closed.

**Return / effect —** pixel position; −1 when unavailable.

**Sample call :**
```amos
_MX=Aga Mouse X
```

### 032. Aga Mouse Y {#cmd-032}

**AMOS form :** Numeric function (assign result)

```amos
_MY=Aga Mouse Y
```

**Purpose and behaviour —** Reads the pointer's vertical position in logical screen pixels; returns -1 if outside the screen or the screen is closed.

**Return / effect —** pixel position; −1 when unavailable.

**Sample call :**
```amos
_MY=Aga Mouse Y
```

### 033. Aga Mouse Buttons {#cmd-033}

**AMOS form :** Numeric function (assign result)

```amos
_B=Aga Mouse Buttons
```

**Purpose and behaviour —** Returns current button state: bit 1 left, bit 2 right, bit 4 middle (combinable 0–7); -1 if the device/window is unavailable.

**Return / effect —** bitmask 0..7; −1 when unavailable.

**Sample call :**
```amos
_B=Aga Mouse Buttons
```

### 034. Aga Mouse Pressed {#cmd-034}

**AMOS form :** Numeric function (assign result)

```amos
_P=Aga Mouse Pressed
```

**Purpose and behaviour —** Returns press edges accumulated since the previous read, using bits 1/2/4. Different from the held-button state returned by Buttons.

**Return / effect —** pressed-edge bitmask 0..7.

**Sample call :**
```amos
_P=Aga Mouse Pressed
```

### 035. Aga Mouse Released {#cmd-035}

**AMOS form :** Numeric function (assign result)

```amos
_R=Aga Mouse Released
```

**Purpose and behaviour —** Returns release edges accumulated since the previous read, using bits 1/2/4, independently of Pressed.

**Return / effect —** released-edge bitmask 0..7.

**Sample call :**
```amos
_R=Aga Mouse Released
```

### 036. Aga Hotspot Hit {#cmd-036}

**AMOS form :** Numeric function (assign result)

```amos
_HIT=Aga Hotspot Hit(_PX,_PY,_X,_Y,_W,_H)
```

**Purpose and behaviour —** Checks whether a point lies inside a rectangle defined by X/Y origin and W/H dimensions. Returns integer 1 inside, 0 outside.

**Parameters :**
- `_PX` — test point X.
- `_PY` — test point Y.
- `_X` — region origin X.
- `_Y` — region origin Y.
- `_W` — region width in pixels.
- `_H` — region height in pixels.

**Return / effect —** 1 = inside rectangle, 0 = outside.

**Sample call :**
```amos
_HIT=Aga Hotspot Hit(20,30,10,10,64,40)
```

### 037. Aga Rect Overlap {#cmd-037}

**AMOS form :** Numeric function (assign result)

```amos
_C=Aga Rect Overlap(_AX,_AY,_AW,_AH,_BX,_BY,_BW,_BH)
```

**Purpose and behaviour —** Tests whether two rectangles (each with origin and dimensions) have overlapping area. Returns 1 for overlap, 0 otherwise.

**Parameters :**
- `_AX` — rectangle A origin X.
- `_AY` — rectangle A origin Y.
- `_AW` — rectangle A width.
- `_AH` — rectangle A height.
- `_BX` — rectangle B origin X.
- `_BY` — rectangle B origin Y.
- `_BW` — rectangle B width.
- `_BH` — rectangle B height.

**Return / effect —** 1 = overlap, 0 = no overlap.

**Sample call :**
```amos
_C=Aga Rect Overlap(0,0,32,32,16,16,32,32)
```

### 045. Aga Mouse Cursor {#cmd-045}

**AMOS form :** Numeric function (assign result)

```amos
_OK=Aga Mouse Cursor(Visible)
```

**Purpose and behaviour —** Shows (1) or hides (0) only the Intuition cursor of the private AGA window. Does not reserve a hardware Sprite channel; returns 1/0.

**Parameters :**
- `Visible` — 0 = hide; 1 = show.

**Return / effect —** Numeric function. For status commands, `1` indicates success and `0` a failed/rejected call; use the description for data getters and special cases.

**Sample call :**
```amos
_OK=Aga Mouse Cursor(0)
```
*Isolated fragment: create the required screen/bank and check status before continuing.*

## 7. Text and fonts {#ch-07}

### Capabilities and limits

| Area | Capability / limit of API 0.15 |
|---|---|
| Text | 1..128 characters per call; one JAM1 line, transparent background, Y = baseline. |
| Disk font | .font name 1..127 characters, requested height 1..255; empty name and 0 = default. Not all sizes guaranteed. |
| BankFont | Live DATA 5..65535 in AMCAF BankFont format; address+length form available, private Chip copy, capacity depends on format/memory. |
| Drawing | One selected font at a time; pen 0..2^Depth-1, Safe page. No font editor or automatic multiline layout. |

**Usage guidance —** Check selection and split long strings. The BankFont format can be read without installing the entire AMCAF extension. After successful selection, the private Chip copy is independent of the source bank; that bank can be erased. A disk font is released on replacement/reset/Screen Close. Explicitly close the screen before End, especially with a BankFont/disk font or private cursor active.

**Sources for limits :** [M11_TEXT_R26.md](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/7ea7234c7723d9d5afa317659b47c812628c1fa8/docs/M11_TEXT_R26.md) · [README.md](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/ab9c8a0569587ae864a8d3c04a7677651c862b7c/README.md)

**Command entries (4)**

### 038. Aga Text {#cmd-038}

**AMOS form :** Numeric function (assign result)

```amos
_OK=Aga Text(_X,_BASELINE_Y,_PEN,_TEXT$)
```

**Purpose and behaviour —** Draws one transparent JAM1 text line into the back buffer: X, baseline Y, colour index and AMOS string. Returns 1/0.

**Parameters :**
- `_X` — horizontal pixel position.
- `_BASELINE_Y` — text baseline Y coordinate.
- `_PEN` — text palette index.
- `_TEXT$` — AMOS text string to draw.

**Return / effect —** Numeric function. For status commands, `1` indicates success and `0` a failed/rejected call; use the description for data getters and special cases.

**Sample call :**
```amos
_OK=Aga Text(16,32,1,"AGA TEXT")
```
*Isolated fragment: create the required screen/bank and check status before continuing.*

### 039. Aga Font Select {#cmd-039}

**AMOS form :** Numeric function (assign result)

```amos
_OK=Aga Font Select(_FONT$,_YSIZE)
```

**Purpose and behaviour —** Loads an AmigaOS .font through diskfont.library and selects its vertical size (1–255). Returns 1/0.

**Parameters :**
- `_FONT$` — AmigaOS `.font` name.
- `_YSIZE` — requested font pixel height, 1–255.

**Return / effect —** Numeric function. For status commands, `1` indicates success and `0` a failed/rejected call; use the description for data getters and special cases.

**Sample call :**
```amos
_OK=Aga Font Select("topaz.font",8)
```
*Isolated fragment: create the required screen/bank and check status before continuing.*

### 040. Aga Bank Font Select {#cmd-040}

**AMOS form :** Numeric function (assign result)

```amos
_OK=Aga Bank Font Select(Bank)
```

**Purpose and behaviour —** Selects an AMCAF BankFont using its existing DATA bank number; address and length are resolved automatically. Returns 1/0.

**Parameters :**
- `Bank` — live AMOS bank number unless pointer form is specified.

**Return / effect —** Numeric function. For status commands, `1` indicates success and `0` a failed/rejected call; use the description for data getters and special cases.

**Important note —** Consumes an AMCAF-format BankFont; the AMCAF extension itself is not automatically required.

**Sample call :**
```amos
_OK=Aga Bank Font Select(10)
```
*Isolated fragment: create the required screen/bank and check status before continuing.*
[Public contract and further details](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/ab9c8a0569587ae864a8d3c04a7677651c862b7c/README.md).

### 100. Aga Font Bank Select {#cmd-100}

**AMOS form :** Numeric function (assign result)

```amos
_OK=Aga Font Bank Select(_START,_LENGTH)
```

**Purpose and behaviour —** Low-level AMCAF BankFont selection by address and length of an existing bank (Start/Length). Returns 1/0; does not automatically require the AMCAF extension itself.

**Parameters :**
- `_START` — pointer to a live AMOS bank.
- `_LENGTH` — bank length in bytes.

**Return / effect —** Numeric function. For status commands, `1` indicates success and `0` a failed/rejected call; use the description for data getters and special cases.

**Important note —** Check `Length(_B)` on the target bank before `Start(_B)` to avoid Bank not reserved.

**Sample call :**
```amos
_OK=Aga Font Bank Select(Start(10),Length(10))
```
*Isolated fragment: create the required screen/bank and check status before continuing.*
[Public contract and further details](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/ab9c8a0569587ae864a8d3c04a7677651c862b7c/README.md).

## 8. Fast Icons, FICON/FICHIP and AGPC caches {#ch-08}

### Capabilities and limits

| Area | Capability / limit of API 0.15 |
|---|---|
| Format | 16×16 px, 8 storage planes in FICON8/FICHIP8 and AGPC. Indexed destination 1..8 planes for all three drawing paths if indices fit. AGPC retains its independent mask and v1/v2 format. |
| Banks / slots | DATA 5..65535, 1..4096 slots per bank; IconID 1..Count, never 0. Cache: corresponding slot. |
| Size | FICON8 = 12+288×N; FICHIP8 = 12+289×N bytes, including ready flag per slot. ABK: +20 bytes, excluding AMOS overhead. |
| Bank offset | Bank Put: 256 chunky bytes at ByteOffset >=0 from Start(PixelBank), in a separate source bank; ByteOffset+256 <= Length(source). |
| Position / mask | Pixel-accurate draw, clipping; 16×16 capture entirely in Safe page. Mode 0 opaque, 1 transparent (pen 0 FICON/FICHIP, independent AGPC mask). |
| AGPC v1/v2 | One cache per bank, 360-byte payload, 380-byte ABK. AGPCACHE name; compatible v2 ModeID; DB and Safe page. No arbitrary 4096 ceiling in the alpha.28 core. |
| Memory | FICON source Fast/Chip; DMA FICHIP/AGPC genuinely Chip. Explicit re-stage after Put/Capture for FICHIP. For AGPC, Load does not guarantee Chip residence: prepare an actual Chip Data bank. |

**Usage guidance —** Create/fill FICON; for Blitter, create cache, Stage each required slot then F Blit. Count is not persistent object count.

**Prepare an AGPC cache for the Blitter —** Load the ABK into a free temporary bank; reserve a final 360-byte Chip Data bank, copy exactly the payload and bank name (8 bytes), not the AMOS system header or flags. Check length, name and Chip residence; AMOS flags 3 are supplementary, native TypeOfMem is authoritative. Release the temporary bank. This method passed for three caches in V2. A bank loaded into Fast is refused even when the ABK requests Chip. [Protocol](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/ab9c8a0569587ae864a8d3c04a7677651c862b7c/tests/current/README.md).

**Qualification —** G2 and minimum one slot integrated; FICON/FICHIP 1..8-plane paths have CPU and alpha.20 B/C evidence. AGPC alpha.28: 856 CPU cases PASS and V2 functional B/C PASS, 76 exact captures per execution mode across both pages, 1..8-plane PAL LowRes/HiRes destinations. Not exhaustive across modes; no measured FPS. [Alpha.28 report](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/ab9c8a0569587ae864a8d3c04a7677651c862b7c/docs/G015_ALPHA28_LAST_GOOD_PROMOTION_2026-12-15.md).

**Sources for limits :** [M18_FAST_ICON_CACHE.md](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/7ea7234c7723d9d5afa317659b47c812628c1fa8/docs/M18_FAST_ICON_CACHE.md) · [m18_ficon_bank_create_emit.py](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/7ea7234c7723d9d5afa317659b47c812628c1fa8/tools/m18_ficon_bank_create_emit.py) · [GENERALISATION_API_0_15.md](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/7ea7234c7723d9d5afa317659b47c812628c1fa8/docs/GENERALISATION_API_0_15.md)

**Command entries (8)**

### 048. Aga F Icon {#cmd-048}

**AMOS form :** Numeric function (assign result)

```amos
_OK=Aga F Icon(Bank,IconID,X,Y,Mode)
```

**Purpose and behaviour —** CPU draws a 16×16 FICON8 icon stored in eight planes onto an indexed 1–8-plane screen. Rejects unrepresentable colour indices before drawing; mode 0 opaque, 1 pen-zero transparency. Returns 1/0.

**Parameters :**
- `Bank` — live AMOS bank number unless pointer form is specified.
- `IconID` — icon ID starting at 1.
- `X` — pixel coordinate (source/destination per its name).
- `Y` — pixel coordinate (source/destination per its name).
- `Mode` — command-specific integer mode.

**Return / effect —** Numeric function. For status commands, `1` indicates success and `0` a failed/rejected call; use the description for data getters and special cases.

**Sample call :**
```amos
_OK=Aga F Icon(11,1,32,32,1)
```
*Isolated fragment: create the required screen/bank and check status before continuing.*
[Public contract and further details](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/ab9c8a0569587ae864a8d3c04a7677651c862b7c/README.md).

### 049. Aga F Blit {#cmd-049}

**AMOS form :** Numeric function (assign result)

```amos
_OK=Aga F Blit(CacheBank,IconID,X,Y,Mode)
```

**Purpose and behaviour —** Blitter draws a pre-staged 16×16 FICHIP8 icon in Chip RAM onto indexed 1–8-plane screen if indices fit. Mode 0 opaque, 1 pen-zero transparency; returns 1/0.

**Parameters :**
- `CacheBank` — AMOS bank number of the required format.
- `IconID` — icon ID starting at 1.
- `X` — pixel coordinate (source/destination per its name).
- `Y` — pixel coordinate (source/destination per its name).
- `Mode` — command-specific integer mode.

**Return / effect —** Numeric function. For status commands, `1` indicates success and `0` a failed/rejected call; use the description for data getters and special cases.

**Sample call :**
```amos
_OK=Aga F Blit(12,1,32,32,1)
```
*Isolated fragment: create the required screen/bank and check status before continuing.*
[Public contract and further details](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/ab9c8a0569587ae864a8d3c04a7677651c862b7c/README.md).

### 050. Aga F Icon Bank Create {#cmd-050}

**AMOS form :** Numeric function (assign result)

```amos
_OK=Aga F Icon Bank Create(Bank,Count)
```

**Purpose and behaviour —** Creates a DATA FICON8 16×16×8 bank of 1–4096 empty slots. Free bank 5..65535; Fast RAM preferred; returns 1/0.

**Parameters :**
- `Bank` — live AMOS bank number unless pointer form is specified.
- `Count` — number of slots, 1..4096.

**Return / effect —** Numeric function. For status commands, `1` indicates success and `0` a failed/rejected call; use the description for data getters and special cases.

**Sample call :**
```amos
_OK=Aga F Icon Bank Create(11,16)
```
*Isolated fragment: create the required screen/bank and check status before continuing.*
[Public contract and further details](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/ab9c8a0569587ae864a8d3c04a7677651c862b7c/README.md).

### 051. Aga F Icon Bank Put {#cmd-051}

**AMOS form :** Numeric function (assign result)

```amos
_OK=Aga F Icon Bank Put(DestBank,IconID,PixelBank,ByteOffset)
```

**Purpose and behaviour —** Converts 256 chunky 8-bit indices from a source DATA bank starting at ByteOffset into an existing FICON8 slot. Icon IDs start at 1; returns 1/0.

**Parameters :**
- `DestBank` — AMOS bank number of the required format.
- `IconID` — icon ID starting at 1.
- `PixelBank` — AMOS bank number of the required format.
- `ByteOffset` — byte offset from Start(PixelBank), >=0; 256 bytes must fit the source bank.

**Return / effect —** Numeric function. For status commands, `1` indicates success and `0` a failed/rejected call; use the description for data getters and special cases.

**Sample call :**
```amos
_OK=Aga F Icon Bank Put(11,1,13,0)
```
*Isolated fragment: create the required screen/bank and check status before continuing.*
[Public contract and further details](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/ab9c8a0569587ae864a8d3c04a7677651c862b7c/README.md).

### 052. Aga F Chip Bank Create {#cmd-052}

**AMOS form :** Numeric function (assign result)

```amos
_OK=Aga F Chip Bank Create(CacheBank,Count)
```

**Purpose and behaviour —** Creates a FICHIP8 cache bank of 1–4096 16×16×8 icons in genuine Chip RAM. Returns 1/0.

**Parameters :**
- `CacheBank` — AMOS bank number of the required format.
- `Count` — number of slots, 1..4096.

**Return / effect —** Numeric function. For status commands, `1` indicates success and `0` a failed/rejected call; use the description for data getters and special cases.

**Sample call :**
```amos
_OK=Aga F Chip Bank Create(12,16)
```
*Isolated fragment: create the required screen/bank and check status before continuing.*
[Public contract and further details](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/ab9c8a0569587ae864a8d3c04a7677651c862b7c/README.md).

### 053. Aga F Chip Stage {#cmd-053}

**AMOS form :** Numeric function (assign result)

```amos
_OK=Aga F Chip Stage(SourceBank,CacheBank,IconID)
```

**Purpose and behaviour —** Stages the selected FICON8 icon into the same-ID slot of an already allocated FICHIP8 Chip cache. Returns 1/0.

**Parameters :**
- `SourceBank` — AMOS bank number of the required format.
- `CacheBank` — AMOS bank number of the required format.
- `IconID` — icon ID starting at 1.

**Return / effect —** Numeric function. For status commands, `1` indicates success and `0` a failed/rejected call; use the description for data getters and special cases.

**Sample call :**
```amos
_OK=Aga F Chip Stage(11,12,1)
```
*Isolated fragment: create the required screen/bank and check status before continuing.*
[Public contract and further details](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/ab9c8a0569587ae864a8d3c04a7677651c862b7c/README.md).

### 054. Aga F Icon Capture {#cmd-054}

**AMOS form :** Numeric function (assign result)

```amos
_OK=Aga F Icon Capture(Bank,IconID,X,Y)
```

**Purpose and behaviour —** Captures a fully included 16×16 rectangle from Safe 1..8-plane back buffer into existing FICON8 slot; unused high planes zero-filled. Returns 1/0.

**Parameters :**
- `Bank` — live AMOS bank number unless pointer form is specified.
- `IconID` — destination ID of an existing icon, starting at 1.
- `X` — pixel coordinate (source/destination per its name).
- `Y` — pixel coordinate (source/destination per its name).

**Return / effect —** Numeric function. For status commands, `1` indicates success and `0` a failed/rejected call; use the description for data getters and special cases.

**Sample call :**
```amos
_OK=Aga F Icon Capture(11,1,32,32)
```
*Isolated fragment: create the required screen/bank and check status before continuing.*
[Public contract and further details](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/ab9c8a0569587ae864a8d3c04a7677651c862b7c/README.md).

### 061. Aga Cache Blit {#cmd-061}

**AMOS form :** Numeric function (assign result)

```amos
_OK=Aga Cache Blit(CacheBank,X,Y,Mode)
```

**Purpose and behaviour —** Blitter-renders a 16×16×8 AGPC v1/v2 cache (360 bytes) in genuine Chip RAM to an indexed 1–8-plane destination, with DB and Safe back page. Storage remains eight-plane; any source colour not representable at destination depth is rejected before writing, even if masked (no truncation). Mode 0 opaque, mode 1 independent mask, not pen-zero transparency. Signed X/Y, clipping to actual geometry, v2 ModeID checked, WaitBlit. Returns 1 or 0, no implicit Swap. Do not confuse with FICON/FICHIP. [Alpha.28 contract](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/ab9c8a0569587ae864a8d3c04a7677651c862b7c/docs/G015_RESIDUAL_AGPC_PLAYFIELD_2026-12-15.md) · [B/C qualification](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/ab9c8a0569587ae864a8d3c04a7677651c862b7c/docs/G015_ALPHA28_LAST_GOOD_PROMOTION_2026-12-15.md).

**Parameters :**
- `CacheBank` — number of a valid AGPC bank physically in Chip RAM; one cache per bank.
- `X` — signed horizontal destination position, in pixels.
- `Y` — signed vertical destination position, in pixels.
- `Mode` — 0 opaque; 1 mask independent of colour index.

**Return / effect —** Numeric function. For status commands, `1` indicates success and `0` a failed/rejected call; use the description for data getters and special cases.

**Sample call :**
```amos
_OK=Aga Cache Blit(16,32,32,1)
```
*Isolated fragment: create the required screen/bank and check status before continuing.*
[Public contract and further details](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/ab9c8a0569587ae864a8d3c04a7677651c862b7c/README.md).

## 9. CBlocks and background restoration {#ch-09}

### Capabilities and limits

| Area | Capability / limit of API 0.15 |
|---|---|
| Bank | Free DATA 5..65535, one AGACBLK v1 block per bank, genuinely Chip. Same-size/depth recapture possible; foreign bank rejected. |
| Geometry | Checked axes and coordinates up to 32767; rectangle entirely on screen, no clipping. The 1 MiB budget remains. |
| Alignment | Methods 0 CPU8 / 2 Blitter: X and W multiples of 8 on capture; 1 CPU16: multiples of 16. Draw: X aligned per method and compatible width. |
| Size | 40+Depth×2×ceil(W/16)×H bytes, 1 MiB bank budget. DMA padding outside logical rectangle. |
| Restore | Opaque including pen 0; captured position retained. No block history, Erase releases bank. |

**Usage guidance —** Capture/restore on the correct Safe physical page, obey method and alignment. No implicit Swap.

**Qualification —** G5-P3 integrated; axes 32767 CPU-tested, alignment, off-screen refusal and 1 MiB budget retained. Alpha.20 CBlock B/C path, not exhaustive validation at all sizes.

**Sources for limits :** [M18_CBLOCK_DESIGN.md](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/7ea7234c7723d9d5afa317659b47c812628c1fa8/docs/M18_CBLOCK_DESIGN.md) · [G5_CBLOCK_GEOMETRY_2026-12-07.md](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/7ea7234c7723d9d5afa317659b47c812628c1fa8/docs/G5_CBLOCK_GEOMETRY_2026-12-07.md)

**Command entries (3)**

### 055. Aga C Block Capture {#cmd-055}

**AMOS form :** Numeric function (assign result)

```amos
_OK=Aga C Block Capture(Bank,X,Y,Width,Height,Method)
```

**Purpose and behaviour —** Captures uncompressed planar data into an AGACBLK bank physically resident in Chip RAM. Method selects the CPU/Blitter path under its contract; returns 1/0.

**Parameters :**
- `Bank` — live AMOS bank number unless pointer form is specified.
- `X` — pixel coordinate (source/destination per its name).
- `Y` — pixel coordinate (source/destination per its name).
- `Width` — positive pixel width.
- `Height` — positive pixel height.
- `Method` — transfer method: 0 CPU8, 1 CPU16, 2 Blitter for CBlock.

**Return / effect —** Numeric function. For status commands, `1` indicates success and `0` a failed/rejected call; use the description for data getters and special cases.

**Important note —** The AGACBLK destination bank must reside in actual Chip RAM.

**Sample call :**
```amos
_OK=Aga C Block Capture(14,32,32,16,16,2)
```
*Isolated fragment: create the required screen/bank and check status before continuing.*
[Public contract and further details](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/ab9c8a0569587ae864a8d3c04a7677651c862b7c/README.md).

### 056. Aga C Block Draw {#cmd-056}

**AMOS form :** Numeric function (assign result)

```amos
_OK=Aga C Block Draw(Bank,X,Y,Method)
```

**Purpose and behaviour —** Restores an opaque AGACBLK CBlock at X/Y, including palette index zero. Method 0 CPU8, 1 CPU16, 2 Blitter; respect 8/16-pixel X alignment; returns 1/0.

**Parameters :**
- `Bank` — live AMOS bank number unless pointer form is specified.
- `X` — pixel coordinate (source/destination per its name).
- `Y` — pixel coordinate (source/destination per its name).
- `Method` — transfer method: 0 CPU8, 1 CPU16, 2 Blitter for CBlock.

**Return / effect —** Numeric function. For status commands, `1` indicates success and `0` a failed/rejected call; use the description for data getters and special cases.

**Sample call :**
```amos
_OK=Aga C Block Draw(14,64,64,2)
```
*Isolated fragment: create the required screen/bank and check status before continuing.*
[Public contract and further details](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/ab9c8a0569587ae864a8d3c04a7677651c862b7c/README.md).

### 057. Aga C Block Restore {#cmd-057}

**AMOS form :** Numeric function (assign result)

```amos
_OK=Aga C Block Restore(Bank,Method)
```

**Purpose and behaviour —** Restores a Chip CBlock at its recorded capture position. Method 0 CPU8, 1 CPU16, 2 Blitter; release the bank with Erase Bank; returns 1/0.

**Parameters :**
- `Bank` — live AMOS bank number unless pointer form is specified.
- `Method` — transfer method: 0 CPU8, 1 CPU16, 2 Blitter for CBlock.

**Return / effect —** Numeric function. For status commands, `1` indicates success and `0` a failed/rejected call; use the description for data getters and special cases.

**Sample call :**
```amos
_OK=Aga C Block Restore(14,2)
```
*Isolated fragment: create the required screen/bank and check status before continuing.*
[Public contract and further details](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/ab9c8a0569587ae864a8d3c04a7677651c862b7c/README.md).

## 10. AGA software Bobs and Batch drawing {#ch-10}

### Capabilities and limits

| Area | Capability / limit of API 0.15 |
|---|---|
| Persistent Bobs | 64 simultaneous objects maximum, IDs 1..64; N=0 reserved for global limit. 64 retained for 0.15; 128-Bob project cancelled 12 Dec 2026. |
| Prepared banks | 256 AGBO banks maximum in Chip registry. The 257th is rejected before allocation; fix integrated since alpha.26, CPU-verified (255/256/257, release/reinsert). Available memory may reduce practical capacity. |
| AGBO v1 | DATA 5..65535, 0..4096 images per bank, stable IDs 1..4096. No renumbering after Del or overwrite by Ins. |
| Geometry | Axes 1..32767 px, max area 4,194,304 pixels per image, 1..8 planes; source depth ≤ destination (Mixed Depth alpha.34) for AGBO drawing. Inclusive capture corners in Safe page. |
| Positions / limits | Signed Bob X/Y -32768..32767; X/Y/I=-32769 missing. Limit Bob N=0 global or 1..64, signed X/Y, positive W/H; four zeros clear. Intersects screen, far edges excluded. |
| Memory budgets | AGBO payload 32 bytes..16 MiB (32+40×N+pixels+masks); 16 MiB stage; B8 background 2 MiB per page. Free Chip may limit well before these caps. |
| Pixels / mask | Per-plane AGBO stride 2×ceil(W/16), 2..4096 bytes/row; even physical destination stride ≤28670 (graphics/Blitter guard). Pen 0 opaque without mask; Bob Planes 0..255, default 255; 0 preserves all planes without changing collision. |
| Modes | Priority 0..3; Flip 0..3; collision 0 rectangle/1 pixels, distinct Bob–Bob IDs; Auto Update 0/1, configure on CLEAN. |
| Independent Batch | 1..65535 BOB1 descriptors per call, DATA 5..65535, exact payload 16+20×Count (max 1,310,716 bytes). AGAPIC/FICON; no persistent slot or automatic background save. |

**Usage guidance —** Select AGBO, capture/edit outside engaged frame, create Bobs, choose manual or Auto Update. Bob Bank Free releases owned cache and disables affected Bobs without erasing AGBO. Do not present a DIRTY frame. Batch and Bob Blit replace neither Update nor per-page backgrounds; Batch failure does not prove full rollback.

**Qualification —** G5-P1/P4b integrated: axes 32767 and Batch Count 65535 subject to MULU.W and real length (513/1024 CPU-rendered, not 65535 successful draws). Alpha.26 B/C and visual PASS on two geometries, 64 Bobs + two simple sprites + RGB24 Copper and six Swaps; stable Chip/Fast at measurement points. Limits 64 Bobs, 256 prepared banks, 4096 images, 16 MiB/bank, 4,194,304 pixels/image, 2 MiB/page unchanged. Rejection of the 65th Bob, 257th bank and ABA cases CPU-covered; no native test at 256 banks. [G5/G6 B/C alpha.26](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/d364b5347074601fc27ddaa016fbaad2f6c65826/docs/M19_G5G6_ALPHA26_NATIVE_BC_2026-12-14.md) · [AGBO bank events](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/d364b5347074601fc27ddaa016fbaad2f6c65826/docs/G5_AGBO_ALPHA26_AMOS_BANK_EVENTS_2026-12-14.md).

### Bank changes and already registered Bobs

A persistent Bob retains the identity of its source bank: logical number, payload stamp and generation. Selecting another bank with `Aga Bob Bank` does not reassign existing Bobs. AMOS bank-change notifications invalidate caches; actual length is also checked (for example Bank Shrink without notification). Do not Poke a bank in use or bypass generation checks.

After a `Bank Swap` affecting active AGBO sources, **explicitly re-register affected Bobs before the next Draw/Update** (also before Swap if Auto Update is active):

- To follow bank numbers, select the same numbers, then call `Aga Bob` again for each affected object.
- To keep the original physical images, select the corresponding new numbers and call `Aga Bob` again with their IDs, positions and images.

Perform these changes outside a frame transaction, in CLEAN state. No automatic rebinding: a stale identity can cause Draw/Update=0, DIRTY and Swap refusal. In that case stop the frame and close/reopen the screen; do not try to repair after the refusal by forcing Swap. Similar precautions apply to Erase, bank replacement/loading and shrinking. The stamp protects identity; direct writes and third-party notifications are not guaranteed safe. Both Bank Swap policies have alpha.26 CPU evidence and passed in the alpha.27 functional B/C campaign. [Promotion logs](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/2278647bcd46f70c4f8060d161a903decedd8f82/docs/G015_ALPHA27_LAST_GOOD_PROMOTION_2026-12-14.md). [Bank Swap/rebinding](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/d364b5347074601fc27ddaa016fbaad2f6c65826/docs/G5_AGBO_ALPHA26_BANK_SWAP_REBIND_2026-12-14.md) · [AGBO bank events](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/d364b5347074601fc27ddaa016fbaad2f6c65826/docs/G5_AGBO_ALPHA26_AMOS_BANK_EVENTS_2026-12-14.md) · [G0–G6 alpha.27](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/d364b5347074601fc27ddaa016fbaad2f6c65826/tests/current/README.md).

**Sources for limits :** [M19_P0A_ABK_FORMAT_2026-11-15.md](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/7ea7234c7723d9d5afa317659b47c812628c1fa8/docs/M19_P0A_ABK_FORMAT_2026-11-15.md) · [M19_P2C_BOB_PLANES_MODEL.md](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/7ea7234c7723d9d5afa317659b47c812628c1fa8/docs/M19_P2C_BOB_PLANES_MODEL.md) · [G5_BOB_GEOMETRY_2026-12-07.md](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/7ea7234c7723d9d5afa317659b47c812628c1fa8/docs/G5_BOB_GEOMETRY_2026-12-07.md) · [G5_BATCH_WORD_CAPACITY_2026-12-08.md](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/7ea7234c7723d9d5afa317659b47c812628c1fa8/docs/G5_BATCH_WORD_CAPACITY_2026-12-08.md) · [GENERALISATION_API_0_15.md](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/7ea7234c7723d9d5afa317659b47c812628c1fa8/docs/GENERALISATION_API_0_15.md)

**Single-PF Mixed Depth (since alpha.34) —** AGBO and AGAPIC: source ≤ destination, indices preserved; extra selected planes zeroed on opaque pixels, transparent pixels and unselected planes preserved. Deeper source refused before writing. Equal-depth Blitter, mixed-depth MC68020 CPU path; no speed guarantee. [Mixed Depth](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/b710eedc774d2de7d6acad1c6e957e4bc3f7649c/docs/MIXED_DEPTH_ALPHA34_BC_2026-12-22.md).

**Command entries (23)**

### 062. Aga Bob Bank {#cmd-062}

**DPF2G: one-shot Bob route; capture at logical depth and native Chip cache for Blit. No persistent Bobs; PF2 cannot be written after publication.**

**AMOS form :** Statement (no assignment)

```amos
Aga Bob Bank _BANK
```

**Purpose and behaviour —** Selects or prepares an AGBO v1 bank by number (5–65535). The bank may be empty; this statement has no function return.

**Parameters :**
- `_BANK` — AGBO DATA bank number.

**Return / effect —** Statement with no result; do not assign it to a variable.

**Important note —** A populated bank can require immediate Chip staging; refusal retains the previous selection. Do not exceed 256 prepared banks. Selection alone does not reassign existing Bobs.

**Sample call :**
```amos
Aga Bob Bank 24
```
[Public contract and further details](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/ab9c8a0569587ae864a8d3c04a7677651c862b7c/README.md).

### 063. Aga Bob Bank Free {#cmd-063}

**AMOS form :** Statement (no assignment)

```amos
Aga Bob Bank Free _BANK
```

**Purpose and behaviour —** Releases the Chip cache tied to an AGBO bank and disables its dependent Bobs when the frame is CLEAN. Does not arbitrarily destroy other banks; no return value.

**Parameters :**
- `_BANK` — AGBO DATA bank number.

**Return / effect —** Statement with no result; do not assign it to a variable.

**Sample call :**
```amos
Aga Bob Bank Free 24
```

### 064. Get AGA Bob {#cmd-064}

**DPF2G: one-shot Bob route; capture at logical depth and native Chip cache for Blit. No persistent Bobs; PF2 cannot be written after publication.**

**AMOS form :** Statement (no assignment)

```amos
Get AGA Bob _I,_X1,_Y1,_X2,_Y2
```

**Purpose and behaviour —** Captures image ID 1–4096 into the selected AGBO bank using inclusive back-buffer corners. Example: (0,0) to (31,31) yields 32×32. Statement without a return value.

**Parameters :**
- `_I` — target AGBO image ID, 1..4096.
- `_X1` — inclusive rectangle left X.
- `_Y1` — inclusive rectangle top Y.
- `_X2` — inclusive rectangle right X.
- `_Y2` — inclusive rectangle bottom Y.

**Return / effect —** Statement with no result; do not assign it to a variable.

**Important note —** `X1,Y1,X2,Y2` are inclusive; (0,0)–(31,31) gives 32×32.

**Sample call :**
```amos
Get AGA Bob 1,0,0,31,31
```
[Public contract and further details](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/ab9c8a0569587ae864a8d3c04a7677651c862b7c/README.md).

### 065. Make AGA Bob Mask {#cmd-065}

**DPF2G: one-shot Bob route; capture at logical depth and native Chip cache for Blit. No persistent Bobs; PF2 cannot be written after publication.**

**AMOS form :** Statement (no assignment)

```amos
Make AGA Bob Mask _I,_C
```

**Purpose and behaviour —** Builds or replaces the transparency mask of an existing AGBO image: pixels of palette index C become transparent. Statement without a return value.

**Parameters :**
- `_I` — existing AGBO image ID, 1..4096.
- `_C` — palette index to make transparent.

**Return / effect —** Statement with no result; do not assign it to a variable.

**Sample call :**
```amos
Make AGA Bob Mask 1,0
```

### 066. No AGA Bob Mask {#cmd-066}

**AMOS form :** Statement (no assignment)

```amos
No AGA Bob Mask _I
```

**Purpose and behaviour —** Removes an AGBO image's transparency mask so all pixels become opaque, including palette index zero. Statement without a return value.

**Parameters :**
- `_I` — AGBO image ID whose mask is removed.

**Return / effect —** Statement with no result; do not assign it to a variable.

**Important note —** Without a mask, palette-index-0 pixels become opaque.

**Sample call :**
```amos
No AGA Bob Mask 1
```

### 067. Aga Bob Blit {#cmd-067}

**DPF2G: one-shot Bob route; capture at logical depth and native Chip cache for Blit. No persistent Bobs; PF2 cannot be written after publication.**

**AMOS form :** Numeric function (assign result)

```amos
_OK=Aga Bob Blit(_I,_X,_Y)
```

**Purpose and behaviour —** Immediately draws selected AGBO image I at signed X/Y into the back buffer, without registering a persistent Bob. Returns 1/0.

**Parameters :**
- `_I` — AGBO image ID to display.
- `_X` — signed draw position X.
- `_Y` — signed draw position Y.

**Return / effect —** Numeric function. For status commands, `1` indicates success and `0` a failed/rejected call; use the description for data getters and special cases.

**Sample call :**
```amos
_OK=Aga Bob Blit(1,32,32)
```
*Isolated fragment: create the required screen/bank and check status before continuing.*
[Public contract and further details](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/ab9c8a0569587ae864a8d3c04a7677651c862b7c/README.md).

### 068. Aga Bob {#cmd-068}

**AMOS form :** Statement (no assignment)

```amos
Aga Bob _N,_X,_Y,_I
```

**Purpose and behaviour —** Declares or moves a persistent Bob ID 1–64 with image I from an identified AGBO bank. X/Y coordinates are signed. Statement without a return value.

**Parameters :**
- `_N` — persistent Bob ID, 1..64.
- `_X` — signed Bob X position.
- `_Y` — signed Bob Y position.
- `_I` — AGBO image ID, 1..4096.

**Return / effect —** Statement with no result; do not assign it to a variable.

**Important note —** Re-register after a bank-number/identity change (especially Bank Swap), before Draw/Update. ID 1..64; no 65th persistent Bob.

**Sample call :**
```amos
Aga Bob 1,32,32,1
```
[Public contract and further details](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/ab9c8a0569587ae864a8d3c04a7677651c862b7c/README.md).

### 069. Aga Bob Off {#cmd-069}

**AMOS form :** Statement (no assignment)

```amos
Aga Bob Off _N
```

**Purpose and behaviour —** Disables persistent Bob N (1–64), without immediate clearing, drawing or Swap. Statement without a return value.

**Parameters :**
- `_N` — persistent Bob ID to deactivate, 1..64.

**Return / effect —** Statement with no result; do not assign it to a variable.

**Sample call :**
```amos
Aga Bob Off 1
```

### 070. Aga Bob Draw {#cmd-070}

**AMOS form :** Numeric function (assign result)

```amos
_OK=Aga Bob Draw
```

**Purpose and behaviour —** Draws active persistent Bobs into the Safe back buffer in priority order. Does not implicitly present the frame; returns 1/0.

**Return / effect —** Numeric function. For status commands, `1` indicates success and `0` a failed/rejected call; use the description for data getters and special cases.

**Important note —** A stale AGBO identity causes preflight refusal before drawing. After failure and DIRTY, Swap is blocked until actual closure; rebinding must precede the first Draw.

**Sample call :**
```amos
_OK=Aga Bob Draw
```
*Isolated fragment: create the required screen/bank and check status before continuing.*
[Public contract and further details](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/ab9c8a0569587ae864a8d3c04a7677651c862b7c/README.md).

### 071. Aga Bob Clear {#cmd-071}

**AMOS form :** Numeric function (assign result)

```amos
_OK=Aga Bob Clear
```

**Purpose and behaviour —** Restores the saved background of the physical Safe back page. Does not assume the two pages share one background; returns 1/0.

**Return / effect —** Numeric function. For status commands, `1` indicates success and `0` a failed/rejected call; use the description for data getters and special cases.

**Sample call :**
```amos
_OK=Aga Bob Clear
```
*Isolated fragment: create the required screen/bank and check status before continuing.*
[Public contract and further details](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/ab9c8a0569587ae864a8d3c04a7677651c862b7c/README.md).

### 072. Aga Bob Update {#cmd-072}

**AMOS form :** Numeric function (assign result)

```amos
_OK=Aga Bob Update
```

**Purpose and behaviour —** Prevalidates images, restores the relevant backgrounds and draws active Bobs on the physical back page. Returns 1/0; presentation is not implicit.

**Return / effect —** Numeric function. For status commands, `1` indicates success and `0` a failed/rejected call; use the description for data getters and special cases.

**Important note —** Source checks precede frame preparation. After a DIRTY failure, do not present the page or retry Update to hide the failure: close and reopen.

**Sample call :**
```amos
_OK=Aga Bob Update
```
*Isolated fragment: create the required screen/bank and check status before continuing.*
[Public contract and further details](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/ab9c8a0569587ae864a8d3c04a7677651c862b7c/README.md).

### 073. Aga Bob Priority {#cmd-073}

**AMOS form :** Numeric function (assign result)

```amos
_OK=Aga Bob Priority(Mode)
```

**Purpose and behaviour —** Sets drawing order: 0 ascending ID, 1 ascending Y then ID, 2 descending ID, 3 descending Y then ID. Returns 1/0.

**Parameters :**
- `Mode` — 0 ascending ID; 1 ascending Y/ID; 2 descending ID; 3 descending Y/ID.

**Return / effect —** Numeric function. For status commands, `1` indicates success and `0` a failed/rejected call; use the description for data getters and special cases.

**Important note —** Priority: 0 ascending ID; 1 ascending Y then ID; 2 descending ID; 3 descending Y then ID.

**Sample call :**
```amos
_OK=Aga Bob Priority(1)
```
*Isolated fragment: create the required screen/bank and check status before continuing.*
[Public contract and further details](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/ab9c8a0569587ae864a8d3c04a7677651c862b7c/README.md).

### 074. Aga Limit Bob {#cmd-074}

**AMOS form :** Numeric function (assign result)

```amos
_OK=Aga Limit Bob(N,X,Y,W,H)
```

**Purpose and behaviour —** Sets a global limit (N=0) or a per-Bob limit (N=1–64), using signed origin and positive dimensions. Half-open region [X,X+W) × [Y,Y+H). Returns 1/0.

**Parameters :**
- `N` — 0 for global limit; 1–64 for per-Bob limit.
- `X` — limit rectangle X origin.
- `Y` — limit rectangle Y origin.
- `W` — positive width of limit rectangle.
- `H` — positive height of limit rectangle.

**Return / effect —** Numeric function. For status commands, `1` indicates success and `0` a failed/rejected call; use the description for data getters and special cases.

**Important note —** Limit rectangle: `[X,X+W) × [Y,Y+H)`; N=0 global, N=1..64 individual.

**Sample call :**
```amos
_OK=Aga Limit Bob(0,0,0,320,256)
```
*Isolated fragment: create the required screen/bank and check status before continuing.*
[Public contract and further details](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/ab9c8a0569587ae864a8d3c04a7677651c862b7c/README.md).

### 075. Aga Del Bob {#cmd-075}

**AMOS form :** Numeric function (assign result)

```amos
_OK=Aga Del Bob(Bank,First,Last)
```

**Purpose and behaviour —** Deletes AGBO images with IDs from First through Last inclusive. Remaining IDs stay stable; editing is disallowed during an engaged frame. Returns 1/0.

**Parameters :**
- `Bank` — live AMOS bank number unless pointer form is specified.
- `First` — first image ID to delete, inclusive.
- `Last` — last image ID to delete, inclusive.

**Return / effect —** Numeric function. For status commands, `1` indicates success and `0` a failed/rejected call; use the description for data getters and special cases.

**Sample call :**
```amos
_OK=Aga Del Bob(24,2,4)
```
*Isolated fragment: create the required screen/bank and check status before continuing.*
[Public contract and further details](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/ab9c8a0569587ae864a8d3c04a7677651c862b7c/README.md).

### 076. Aga Ins Bob {#cmd-076}

**AMOS form :** Numeric function (assign result)

```amos
_OK=Aga Ins Bob(Bank,Image,W,H,Depth)
```

**Purpose and behaviour —** Inserts a transparent AGBO image slot at an available image ID, with dimensions W/H and depth of 1–8 bitplanes. Returns 1/0.

**Parameters :**
- `Bank` — live AMOS bank number unless pointer form is specified.
- `Image` — free image ID to create.
- `W` — image width in pixels.
- `H` — image height in pixels.
- `Depth` — image bitplane depth, 1–8.

**Return / effect —** Numeric function. For status commands, `1` indicates success and `0` a failed/rejected call; use the description for data getters and special cases.

**Sample call :**
```amos
_OK=Aga Ins Bob(24,2,16,16,8)
```
*Isolated fragment: create the required screen/bank and check status before continuing.*
[Public contract and further details](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/ab9c8a0569587ae864a8d3c04a7677651c862b7c/README.md).

### 077. Aga Bob Col {#cmd-077}

**AMOS form :** Numeric function (assign result)

```amos
_C=Aga Bob Col(_A,_B,_MODE)
```

**Purpose and behaviour —** Tests two distinct active persistent Bobs: mode 0 visible rectangles, mode 1 visible pixel masks. Returns 1 collision, 0 no collision, -1 invalid request.

**Parameters :**
- `_A` — first active persistent Bob ID, 1–64.
- `_B` — distinct second active persistent Bob ID, 1–64.
- `_MODE` — 0 visible rectangle; 1 visible masks.

**Return / effect —** 1 = collision; 0 = none; −1 = rejected.

**Important note —** Mode 0 = visible boxes; 1 = visible pixel masks; unlike `Aga Rect Overlap`.

**Sample call :**
```amos
_C=Aga Bob Col(1,2,1)
```
*Isolated fragment: create the required screen/bank and check status before continuing.*
[Public contract and further details](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/ab9c8a0569587ae864a8d3c04a7677651c862b7c/README.md).

### 078. Aga Bob Flip {#cmd-078}

**AMOS form :** Numeric function (assign result)

```amos
_OK=Aga Bob Flip(_N,_MODE)
```

**Purpose and behaviour —** Changes Bob N orientation: 0 normal, 1 horizontal mirror, 2 vertical mirror, 3 both axes. Keeps X/Y anchor; returns 1/0.

**Parameters :**
- `_N` — active persistent Bob, 1–64.
- `_MODE` — 0 normal; 1 horizontal; 2 vertical; 3 H+V.

**Return / effect —** Numeric function. For status commands, `1` indicates success and `0` a failed/rejected call; use the description for data getters and special cases.

**Important note —** Mode 0 normal, 1 horizontal, 2 vertical, 3 both; mind the hotspot.

**Sample call :**
```amos
_OK=Aga Bob Flip(1,1)
```
*Isolated fragment: create the required screen/bank and check status before continuing.*
[Public contract and further details](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/ab9c8a0569587ae864a8d3c04a7677651c862b7c/README.md).

### 079. Aga Bob Planes {#cmd-079}

**AMOS form :** Numeric function (assign result)

```amos
_OK=Aga Bob Planes(_N,_MASK)
```

**Purpose and behaviour —** Selects destination planes written by Bob N using an 8-bit mask (0–255). Plane selection differs from the AGBO transparency mask. Returns 1/0.

**Parameters :**
- `_N` — active persistent Bob, 1–64.
- `_MASK` — destination bitplane mask, 0–255.

**Return / effect —** Numeric function. For status commands, `1` indicates success and `0` a failed/rejected call; use the description for data getters and special cases.

**Important note —** Bits 0..7 select destination planes; 255 = all planes.

**Sample call :**
```amos
_OK=Aga Bob Planes(1,255)
```
*Isolated fragment: create the required screen/bank and check status before continuing.*
[Public contract and further details](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/ab9c8a0569587ae864a8d3c04a7677651c862b7c/README.md).

### 080. Aga Bob Auto Update {#cmd-080}

**AMOS form :** Numeric function (assign result)

```amos
_OK=Aga Bob Auto Update(_MODE)
```

**Purpose and behaviour —** Mode 1 updates/prepares Bobs on each Aga Swap; mode 0 restores manual operation. Changing mode requires a clean frame; returns 1/0.

**Parameters :**
- `_MODE` — 0: manual (default); 1: automatic before Swap.

**Return / effect —** Numeric function. For status commands, `1` indicates success and `0` a failed/rejected call; use the description for data getters and special cases.

**Important note —** Automatic mode prepares Bobs just before `Aga Swap`; do not blindly issue an extra manual Update.

**Sample call :**
```amos
_OK=Aga Bob Auto Update(1)
```
*Isolated fragment: create the required screen/bank and check status before continuing.*
[Public contract and further details](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/ab9c8a0569587ae864a8d3c04a7677651c862b7c/README.md).

### 081. Aga X Bob {#cmd-081}

**AMOS form :** Numeric function (assign result)

```amos
_X=Aga X Bob(_N)
```

**Purpose and behaviour —** Reads signed X position of active persistent Bob N. Returns -32769 when missing, disabled or unavailable; no drawing side effect.

**Parameters :**
- `_N` — active Bob ID, 1–64.

**Return / effect —** X coordinate; −32769 = unavailable Bob.

**Sample call :**
```amos
_X=Aga X Bob(1)
```
*Isolated fragment: create the required screen/bank and check status before continuing.*

### 082. Aga Y Bob {#cmd-082}

**AMOS form :** Numeric function (assign result)

```amos
_Y=Aga Y Bob(_N)
```

**Purpose and behaviour —** Reads signed Y position of active persistent Bob N. Returns -32769 when missing, disabled or unavailable; no drawing side effect.

**Parameters :**
- `_N` — active Bob ID, 1–64.

**Return / effect —** Y coordinate; −32769 = unavailable Bob.

**Sample call :**
```amos
_Y=Aga Y Bob(1)
```
*Isolated fragment: create the required screen/bank and check status before continuing.*

### 083. Aga I Bob {#cmd-083}

**AMOS form :** Numeric function (assign result)

```amos
_I=Aga I Bob(_N)
```

**Purpose and behaviour —** Reads image ID (1–4096) of active Bob N. Returns -32769 if missing, OFF or unavailable; no drawing side effect.

**Parameters :**
- `_N` — active Bob ID, 1–64.

**Return / effect —** image ID; −32769 = unavailable Bob.

**Sample call :**
```amos
_I=Aga I Bob(1)
```
*Isolated fragment: create the required screen/bank and check status before continuing.*

### 060. Aga Bob Batch {#cmd-060}

**AMOS form :** Numeric function (assign result)

```amos
_OK=Aga Bob Batch(DescriptorBank,Count)
```

**Purpose and behaviour —** Draws 1..65535 BOB1 descriptors in order from a DATA bank into the Safe inactive page; exact size 16+20×Count, AGAPIC/FICON backends. Independent of persistent Bobs; returns 1/0.

**Parameters :**
- `DescriptorBank` — DATA bank containing BOB1 descriptors.
- `Count` — descriptor count, 1..65535; exact bank length required.

**Return / effect —** Numeric function. For status commands, `1` indicates success and `0` a failed/rejected call; use the description for data getters and special cases.

**Sample call :**
```amos
_OK=Aga Bob Batch(15,4)
```
*Isolated fragment: create the required screen/bank and check status before continuing.*
[Public contract and further details](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/ab9c8a0569587ae864a8d3c04a7677651c862b7c/README.md).

## 11. AGA hardware sprites {#ch-11}

**Experimental status:** 18 commands, 19 signatures, excluded from 0.14.1. No Sprite route in DPF. Historical evidence does not exhaustively qualify DPF2G.

Sprites are hardware DMA objects independent of the playfield and its double-buffer pages. They are neither AGBO software Bobs nor native AMOS OCS sprites. The supported mode is **classic, Intuition-cooperative**.

### Capabilities and limits — configuration

- AGA Amiga, MC68020/68EC020 minimum; compatible private indexed screen, actual geometry for clipping and collisions. 320×256 PAL LowRes was the historical S3a.2 case; dynamic G4 is integrated. OS profiles, modes and available resources remain guarded; no generalization to HAM/EHB, dual playfield or RTG. RGB24 coexistence qualified in progressive PAL 320×256 and 352×288, 256 colours.
- graphics.library V39 minimum; V39/V40/V47 modelled in Gate A, WinUAE V40.24 context for native qualification. No arbitrary upper version ceiling; availability depends on context guards.
- Reject foreign Sprite resources and incompatible context. A user Copper list is admissible only under the guarded G6 profile with simple sprites (chapter 5); attached objects are outside coexistence contract. Do not change FMODE, BPLCON2/4, Copper/DMA or OS descriptors. Prepare palette and priority before Show.
- Channel 0 remains reserved for the system. Hiding the pointer (`Aga Mouse Cursor(0)`) does not release channel 0 or guarantee channel 1. **No eighth hardware sprite, exclusive mode or raster multiplexing**.

**Playfield — variable geometry:** since alpha.28, `Aga Sprite Playfield` uses the actual ModeID, geometry and depth of the private indexed screen. No fixed PAL 320×256×8 restriction; the mode must advertise sprite and priority-change capabilities through graphics.library, with consistent ViewPort and LOF/SHF Copper checks if interlaced. Before Double Buffer, user Copper and active Sprites; HAM/EHB/Dual Playfield and foreign contexts rejected. This does not promise that every mode permits every Sprite command. V2 B/C: 55 settings across 11 PAL LowRes/HiRes configurations including two Lace, covering 1..8 planes; Sprite scenes executed, no independent visual measurement. [Alpha.28 report](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/ab9c8a0569587ae864a8d3c04a7677651c862b7c/docs/G015_ALPHA28_LAST_GOOD_PROMOTION_2026-12-15.md).

### Capacity and colours

| Type | Width (px) | Height (px) | Colours per image | Channels |
|---|---|---|---|---|
| Simple (2 planes) | 16 / 32 / 64 | 1 to 256 | 3 opaque + transparent | 1 |
| Attached (4 planes) | 16 / 32 / 64 | 1 to 256 | 15 opaque + transparent | 2, aligned pair |

DMA width is **common to all active objects**. To change it, retire every sprite and show again at the new width if context allows. Heights may differ between objects. The 64 logical IDs are not 64 channels; a bank stores up to 4096 images (16 MiB maximum payload).

| Active attached | Max simple on 2..7 | Max simple with channel 1 | Conditional total |
|---:|---:|---:|---:|
| 0 | 6 | 7 | 7 |
| 1 | 4 | 5 | 6 |
| 2 | 2 | 3 | 5 |
| 3 | 0 | 1 | 4 |

These maxima assume compatible palettes, available channels and unfragmented pairs. An attached object cannot use two isolated channels. No automatic migration. Channel 1 is an **AUTO-only, simple 2-plane fallback**, conditional on OS reservation, pointer, pens 17..19 and width. On refusal, reduce the scene or use a Bob.

| Requested layer | Channels | Screen pens for simple |
|---|---|---|
| 0 (AUTO) | 2..7 then conditional 1 | Pair-dependent; 17..19 for 1 |
| 1 (front) | 2/3 | 21..23 |
| 2 | 4/5 | 25..27 |
| 3 (rear) | 6/7 | 29..31 |

Attached objects use pens **17..31** regardless of pair; two simple objects in one pair share three colours. Local RGB24 colours must match the screen pens used exactly and in order. The extension does not rewrite them on Show: prepare `Aga Palette Set` or load a compatible palette. Object palettes may overlap: they are not independent. Channel 1 requires already compatible pointer colours; never change them to force its acquisition.

**Banks and positions:** AGSP v1 DATA 5..65535, 0..4096 images per bank, image IDs 1..4096, payload 32 bytes..16 MiB. Object IDs 1..64 independent of channel; N=0 reserved for global limit. Signed LONG anchor X/Y; signed hotspot -32768..32767; overflow rejected.

**With Copper:** table maxima refer to classic operation without user Copper. Guarded G6 coexistence remains limited to simple sprites, with pointer and sprite colours protected. Two simple sprites + 64 Bobs + RGB24 Copper passed B/C and visual on alpha.26; this does not establish seven simultaneous simple sprites with Copper. [G5/G6 B/C alpha.26](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/d364b5347074601fc27ddaa016fbaad2f6c65826/docs/M19_G5G6_ALPHA26_NATIVE_BC_2026-12-14.md).

### Prepare a sheet and AGSP bank

1. Prepare an indexed IFF/ILBM with RGB24 CMAP and a chosen transparent index. Load on the AGA screen; capture only when the inactive back buffer is Safe.
2. Select a free DATA bank, e.g. `Aga Sprite Bank 29` if 29 is free. Capture with `Get AGA Sprite`, inclusive corners. A 16×16 rectangle at the origin: `Get AGA Sprite 1,0,0,15,15,0`.
3. Exact source transparent index becomes local pen 0; opaque black stays opaque. Identical opaque RGB24 colours merge; distinct colours are numbered in first-occurrence order. No automatic quantisation or separate AGBO mask. Inspect with `Aga Sprite Palette`.
4. Edit hotspots before activation; save using `Save "SPRITES.ABK",29`, reload with `Load "SPRITES.ABK",29` into a free bank and select again. AGSP v1 is an AmBk DATA bank named AGASPRT, incompatible with OCS Sprite/Object and AGBO banks. Images may reside in Fast RAM; DMA streams are extension-managed Chip copies.

### Display, animation and cleanup

After Open, optionally set `Aga Sprite Playfield` **before Double Buffer and any Show**, then prepare colours and bank. Use distinct logical IDs 1..64 and test each `Aga Sprite` return for **=1** (a negative is a diagnostic, not success). Move by calling with the same image; animate by changing image ID while retaining compatible width, height, depth and palette. Off then Show to change type, geometry or pair. Off all objects to change width. Sprites need neither Bob drawing nor Swap for publication; playfield and Bobs retain their buffer rules. Pace with `Aga Wait Vbl` as required, without a 50 fps guarantee.

The hotspot defines the logical anchor. Flip retains that anchor; global and per-object limits apply on the next successful Show/Move/Flip, with screen clipping. Fully off-screen objects retain their channel. Mode 0 (visible rectangles) and mode 1 (opaque pixels) collisions do not depend on priority or occlusion. Mixed collisions use the published Sprite and the current logical Bob; complete successful Bob updates before querying for agreement with display.

Clean up with `Aga Sprite Off` or `Aga Sprite Bank Free` (check returns), then `Aga Screen Close` and `Amos To Front`. Bank Free does not erase the DATA bank. On uncertain state (-211) or cleanup refusal, stop the scene and use extension-managed closure; never directly free a DMA allocation. Under G6 coexistence, retire all sprites before `Aga Copper Off`, check return, then close the screen. See chapter 5.

**Historical B/C-qualified reference (campaign closed, do not rerun):** [SPRITE_PUBLIC.asc](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/7ea7234c7723d9d5afa317659b47c812628c1fa8/tests/current/SPRITE_PUBLIC.asc) and [AGSP_HOTSPOT_TEST.ABK](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/7ea7234c7723d9d5afa317659b47c812628c1fa8/tests/current/AGSP_HOTSPOT_TEST.ABK) in the same folder; [protocol](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/7ea7234c7723d9d5afa317659b47c812628c1fa8/tests/current/README.md), Merge ASCII import and real Compiler. Banks 24 and 29 plus a scratch bank 100..255 must be free. The campaign covers conditional seventh simple, mixtures, three attached, three widths, animation, clipping, collisions and cleanup. It does not prove physical hardware or a measured frame rate.

**Qualification —** Dynamic G4 integrated, targeted CPU evidence and alpha.20 campaign. G5/G6 alpha.26 qualifies two simple sprites + RGB24 Copper + 64 Bobs; S3a.2 seventh-channel evidence remains historical. 16/32/64 widths, 1..256 height, 6+1 channels and OS protection unchanged. [G5/G6 B/C alpha.26](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/d364b5347074601fc27ddaa016fbaad2f6c65826/docs/M19_G5G6_ALPHA26_NATIVE_BC_2026-12-14.md). Alpha.28 functionally qualifies variable Playfield (55 settings in 11 configurations per B/C execution); previous hardware capacity and coexistence evidence remains historical and separate. [Report](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/ab9c8a0569587ae864a8d3c04a7677651c862b7c/docs/G015_ALPHA28_LAST_GOOD_PROMOTION_2026-12-15.md).

**Sources for limits :** [M19_SPRITES_CLASSIC_ONLY_2026-12-06.md](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/7ea7234c7723d9d5afa317659b47c812628c1fa8/docs/M19_SPRITES_CLASSIC_ONLY_2026-12-06.md) · [M19_S3A2_POINTER_CHANNEL.md](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/7ea7234c7723d9d5afa317659b47c812628c1fa8/docs/M19_S3A2_POINTER_CHANNEL.md) · [M19_S1_AGSP_V1_FORMAT_2026-11-22.md](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/7ea7234c7723d9d5afa317659b47c812628c1fa8/docs/M19_S1_AGSP_V1_FORMAT_2026-11-22.md) · [G4_SPRITE_BOB_COPPER_VARIABLE_GEOMETRY_2026-12-07.md](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/7ea7234c7723d9d5afa317659b47c812628c1fa8/docs/G4_SPRITE_BOB_COPPER_VARIABLE_GEOMETRY_2026-12-07.md)

**Command entries (18)**

### 101. Aga Sprite Bank {#cmd-101}

**Status: experimental — 0.15 test API.**

**AMOS form :** Statement

```amos
Aga Sprite Bank _N
```

**Purpose, behaviour and limits —** Select or create an AMOS DATA AGSP bank; rejects foreign or invalid banks. No DMA allocation. Number 5..65535. Failed selection invalidates the former selection. AMOS statement: no accessible numeric return; check bank/image before use.

**Example call (fragment) :**
```amos
Aga Sprite Bank 29
```

### 102. Get AGA Sprite {#cmd-102}

**Status: experimental — 0.15 test API.**

**AMOS form :** Statement

```amos
Get AGA Sprite _I,_X1,_Y1,_X2,_Y2,_TRANSPARENT
```

**Purpose, behaviour and limits —** Capture the safe inactive AGA buffer into the selected AGSP bank; inclusive bounds, width 16/32/64, height 1..256, 0..3 opaque RGB24 colours use 2 planes, 4..15 use 4 planes, 16 or more rejected without altering the bank. Replaces image ID, no DMA display. ID 1..4096, source transparent pen 0..255. AMOS statement: no accessible numeric return; check bank/image before use.

**Example call (fragment) :**
```amos
Get AGA Sprite 1,0,0,15,15,0
```

### 103. Aga Sprite {#cmd-103}

**Status: experimental — 0.15 test API.**

**AMOS form :** Numeric function (assign the result)

```amos
_OK=Aga Sprite(_N,_X,_Y,_I)
_OK=Aga Sprite(_N,_X,_Y,_I,_LAYER)
```

**Purpose, behaviour and limits —** Display, move or change a logical object's frame (ID 1..64, up to seven simple objects conditionally, or three attached plus one simple (or compatible mixtures), common width 16/32/64 for active objects, signed hotspot per image). 2 planes: 3 opaque colours; 4 attached planes: 15 opaque colours, pens 17..31. Pairs 2/3, 4/5, 6/7, matching simple palettes 21..23, 25..27, 29..31. Same height, depth and palette per object; Off then Show to change depth; retire every object before switching width. graphics.library V39 minimum; no upper version ceiling, context checked. No ColorMap writes. X/Y is the logical anchor; origin = X/Y minus the current image hotspot. Zero hotspot preserves old behaviour. Clips to actual logical screen geometry without changing the DMA width; a fully outside object remains reserved and transparent, and can return. Signed overflow is refused (-128). Same-image moves use the retained original and hotspot even after source bank erase. Edit the hotspot with Aga Sprite Hotspot before activating objects. Returns 1 or negative diagnostic; test =1. Layer 0 selects the first admissible channel in order 2–7, then channel 1 as a conditional simple-only fallback (pens 17..19 must match the OS pointer palette; width and context must be proven); 1=2/3 front, 2=4/5, 3=6/7 rear. Channel 0 remains reserved for the OS. Two simple objects can share a rank and palette; attached objects require a free aligned pair. No automatic migration or defragmentation. Unavailable/incompatible rank or live-object migration: -206; layer outside 0..3: -210. Off then Show to change pair. Playfield priority set before DB/Show by Aga Sprite Playfield.

**Example call (fragment) :**
```amos
_OK=Aga Sprite(17,96,80,17,1)
```

### 104. Aga Sprite Playfield {#cmd-104}

**Status: experimental — 0.15 test API.**

**AMOS form :** Numeric function (assign the result)

```amos
_OK=Aga Sprite Playfield(_MODE)
```

**Purpose, behaviour and limits —** Mode 0..3: number of Sprite pairs in front of playfield (0 behind, 3 in front; default 3 on Open). Compatible private indexed screen with consistent actual geometry/depth/ModeID; graphics.library V39 minimum and DIPF_IS_SPRITES/DIPF_IS_SPRITES_CHNG_PRI capabilities required. Merged Copper checked (LOF and SHF if interlaced), non-priority BPLCON2 bits preserved. Before DB, any active Sprite and user Copper; foreign resources, HAM/EHB/Dual Playfield and unproven contexts rejected. Returns 1 verified setting, 0 refusal without mutation or verified restored state, -211 uncertain: close the screen. Channel 1 shares pointer priority, not independent adjustment. Actual V39 and all modes not qualified. [Contract](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/ab9c8a0569587ae864a8d3c04a7677651c862b7c/docs/G015_RESIDUAL_AGPC_PLAYFIELD_2026-12-15.md) · [V2 B/C](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/ab9c8a0569587ae864a8d3c04a7677651c862b7c/docs/G015_ALPHA28_LAST_GOOD_PROMOTION_2026-12-15.md).

**Example call (fragment) :**
```amos
_OK=Aga Sprite Playfield(2)
```

### 105. Aga X Sprite {#cmd-105}

**Status: experimental — 0.15 test API.**

**AMOS form :** Numeric function (assign the result)

```amos
_X=Aga X Sprite(_N)
```

**Purpose, behaviour and limits —** Last signed 32-bit logical X anchor, including off-screen; -32769 if missing/inaccessible. The same value can be a valid coordinate: use Aga I Sprite to distinguish. No allocation or DMA changes.

**Example call (fragment) :**
```amos
_X=Aga X Sprite(17)
```

### 106. Aga Y Sprite {#cmd-106}

**Status: experimental — 0.15 test API.**

**AMOS form :** Numeric function (assign the result)

```amos
_Y=Aga Y Sprite(_N)
```

**Purpose, behaviour and limits —** Last signed 32-bit logical Y anchor; -32769 if missing/inaccessible, distinguish with Aga I Sprite. No allocation or DMA changes.

**Example call (fragment) :**
```amos
_Y=Aga Y Sprite(17)
```

### 107. Aga I Sprite {#cmd-107}

**Status: experimental — 0.15 test API.**

**AMOS form :** Numeric function (assign the result)

```amos
_I=Aga I Sprite(_N)
```

**Purpose, behaviour and limits —** Published image 1..4096; -32769 if missing, inaccessible context or uncertain publication.

**Example call (fragment) :**
```amos
_I=Aga I Sprite(17)
```

### 108. Aga Sprite Layer {#cmd-108}

**Status: experimental — 0.15 test API.**

**AMOS form :** Numeric function (assign the result)

```amos
_L=Aga Sprite Layer(_N)
```

**Purpose, behaviour and limits —** Hardware rank 0 for a simple object on channel 1, 1..3 for pairs 2/3, 4/5, 6/7; two simple objects can share a rank; -32769 if missing/inaccessible. Do not confuse read-back rank 0 with AUTO input.

**Example call (fragment) :**
```amos
_L=Aga Sprite Layer(17)
```

### 109. Aga Sprite Hotspot {#cmd-109}

**Status: experimental — 0.15 test API.**

**AMOS form :** Numeric function (assign the result)

```amos
_OK=Aga Sprite Hotspot(_I,_X,_Y)
```

**Purpose, behaviour and limits —** Edit the signed 16-bit hotspot of the selected AGSP image with owned screen and no active/pending/foreign object. Returns 1/0; RAM edit, generation increments only on change, overflow refused. Off all sprites before edit, then Show. Use AMOS Save to persist the bank. A/B/C PASS V40.24; D untested.

**Example call (fragment) :**
```amos
_OK=Aga Sprite Hotspot(1,8,8)
```

### 110. Aga Del Sprite {#cmd-110}

**Status: experimental — 0.15 test API.**

**AMOS form :** Numeric function (assign the result)

```amos
_OK=Aga Del Sprite(_FIRST,_LAST)
```

**Purpose, behaviour and limits —** Selected AGSP bank; delete present IDs in inclusive range 1..4096 without renumbering. Deleting the last image leaves a valid empty header. Returns 1/0; reject no match, invalid context, active Sprite, invalid registry or saturated generation (valid global-only root allowed). Transactional publication, no mutation on prepublication refusal.

**Example call (fragment) :**
```amos
_OK=Aga Del Sprite(10,12)
```

### 111. Aga Ins Sprite {#cmd-111}

**Status: experimental — 0.15 test API.**

**AMOS form :** Numeric function (assign the result)

```amos
_OK=Aga Ins Sprite(_I,_W,_H,_DEPTH)
```

**Purpose, behaviour and limits —** Insert a transparent image at unused ID 1..4096, W=16/32/64, H=1..256, DEPTH=2 or 4. Zero hotspot and palette, no overwrite. Returns 1/0; same guards as Del Sprite. A blank 4-plane image is a bank slot and cannot be shown until it meets Show constraints. A capture with 4..15 opaque colours can replace this slot with a showable image.

**Example call (fragment) :**
```amos
_OK=Aga Ins Sprite(10,32,24,2)
```

### 112. Aga Sprite Palette {#cmd-112}

**Status: experimental — 0.15 test API.**

**AMOS form :** Numeric function (assign the result)

```amos
_RGB=Aga Sprite Palette(_I,_PEN)
```

**Purpose, behaviour and limits —** Read exact RGB24 from the AGSP image's local palette (PEN=0..15). -1 on missing/refused access, 0 for transparent and unused entries (opaque black is possible). Read on a valid snapshot even with an active Sprite; no bank or DMA mutation. A/B/C PASS; D untested.

**Example call (fragment) :**
```amos
_RGB=Aga Sprite Palette(1,1)
```

### 113. Aga Sprite Flip {#cmd-113}

**Status: experimental — 0.15 test API.**

**AMOS form :** Numeric function (assign the result)

```amos
_OK=Aga Sprite Flip(_N,_MODE)
```

**Purpose, behaviour and limits —** Active Sprite N=1..64; mode 0 normal, 1 H, 2 V, 3 HV. Immediate transactional publication, fixed logical anchor, transformed hotspot, mode persists until Off/Close. Returns 1/0; applies desired limits. A/B/C and visual PASS; D untested. H transforms HX to W-1-HX; V transforms HY to H-1-HY.

**Example call (fragment) :**
```amos
_OK=Aga Sprite Flip(17,1)
```

### 114. Aga Limit Sprite {#cmd-114}

**Status: experimental — 0.15 test API.**

**AMOS form :** Numeric function (assign the result)

```amos
_OK=Aga Limit Sprite(_N,_X,_Y,_W,_H)
```

**Purpose, behaviour and limits —** N=0 global or active Sprite 1..64. Signed LONG X/Y, positive W/H, endpoints without overflow; four zeros clear. Applied at next successful Move/Show/Flip; DMA width unchanged; global persists until Close/End. Returns 1/0. A/B/C and visual PASS; D untested.

**Example call (fragment) :**
```amos
_OK=Aga Limit Sprite(17,0,0,320,128)
```

### 115. Aga Sprite Col {#cmd-115}

**Status: experimental — 0.15 test API.**

**AMOS form :** Numeric function (assign the result)

```amos
_C=Aga Sprite Col(_S1,_S2,_MODE)
```

**Purpose, behaviour and limits —** Two distinct active Sprites (1..64); mode 0: intersection of published visible rectangles, mode 1: opaque pixels using published image, flip and clipping. Returns 1 collision, 0 none, -1 invalid. Published cache remains usable after bank Erase. No drawing or swapping. A/B/C and visual PASS; D untested. Occlusion and priority do not affect the result.

**Example call (fragment) :**
```amos
_C=Aga Sprite Col(17,42,1)
```

### 116. Aga Sprite Bob Col {#cmd-116}

**Status: experimental — 0.15 test API.**

**AMOS form :** Numeric function (assign the result)

```amos
_C=Aga Sprite Bob Col(_S,_B,_MODE)
```

**Purpose, behaviour and limits —** Active Sprite and logical Bob (1..64; equal IDs allowed). Mode 0 rectangle, mode 1 opaque pixel: published Sprite cache and original AGBO mask (all Bob pixels opaque if unmasked, including pen 0). Returns 1/0/-1. No drawing or swapping. A/B/C and visual PASS; D untested. Current logical Bob, not front-buffer pixels.

**Example call (fragment) :**
```amos
_C=Aga Sprite Bob Col(17,17,1)
```

### 117. Aga Sprite Off {#cmd-117}

**Status: experimental — 0.15 test API.**

**AMOS form :** Numeric function (assign the result)

```amos
_OK=Aga Sprite Off(_N)
```

**Purpose, behaviour and limits —** Retire only the specified logical object, release confirmed private allocations; redisplay from the selected bank. Returns 1/0.

**Example call (fragment) :**
```amos
_OK=Aga Sprite Off(17)
```

### 118. Aga Sprite Bank Free {#cmd-118}

**Status: experimental — 0.15 test API.**

**AMOS form :** Numeric function (assign the result)

```amos
_OK=Aga Sprite Bank Free(_N)
```

**Purpose, behaviour and limits —** Release matching Sprite resources after confirmed retirement, without erasing the AMOS data bank. Returns 1/0.

**Example call (fragment) :**
```amos
_OK=Aga Sprite Bank Free(29)
```

## 12. Chunky-to-planar (C2P) and chunky operations {#ch-12}

### Capabilities and limits

| Area | Capability / limit of API 0.15 |
|---|---|
| Context | One C2P context; private indexed 1..8-plane screen, actual W/H 1..32767, area ≤2,097,152 pixels (SDK), double buffer required. |
| Bound bank | DATA/WORK 5..65535, ≥W×H bytes; destination pitch W bytes. Depth-compatible indices; intermediate SDK Chip bitmap. |
| Blit/Zoom source | Separate DATA/WORK 5..65535 without alias, SrcPitch>0, SrcX/Y>=0; source width/height 1..32767; SrcX+W<=SrcPitch. Last byte read within real length, no overflow. |
| Destination | Clips to actual context dimensions, empty intersection = 0. Zoom DstW/H 1..32767, signed X/Y with intersection and overflow guards. Opaque including index 0; nearest-neighbour. |
| IFF To Chunky | No context/c2p.library: indexed W×H ILBM from BMHD (UWORD), 1..8 planes, RAW/ByteRun1; DATA/WORK ≥W×H bytes, valid product. Old 1 MiB file limit removed; memory/format/DOS remain constraints. HAM/EHB/dual playfield and masking unsupported. |
| Dependency | LIBS:c2p.library (OpenLibrary version 1), not an AMOS slot. Close/Screen Close/End manage lifetime; no second Open. |

**Usage guidance —** Draw chunky, Convert to Safe page, explicit Swap. For Blit/Zoom: (SrcY+H-1)×SrcPitch+SrcX+W <= Length(source), without overflow. Do not reallocate a bound bank during use.

**Qualification —** G3-P4/P5 integrated; variable dimensions/depth CPU-tested and alpha.20 transversal B/C. SDK limits, actual c2p.library capabilities and memory still apply; no universal mode/performance guarantee.

**Sources for limits :** [C2P_R74_OPEN_2026-11-14.md](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/7ea7234c7723d9d5afa317659b47c812628c1fa8/docs/C2P_R74_OPEN_2026-11-14.md) · [C2P_R78_BLIT_CONTRACT_2026-11-14.md](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/7ea7234c7723d9d5afa317659b47c812628c1fa8/docs/C2P_R78_BLIT_CONTRACT_2026-11-14.md) · [C2P_R79_ZOOM_CONTRACT_2026-11-14.md](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/7ea7234c7723d9d5afa317659b47c812628c1fa8/docs/C2P_R79_ZOOM_CONTRACT_2026-11-14.md) · [GENERALISATION_API_0_15.md](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/7ea7234c7723d9d5afa317659b47c812628c1fa8/docs/GENERALISATION_API_0_15.md)

**Command entries (6)**

### 084. Aga Iff To Chunky {#cmd-084}

**AMOS form :** Numeric function (assign result)

```amos
_OK=Aga Iff To Chunky(File$,Bank)
```

**Purpose and behaviour —** Decodes indexed RAW/ByteRun1 ILBM from BMHD W×H and 1..8 planes into existing DATA/WORK of at least W×H bytes. Rejects overflow, invalid file, HAM/EHB/dual playfield and unsupported masking; returns 1/0.

**Parameters :**
- `File$` — AmigaDOS path to the ILBM image.
- `Bank` — live AMOS bank number unless pointer form is specified.

**Return / effect —** Numeric function. For status commands, `1` indicates success and `0` a failed/rejected call; use the description for data getters and special cases.

**Important note —** Decoder independent of screen and `c2p.library`; bank length computed from actual BMHD.

**Sample call :**
```amos
_OK=Aga Iff To Chunky(_FILE$,10)
```
*Isolated fragment: create the required screen/bank and check status before continuing.*
[Public contract and further details](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/ab9c8a0569587ae864a8d3c04a7677651c862b7c/README.md).

### 085. Aga C2P Open {#cmd-085}

**AMOS form :** Numeric function (assign result)

```amos
_OK=Aga C2P Open(Bank)
```

**Purpose and behaviour —** Binds a chunky DATA/WORK bank of at least W×H bytes, actual geometry and 1..8 planes, allocates SDK Chip bitmap. Area ≤2,097,152 pixels; c2p.library and double buffer required, second Open rejected. Returns 1/0.

**Parameters :**
- `Bank` — live AMOS bank number unless pointer form is specified.

**Return / effect —** Numeric function. For status commands, `1` indicates success and `0` a failed/rejected call; use the description for data getters and special cases.

**Important note —** `LIBS:c2p.library`, at least W×H byte bank, compatible screen and double buffer; Convert applies neither palette nor Swap.

**Sample call :**
```amos
_OK=Aga C2P Open(10)
```
*Isolated fragment: create the required screen/bank and check status before continuing.*
[Public contract and further details](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/ab9c8a0569587ae864a8d3c04a7677651c862b7c/README.md).

### 086. Aga C2P Blit {#cmd-086}

**AMOS form :** Numeric function (assign result)

```amos
_OK=Aga C2P Blit(SrcBank,SrcPitch,SrcX,SrcY,W,H,DstX,DstY)
```

**Purpose and behaviour —** Copies an opaque 8-bit chunky rectangle from a source bank into the active C2P chunky bank. SrcPitch is a stride in bytes. Returns 1/0, without presentation.

**Parameters :**
- `SrcBank` — source bank number.
- `SrcPitch` — actual byte pitch between source rows.
- `SrcX` — pixel coordinate (source/destination per its name).
- `SrcY` — pixel coordinate (source/destination per its name).
- `W` — pixel size according to parameter role.
- `H` — pixel size according to parameter role.
- `DstX` — pixel coordinate (source/destination per its name).
- `DstY` — pixel coordinate (source/destination per its name).

**Return / effect —** Numeric function. For status commands, `1` indicates success and `0` a failed/rejected call; use the description for data getters and special cases.

**Sample call :**
```amos
_OK=Aga C2P Blit(11,320,0,0,32,32,64,64)
```
*Isolated fragment: create the required screen/bank and check status before continuing.*

### 087. Aga C2P Zoom {#cmd-087}

**AMOS form :** Numeric function (assign result)

```amos
_OK=Aga C2P Zoom(SrcBank,SrcPitch,SrcX,SrcY,SrcW,SrcH,DstX,DstY,DstW,DstH)
```

**Purpose and behaviour —** Scales an 8-bit chunky rectangle into the C2P context using nearest-neighbour sampling, with explicit source and destination dimensions. Returns 1/0.

**Parameters :**
- `SrcBank` — source bank number.
- `SrcPitch` — actual byte pitch between source rows.
- `SrcX` — pixel coordinate (source/destination per its name).
- `SrcY` — pixel coordinate (source/destination per its name).
- `SrcW` — pixel size according to parameter role.
- `SrcH` — pixel size according to parameter role.
- `DstX` — pixel coordinate (source/destination per its name).
- `DstY` — pixel coordinate (source/destination per its name).
- `DstW` — pixel size according to parameter role.
- `DstH` — pixel size according to parameter role.

**Return / effect —** Numeric function. For status commands, `1` indicates success and `0` a failed/rejected call; use the description for data getters and special cases.

**Sample call :**
```amos
_OK=Aga C2P Zoom(11,320,0,0,32,32,64,64,64,64)
```
*Isolated fragment: create the required screen/bank and check status before continuing.*

### 088. Aga C2P Convert {#cmd-088}

**AMOS form :** Numeric function (assign result)

```amos
_OK=Aga C2P Convert
```

**Purpose and behaviour —** Converts the bound chunky bank to planar via c2p.library and copies into the Safe back buffer. Does not change palette or display; explicit Aga Swap is needed; returns 1/0.

**Return / effect —** Numeric function. For status commands, `1` indicates success and `0` a failed/rejected call; use the description for data getters and special cases.

**Important note —** Conversion does not call `Aga Swap`; palette management is separate.

**Sample call :**
```amos
_OK=Aga C2P Convert
```
*Isolated fragment: create the required screen/bank and check status before continuing.*
[Public contract and further details](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/ab9c8a0569587ae864a8d3c04a7677651c862b7c/README.md).

### 089. Aga C2P Close {#cmd-089}

**AMOS form :** Numeric function (assign result)

```amos
_OK=Aga C2P Close
```

**Purpose and behaviour —** Releases the C2P context and its Chip bitmap after Blitter synchronization. Returns 1 if a context was closed, 0 if none existed (including a second Close).

**Return / effect —** Numeric function. For status commands, `1` indicates success and `0` a failed/rejected call; use the description for data getters and special cases.

**Sample call :**
```amos
_OK=Aga C2P Close
```
*Isolated fragment: create the required screen/bank and check status before continuing.*
[Public contract and further details](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/ab9c8a0569587ae864a8d3c04a7677651c862b7c/README.md).

## 13. Diagnostics and visual checks {#ch-13}

### Capabilities and limits

| Area | Capability / limit of API 0.15 |
|---|---|
| Probe / Demo | No stable application contract; reserved for designated tests. |
| Screen Pattern | Private screen and writable page required; diagnostic, not a gameplay primitive or guaranteed benchmark. |
| Qualification | A static/CPU, B Runtime, C actual AMOS Compiler, D physical are distinct. No new execution evidence from this revision. |

**Usage guidance —** Applications use documented rendering, input and object functions; historical campaigns are references, not tests to rerun.

**Sources for limits :** [NEXT_SESSION.md](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/7ea7234c7723d9d5afa317659b47c812628c1fa8/docs/NEXT_SESSION.md) · [GENERALISATION_API_0_15.md](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/7ea7234c7723d9d5afa317659b47c812628c1fa8/docs/GENERALISATION_API_0_15.md)

**Command entries (3)**

### 090. Aga Probe {#cmd-090}

**AMOS form :** Statement (no assignment)

```amos
Aga Probe
```

**Purpose and behaviour —** Internal diagnostic statement without arguments, not designed as a game API. Do not build application logic on it.

**Return / effect —** Statement with no result; do not assign it to a variable.

**Sample call :**
```amos
Aga Probe
```

### 091. Aga Demo {#cmd-091}

**AMOS form :** Numeric function (assign result)

```amos
_D=Aga Demo
```

**Purpose and behaviour —** Internal diagnostic function whose return contract is not stable for games. Use only for designated tests.

**Return / effect —** diagnostic: no stable result value guaranteed.

**Sample call :**
```amos
_D=Aga Demo
```

### 092. Aga Screen Pattern {#cmd-092}

**AMOS form :** Statement (no assignment)

```amos
Aga Screen Pattern
```

**Purpose and behaviour —** Draws a diagnostic pattern on the open AGA screen. Statement without a return value, useful for visual display checks.

**Return / effect —** Statement with no result; do not assign it to a variable.

**Sample call :**
```amos
Aga Screen Pattern
```

# Examples and usage patterns

## Example A — safe screen open and close
Complete source adapted from `examples/screen.asc`, omitting its opening comments. No external image needed. `Aga Screen Pattern` is deliberately diagnostic.
```amos
Cls
Print "AGA SCREEN - 320 X 256"
If Aga Detect=0
   Print "AGA CHIPSET NOT DETECTED"
   End
End If
_OK=Aga Screen Open(320,256,256,$00021000)
If _OK<>1
   Print "SCREEN OPEN FAILED"
   End
End If
Aga Screen Pattern
Amos To Back
For _I=1 To 150
   Aga Wait Vbl
Next _I
Aga Screen Close
Amos To Front
Print "SCREEN CLOSED - BACK IN AMOS"
End
```
[Original source](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/a2b4a8a9a5a86a789817bab92e49f1a480b1e816/examples/screen.asc).

## Example B — IFF, Blitter and return checking
Complete program taken from `examples/blitter.asc`. Choose a compatible **320×256×8-plane** ILBM such as `examples/demo.iff`; the path **must be visible in AmigaOS**. This listing was not rerun for this manual.
```amos
Cls
Print "AGA BLITTER - SELECT demo.iff"
_FILE$=Fsel$("**")
If _FILE$=""
   Print "CANCELLED"
   End
End If
_W=Aga Pic Info(_FILE$,0)
_H=Aga Pic Info(_FILE$,1)
_D=Aga Pic Info(_FILE$,2)
_C=Aga Pic Info(_FILE$,7)
_MODE=Aga Pic Info(_FILE$,6)
If _W<>320 or _H<>256 or _D<>8 or _C<>256
   Print "PLEASE SELECT A 320X256X8 IFF"
   End
End If
_OPEN=Aga Screen Open(_W,_H,_C,_MODE)
If _OPEN<>1
   Print "SCREEN OPEN FAILED"
   End
End If
_DB=Aga Double Buffer
If _DB<>1
   Aga Screen Close
   Amos To Front
   Print "DOUBLE BUFFER FAILED"
   End
End If
_LOAD=Aga Iff Load(_FILE$)
If _LOAD<>1
   Aga Screen Close
   Amos To Front
   Print "IFF LOAD FAILED"
   End
End If
_F=Aga Blit Fill(16,24,104,68,63)
_C=Aga Blit Clear(32,40,72,36)
_B=Aga Blit Copy(16,24,152,24,104,68)
If _F<>1 or _C<>1 or _B<>1
   Aga Screen Close
   Amos To Front
   Print "BLITTER ERROR ";_F;" ";_C;" ";_B
   End
End If
_SW=Aga Swap
If _SW<>1
   Aga Screen Close
   Amos To Front
   Print "SWAP FAILED"
   End
End If
Amos To Back
_K=Aga Wait Key
Aga Screen Close
Amos To Front
Print "FILL ";_F;" CLEAR ";_C;" COPY ";_B
Print "BLITTER CLOSED - KEY ";_K
End
```
[Original source](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/a2b4a8a9a5a86a789817bab92e49f1a480b1e816/examples/blitter.asc).

## Example C — Copper raster effect (fragment)
Once the screen and double buffering are successfully open, these calls build the colour raster. This **fragment is not standalone**: error exits and screen closure belong to its caller.
```amos
_C=Aga Copper Clear
_W1=Aga Copper Wait(20,0)
_M1=Aga Copper Move($180,$F00)
_W2=Aga Copper Wait(80,0)
_M2=Aga Copper Move($180,$0F0)
_W3=Aga Copper Wait(140,0)
_M3=Aga Copper Move($180,$00F)
_W4=Aga Copper Wait(200,0)
_M4=Aga Copper Move($180,$000)
_E=Aga Copper End
_ON=Aga Copper On
_SW=Aga Swap
_K=Aga Wait Key
_OFF=Aga Copper Off
```

## Example D — Copper RGB24 (fragment)

After successful compatible progressive PAL LowRes opening (320×256 or 352×288, 256 colours), prepare resources and playfield. These calls illustrate the sequence using colour values actually observed in G6 logs. This fragment is not standalone: check **each** return for 1 before the next call, and handle refusal/closure in the caller.

```amos
_RC=Aga Copper Clear
_RC=Aga Copper Wait(20,0)
_RC=Aga Copper RGB(0,$E72539)
_RC=Aga Copper Wait(80,0)
_RC=Aga Copper RGB(0,$36D872)
_RC=Aga Copper End
_RC=Aga Copper On
```
Lines are ViewPort-relative. Do not mix with example C's RGB4 MOVEs. After successful On, compatible simple sprites can be shown and Bobs prepared then Swap. To finish, retire sprites then Copper Off and Screen Close. Complete historical reference: [G6 V1 campaign](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/64c2be71457130c91ef529fe1768ef94feab76b4/docs/M19_G6_ALPHA25_NATIVE_BC_2026-12-13.md); fragment not separately rerun.

## Recommended render lifecycle
```text
Detect AGA -> Open -> Double Buffer
  -> create/load resources -> wait for a Safe back buffer
  -> draw complete frame -> check results
  -> Swap (bounded VBL retry on refusal)
  -> release resources -> Screen Close -> Amos To Front
```

## Manual versus automatic Bobs
**Manual mode:** `Aga Bob Bank` selects an image bank, `Get AGA Bob` captures images and `Aga Bob` registers persistent objects. The loop invokes `Aga Bob Clear`, `Aga Bob Update`/`Aga Bob Draw`, then `Aga Swap` as required, checking Safe state. **P2d automatic mode:** enable `Aga Bob Auto Update(1)` on a CLEAN page; preparation occurs before Swap. Do not call another manual Update during retry of a rejected `Swap`.
**Validated B/C reference:** use `examples/bob_p2_all_in_one/BOB_ALL_IN_ONE.asc` unchanged; it uses banks 24, 27 and 28 (ensure they are free before importing) and employs native AMAL channels alongside AGA commands. The original logs are retained in the repository.
[Complete Bob example](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/a2b4a8a9a5a86a789817bab92e49f1a480b1e816/examples/bob_p2_all_in_one/BOB_ALL_IN_ONE.asc).

# Appendices and verification

## Aga Pic Info field index
| Field | Returned value |
|---:|---|
| 0 | Width |
| 1 | Height |
| 2 | Bitplane count |
| 3 | CMAP colour count |
| 4 | Compression (0 RAW; 1 ByteRun1) |
| 5 | Original CAMG |
| 6 | Display ModeID suitable for Open |
| 7 | Screen colour count for Open |

## Confusing return values and errors
| Case | Convention |
|---|---|
| `Aga Detect` | nonzero = present; `−1` can represent true on WinUAE |
| `Aga Screen Open` / `Aga Double Buffer` | `1` = success; `0` = failure |
| `Aga Palette Get` | `$00RRGGBB` = valid value; `−1` = error |
| `Aga Pic Info` | `−1` = error; field indices `0..7` |
| `Aga Mouse Buttons` | `1/2/4`: left/right/middle; `−1` invalid |
| `Aga Bob Col` | `1` collision, `0` none, `−1` rejected |
| `Aga Sprite` | Only `1` = success; negative = diagnostic, including -206 context/channel unavailable, -210 invalid layer, -128 overflow. |
| `Aga Sprite Playfield` | `-211` = uncertain state, close the screen. |
| `Aga Sprite Col` / `Aga Sprite Bob Col` | `1` collision, `0` none, `-1` invalid. |
| `Aga I Sprite` / `Aga Sprite Layer` | `-32769` missing/inaccessible; X/Y may be valid -32769 coordinates. |
| `Aga X/Y/I Bob` | `−32769` = invalid/unavailable Bob |
| `Aga Swap` | return `0` possible when not ready; bounded and checked VBL retry |

## Pre-release checklist for an AMOS program
- Identify the exact installed binary, AMOS slot and SHA256; a program title does not prove which binary was loaded.
- Check dependencies: `LIBS:c2p.library`, available banks and sizes, IFF/ABK visible to AmigaOS, and sufficient Chip RAM.
- Check rectangle boundaries, transparency masks and colour indices; check returns after drawing and Swap.
- Record WinUAE Runtime and actual AMOS Compiler results separately; do not claim Gate C based on a simulation.
- Re-register affected Bobs before Draw/Update after Bank Swap; never present a DIRTY page.
- Explicitly close with `Aga Screen Close` before End, return to `Amos To Front`, check actual return and resource release. READY_FOR_END does not prove return. Test interruptions and repeated runs separately.

## Sources and references
- [G0–G6 alpha.28 LAST_GOOD](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/ab9c8a0569587ae864a8d3c04a7677651c862b7c/docs/G015_ALPHA28_LAST_GOOD_PROMOTION_2026-12-15.md) · [AGPC / Playfield](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/ab9c8a0569587ae864a8d3c04a7677651c862b7c/docs/G015_RESIDUAL_AGPC_PLAYFIELD_2026-12-15.md) · [V2](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/ab9c8a0569587ae864a8d3c04a7677651c862b7c/tests/current/README.md)
- [G0–G6 alpha.27 LAST_GOOD](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/2278647bcd46f70c4f8060d161a903decedd8f82/docs/G015_ALPHA27_LAST_GOOD_PROMOTION_2026-12-14.md)
- [G5/G6 B/C alpha.26](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/d364b5347074601fc27ddaa016fbaad2f6c65826/docs/M19_G5G6_ALPHA26_NATIVE_BC_2026-12-14.md) · [API matrix alpha.26](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/d364b5347074601fc27ddaa016fbaad2f6c65826/docs/G015_ALPHA26_API_MATRIX_2026-12-14.md) · [G0–G6 source coverage](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/d364b5347074601fc27ddaa016fbaad2f6c65826/docs/G015_ALPHA26_SOURCE_COVERAGE_AND_BC_PLAN_2026-12-14.md) · [CI alpha.27](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49403443493) · [Preflight alpha.27](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/49405794074) · [G0–G6 alpha.27](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/d364b5347074601fc27ddaa016fbaad2f6c65826/tests/current/README.md)
- [AGBO bank events](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/d364b5347074601fc27ddaa016fbaad2f6c65826/docs/G5_AGBO_ALPHA26_AMOS_BANK_EVENTS_2026-12-14.md) · [Bank Swap/rebinding](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/d364b5347074601fc27ddaa016fbaad2f6c65826/docs/G5_AGBO_ALPHA26_BANK_SWAP_REBIND_2026-12-14.md) · [NEXT_SESSION.md](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/main/docs/NEXT_SESSION.md)
- [G6 B/C](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/64c2be71457130c91ef529fe1768ef94feab76b4/docs/M19_G6_ALPHA25_NATIVE_BC_2026-12-13.md) · [Contrat G6 RGB24 / G6 RGB24 contract](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/64c2be71457130c91ef529fe1768ef94feab76b4/tests/proto/g6_rgb24/README.md) · [Audit AGBO 13/12](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/64c2be71457130c91ef529fe1768ef94feab76b4/docs/G5_AGBO_BANK_REGISTRY_AUDIT_2026-12-13.md) · [G2–G6](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/64c2be71457130c91ef529fe1768ef94feab76b4/docs/GENERALISATION_API_0_15.md)
- [S3a.2 B/C](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/7ea7234c7723d9d5afa317659b47c812628c1fa8/docs/M19_S3A2_NATIVE_BC_2026-12-02.md) · [Gate A](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46763087944) · [Classic only](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/7ea7234c7723d9d5afa317659b47c812628c1fa8/docs/M19_SPRITES_CLASSIC_ONLY_2026-12-06.md) · [Channel 1](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/7ea7234c7723d9d5afa317659b47c812628c1fa8/docs/M19_S3A2_POINTER_CHANNEL.md).
- [AGSP v1](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/7ea7234c7723d9d5afa317659b47c812628c1fa8/docs/M19_S1_AGSP_V1_FORMAT_2026-11-22.md) · [Geometry](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/7ea7234c7723d9d5afa317659b47c812628c1fa8/docs/M19_S2J_GEOMETRY_0_15_0.md) · [Collisions](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/7ea7234c7723d9d5afa317659b47c812628c1fa8/docs/M19_S2K_COLLISIONS_0_15_0.md)
- [README API FR](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/ab9c8a0569587ae864a8d3c04a7677651c862b7c/README.fr.md)
- [README API EN](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/ab9c8a0569587ae864a8d3c04a7677651c862b7c/README.md)
- [EXTENSION_SOURCE_RULES](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/7ea7234c7723d9d5afa317659b47c812628c1fa8/EXTENSION_SOURCE_RULES.md)
- [INSTALL FR](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/7ea7234c7723d9d5afa317659b47c812628c1fa8/INSTALL.fr.md)
- [INSTALL EN](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/7ea7234c7723d9d5afa317659b47c812628c1fa8/INSTALL.md)
- [Bob P2d promotion](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/a2b4a8a9a5a86a789817bab92e49f1a480b1e816/docs/M19_P2D_LAST_GOOD_PROMOTION_2026-11-21.md)
- [Bob P2 integrated tests](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/a2b4a8a9a5a86a789817bab92e49f1a480b1e816/docs/M19_P2_ALL_IN_ONE_2026-11-21.md)
- [AMOS examples](https://github.com/anthea176/AMOSPro-AGA-Extension/tree/a2b4a8a9a5a86a789817bab92e49f1a480b1e816/examples)
- [Original AMOS Pro manual](https://amospromanual.dev/)

---

**Method note:** syntax and signatures cross-checked against both public READMEs at a pinned commit. Short examples illustrate calls but were **not independently run under AMOS**. This edition documents the exact author-approved R2 activation; historical evidence remains version-specific.

- [M21 API](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/b710eedc774d2de7d6acad1c6e957e4bc3f7649c/docs/M21_ALPHA36_INTEGRATION_2026-12-26.md) · [M21 R3](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/b710eedc774d2de7d6acad1c6e957e4bc3f7649c/docs/M21_ALPHA36_R3_2026-12-27.md) · [DPF2G](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/b710eedc774d2de7d6acad1c6e957e4bc3f7649c/docs/HWARF_DUAL_PLAYFIELD_REPRISE_2026-12-27.md) · [Mixed Depth](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/b710eedc774d2de7d6acad1c6e957e4bc3f7649c/docs/MIXED_DEPTH_ALPHA34_BC_2026-12-22.md) · [AP20 alpha.35](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/b710eedc774d2de7d6acad1c6e957e4bc3f7649c/docs/QUAD_COMPILER_AP20_ALPHA35.md).
