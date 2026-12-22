# Mixed-depth AGAPIC + AGBO — source-only stage 2

Supersedes the incomplete stage-1 AGBO status in
[MIXED_DEPTH_SOURCE_STAGE1.md](MIXED_DEPTH_SOURCE_STAGE1.md). Source-only
candidate on alpha.30; no authorization to activate or promote.

## Native paths

- AGAPIC v1/v2: unchanged stage-1 mixed-depth implementations in
  Image Draw, Bank Image Draw, Image Region and Bob Batch/AGAPIC.
- AGBO: direct Bob Blit, explicit bank draw, frame Draw and Update share
  the existing Safe bridge and private painter. The full-frame image
  preflight now accepts source <= screen depth. The Safe bridge checks
  actual inactive BitMap depth against screen state before any write.
- Equal-depth private painter retains its original graphics.library
  Blitter calls, clipping, WaitBlit and existing RP plane selection.
  Only the depth dispatch and shared check change.
- Mixed-depth path uses clipped MC68020 BFEXTU/BFINS fields of up to
  16 pixels, with a plane-major loop. It reuses the validated private
  frame and Chip source/mask, and waits for pending Blitter work before
  CPU access. It does NOT allocate a padded Chip image, call a Blitter
  with invalid source-plane pointers, implicitly swap, or change palettes.
  Source plane numbers retain their indexed colour meaning; selected
  extra planes are zero for visible pixels; all transparent pixels and
  deselected planes are unchanged. Existing image/mask/geometry checks
  are retained and extended to every destination plane. Source deeper
  than destination is refused.
- No change to equal-depth legacy masked graphics.library behavior or
  FICON. Mixed-depth CPU painting has not been performance-benchmarked
  on Amiga hardware; it is deliberately not the equal-depth DMA path.

## Link and provenance

The active builder remains `tools/build_primitives_in_memory.py`
(`build_p2`, exact alpha.30), followed in RAM by stage 1 and
`tools/mixed_depth_bob_in_memory.py`. The latter verifies the exact
stage-1 SHA, re-emits the pinned historical private painter and gate
sites, checks the active geometry-source bytes, and places the mixed
tail in the detached, source-proven Batch prefix of AGBO unit 250.
Stage 1 has already retargeted the public Batch route to its own island;
no existing AP20 stub targets the detached prefix. The new tail calls
the existing scoped plane selection through a local same-unit BSR.L.
Only 2000 bytes of this detached prefix and the three source-authenticated
branch sites may change; all other native units, tokens and offsets
remain unchanged from stage 1. No AP20 unit grows.

Candidate: **216304 bytes**, SHA256
`c61b05f3dbc47987aea7fdd6b1c13dfb673a78e095aed9607447e848154fffcf`.
Title remains alpha.30 (RAM-only candidate not an installable release).
Active alpha.30 and author-promoted alpha.28 LAST_GOOD not modified.
No alternative Lib delivered; existing active test remains unchanged.

## Tests

With existing Unicorn / machine68k dependencies at repository root:

```sh
python3 tools/mixed_depth_bob_in_memory.py
python3 tools/test_mixed_depth_bob_cpu.py
python3 tools/test_mixed_depth_bob_frame_cpu.py
PYTHONPATH=tools python3 -c 'import test_mixed_depth_agapic_cpu as t; from mixed_depth_bob_in_memory import build; t.build=build; t.main()'
python3 tools/amos_preflight.py --strict-target --fail-on-warnings tests/proto/mixed_depth/*.asc
python3 tools/native_cpu_policy.py --self-test
python3 tools/check_aga_delivery_paths.py --self-test
```

- Private painter: 1080 CPU scenarios, all 64 source/destination depth
  pairs at two actual MC68020 memory placements, opaque/masked, clipping
  on negative and right/bottom axes, off-screen no-op, selected/deselected
  planes, missing high plane refusal, source/front/canary and ABI checks.
  Equal-depth case verifies original modeled Blitter dispatch, not hardware DMA.
- Integrated native source routes: exact candidate AP20 token/entry lookup,
  then actual native entry execution with modeled OS in both interpreted
  and compiled memory placements: direct Blit, 64-Bob Draw and 64-Bob
  Update, 4-bit masked and 2-bit opaque sources on 8-bit destination,
  selected-plane Bob, exact full back/front pages, incompatible depth and
  state/bitmap disagreement refusal. The inherited historical fixture uses
  its known P2d-L2b parent from Git in RAM while constructing its model;
  the candidate functions themselves are exact bytes from the linked image.
  This is not a real AMOS Runtime or Compiler execution.
- AGAPIC regression uses stage-2 linked image, 2242 calls including Batch.
- Both ASC prototypes preflight PASS. They capture and decode one-pixel
  images as independent pixel checks, not just return codes. The AGBO
  bench exercises native Get Bob, Mask, Blit, Draw, Update, Planes and
  wider-to-narrower refusal. Neither ASC has been run under AMOS/WinUAE.
- Native CPU and delivery policy self-tests PASS (9/9 and 19/19).

## Remaining validation

Real AMOS interpreted / Runtime and Compiler tests plus WinUAE or A1200
performance. Activate a single exact test Lib/ASC only after explicit
author approval. Preserve both the current alpha.30 and LAST_GOOD until
that approval; no assertion of real Gates B/C/D or FPS.
