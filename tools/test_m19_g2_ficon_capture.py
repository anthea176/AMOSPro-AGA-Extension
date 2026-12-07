#!/usr/bin/env python3
"""G2 FICON8 16x16 Capture from depth-1..8 AGA back BitMaps (CPU Gate A).

Executes source-backed MC68020 bytes in Musashi, with true AMOS/Exec/Gfx
call ABI hooks. Unused screen plane pointers are NULL; capture writes zero
high planes into a still-compatible 288-byte FICON8 icon. Tests Save/Load
bank geometry, exact pixel mask, error atomicity, Safe and legacy depth8.
No new installed library and no WinUAE Runtime or real AMOS Compiler.
"""
from __future__ import annotations

from struct import pack
from capstone import Cs,CS_ARCH_M68K,CS_MODE_BIG_ENDIAN,CS_MODE_M68K_020
from machine68k import CPUType
from m18_ficon16_model import build_bank
from m18_ficon_capture_emit import emit_ficon_capture
from m19_g2_ficon_capture_emit import (
    emit_g2_ficon_multiplane_capture, GETADR_MARKER)
from test_opt020_p3_native_gate_a import (
    Harness, BANK_SERVICE, BANK, WIDTH, HEIGHT,
    STATE, BMP0, BMP1, BACK, FRONT, pixels,
)

def case(binary, *, depth=8, x=7, y=3, front=0, pending=0,
         state_depth=None, bmp_depth=None, bad_plane=None,
         expect=True, icon=2):
    assert binary.count(GETADR_MARKER)==1
    code=binary.replace(GETADR_MARKER,b"\x4e\xb9"+pack(">I",BANK_SERVICE))
    m=Harness(code,CPUType.M68020,"G2 Capture",front=front,pending=pending,
              safe_ready=True,attnflags=2)
    try:
        m.mem.w32(STATE+28,depth if state_depth is None else state_depth)
        for bmp in (BMP0,BMP1):
            m.mem.w_block(bmp+5,bytes([depth if bmp_depth is None else bmp_depth]))
            for i in range(depth,8):
                m.mem.w32(bmp+8+i*4,0)
            if bad_plane is not None:
                m.mem.w32(bmp+8+4*bad_plane,0)
        before=m.mem.r_block(BANK,len(m.bankraw))
        result=m.run(x=x,y=y,icon=icon,entry="capture")
        assert result==int(expect),("capture return",depth,x,y,icon,result)
        after=m.mem.r_block(BANK,len(m.bankraw))
        if expect:
            palette=(1<<depth)-1
            rect=bytes(pixels(seed=1)[(y+yy)*WIDTH+x+xx]&palette
                       for yy in range(16) for xx in range(16))
            expected_slot=build_bank((rect,)*4)[12:300]
            target=bytearray(before)
            offset=12+(icon-1)*288
            target[offset:offset+288]=expected_slot
            assert after==bytes(target),("capture pixels",depth,x,y,icon)
            assert m.calls["waitblit"]==1
            assert m.calls["getmsg"]==int(bool(pending&1))
        else:
            assert after==before,"capture wrote a rejected bank"
            assert m.calls["waitblit"]==0 and m.calls["getmsg"]==0
        assert m.read_planes(m.backptrs)==m.back_before
        assert m.read_planes(m.frontptrs)==m.front_before
        m.checks()
        return after
    finally:
        m.close()

def main():
    variants=[emit_g2_ficon_multiplane_capture(opt020=v)
              for v in (False,True)]
    for binary,labels in variants:
        clean=binary.replace(GETADR_MARKER,b"\x4e\xb9"+pack(">I",BANK_SERVICE))
        code=list(Cs(CS_ARCH_M68K,CS_MODE_BIG_ENDIAN|CS_MODE_M68K_020)
                  .disasm(clean,0x1C000))
        assert sum(ins.size for ins in code)==len(binary)
        assert {"clear_unused_planes","row_complete","check_plane",
                "plane","safe","row","fail"} <= set(labels)
    passed=0
    positions=((0,0),(1,3),(7,5),(16,8),(WIDTH-16,HEIGHT-16))
    for depth in range(1,9):
        for binary,_ in variants:
            for x,y in positions:
                for icon in (1,2,3,4):
                    case(binary,depth=depth,x=x,y=y,icon=icon,
                         front=icon&1)
                    passed+=1
            case(binary,depth=depth,x=7,y=3,pending=1)
            passed+=1
            for bad in (dict(state_depth=0),dict(state_depth=9),
                        dict(bmp_depth=0),dict(bmp_depth=9),
                        dict(bad_plane=depth-1)):
                case(binary,depth=depth,x=7,y=3,expect=False,**bad)
                passed+=1
        if depth==8:
            legacy,_=emit_ficon_capture(opt020=True)
            for x,y in positions:
                for icon in (1,2,4):
                    before=case(legacy,depth=8,x=x,y=y,icon=icon)
                    for binary,_ in variants:
                        assert case(binary,depth=8,x=x,y=y,icon=icon)==before
    print("G2 FICON 1..8 PLANES CAPTURE MC68020 CPU GATE A PASS",
          passed,"source-only cases (no AMOS Runtime/Compiler)")

if __name__=="__main__":
    main()
