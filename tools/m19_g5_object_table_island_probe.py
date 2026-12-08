#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5-P5c private P0e 128-object external-data island, source-only prototype.

Re-emits a source-pinned legacy P0e native routine with all 128*24 object
records outside its Compiler V2 unit. The trusted owner provisions a 3072-byte
contiguous allocation and installs its aligned address at object_root+4.
This is ONLY an isolated core. No allocation, TypeOfMem or Close/End lifecycle
is implemented here; DO NOT link into public AP20 or installed .Lib.
"""
from __future__ import annotations

from hashlib import sha1,sha256
from pathlib import Path

from m19_g5_object_capacity_probe import emit as original_variants, PIN

ROOT=Path(__file__).resolve().parents[1]
COUNT=128
SLOT_BYTES=24
ISLAND_BYTES=COUNT*SLOT_BYTES

def emit():
    old,static,old_labels,_changes=original_variants()
    source=ROOT/"tools/m19_p0e_object_table_emit.py"
    raw=source.read_bytes()
    assert sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()==PIN
    text=raw.decode("utf8")
    assert text.count("MAX_OBJECTS = 64")==1
    assert text.count("c.lea(0,'object_table')")==2
    assert text.count("    c.raw('00'*(MAX_OBJECTS*SLOT_BYTES))")==1
    assert text.count("    c.move(I(0),M(0,4))")==1
    assert text.count("    assert c.labels['object_root']<c.labels['object_table']<len(binary)")==1
    assert text.count("    assert binary[c.labels['object_root']:] == bytes(ROOT_BYTES+MAX_OBJECTS*SLOT_BYTES)")==1
    text=text.replace("MAX_OBJECTS = 64","MAX_OBJECTS = 128")
    # root+4 was historically reserved and reset to zero; it now holds
    # the trusted external table pointer and must survive object_reset.
    text=text.replace("    c.move(I(0),M(0,4))",
                      "    # Root +4 points to the external record island.")
    # Original D0 is slot offset from MULU.W #24. Verify A0 before
    # adding it. Test for null/unaligned, fail closed via common epilogue.
    slot_addr="""c.lea(0,'object_root')
        c.move(M(0,4),A(0))
        c.move(A(0),D(1));c.tst(D(1)); B(7,'object_return')
        c.imm('and',1,D(1));B(6,'object_return')"""
    reset_addr="""c.lea(0,'object_root')
    c.move(M(0,4),A(0))
    c.move(A(0),D(1));c.tst(D(1)); B(7,'object_return')
    c.imm('and',1,D(1));B(6,'object_return')"""
    text=text.replace("        c.lea(0,'object_table')", "        "+slot_addr,1)
    text=text.replace("    c.lea(0,'object_table')", "    "+reset_addr,1)
    assert "c.lea(0,'object_table')" not in text
    # The label is kept at the end for historical source audit only.
    text=text.replace("    c.raw('00'*(MAX_OBJECTS*SLOT_BYTES))",
                      "    # External 128*24 island has no bytes in this native unit.")
    text=text.replace("c.labels['object_table']<len(binary)",
                      "c.labels['object_table']<=len(binary)")
    text=text.replace("bytes(ROOT_BYTES+MAX_OBJECTS*SLOT_BYTES)",
                      "bytes(ROOT_BYTES)")
    ns={"__name__":"_g5p5c_private_external_island","__file__":str(source)}
    exec(compile(text,str(source),"exec"),ns)
    native,labels=ns["emit_object_table"]()
    assert ns["MAX_OBJECTS"]==COUNT
    assert labels['object_put_entry']==0
    assert all(labels['object_'+k+'_entry']%2==0 for k in ('put','off','read','reset'))
    assert len(static)==3868 and len(old)==2332
    assert labels['object_table']==labels['object_root']+8==len(native)
    assert native[labels["object_root"]:]==bytes(8)
    assert len(native)<len(old)
    assert b"\x00"*ISLAND_BYTES not in native
    return native,labels

def receipt():
    raw,labels=emit()
    return dict(pinned_source_blob=PIN,native_bytes=len(raw),
        sha256=sha256(raw).hexdigest(),slots=COUNT,record_bytes=SLOT_BYTES,
        external_allocation_bytes=ISLAND_BYTES,
        pointer_offset_from_object_root=4,
        entry_offsets={k:v for k,v in labels.items() if k.endswith("_entry")},
        zero_null_unaligned_pointer="REFUSED",
        type_of_mem="NOT IMPLEMENTED; trusted private owner must validate",
        owner_lifecycle="NOT IMPLEMENTED; Open/Close/End must provision/free",
        ap20="NOT LINKED",B_C_D="NOT EXECUTED")

if __name__=="__main__":
    print("G5_P5C_PRIVATE_EXTERNAL_ISLAND_SOURCE_PASS",receipt())
