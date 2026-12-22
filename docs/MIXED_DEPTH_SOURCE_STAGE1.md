# Mixed-depth AGAPIC — source-only stage 1

Status: partial implementation, not a promotion. Parent is the active alpha.30
(205712 bytes, SHA256
`6f303b9c4d5d69f62b272a969d40b5a4cc9de8ae2574703b52d16f4d0829cac6`).
The active builder is `tools/build_primitives_in_memory.py`, entry `build_p2`,
which reconstructs this exact binary from the frozen alpha.28 parent using
the MC68020 assembly source. Both active Lib and LAST_GOOD are read-only.

## Implemented and CPU verified

* `Aga Image Draw`, `Aga Bank Image Draw`, `Aga Image Region` and the
  AGAPIC backend of `Aga Bob Batch`. ABI, indexed colours and v2 ModeID
  constraints unchanged. Source depth <= destination depth (1..8).
* Validate the actual bitmap depth against screen state and every destination
  plane, including extra planes, before painting; deeper source still rejected.
* Existing equal-depth full/fragment 68020 kernels kept. Mixed-depth groups
  are zero-extended in 16 bytes of local stack scratch before invoking the same
  kernels, with the original mask and clipping. Transparent pixels preserve
  every plane; visible pixels clear extra high planes. No Chip allocation,
  implicit palette, swap, or wait added.
* Source-pinned original emissions must match the verified parent byte-for-byte.
  Two local AP20 islands avoid oversized 65534-byte units; existing native
  bodies are preserved except three source-proven embedded RBSR group indices.
  All affected public token indices and RBSR destinations are remapped.
  The historical batch count of 65535 is retained.
* Candidate generated in RAM only: 216304 bytes, SHA256
  `42958018271be2b0fcff44f1126cf4e2ee346e1457b14540e93fbf55708ce2f9`,
  maximum public PC16 displacement 11704. No new library file or title/version
  promotion. The source-only candidate deliberately retains its parent's title.

## Remaining native AGBO Bob paths (not implemented)

| Path | Audit |
|---|---|
| `Aga Bob Blit` | `m19_p0d_safe_bank_blit_emit.py`: state depth equals descriptor depth at `draw_live_image_resolved`. |
| Explicit bank / object draw | `m19_p0j_explicit_safe_draw_emit.py` joins the same guarded path. |
| Frame draw / update | `m19_p0j_frame_image_preflight_emit.py`: source depth equals state depth in `img_gate_found`; must keep preflight before any writes. |
| Private native painter | `m19_p0d_private_blit_emit.py`: bitmap depth equality, source BitMap plane pointers built from the staged Chip data, destination pointer validation for participating planes, graphics.library masked/opaque calls and WaitBlit. |
| Plane selection | `m19_p2c_bob_planes_emit.py`: private RastPort mask scoped to Bob ID; any extra-plane clear must respect this selection as well as the image mask. |

Do not weaken the three equality guards alone. The AGBO native path must
validate extra destination planes, preserve existing equal-depth DMA path,
guarantee zero for selected extra planes on visible pixels without reading
beyond staged source, preserve transparent and deselected planes, and cover
explicit bank, frame preflight, per-Bob selection, clipping and fill/restore on
both buffers. It still rejects mixed depth in this stage. No claim of AGBO
implementation or hardware DMA validation. FICON contracts untouched.

## Checks and reproduction

From repository root, with the existing machine68k Python dependencies:

```sh
python3 tools/build_primitives_in_memory.py --vasm /path/to/vasmm68k_mot
python3 tools/mixed_depth_in_memory.py
python3 tools/test_mixed_depth_agapic_cpu.py
python3 tools/amos_preflight.py --strict-target --fail-on-warnings tests/proto/mixed_depth/MIXED_DEPTH_AGAPIC_UNVALIDATED.asc
python3 tools/native_cpu_policy.py --self-test
python3 tools/check_aga_delivery_paths.py --self-test
```

Local Gate A PASS, actual linked MC68020 code via modeled Runtime/direct
Compiler dispatch, independent planar oracle:
- 1536 matrix draws/regions/refusals in both layouts, v1/v2, all 64 pairs,
  opaque/masked, clipping and page padding.
- 256 batch calls across the same matrix, two records per call.
- Including regression checks: 642 successful draws, 320 regions, 830 refusals,
  32 captures, 162 info queries, plus the 256 batch calls.
- Complete pages, source banks, front/canaries and ABI checked by existing
  fixtures. Extra missing plane rejects; opaque no-mask mixed draw passes.
- Parent rebuilt with VASM -m68020 and exact hash checked. AP20 token/relocation
  audit and static ASC preflight pass. Policy self-tests 9/9 and 19/19.

The ASC is a pending Runtime/Compiler prototype, with independent one-pixel
capture checks and RAM result log. It must not replace the current active ASC.
AMOS Runtime (B), real AMOS Compiler (C), and WinUAE/hardware are NOT tested.
Native AGBO CPU/AMOS tests and final integration remain open.
