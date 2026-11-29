# Alpha.9 — S2k collision campaign (source of the active campaign)

Gate A CPU full PASS: [46308002437](https://github.com/anthea176/AMOSPro-AGA-Extension/actions/runs/46308002437), source b7be8b64cba10c2eb1741a8d5551ec5d02fda554.
Qualified Lib: 175200 bytes, SHA256 `4fb6f6d5180df60c31fc9532b5515ff6df99af4b59279505e5b9275400d2935b`, Git blob `3cad03fe397d4ee3be7cdd6c386d847a03dee18c`. Do not run with alpha.8. MC68020+, AGA PAL 320x256x256, graphics.library V39/40. Existing [AGSP fixture](../../current/AGSP_HOTSPOT_TEST.ABK), exact 6836 bytes, next to the ASC at launch. Banks 24 and 29 free, one free scratch bank 100..255. AGBO bank 24 generated in RAM by the already-tested capture/mask instructions (16x16, one 3x3 opaque corner; second image pen-zero without mask).
 
Expected: SS_OK 64, SB_OK 28, REFUSE_OK 19, BYTE_OK 6816, VIS_OK 23, RESULT 1 ERR 0 CLEAN_ERR 0 CLOSE_RETURNED 1. Equal logical IDs in mixed query permitted. Visual: sprite pair overlap, edge contact and separation; yellow Bob patch versus transparent Sprite pixels; maskless pen-zero case intentionally not visually opaque in black background; clipping deferred vs applied; Bob logical limits; cached Sprite after Erase. Results in RAM:M19_S2K_RUNTIME.TXT and RAM:M19_S2K_COMPILED.TXT (interpreter distinct). Finite 50 VBL per visual stage, returns to AMOS. B/C/D not tested.

The preparation workflow emitted the exact preflight and byte receipt (run 46316929618, PASS). The matching ASC is now active under tests/current. LAST_GOOD protected.
