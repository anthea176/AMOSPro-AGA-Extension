#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5/0.15 PRIVATE source-proven P2b planar Flip 128 pixel/alpha-mask kernel.

Append exact full P2b orientation source, with ONLY its verified width/
height upper comparison generalized 4096 -> 32767 in an isolated source
variant. Original 4M-pixel/16MB AGBO budget and all overflow checks remain.
A0=validated planar source, A1=disjoint writable destination; D0/D1=
width/height, D4=colour depth plus optional 1-bit mask (1..9),
D5=mode 0/1/2/3, D6/D7=source/dest capacity. D3=1/0, D2=0.

The original P2b Chip materializer is also included as a PRIVATE entry,
but IS NOT connected to B7, called by this wrapper or qualified for
allocation ownership here. The pure kernel requires a separately checked
AGBO directory, P0f identity and Chip lifecycle from its FUTURE caller.
No new cache, public API token, allocation or DMA in this stage.
No installed .Lib, no true Runtime/Compiler/physical hardware claim.
"""
from __future__ import annotations

from hashlib import sha256
from pathlib import Path
from compiler_bridge_v2_probe import DISPATCH_V2
from m19_g5_bob_geometry_source import PINS,variant,emit_source

ENTRY="g5_015_flip_pixels_128_private_entry"
CHIP_ENTRY="g5_015_flip_chip_materialize_128_unrouted_entry"
HISTORICAL="m19_p2b_planar_orientation020_emit"
FUNCTION="emit_planar_orientation020"
MAX_SIDE=32767
MAX_PIXELS=4*1024*1024

def source_verified_variant():
    path=Path(__file__).with_name(HISTORICAL+".py")
    original=path.read_bytes()
    if sha256(original).hexdigest()!=PINS[HISTORICAL]:
        raise ValueError("G5 Flip source P2b SHA drift")
    source=original.decode("utf-8")
    changed=variant(HISTORICAL,source)
    orig,old_labels,old_immediates=emit_source(HISTORICAL,source,FUNCTION)
    new,new_labels,new_immediates=emit_source(HISTORICAL,changed,FUNCTION)
    if (old_labels!=new_labels or len(orig)!=len(new)
            or len(new)&1 or orig==new):
        raise ValueError("G5 Flip must keep exact source P2b offsets")
    touches=[]
    for old,newimm in zip(old_immediates,new_immediates):
        begin,end,op,value,dst,size=old
        if newimm==(begin,end,op,value,dst,size):
            continue
        if newimm!=(begin,end,"cmp",MAX_SIDE,dst,size) or op!="cmp" or value!=4096:
            raise ValueError("G5 Flip unexpected historical source change")
        touches.append((begin,end))
    if (len(old_immediates)!=len(new_immediates) or len(touches)!=2
        or any(orig[i]!=new[i] and not any(a<=i<b for a,b in touches)
               for i in range(len(new)))):
        raise ValueError("G5 Flip changed more than two source width/height guards")
    keys=("p2b_planar_orientation_entry","p2b_planar_chip_prepare_entry")
    if any(k not in new_labels or new_labels[k]&1 for k in keys):
        raise ValueError("G5 Flip missing source entry")
    return new,new_labels,dict(
        original_sha256=sha256(orig).hexdigest(),
        source_file_sha256=PINS[HISTORICAL],
        isolated_source_sha256=sha256(changed.encode()).hexdigest(),
        native_sha256=sha256(new).hexdigest(),
        native_bytes=len(new),original_cmp_changes=len(touches),
        max_side=MAX_SIDE,max_pixels=MAX_PIXELS,plane_count_max=9,
        entries={k:new_labels[k] for k in keys},
        external_chip_lifetime="NOT YET ROUTED",
        source="original P2b color/mask planar MC68020 emitter, SHA pinned",
        real_chip_Dma="UNTESTED")

def emit(base:bytes,source_labels:dict[str,int],*,source_prefix:bytes,
         with_dispatcher:bool=True):
    dispatch=DISPATCH_V2 if with_dispatcher else b""
    if (not base.startswith(dispatch+source_prefix)
        or len(base)&1 or len(base)>=65534):
        raise ValueError("G5 Flip pixels requires exact one native candidate")
    pixel,labels,proof=source_verified_variant()
    result=base+pixel
    if len(result)&1 or len(result)>=65534:
        raise ValueError("G5 Flip pixels exceeds AP20 one-native unit")
    at=len(base)
    output_labels={
        ENTRY:at+labels["p2b_planar_orientation_entry"],
        CHIP_ENTRY:at+labels["p2b_planar_chip_prepare_entry"],
    }
    return result,output_labels,dict(
        **proof,
        entry=output_labels[ENTRY]-len(dispatch),
        chip_entry=output_labels[CHIP_ENTRY]-len(dispatch),
        added_bytes=len(pixel),source_prefix_sha256=sha256(source_prefix).hexdigest(),
        mask_mirror=True,orientation_modes=4,color_depths="1..8, optional 1 mask",
        no_new_cache=True,public="PENDING: source AGBO/B7/Col integration",
        installable=False,gates="SOURCE/PURE MC68020 ONLY; B/C/D/DMA untested")
