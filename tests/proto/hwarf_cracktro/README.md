# HWARF CT02 — resource rendering on alpha.28

**V2 Runtime and pixel oracle PASS with corrected DATA envelope; original icon-bank colours differ from the demo. V3 PREPARED / preflight PASS for faithful scene colours.** V3 visual/Runtime pending. Author decision: Runtime only for this parallel example project; Compiler C not required. This does not change library qualification policy. This standalone parallel prototype does not replace the bank or ASC campaign under `tests/current/` and does not modify M21, the active library or LAST_GOOD. The eventual distributable example is documented at [examples/hwarf_cracktro](../../../examples/hwarf_cracktro/README.md). Original code, music and graphical assets remain private; neither the original nor generated artwork is committed.

## V1 failure / V2 discriminating test — 2026-12-17

V1 Runtime (`PRG_STATE 1`) returned `APPLY RC 0` at stage 31 after three successful Loads (payload lengths 8166, 295, 792), metadata checks and opening the 32-colour screen. Close returned, Chip/Fast deltas 0/0, RESULT 0 ERR 31 CLEAN_ERR 0. No logo/font operations executed. This is a real palette-path refusal, not evidence that the icon conversion or graphics path failed. [Frozen V1 ASC](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/e7dba6385c668409b158a696841a52021f15c3bc/tests/proto/hwarf_cracktro/HWARF_CT02.asc).

V2 logs native AMOS bank name, header size, ID and flags (only after validating a live 792-byte payload), and pen 31 readback. It attempts the identical bank-number apply first, then if refused: pointer API on the same bank, bank-number API after enabling DB, fresh AMOS DATA bank initialized with pointer Init and exact palette payload copy (number API then pointer API), finally per-pen set. The loaded input is never edited. All 32 colours must still match readback; the temporary bank is freed before the logo and font captures.

`PAL PATH 1`: initial direct success; 2: pointer succeeds; 3: number succeeds after DB; 4: initialized copy succeeds; 5: only individual pen set succeeds. Every non-direct path remains a **direct API failure** even when the graphics test succeeds. `RENDER_RESULT 1` denotes successful counters and capture calls, not actual pixel or visual PASS; `RESULT 1` additionally requires direct initial palette success. A fallback can therefore yield `RESULT 0 ERR 0` with `RENDER_RESULT 1`. No native patch or presumed root cause.

V2 was run in Runtime as documented below. Compiler testing is excluded from this example project by author decision.

## V2 Runtime result / CT01 envelope correction — 2026-12-17

Author's Runtime log (PRG_STATE 1, SOURCE_TAG HWARF_CT02_V2) showed loaded AGAPAL native flags **0** (WORK), correct payload size and bank name. Both direct number and pointer apply returned 0; enabling DB did not change that. A fresh initialized DATA bank, flags **1**, with the **identical 792-byte payload**, succeeded through the number API (PAL PATH 4). All 32 palette colours matched. The remaining rendering and closure counters were successful: OPENED/CLOSED 3/3, LOGO_OK 1, GLYPH_OK 50, CLIP_OK 2, SAVES/SWAPS 2/2, RENDER_RESULT 1, RESULT 0, ERR/CLEAN_ERR 0, Chip/Fast delta 0/0. No direct palette PASS claimed for the old envelope.

The two actual Runtime capture files were parsed by the host oracle: **25,600 logo-region pixels and 10,240 font-band pixels, all 35,840 exact**, with clipping and opaque pen 0 verified. Visual fidelity is a separate check; Compiler is out of scope. The private evidence is not distributed.

Native AMOS Save captures use bit 31 of the AmBk on-disk length field; the CT01 exporter originally omitted it. The standalone converter now sets this DATA marker for all three exported ABKs, retaining all other bytes. Seven synthetic tests PASS; exact byte comparison against the original exports confirms just one header byte changed per bank. The former AGAPIC codec is unchanged. Replaying the unchanged V2 ASC with corrected banks confirmed the native Load fix (see next section).

## V2 corrected-envelope replay and V3 scene colours — 2026-12-17

Author's second Runtime V2 log confirms FLAGS 1, PAL DIRECT RC 1, PAL PATH 1, PAL_OK 32, LOGO_OK 1, GLYPH_OK 50, CLIP_OK 2, SAVES/SWAPS 2/2, RENDER_RESULT 1, RESULT 1 ERR 0 CLEAN_ERR 0, three successful closes, Chip/Fast delta 0/0. Previous real captures already proved 35,840 exact indexed pixels; new replay captures were not supplied. Screenshot shows geometrically correct logo but colours differ from original AMOS: V2 deliberately used the raw palette embedded in the icon bank, not the palette programmed by the source's Fade and Colour instructions. This is a test setup issue, not a pixel-index conversion failure.

