# S2j 0.15.0-alpha.8 — future single visual campaign

**Prototype only. Do not execute with alpha.7.** Target candidate 170824 bytes, SHA256 `6182b96a09aa0d3018c4f0c5e024a36d859f32383396d780dc77088838c34760`. Requires AGA 320x256x256 PAL, MC68020+, AMOS Professional, graphics.library V39/V40, bank 29 free and a free scratch bank in 100..255. The ABK is exactly the S2e/S2h/S2i fixture (blob `fcc7f978aa73ae755d8028905f8e4a84c001214e`), copied by Git blob, no asset regeneration.

After explicit activation, install the canonical Lib, restart AMOS, merge the ASC as ASCII, keep the ABK beside the launch file. Run Runtime then a newly compiled executable. Each visual stage holds 80 VBL; no permanent terminal loop. Log names: RAM:M19_S2J_INTERPRETED.TXT, RAM:M19_S2J_RUNTIME.TXT, RAM:M19_S2J_COMPILED.TXT. Preserve distinct B/C logs and report visual observations.

- Two asymmetric 64x16 objects: image 17 simple (red/orange/yellow), image 23 attached (15 colors). Fixed vertical marks indicate logical X; anchor Y=80. Modes 0/1/2/3: observe both reflections and no anchor shift. Flip changes the reflected hotspot.
- Global interior outline (77,68,161,25), individual outline (81,73,31,10). Before next Move/Flip, image remains unchanged. The global rectangle cuts both sprites (left of simple, right of attached); after update, only pixels inside the effective mask remain; no width renegotiation.
- Edge/outside/return sequence; frame 18 has negative hotspot, orientation retained. Last Off followed by re-Show resets orientation/individual limit, keeps global bound (the simple sprite remains visibly cut on the left). After bank Erase the same image still flips from the private cache. Bank Free then Close releases global-only state.
- First configure a global limit before Show; S2i insertion/deletion must succeed when empty. Compare 6812 immutable bank bytes and separately generation +2. Refuse 6 invalid/active requests.

Expected integer witnesses: SHOW_OK 3, FLIP_OK 11, LIMIT_OK 7, MOVE_OK 9, REFUSE_OK 6, GET_OK 17, BYTE_OK 6812, EDIT_OK 2, OFF_OK 2, FREE_OK 1. RESULT 1 ERR 0 CLEAN_ERR 0 CLOSE_RETURNED 1. VERDICT VISUAL_CONFIRMATION_REQUIRED. Memory baseline before log creation; RAM log/buffer overhead must not be equated with a leak.

No native B/C/D or visual PASS claimed. Gate A preflight and full regression pending.
