# HWARF CT02 — resource rendering on alpha.28

**V1 Runtime FAIL (stage 31). V2 Runtime rendering and pixel oracle PASS; direct AGAPAL import FAIL with old ABK envelope.** Corrected DATA-marked banks prepared, replay of the same V2 ASC pending. Compiler C, visual confirmation and physical D not yet established. This standalone parallel prototype does not replace the bank or ASC campaign under `tests/current/` and does not modify M21, the active library or LAST_GOOD. The eventual distributable example is documented at [examples/hwarf_cracktro](../../../examples/hwarf_cracktro/README.md). Original code, music and graphical assets remain private; neither the original nor generated artwork is committed.

## V1 failure / V2 discriminating test — 2026-12-17

V1 Runtime (`PRG_STATE 1`) returned `APPLY RC 0` at stage 31 after three successful Loads (payload lengths 8166, 295, 792), metadata checks and opening the 32-colour screen. Close returned, Chip/Fast deltas 0/0, RESULT 0 ERR 31 CLEAN_ERR 0. No logo/font operations executed. This is a real palette-path refusal, not evidence that the icon conversion or graphics path failed. [Frozen V1 ASC](https://github.com/anthea176/AMOSPro-AGA-Extension/blob/e7dba6385c668409b158a696841a52021f15c3bc/tests/proto/hwarf_cracktro/HWARF_CT02.asc).

V2 logs native AMOS bank name, header size, ID and flags (only after validating a live 792-byte payload), and pen 31 readback. It attempts the identical bank-number apply first, then if refused: pointer API on the same bank, bank-number API after enabling DB, fresh AMOS DATA bank initialized with pointer Init and exact palette payload copy (number API then pointer API), finally per-pen set. The loaded input is never edited. All 32 colours must still match readback; the temporary bank is freed before the logo and font captures.

`PAL PATH 1`: initial direct success; 2: pointer succeeds; 3: number succeeds after DB; 4: initialized copy succeeds; 5: only individual pen set succeeds. Every non-direct path remains a **direct API failure** even when the graphics test succeeds. `RENDER_RESULT 1` denotes successful counters and capture calls, not actual pixel or visual PASS; `RESULT 1` additionally requires direct initial palette success. A fallback can therefore yield `RESULT 0 ERR 0` with `RENDER_RESULT 1`. No native patch or presumed root cause.

Run V2 Runtime first, return the log and whichever captures were created. Do not start Compiler until the Runtime outcome is understood.

## V2 Runtime result / CT01 envelope correction — 2026-12-17

Author's Runtime log (PRG_STATE 1, SOURCE_TAG HWARF_CT02_V2) showed loaded AGAPAL native flags **0** (WORK), correct payload size and bank name. Both direct number and pointer apply returned 0; enabling DB did not change that. A fresh initialized DATA bank, flags **1**, with the **identical 792-byte payload**, succeeded through the number API (PAL PATH 4). All 32 palette colours matched. The remaining rendering and closure counters were successful: OPENED/CLOSED 3/3, LOGO_OK 1, GLYPH_OK 50, CLIP_OK 2, SAVES/SWAPS 2/2, RENDER_RESULT 1, RESULT 0, ERR/CLEAN_ERR 0, Chip/Fast delta 0/0. No direct palette PASS claimed for the old envelope.

The two actual Runtime capture files were parsed by the host oracle: **25,600 logo-region pixels and 10,240 font-band pixels, all 35,840 exact**, with clipping and opaque pen 0 verified. Screenshots/visual confirmation and actual Compiler still pending. The private evidence is not distributed.

Native AMOS Save captures use bit 31 of the AmBk on-disk length field; the CT01 exporter originally omitted it. The standalone converter now sets this DATA marker for all three exported ABKs, retaining all other bytes. Seven synthetic tests PASS; exact byte comparison against the original exports confirms just one header byte changed per bank. The former AGAPIC codec is unchanged. The V2 ASC is unchanged: rerun it with the replacement three private ABKs (same filenames and lengths), expecting header FLAGS 1, PAL DIRECT 1, PAL PATH 1 and RESULT 1 without fallback. Native Load acceptance for this corrected envelope still requires the replay.

## Files and configuration

- [HWARF_CT02.asc](HWARF_CT02.asc), SHA256 `baf6bfdd2904cfc99d6d5573d12861cea31631c0e343d8211e077fe11cfdcc29`.
- AMOS Professional with the already installed [alpha.28 library](../../../dist/AMOSPro_AGA.Lib), expected 203680 bytes, SHA256 `393aed699fdb802e1994b68b6e2b929a9b50619cc3f4d4965393813c75cd3fb9`. Verify the installed file; the logged SHA is only an expectation. No new library or installation change if alpha.28 is already installed.
- Three private CT01 resources: `HWARF_LOGO4.ABK` (8186 bytes), `HWARF_FONT1.ABK` (315 bytes), `HWARF_PALETTE.ABK` (812 bytes). Obtain them privately or regenerate using the [CT01 recipe](../../../examples/hwarf_cracktro/README.md). Put them beside the ASC and compiled program in the active AMOS working directory.
- Banks 20, 21, 22, 23 must be free; the test refuses occupied banks. SYS: must be writable and have room for the captures and logs. Existing CT02 outputs of the same run mode are overwritten; archive them first if needed.
- WinUAE AGA PAL, 68020/68030 (record exact CPU, JIT, ROM and AMOS Compiler version); existing alpha.28 B/C configuration is the functional reference. No AMCAF, Turbo, C2P or M21 is needed.

## Run

1. Open a new empty program and merge the ASC via Project → Merge ASCII. Ensure the current directory contains the required ABK files.
2. Run in Runtime. The palette test opens/closes a 32-colour screen, applies the full 32-entry AGAPAL, reads every pen back and compares to the loaded RGB24 bytes.
3. Next, the 16-colour screen shows the opaque logo at (53,4), on a pen-15 background. First 16 source bank colours are applied directly; this is **not the original programmed fade palette**. Capture the screen and press a key.
4. The 2-colour screen shows all 50 cells in a single row, 5 pixels apart, on a white test band with an opaque black glyph background. Two glyph fragments at the left/right boundaries deliberately exercise clipping. Capture the screen and press a key.
5. The program explicitly closes its screen(s) and returns to AMOS. If Runtime returns normally, use the actual AMOS Compiler to build a fresh executable from the same source with external banks, then run in the same directory. Repeat the two visual checks.

The program saves the **back buffer before Swap** (AGAPIC v1), so the pixel oracle checks exact indices independently of the visible RGB colors; screenshots are still needed to verify presentation and palette visually.

## Expected log and files

| Counter | Expected |
| --- | ---: |
| OPENED / CLOSED | 3 / 3 |
| PAL_OK | 32 |
| LOGO_OK | 1 |
| GLYPH_OK | 50 |
| CLIP_OK | 2 |
| SAVES / SWAPS | 2 / 2 |
| RENDER_RESULT / ERR / CLEAN_ERR | 1 / 0 / 0 |
| RESULT | 1 only when initial direct palette apply succeeds; otherwise 0 |

Send privately the six files: `SYS:HWARF_CT02_R.TXT`, `SYS:CT02_LOGO_R.ABK`, `SYS:CT02_FONT_R.ABK` for Runtime (PRG_STATE 1), and the corresponding `_C` files for real Compiler (PRG_STATE -1). Strict interpreter uses suffix `_I` and is a separate optional run. Record any abnormal exit or Guru, the last stage, and the two screen captures. A positive result alone is not a pixel PASS. Chip/Fast deltas are diagnostic only and sampled while the log is open.

## Offline pixel verification

From repo root, with the three private original CT01 banks and real captures in private directories:

```sh
python tools/verify_hwarf_ct02.py --self-test
python tools/verify_hwarf_ct02.py --source-dir /private/ct01 --capture-dir /private/captures --mode R
python tools/verify_hwarf_ct02.py --source-dir /private/ct01 --capture-dir /private/captures --mode C
```

Per real run the verifier requires all 25,600 logo-region pixels and 10,240 font-band pixels to match (35,840 total), including padding/background, pen 0 opaque, 5-pixel advance, and left/right clipping. It validates bank headers and AGAPIC depth/geometry, accepts AMOS Save's high-bit length flag, and reports the first discrepant coordinate. No source/capture pixels are written to the public repository.

Local checks executed: `python tools/amos_preflight.py --strict-target tests/proto/hwarf_cracktro/HWARF_CT02.asc` PASS; `python tools/verify_hwarf_ct02.py --self-test` PASS using synthetic banks, including deliberate mismatch rejection. Neither establishes native execution.
