#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5 0.15 PRIVATE atomic P0f/P0j/B8/Flip source collision MC68020.

Source-pin and specialize the *existing* synchronous Col MC68020 chain,
not the installed library, historical P2a emitter or another Bob cache.
One native entry:
  live P5lb/B8/Limit context -> P0f/P0j original source+Chip pair ->
  original AGBO hotspot WORD stamp -> P5d/B8 Flip projection to LONG ->
  source P2a LONG clipped geometry -> original Chip mask with Flip bits ->
  P0f/AGBO stamp + P0j Chip pair + P5d Flip/epoch + Limit context RECHECK.

D0=Bob A, D1=Bob B (distinct 1..128), D4=mode (0 rect, 1 pixel).
A5=AMOS owner. A0/A1/A4 caller pointers ignored.
D3=-1 fail-closed /0 miss /1 hit; D2=0, preserve other AMOS regs
(including A3) and stack. One engine-owned stack frame, no Chip/Bob
allocation, no duplicated mirror mask, no external descriptor input.

The helper labels MUST be emitted in the ONE source-linked RAM group
with pinned P5d/P0f/P0j/B8 and within 65534 bytes. A successful
model-CPU test is not a public Col, a distributable .Lib, an integral
Gate A, real AMOS Runtime B, Compiler C or physical DMA/Amiga D.
"""
from __future__ import annotations

from hashlib import sha1,sha256
from pathlib import Path

from m19_g5_015_bob_col_pair_geometry_128_emit import source_verified_variant as geom_variant
from m19_g5_015_col_flip_bit_kernel_128_emit import source_verified_variant as mask_variant
from compiler_bridge_v2_probe import DISPATCH_V2
from m19_g5_015_col_source_flip_pair_hotspots_128_emit import OUTPUT_BYTES as PROJECTED_BYTES

ROOT=Path(__file__).resolve().parents[1]
ORIGINAL="m19_g5_015_bob_col_source_kernel_128_emit.py"
ORIGINAL_GIT_BLOB_SHA1="c3be8630f79887949f31c4c0f61ceee3111f06e9"
ENTRY="g5_015_col_flip_atomic_128_private_entry"
FRAME=704
PROJECTION=448
PROJECTION_AGAIN=472
CHIP_AGAIN=496
LIMITS_SNAP=624
assert PROJECTED_BYTES==24 and PROJECTION_AGAIN==PROJECTION+24
assert CHIP_AGAIN==PROJECTION_AGAIN+24
assert CHIP_AGAIN+120<=LIMITS_SNAP and LIMITS_SNAP+48<=FRAME


def _once(source:str,old:str,new:str,*,tag:str)->str:
    if source.count(old)!=1:
        raise ValueError(f"G5 Col atomic SOURCE DRIFT {tag}: {source.count(old)}")
    return source.replace(old,new,1)


def pinned_atomic_emitter():
    path=ROOT/"tools"/ORIGINAL
    original=path.read_bytes()
    blob=sha1(b"blob "+str(len(original)).encode()+b"\0"+original).hexdigest()
    if blob!=ORIGINAL_GIT_BLOB_SHA1:
        raise ValueError("G5 Col atomic base source Git blob identity changed")
    old_src=original.decode("utf-8")
    src=old_src
    def rep(old,new,tag):
        nonlocal src
        src=_once(src,old,new,tag=tag)

    rep('ENTRY="g5_015_bob_col_source_kernel_128_private_entry"',
        f'ENTRY="{ENTRY}"',"private entry")
    rep("FRAME=448","FRAME=704","stack frame")
    rep("CONTEXT_AGAIN=CONTEXT+CONTEXT_BYTES",
        "CONTEXT_AGAIN=CONTEXT+CONTEXT_BYTES\n"
        "PROJECTION=448\nPROJECTION_AGAIN=472\nCHIP_AGAIN=496\nLIMITS_SNAP=624",
        "new scratch")
    rep("assert CONTEXT_AGAIN+CONTEXT_BYTES<=FRAME",
        "assert CONTEXT_AGAIN+CONTEXT_BYTES<=PROJECTION\n"
        "assert CHIP_AGAIN+PAIR_BYTES<=LIMITS_SNAP\n"
        "assert LIMITS_SNAP+48<=FRAME",
        "stack overlap guard")
    rep("         chip_entry:int,geometry_entry:int,kernel_entry:int,context_entry:int,\n"
        "         with_dispatcher:bool=True):",
        "         chip_entry:int,geometry_entry:int,kernel_entry:int,context_entry:int,\n"
        "         projection_entry:int,with_dispatcher:bool=True):",
        "projection source entry ABI")
    rep("offsets=(pair_entry,chip_entry,geometry_entry,kernel_entry,context_entry)",
        "offsets=(pair_entry,chip_entry,geometry_entry,kernel_entry,context_entry,"
        "projection_entry)","source entry list")
    rep("len(set(offsets))!=5","len(set(offsets))!=6",
        "source entry uniqueness")

    # The original AGBO WORDs are read via P0f stamp_verify_entry BEFORE
    # asking the current source-owned Flip service to project four LONGs.
    rep(
        '    source_hotspot("id_b",PAIR+60,STAMP_B,HOTSPOTS+4)\n\n'
        "    # P2a source formatter",
        '    source_hotspot("id_b",PAIR+60,STAMP_B,HOTSPOTS+4)\n'
        '    G("id_a",D(0));G("id_b",D(1))\n'
        "    scratch(PAIR,0);scratch(HOTSPOTS,1);scratch(PROJECTION,6)\n"
        "    pc_call(projection_entry)\n"
        '    c.move(A(7),A(2));c.tst(D(3));B(7,"col_source_refuse")\n\n'
        "    # P2a source formatter",
        "P0f to Flip LONG projection")
    rep(
        "    scratch(HOTSPOTS,3)\n"
        "    c.move(M(2,CONTEXT+8),A(4))",
        "    scratch(PROJECTION,3)  # signed LONGs; never truncate to WORD\n"
        "    c.move(M(2,CONTEXT+8),A(4))",
        "LONG native geometry")
    rep(
        "    G(\"mode\",D(0))\n"
        "    scratch(DESCRIPTORS,0)\n"
        "    scratch(DESCRIPTORS+40,1)\n"
        "    pc_call(kernel_entry)",
        "    G(\"mode\",D(0))\n"
        "    scratch(DESCRIPTORS,0)\n"
        "    scratch(DESCRIPTORS+40,1)\n"
        "    c.move(M(2,PROJECTION+16),D(1)) # Bob A Flip\n"
        "    c.move(M(2,PROJECTION+20),D(4)) # Bob B Flip\n"
        "    pc_call(kernel_entry)",
        "Flip mask argument ABI")


    # A Limit setter must not change any of the three active rectangles
    # while we are comparing source Chip pixels. The two owned Bob IDs
    # are checked by chip_entry BEFORE this helper is first called.
    # A table pointer of zero is the authenticated unconfigured state.
    limits_helper = (
        "    def three_limit_slots(again):\n"
        "        tag='col_source_limits_again' if again else 'col_source_limits_first'\n"
        "        c.move(M(2,CONTEXT+8),D(4))\n"
        "        c.tst(D(4));B(7,tag+'_done')\n"
        "        for which,start in ((None,0),('id_a',16),('id_b',32)):\n"
        "            c.move(M(2,CONTEXT+8),A(0))\n"
        "            if which is not None:\n"
        "                G(which,D(0));c.shift(0,4,left=True)\n"
        "                c.raw('d1c0') # ADDA.L ID*16,A0\n"
        "            for off in range(0,16,4):\n"
        "                c.move(M(0,off),D(4))\n"
        "                if again:\n"
        "                    c.alu('cmp',M(2,LIMITS_SNAP+start+off),4)\n"
        "                    B(6,'col_source_refuse')\n"
        "                else:\n"
        "                    c.move(D(4),M(2,LIMITS_SNAP+start+off))\n"
        "        L(tag+'_done')\n\n"
    )
    rep(
        "    def source_hotspot(id_key,record,stamp,hot,*,recheck=False):",
        limits_helper+"    def source_hotspot(id_key,record,stamp,hot,*,recheck=False):",
        "real three-rectangle Limit snapshot helper")
    rep(
        '    B(7,"col_source_refuse")\n\n'
        '    source_hotspot("id_a",PAIR,STAMP_A,HOTSPOTS)',
        '    B(7,"col_source_refuse")\n'
        "    three_limit_slots(False)\n\n"
        '    source_hotspot("id_a",PAIR,STAMP_A,HOTSPOTS)',
        "Limit snapshot after checked IDs")
    rep(
        '        B(6,"col_source_refuse")\n'
        '    B(0,"col_source_return")',
        '        B(6,"col_source_refuse")\n'
        "    three_limit_slots(True)\n"
        '    B(0,"col_source_return")',
        "Limit snapshot recheck before commit")

    # Existing P0f double-ID check and both original AGBO-stamp checks
    # remain unchanged. Additionally read P0j two-bank Chip descriptors
    # AGAIN, to reject a changed source mask pointer/cache generation.
    rep(
        '    source_hotspot("id_b",PAIR+60,STAMP_B,HOTSPOTS+4,recheck=True)\n'
        "    live_context(CONTEXT_AGAIN)",
        '    source_hotspot("id_b",PAIR+60,STAMP_B,HOTSPOTS+4,recheck=True)\n'
        '    G("id_a",D(0));G("id_b",D(1))\n'
        "    scratch(CHIP_AGAIN)\n"
        "    pc_call(chip_entry)\n"
        '    c.move(A(7),A(2));c.tst(D(3));B(7,"col_source_refuse")\n'
        "    for off in range(0,PAIR_BYTES,4):\n"
        "        c.move(M(2,PAIR+off),D(4))\n"
        "        c.alu('cmp',M(2,CHIP_AGAIN+off),4)\n"
        '        B(6,"col_source_refuse")\n'
        "    # Same two mirrored LONG hotspots AND exact Flip modes.\n"
        '    G("id_a",D(0));G("id_b",D(1))\n'
        "    scratch(PAIR,0);scratch(HOTSPOTS,1);scratch(PROJECTION_AGAIN,6)\n"
        "    pc_call(projection_entry)\n"
        '    c.move(A(7),A(2));c.tst(D(3));B(7,"col_source_refuse")\n'
        "    for off in range(0,24,4):\n"
        "        c.move(M(2,PROJECTION+off),D(4))\n"
        "        c.alu('cmp',M(2,PROJECTION_AGAIN+off),4)\n"
        '        B(6,"col_source_refuse")\n'
        "    live_context(CONTEXT_AGAIN)",
        "P0j Chip and P5d Flip rechecks")
    rep("        original_mask_kernel=True,one_source_owner=True,",
        "        original_mask_kernel=True,flip_mask_source_bits=True,\n"
        "        atomic_single_native_entry=True,source_chip_rechecked=True,\n"
        "        limit_three_slots_rechecked=True,\n"
        "        projected_long_hotspots=True,flip_modes_rechecked=True,\n"
        "        one_source_owner=True,",
        "testable private metadata")
    # Diagnostic-only replacement in the SHA-pinned in-memory variant.
    # Preserve the source emitter and machine code; expose exact group size.
    rep(
        'raise ValueError("G5 P0f/P0j/P2a chain must append to ONE native group")',
        'raise ValueError("G5 Col Flip atomic AP20 overflow: base=%d emitted=%d limit=65534 over=%d" % (len(base),len(native),len(native)-65534))',
        "native group exact size diagnostic")
    rep('        public="PENDING: B7 render clipping/Flip and tokens",',
        '        public="PRIVATE CPU ONLY; public Col still refuses Flip 1/2/3",',
        "public safety notice")
    env={"__name__":"_g5_015_col_flip_atomic_src",
         "__file__":str(path)}
    exec(compile(src,str(path),"exec"),env)
    if env.get("ENTRY")!=ENTRY or env.get("FRAME")!=FRAME:
        raise ValueError("G5 Col atomic source-variant entry/frame drift")
    return env["emit"], dict(
        original_git_blob_sha1=blob,
        original_source_sha256=sha256(original).hexdigest(),
        source_variant_sha256=sha256(src.encode()).hexdigest(),
        entry=ENTRY,frame_bytes=FRAME,projection_bytes=PROJECTED_BYTES,
        chip_recheck_bytes=120,source_pinned=True)


def emit(base:bytes,source_labels:dict[str,int],*,source_prefix:bytes,
         pair_entry:int,chip_entry:int,geometry_entry:int,
         kernel_entry:int,context_entry:int,projection_entry:int,
         with_dispatcher:bool=True):
    # Reject unrelated geometry or kernel variants at the builder boundary.
    geom=geom_variant(long_hotspots=True)
    mask,_,mask_meta=mask_variant()
    if (len(geom)&1 or len(mask)&1 or len(geom)>=32766
        or len(mask)>=32766 or not mask_meta["original_mask_addressing"]
        or mask_meta["installable"]):
        raise ValueError("G5 atomic Flip requires exact source P2a LONG/mask")
    shift=len(DISPATCH_V2) if with_dispatcher else 0
    if base[shift+geometry_entry:shift+geometry_entry+len(geom)]!=geom:
        raise ValueError("G5 Col atomic wrong LONG geometry helper bytes")
    if base[shift+kernel_entry:shift+kernel_entry+len(mask)]!=mask:
        raise ValueError("G5 Col atomic wrong original-mask Flip helper bytes")
    fun,provenance=pinned_atomic_emitter()
    native,labels,meta=fun(
        base,source_labels,source_prefix=source_prefix,
        pair_entry=pair_entry,chip_entry=chip_entry,
        geometry_entry=geometry_entry,kernel_entry=kernel_entry,
        context_entry=context_entry,projection_entry=projection_entry,
        with_dispatcher=with_dispatcher)
    if (meta["installable"] or not meta["atomic_single_native_entry"]
        or not meta["source_chip_rechecked"] or not meta["flip_modes_rechecked"]
        or not meta["limit_three_slots_rechecked"]
        or labels.get(ENTRY)!=len(base) or len(native)>=65534):
        raise ValueError("G5 atomic Flip source/native/AP20 invariant violation")
    return native,labels,{**meta,**provenance,
        "public":False,"installable":False,
        "source_geometry_sha256":sha256(geom).hexdigest(),
        "source_flip_kernel_sha256":sha256(mask).hexdigest(),
        "source_owner":"ONE P5d/P0f/P0j/B8; no second 128-Bob table",
        "gates":"TARGETED MC68020 CPU MODEL ONLY; not A integral, B/C/D/DMA"}


if __name__=="__main__":
    print("G5_015_COL_FLIP_ATOMIC_PRIVATE_SRC_PIN",pinned_atomic_emitter()[1],
          flush=True)