V3 retains the original palette bank and adds separate private `HWARF_SCENE.ABK` (bank 24, 1588 bytes). Two AGAPAL DATA slots: the 16-colour single-playfield logo preview, based on the source's first completed Fade (RGB12 expanded by nibble replication), and the two-colour scroll palette after its background change. Diagnostic pen 15 duplicates pen 0's RGB value so the visible fill matches the logo backdrop while the old pixel sentinel remains testable. Unused pens 8–14 are black; cube palettes, real DPF priority and palette effects are not implemented here.

V3 applies each scene slot in the matching-depth screen and compares all 18 RGB24 values with Get. The previous pixel oracle and geometry are unchanged. Strict host preflight PASS for V3; actual V3 Runtime and visual comparison pending. No new library or native code. No palette contents/derived graphic files committed.

## Files and configuration

- [HWARF_CT02.asc](HWARF_CT02.asc), SHA256 `1478df59ea021fdbace0c9a61e6e266741669ba7c156f0cdca51baf69e5763ac`.
- AMOS Professional with the already installed [alpha.28 library](../../../dist/AMOSPro_AGA.Lib), expected 203680 bytes, SHA256 `393aed699fdb802e1994b68b6e2b929a9b50619cc3f4d4965393813c75cd3fb9`. Verify the installed file; the logged SHA is only an expectation. No new library or installation change if alpha.28 is already installed.
- Three private CT01 resources: `HWARF_LOGO4.ABK` (8186 bytes), `HWARF_FONT1.ABK` (315 bytes), `HWARF_PALETTE.ABK` (812 bytes). Obtain them privately or regenerate using the [CT01 recipe](../../../examples/hwarf_cracktro/README.md). Add the private `HWARF_SCENE.ABK` (1588 bytes). Put all four banks beside the ASC in the active AMOS working directory.
- Banks 20, 21, 22, 23, 24 must be free; the test refuses occupied banks. SYS: must be writable and have room for the captures and logs. Existing CT02 outputs of the same run mode are overwritten; archive them first if needed.
- WinUAE AGA PAL, 68020/68030 (record exact CPU, JIT, ROM and AMOS version); existing alpha.28 Runtime configuration is the functional reference. No AMCAF, Turbo, C2P or M21 is needed.

## Run

1. Open a new empty program and merge the ASC via Project → Merge ASCII. Ensure the current directory contains the required ABK files.
2. Run in Runtime. The palette test opens/closes a 32-colour screen, applies the full 32-entry AGAPAL, reads every pen back and compares to the loaded RGB24 bytes.
3. Next, the 16-colour screen shows the opaque logo at (53,4), on a pen-15 background. Scene slot 0 applies the final first Fade palette and pen 15 visually matches pen 0. Capture the screen and press a key.
4. The 2-colour screen shows all 50 cells in a single row, 5 pixels apart, on a white diagnostic band with opaque glyphs using the programmed scroll background. The band is not the final scrolling scene. Two glyph fragments at the left/right boundaries deliberately exercise clipping. Capture the screen and press a key.
5. The program explicitly closes its screen(s) and returns to AMOS. No Compiler run is requested for this project.

The program saves the **back buffer before Swap** (AGAPIC v1), so the pixel oracle checks exact indices independently of the visible RGB colors; screenshots are still needed to verify presentation and palette visually.

## Expected log and files

| Counter | Expected |
| --- | ---: |
| OPENED / CLOSED | 3 / 3 |
| PAL_OK | 32 |
| SCENE_OK | 18 |
| LOGO_OK | 1 |
| GLYPH_OK | 50 |
| CLIP_OK | 2 |
| SAVES / SWAPS | 2 / 2 |
| RENDER_RESULT / ERR / CLEAN_ERR | 1 / 0 / 0 |
| RESULT | 1 only when initial direct palette apply succeeds; otherwise 0 |

Send privately the three Runtime files: `SYS:HWARF_CT02_R.TXT`, `SYS:CT02_LOGO_R.ABK`, `SYS:CT02_FONT_R.ABK` (PRG_STATE 1). Strict interpreter uses suffix `_I` and is a separate optional run. Record any abnormal exit or Guru, the last stage, and the two screen captures. A positive result alone is not a pixel PASS. Chip/Fast deltas are diagnostic only and sampled while the log is open.

## Offline pixel verification

From repo root, with the three private original CT01 banks and real captures in private directories:

```sh
python tools/verify_hwarf_ct02.py --self-test
python tools/verify_hwarf_ct02.py --source-dir /private/ct01 --capture-dir /private/captures --mode R
```

Per real run the verifier requires all 25,600 logo-region pixels and 10,240 font-band pixels to match (35,840 total), including padding/background, pen 0 opaque, 5-pixel advance, and left/right clipping. It validates bank headers and AGAPIC depth/geometry, accepts AMOS Save's high-bit length flag, and reports the first discrepant coordinate. No source/capture pixels are written to the public repository.

Local checks executed: `python tools/amos_preflight.py --strict-target tests/proto/hwarf_cracktro/HWARF_CT02.asc` PASS; `python tools/verify_hwarf_ct02.py --self-test` PASS using synthetic banks, including deliberate mismatch rejection. Neither establishes native execution.
