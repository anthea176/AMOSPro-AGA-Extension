#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5-P5a source-authenticated PRIVATE persistent-object capacity 64->128.

PROBE ONLY. A 128-slot object table is not linked into AP20: identity stamps,
P1e edits, P2d swap and close paths still assume 64 slots. This instrument
must never be treated as proof of a functioning 128-Bob public engine.
"""
from __future__ import annotations

from hashlib import sha1,sha256
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
PIN="04ad69c389e5115ef91402e1f151d60405e48b47"
SLOT_BYTES=24
OLD=64
NEW=128

def emit():
    source=ROOT/"tools/m19_p0e_object_table_emit.py"
    raw=source.read_bytes()
    blob=b"blob "+str(len(raw)).encode()+b"\0"+raw
    assert sha1(blob).hexdigest()==PIN,"P0e historical emitter changed"
    text=raw.decode("utf8")
    marker="MAX_OBJECTS = 64"
    assert text.count(marker)==1
    def isolated(code,name):
        ns={"__name__":"_g5_p5a_"+name,"__file__":str(source)}
        exec(compile(code,ns["__file__"],"exec"),ns)
        return ns["emit_object_table"]()
    old,old_labels=isolated(text,"old")
    new,new_labels=isolated(text.replace(marker,"MAX_OBJECTS = 128"),"new")
    assert len(old)==2332
    assert old_labels==new_labels,("unexpected code-entry relocation",old_labels,new_labels)
    assert old_labels["object_table"]+OLD*SLOT_BYTES==len(old)
    assert new_labels["object_table"]+NEW*SLOT_BYTES==len(new)
    assert len(new)-len(old)==(NEW-OLD)*SLOT_BYTES
    # Code changes solely in the object-id comparison and reset word count.
    op_end=old_labels["object_root"]
    changed=[i for i,(a,b) in enumerate(zip(old[:op_end],new[:op_end])) if a!=b]
    assert 1<=len(changed)<=8,changed
    assert old[old_labels["object_root"]:] == bytes(8+OLD*SLOT_BYTES)
    assert new[new_labels["object_root"]:] == bytes(8+NEW*SLOT_BYTES)
    return old,new,new_labels,changed

def receipt():
    old,new,labels,changed=emit()
    return dict(source_git_blob=PIN,source64_sha256=sha256(old).hexdigest(),
        source128_sha256=sha256(new).hexdigest(),source64_bytes=len(old),
        source128_bytes=len(new),id_max=128,slot_bytes=SLOT_BYTES,
        added_object_bytes=1536,code_diff_offsets=changed,
        object_root_offset=labels["object_root"],
        object_table_offset=labels["object_table"],
        integration="NOT LINKED; 64-slot identity, edit, swap and reset dependencies remain")

if __name__=="__main__":
    print("G5_P5A_OBJECT_TABLE_SOURCE_PROBE_PASS",receipt())
