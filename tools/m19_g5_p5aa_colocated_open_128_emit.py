#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5-P5aa: source-IDENTICAL P5s + P5z in ONE AP20 unit, RAM-only.

Eliminate the P5s(group292)->P5z(group294) cross-unit call by composing
their exact qualified native byte strings as adjacent portions of one
new group, preserving each source's internal PC-relative calls and data.
An added private BSR.W wrapper calls the exact P5s completed-open entry
then the exact P5z ARM/rollback entry, with a single AMOS-style numeric
D2=0 / D3=0 or 1. No OS Open is duplicated or reverse-engineered.

SOURCE P5s presumes ORIGINAL AGA Screen Open already succeeded; the
historical public function index12/group145 is NOT called or rewritten.
The co-located group has its OWN private P5k/B8/End roots; public Bob,
Swap, Close and Open routes still point to DIFFERENT groups. No public
token may be rebound until all those routes share the same roots.
Never install or export this partial HUNK. Gates B/C/D/DMA not executed.
"""
from __future__ import annotations

from hashlib import sha1,sha256
from pathlib import Path
from m68k_emit import Code,D
from m19_g5_p5t_private_close_split_128_emit import _source as p5s_source
from m19_g5_p5s_open_end_handoff_128_emit import (
    emit as emit_p5s,ENTRY as P5S_ENTRY,
)
from m19_g5_p5z_open_arm_rollback_128_emit import (
    emit as emit_p5z,ENTRY as P5Z_ENTRY,
)

P5Z_SOURCE_GIT_BLOB="168d47fede109b4899f0fc2e814ca853cd4469dd"
P5Z_NATIVE_SHA256="0e1a20c5bbb0fefa7d5dd9a8e784099274989d2f3625cfbc5f955c1ad9aebceb"
P5S_NATIVE_BYTES=32204
P5Z_NATIVE_BYTES=5390
ENTRY="p5aa_colocated_after_original_open_128_entry"


def source_parts(p5s_args=None):
    source_blob,p5s_labels,deltas,default_args=p5s_source()
    # The qualified P5s *production RAM builder* parameterizes B7
    # callback/guard/state deltas using the exact P4b source symbols.
    # The stand-alone Unicorn fixture instead uses emit_b7() defaults.
    # Both are genuinely source-emitted MC68020, with identical labels
    # and lengths but possibly DIFFERENT immediate delta words. Never
    # clone raw bytes from a HUNK instead of reconstructing this source.
    args=tuple(default_args if p5s_args is None else p5s_args)
    if len(args)!=7 or any(not isinstance(x,int) for x in args):
        raise ValueError("G5-P5aa seven exact native P5s source deltas required")
    p5s,p5s_labels_live,p5s_meta=emit_p5s(*args)
    assert p5s_labels_live==p5s_labels
    path=Path(__file__).with_name("m19_g5_p5z_open_arm_rollback_128_emit.py")
    raw=path.read_bytes()
    blob=sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
    if blob!=P5Z_SOURCE_GIT_BLOB:
        raise ValueError(f"G5-P5aa exact P5z source changed {blob}")
    p5z,p5z_labels,p5z_meta=emit_p5z()
    if (len(p5s)!=P5S_NATIVE_BYTES or len(p5z)!=P5Z_NATIVE_BYTES or
            sha256(p5z).hexdigest()!=P5Z_NATIVE_SHA256 or
            P5S_ENTRY not in p5s_labels or P5Z_ENTRY not in p5z_labels):
        raise ValueError("G5-P5aa source-native P5s/P5z drift")
    return p5s,p5s_labels,p5z,p5z_labels,source_blob,blob


def emit(p5s_args=None)->tuple[bytes,dict[str,int],dict]:
    p5s,slabels,p5z,zlabels,sblob,zblob=source_parts(p5s_args)
    c=Code()
    c.raw(p5s.hex())
    c.labels.update({"p5s_"+name:offset for name,offset in slabels.items()})
    c.raw(p5z.hex())
    c.labels.update({"p5z_"+name:len(p5s)+offset for name,offset in zlabels.items()})
    B,L=c.branch,c.label

    L(ENTRY)
    c.raw("48e7fffe") # saves D0-D7/A0-A6; no arguments are popped
    # Source P5s needs A0 = exactly pinned P5i B7 callback.
    # BSR remains signed-PC16 because P5s ENTRY is near its own tail,
    # even though its whole code group is > 32 KiB.
    B(1,"p5s_"+P5S_ENTRY)
    c.tst(D(3));B(7,"p5aa_refuse")
    # P5s installed P5r owner, B8 2 pages, and two End callbacks.
    # P5z authenticates source P5r and arms P5tb. Its failure path
    # calls ORIGINAL P5t-a guarded Close if and only if safe.
    B(1,"p5z_"+P5Z_ENTRY)
    c.tst(D(3));B(7,"p5aa_refuse")
    L("p5aa_success")
    c.raw("4cdf7fff760174004e75")
    L("p5aa_refuse")
    c.raw("4cdf7fff760074004e75")
    native=c.out()
    assert native.startswith(p5s+p5z)
    assert c.labels[ENTRY]==len(p5s)+len(p5z)
    assert 0< len(native) < 65500 and len(native)%2==0
    assert 0<len(native)-c.labels[ENTRY]<100
    # Guard the two LOCAL calls' displacement, independent of where the
    # combined AP20 group is placed in Runtime/Compiler memory.
    for name in ("p5s_"+P5S_ENTRY,"p5z_"+P5Z_ENTRY):
        displacement=c.labels[name]-(c.labels[ENTRY]+6)
        if abs(displacement)>32766:
            raise ValueError("G5-P5aa source entry beyond local BSR.W range")
    return native,c.labels,dict(
        p5s_source_git_blob=sblob,p5z_source_git_blob=zblob,
        p5s_sha256=sha256(p5s).hexdigest(),
        p5z_sha256=sha256(p5z).hexdigest(),
        p5s_parametrization=("SOURCE P4b parent" if p5s_args is not None
                            else "source B7 independent CPU fixture"),
        sha256=sha256(native).hexdigest(),
        native_bytes=len(native),added_bytes=len(native)-len(p5s)-len(p5z),
        p5s_bytes=len(p5s),p5z_bytes=len(p5z),entry=c.labels[ENTRY],
        p5s_entry=c.labels["p5s_"+P5S_ENTRY],
        p5z_entry=c.labels["p5z_"+P5Z_ENTRY],
        close="real P5z/P5t-a source rollback on refused ARM",
        semantics="P5s completed Open AFTER source original Open, then P5tb ARM",
        route="PRIVATE co-located P5s+P5z group ONLY",
        public="ORIGINAL OPEN/Bob/Swap/Close STAGED ROUTES UNMODIFIED",
        installable=False,
        gates="Targeted MC68020/AP20; B/C/D/DMA not executed")


if __name__=="__main__":
    print("G5_P5AA_128_COLOCATED_POST_OPEN_MC68020_SOURCE",emit()[2],flush=True)
