#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5-P5b source-pinned 128-slot object+stamp layout feasibility audit.

This is an isolated source-emission and PC16/Compiler-unit budget probe,
NOT an AP20 linkage or public 128-Bob implementation. Never write .Lib.
"""
from __future__ import annotations

from hashlib import sha1,sha256
from pathlib import Path
from types import ModuleType
import sys

from m19_g5_object_capacity_probe import emit as emit_objects, PIN as OBJECT_PIN
from m19_p0f_object_identity_emit import (
    emit_object_identity as old_identity, OBJ as OLD_OBJ,
    AGA_CORE, STAMP_TABLE_BYTES as OLD_STAMP_TABLE_BYTES
)
from m19_p0e_split_bridge_emit import AGA_OLD_GROUP, AGA_BRIDGE_DELTA

ROOT=Path(__file__).resolve().parents[1]
IDENTITY_PIN="3e629b3478c36e72277d054fa0c230c5eb66fb5f"
OLD_SLOTS=64
NEW_SLOTS=128
SLOT_BYTES=24
STAMP_BYTES=16
AP20_UNIT_MAX=65534

def generate():
    prior,expanded,labels,changed=emit_objects()
    assert prior==OLD_OBJ and len(expanded)-len(prior)==1536
    old_stamp,old_labels=old_identity()
    assert OLD_STAMP_TABLE_BYTES==OLD_SLOTS*STAMP_BYTES
    source_path=ROOT/"tools/m19_p0f_object_identity_emit.py"
    raw=source_path.read_bytes()
    assert sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()==IDENTITY_PIN
    text=raw.decode("utf8")
    assert text.count("len(OBJ)==2332")==1
    # Rebind imported P0e *only inside the historical identity emitter's
    # isolated execution. Its AGA_CORE is the exact historical frozen bridge;
    # every offset affected by growing OBJ or stamps must be measured anew.
    fake=ModuleType("m19_p0e_object_table_emit")
    fake.MAX_OBJECTS=NEW_SLOTS
    fake.SLOT_BYTES=SLOT_BYTES
    fake.emit_object_table=lambda:(expanded,labels)
    backup=sys.modules.get(fake.__name__)
    try:
        sys.modules[fake.__name__]=fake
        scope={"__name__":"_g5_p5b_128_source","__file__":str(source_path)}
        exec(compile(text.replace("len(OBJ)==2332","len(OBJ)==3868"),
                     str(source_path),"exec"),scope)
        new_stamp,new_labels=scope["emit_object_identity"]()
        assert scope["OBJ"]==expanded
        assert scope["MAX_OBJECTS"]==NEW_SLOTS
        assert scope["STAMP_TABLE_BYTES"]==NEW_SLOTS*STAMP_BYTES
        assert scope["AGA_CORE"]==AGA_CORE
    finally:
        if backup is None:
            del sys.modules[fake.__name__]
        else:
            sys.modules[fake.__name__]=backup
    assert old_stamp[:old_labels["identity_bind_entry"]]==new_stamp[:new_labels["identity_bind_entry"]]
    assert new_labels["identity_stamp_table"]+NEW_SLOTS*STAMP_BYTES==len(new_stamp)
    assert len(new_stamp)-len(old_stamp)==(NEW_SLOTS-OLD_SLOTS)*STAMP_BYTES
    # Exact P0d+P0e+bridge+P0f composition. Old path must be a legal unit
    # before discussing its 128 slot replacement.
    old_total=AGA_OLD_GROUP+len(prior)+len(AGA_CORE)+len(old_stamp)
    new_total=AGA_OLD_GROUP+len(expanded)+len(AGA_CORE)+len(new_stamp)
    assert new_total-old_total==2560
    return dict(objects_old=len(prior),objects_new=len(expanded),
        identity_old=len(old_stamp),identity_new=len(new_stamp),
        total_old=old_total,total_new=new_total,unit_max=AP20_UNIT_MAX,
        bytes_added=2560,existing_bridge_delta=AGA_BRIDGE_DELTA,
        new_bridge_delta=AGA_BRIDGE_DELTA+1536,
        old_stamp_sha256=sha256(old_stamp).hexdigest(),
        new_stamp_sha256=sha256(new_stamp).hexdigest(),
        new_stamp_table_offset=new_labels["identity_stamp_table"],
        identity_bind_old=old_labels["identity_bind_entry"],
        identity_bind_new=new_labels["identity_bind_entry"],
        layout_fits_compiler_unit=(new_total<=AP20_UNIT_MAX),
        qualification="source layout only; P1e/P2d/close/page/API NOT LINKED")

if __name__=="__main__":
    print("G5_P5B_OBJECT_STAMP_LAYOUT_AUDIT",generate(),flush=True)
