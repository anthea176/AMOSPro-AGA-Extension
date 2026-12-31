#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Owner-independent private clipped painter, emitted from authenticated M19 sources.
A3 points to six LONGs: logical W,H, clipped left,top,right,bottom.
Equal-depth retains graphics.library blits; mixed depth uses existing MC68020
bitfields with all planes enabled. No legacy P1d/P2c global state is read.
"""
from mixed_depth_bob_in_memory import pinned, emit_cpu_mixed
from mixed_depth_in_memory import load_emitter
from m19_g5_bob_geometry_source import once
from m68k_emit import A,D,M,I


def emit(*,planes=False):
    name='m19_p0d_private_blit_emit'
    s=pinned(name)
    s=once(s,"c.imm('add', 7, D(0))", "c.imm('add', 23, D(0))")
    guard="G('depth', D(1)); c.alu('cmp', D(1), 0); B(6, 'reject')"
    s=once(s,guard,"G('depth', D(1)); c.alu('cmp', D(1), 0); B(5,'reject'); c.imm('cmp',8,D(0)); B(2,'reject'); S(D(0),'dstdepth')")
    s=once(s,"G('depth', D(0)); c.imm('cmp', i+1, D(0)); B(5, skip)","G('dstdepth', D(0)); c.imm('cmp', i+1, D(0)); B(5, skip)")
    s=once(s,"    # Make the exact source BitMap", "    clip(c,S,G,B,L)\n\n    # Make the exact source BitMap")
    s=once(s,"    # InitRastPort initializes", "    G('dstdepth',D(0)); G('depth',D(1)); c.alu('cmp',D(1),0); B(6,'g5b3a_mixed')\n    # InitRastPort initializes")
    s=once(s,"    L('ok')", "    B(0,'ok')\n    L('g5b3a_mixed')\n    emit_cpu_mixed(c,S,G,B,L)\n    L('ok')")
    if planes:
        needle="G('dst', D(0)); c.move(D(0), M(1, 4))  # rp_BitMap"
        s=once(s,needle,needle+"\n    G('logical_ptr', A(0)); c.move(M(0,27), M(1,24), 'b')")
    from functools import partial
    ns=load_emitter(name,s,clip=clip,emit_cpu_mixed=partial(emit_cpu_mixed,planes=planes))
    ns['F'].update(dstdepth=308,selection=312,plane=316,srcrow=320,
                   dstrow=324,maskrow=328,rows=332,srcbit=336,dstbit=340,remaining=344)
    raw,labels=ns['emit_private_bob_blit']()
    at=labels['plane_selection_call']
    assert raw[at:at+6]==bytes.fromhex('61ff00000000')
    # The source emitter initializes RP mask to 255 immediately before
    # this hook. The DPF owner never uses the mono-PF plane-selection state.
    raw=raw[:at]+bytes.fromhex('4e714e714e71')+raw[at+6:]
    return raw


def clip(c,S,G,B,L):
    # Existing screen clip already ensures src/dst spans. Intersect its
    # absolute destination rectangle and adjust source offset by the exact delta.
    G('logical_ptr',A(0))
    for axis,start,end,extent in (('x',8,16,'cw'),('y',12,20,'ch')):
        G('d'+axis,D(0)); c.move(D(0),D(1)); G(extent,D(7)); c.alu('add',D(7),1)
        c.alu('cmp',M(0,start),0); B(12,'g5b3a_start_'+axis); c.move(M(0,start),D(0))
        L('g5b3a_start_'+axis)
        c.alu('cmp',M(0,end),1); B(15,'g5b3a_end_'+axis); c.move(M(0,end),D(1))
        L('g5b3a_end_'+axis)
        c.alu('cmp',D(0),1); B(15,'ok')
        c.alu('sub',D(0),1); S(D(1),extent)
        c.move(D(0),D(1)); G('d'+axis,D(7)); c.alu('sub',D(7),1)
        G('s'+axis,D(7)); c.alu('add',D(7),1); S(D(1),'s'+axis); S(D(0),'d'+axis)


if __name__=='__main__':
    from hashlib import sha256
    raw=emit(); print('G5B3A_CLIPPED_PAINTER_SOURCE',len(raw),sha256(raw).hexdigest())
