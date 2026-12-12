#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Source-exact P5t-a/P5tb/P5x B7 deltas: standalone -> P4b group249.

P5s has the real P4b callback displacement (source_p5s_args), whereas
P5z embeds the historical standalone P5t-a/P5tb/P5x compiled using
a smaller standalone B7 emitter. Their seven callback-relative deltas
differ by one attested constant, causing P5tb ARM to refuse after P5s
Open. Patch ONLY eight 6-byte original CMP/SUB immediates in P5z:
two guard/End checks in P5t-a, two in P5tb live context, two P0c End
bridge checks in P5x mode1, two original B7 Swap checks in P5x mode0.
Preserve every original BCS, End/owner/epoch check and public ABI.
The separate P5x Priority/Flip dispatch patch stays byte-identical.
Every edit is SHA-proven reversible; no source-pinned legacy emitter,
installed Lib, Bob table or Chip cache is modified.
"""
from __future__ import annotations
from hashlib import sha256
from struct import pack
from compiler_bridge_v2_probe import DISPATCH_V2
from m19_g5_p5t_private_close_split_128_emit import (
    _source as standalone_p5s, ENTRY as P5TA_ENTRY,
)
from m19_g5_p5x_auto_update_swap_128_emit import SWAP as P5X_SWAP

CMPI_D0=bytes.fromhex("0c80")
SUBI_D0=bytes.fromhex("0480")
SUBI_D1=bytes.fromhex("0481")
BCS=bytes.fromhex("6500")
PATCHES=8
PATCH_BYTES=PATCHES*6

def link(native:bytes, *,p5s:bytes,p5z:bytes,p5z_labels:dict,
         p5s_args:tuple,b7_labels:dict,p5x_source_meta:dict,
         prior_priority_patch:dict)->tuple[bytes,dict]:
    dispatch=DISPATCH_V2
    old_args=tuple(standalone_p5s()[3])
    new_args=tuple(p5s_args)
    if len(old_args)!=7 or len(new_args)!=7:
        raise ValueError("G5 B7 delta seven-argument source arity drift")
    differences=[n-o for n,o in zip(new_args,old_args)]
    if not differences or len(set(differences))!=1 or differences[0]<=0:
        raise ValueError("G5 P4b callback displacement is NOT source-uniform")
    correction=differences[0]
    if (len(native)&1 or len(native)>=65534
        or not native.startswith(dispatch+p5s)
        or len(p5z)<=2000 or len(p5s)<10000
        or sha256(native).hexdigest()!=prior_priority_patch["patched_sha256"]
        or not prior_priority_patch["exact_b7_end_pair_unchanged"]):
        raise ValueError("G5 original source/Priority patch receipt mismatch")

    cb=b7_labels["p5i_b7_callback_entry"]
    source_keys=("bank_active_state","frame_guard_state",
                 "registry_state","registry_close_entry",
                 "guarded_swap_entry","guarded_close_entry","b7_end_entry")
    if tuple(cb-b7_labels[key] for key in source_keys)!=new_args:
        raise ValueError("G5 P4b actual B7 labels disagree with P5s")
    old_bridge=p5x_source_meta["b7_program_end_bridge_delta"]
    new_bridge=cb-b7_labels["program_end_bridge_entry"]
    if not (old_bridge>0 and new_bridge-old_bridge==correction
            and new_bridge<=65534
            and new_args[1]<=65534 and new_args[6]<=65534):
        raise ValueError("G5 P0c B7 End bridge delta changed asymmetrically")

    shift=len(dispatch)+len(p5s)
    required=(P5TA_ENTRY,"p5tb_live_context","p5tb_context_yes",
              P5X_SWAP,"p5x_plain_swap","p5x_call_swap")
    if any(key not in p5z_labels for key in required):
        raise ValueError("G5 P5z missing source exact entry label")
    def segment(start,end):
        lo=shift+p5z_labels[start];hi=shift+p5z_labels[end]
        if not (len(dispatch)<=lo<hi<=len(native) and not lo&1 and not hi&1):
            raise ValueError("G5 P5z source label interval drift")
        return lo,hi

    edits=[]
    def patch(region,opcode,old,new,name):
        lo,hi=region
        expected=opcode+pack(">I",old)
        updated=opcode+pack(">I",new)
        candidates=[at for at in range(lo,hi-5,2)
                    if native[at:at+6]==expected and
                       native[at+6:at+8]==BCS]
        if len(candidates)!=1 or old==new:
            raise ValueError("G5 "+name+
                             " single source CMPI/SUBI+BCS not found")
        edits.append((candidates[0],expected,updated,name))

    close=segment(P5TA_ENTRY,"p5tb_live_context")
    patch(close,SUBI_D0,old_args[1],new_args[1],"P5t-a guard")
    patch(close,SUBI_D1,old_args[6],new_args[6],"P5t-a End")
    end=segment("p5tb_live_context","p5tb_context_yes")
    patch(end,SUBI_D0,old_args[1],new_args[1],"P5tb guard")
    patch(end,SUBI_D1,old_args[6],new_args[6],"P5tb End")
    mode1=segment(P5X_SWAP,"p5x_plain_swap")
    patch(mode1,CMPI_D0,old_bridge,new_bridge,"P5x P0c bridge CMP")
    patch(mode1,SUBI_D0,old_bridge,new_bridge,"P5x P0c bridge SUB")
    mode0=segment("p5x_plain_swap","p5x_call_swap")
    patch(mode0,CMPI_D0,old_args[4],new_args[4],"P5x Swap CMP")
    patch(mode0,SUBI_D0,old_args[4],new_args[4],"P5x Swap SUB")
    if len(edits)!=PATCHES or len({at for at,*_ in edits})!=PATCHES:
        raise ValueError("G5 eight independent source B7 edits missing")
    if any(abs(at-wat)<6 for at,*_ in edits
           for wat,*_other in prior_priority_patch["windows"]):
        raise ValueError("G5 B7 edit overlaps Priority patch")
    changed=bytearray(native)
    for at,old,updated,_ in edits:
        if changed[at:at+6]!=old:
            raise ValueError("G5 B7 original immediate instruction changed")
        changed[at:at+6]=updated
    fixed=bytes(changed)
    receipt=dict(
        patch_bytes=PATCH_BYTES,patch_count=PATCHES,
        source_old_args=old_args,source_p4b_args=new_args,
        b7_uniform_delta=correction,
        source_old_bridge_delta=old_bridge,
        source_p4b_bridge_delta=new_bridge,
        windows=tuple((at,old.hex(),updated.hex(),name)
                      for at,old,updated,name in edits),
        parent_sha256=sha256(native).hexdigest(),
        patched_sha256=sha256(fixed).hexdigest(),
        source_p5s_sha256=sha256(p5s).hexdigest(),
        source_p5z_sha256=sha256(p5z).hexdigest(),
        source_p5tb_end_unchanged=True,source_b7_guard_active=True,
        priority_patch_unchanged=True,open_end_same_owner=True,
        installable=False,
        gates="RAM source/HUNK/MC68020 only; no real Gates B/C/D/DMA")
    if undo(fixed,receipt)!=native:
        raise ValueError("G5 B7 delta reversible witness failed")
    return fixed,receipt

def undo(patched:bytes,receipt:dict)->bytes:
    if sha256(patched).hexdigest()!=receipt["patched_sha256"]:
        raise ValueError("G5 B7 delta patch SHA witness mismatch")
    raw=bytearray(patched)
    for at,oldhex,newhex,_name in receipt["windows"]:
        old,new=bytes.fromhex(oldhex),bytes.fromhex(newhex)
        if len(old)!=6 or len(new)!=6 or bytes(raw[at:at+6])!=new:
            raise ValueError("G5 B7 reverse instruction receipt mismatch")
        raw[at:at+6]=old
    original=bytes(raw)
    if sha256(original).hexdigest()!=receipt["parent_sha256"]:
        raise ValueError("G5 B7 delta undo altered original source")
    return original
