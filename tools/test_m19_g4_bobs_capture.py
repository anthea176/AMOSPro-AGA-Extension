#!/usr/bin/env python3
"""G4 Bob Capture screen coordinates >4095 with real native MC68020 bytes.

Build R89 in memory from SHA-pinned source, replacing ONLY its Get AGA Bob
emitter via a temporary Python binding. The installed alpha.14 and the
R89 source emitter stay byte-identical. Real emitted opcodes are executed
in Unicorn under two AP20 relocations with OS/AMOS service mocks.

- Pixel oracle and equivalent 1/4/8-plane 65x43 legacy contents.
- Capture after X=4096, Y=4096 on physically larger AGA BitMaps.
- Same 131072-byte AGABOB01 bank constraints, 128 IDs and Safe/WaitBlit.
- Refuse rectangle/screen >32767 and failure without modifying bank.
No Runtime B, actual Compiler C or physical DMA D.
"""
from __future__ import annotations

from contextlib import ExitStack
from hashlib import sha256
from unittest.mock import patch
from tempfile import TemporaryDirectory
from functools import lru_cache
from pathlib import Path
from subprocess import check_output
from capstone import Cs,CS_ARCH_M68K,CS_MODE_BIG_ENDIAN,CS_MODE_M68K_000
import build_m19_bobs_native_r89 as builder
import test_m19_bobs_native_r89_gate_a as historic
from m19_bobs_capture_emit import emit_get_bob as old_emitter,GETADR
from m19_g4_bobs_capture_emit import emit_g4_get_bob
from test_m5_generic import STATE
from compiler_relocation import unpack_ap20


R84_REF="56733658de27533533e4ce86cd3ea4f4dfd2b13a"

@lru_cache(maxsize=1)
def qualified_r84():
    # R89 requires exact R84, which is not the current protected LAST_GOOD.
    # Recover it strictly from its published historical promotion commit.
    # NEVER replace the active repository's LAST_GOOD file.
    raw=check_output(["git","show",
                      f"{R84_REF}:dist/AMOSPro_AGA_LAST_GOOD.Lib"])
    assert len(raw)==67904 and sha256(raw).hexdigest()==builder.R84_SHA
    return raw

def invoke_source(emitter,fn):
    with TemporaryDirectory(prefix="g4_r84_") as folder:
        historical=Path(folder)/"R84_LAST_GOOD_HISTORY_ONLY.Lib"
        historical.write_bytes(qualified_r84())
        with patch.object(builder,'R84',historical),\
             patch.object(builder,'emit_get_bob',emitter),\
             patch.object(historic,'emit_get_bob',emitter):
            candidate,report=builder.build()
            return fn(candidate,report)


def captured(image,layout,depth):
    m=historic.NativeBobMachine(image,layout=layout,depth=depth)
    assert m.call('get',(1,3,2,19,8))==0
    assert m.call('bank',(10,))==1
    assert m.call('get',(1,3,2,19,8))==1
    assert m.check_image(1,3,2,19,8)==1
    assert m.call('get',(2,17,1,47,7))==1
    assert m.check_image(2,17,1,47,7)==2
    assert m.call('get',(3,64,42,64,42))==1
    assert m.check_image(3,64,42,64,42)==3
    return m.contents()


def make_extended(image,*,width,height,depth,layout,box):
    row_bytes=((width+15)//16)*2
    with patch.object(historic,'W',width),\
         patch.object(historic,'H',height),\
         patch.object(historic,'ROW_BYTES',row_bytes):
        m=historic.NativeBobMachine(image,layout=layout,depth=depth)
        assert m.call('bank',(10,))==1
        assert m.call('get',(1,*box))==1,(
            'G4 high-coordinate capture unexpectedly rejected',layout,
            depth,width,height,box,m.calls,m.oscalls)
        assert m.check_image(1,*box)==1
        saved=m.contents()
        # Explicit unrepresentable physical dimensions must fail closed.
        m.put(STATE+12,32768)
        assert m.call('get',(2,*box))==0
        assert m.contents()==saved
        m.put(STATE+12,width)
        m.put(STATE+16,32768)
        assert m.call('get',(2,*box))==0
        assert m.contents()==saved
        m.put(STATE+16,height)
        for bad in ((2,32768,0,32768,0),
                    (2,0,32768,0,32768),
                    (2,-1,0,1,1),
                    (2,0,0,width,0),
                    (2,0,0,0,height)):
            assert m.call('get',bad)==0,('invalid capture accepted',bad)
            assert m.contents()==saved,('rejected capture wrote bank',bad)
    return 1


def main():
    new,labels=emit_g4_get_bob()
    old,_=old_emitter()
    assert new==emit_g4_get_bob()[0]
    assert new!=old and new.count(GETADR)==old.count(GETADR)==1
    assert labels['selection_reference']<labels['unlinked_selected_word']
    assert {'row_start','pixel','check_source_plane','reject'} <= set(labels)
    body=new.replace(GETADR,bytes.fromhex('4eb900030000'))
    before=body[:labels['unlinked_selected_word']]
    ins=list(Cs(CS_ARCH_M68K,CS_MODE_BIG_ENDIAN|CS_MODE_M68K_000)
             .disasm(before,0))
    assert sum(i.size for i in ins)==len(before),'G4 native opcode decode'
    legacy_cases=0
    for layout in ('interpreter','compiler_v2_copy'):
        for depth in (1,4,8):
            older=invoke_source(old_emitter,
                  lambda image,report:captured(image,layout,depth))
            newer=invoke_source(emit_g4_get_bob,
                  lambda image,report:captured(image,layout,depth))
            assert newer==older,('legacy bank changed',layout,depth)
            legacy_cases+=1
    def new_scenarios(image,report):
        cases=0
        for layout in ('interpreter','compiler_v2_copy'):
            for depth in (1,4,8):
                cases+=make_extended(image,width=4209,height=8,depth=depth,
                         layout=layout,box=(4099,1,4111,5))
            for depth in (1,4):
                cases+=make_extended(image,width=65,height=4209,depth=depth,
                         layout=layout,box=(3,4094,19,4102))
        return cases
    cases=invoke_source(emit_g4_get_bob,new_scenarios)
    print('G4 GET AGA BOB COORDINATES 1..8 PLANES MC68020 CPU GATE A PASS',
          legacy_cases,'legacy byte-for-byte equivalences,',cases,
          'high X/Y captures with bank guards in two AP20 layouts')
    print('SOURCE_ONLY: AGABOB01 bank still 131072 bytes; no B/C/D')


if __name__=='__main__':
    main()
