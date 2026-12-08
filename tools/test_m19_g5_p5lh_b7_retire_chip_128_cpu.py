#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""P5lh: actual B7 registry_close/WaitBlit/FreeVec through P5k owner.

The Python/Unicorn fixture supplies mocked graphics.library/Exec and
real emitted MC68020 instructions. Tests are NOT real hardware DMA,
AMOS Runtime B, AMOS Compiler C or public AP20 command validation.
"""
from __future__ import annotations

from unicorn import UC_HOOK_CODE
from unicorn.m68k_const import UC_M68K_REG_PC,UC_M68K_REG_SR
from amos_link_test_support import relocate
from m19_g5_p5lh_b7_retire_chip_128_emit import emit
from m19_g5_p5lg_p1e_empty_edge_128_emit import emit as emit_p5lg
from test_m19_g5_p5lg_p1e_empty_edge_128_cpu import loaded as loaded_p5lg,edit as edit_p5lg
from test_m19_g5_p5lf_p1e_alloc_repack_128_cpu import edit as edit_p5lf
from test_m19_g5_p5le_p1e_prepared_128_cpu import signature
from test_m19_p0j_swap_barrier_gate_a import DIRTY,READY
from m19_p0a_multi_bob_abk import delete_images,insert_blank_image
from test_m5_generic import AMOS,DR,AR,STACK,STOP,EXEC,GFX
from test_m19_p0a_r88_get_gate_a import CaptureMachine

# The old CaptureMachine TypeOfMem mock treats every address below 0x50000
# as absent except Chip planes. GFX is already mapped by Unicorn and is
# a valid graphics.library base; only this exact pointer is added here.
# This changes the MOCK, not the native 68020 TypeOfMem safety gate.
_capture_typeofmem=CaptureMachine.os_call
def _mapped_gfx_typeofmem(self,uc,address,size,user):
    if address==EXEC-534 and GFX<=self.a(1)<=GFX+3:
        return self._os_return(1)
    return _capture_typeofmem(self,uc,address,size,user)
CaptureMachine.os_call=_mapped_gfx_typeofmem

def loaded(layout):
    m,_=loaded_p5lg(layout)
    callback=m.labels["p5i_b7_callback_entry"]
    registry_delta=callback-m.labels["registry_state"]
    close_delta=callback-m.labels["registry_close_entry"]
    raw,labels,meta=emit(m.bank_delta,m.guard_delta,registry_delta,close_delta)
    old,_,_=emit_p5lg(m.bank_delta,m.guard_delta,registry_delta)
    assert raw.startswith(old)
    m.uc.mem_write(m.frame_base,relocate(raw,m.frame_base,{},m.uc))
    m.uc.ctl_remove_cache(m.frame_base,m.frame_base+len(raw))
    m.frame_labels=labels
    return m,meta

def retire(m,*,owner=AMOS,count=40000000):
    for i,r in enumerate(DR):
        m.uc.reg_write(r,0x114400+i)
    for i,r in enumerate(AR[:7]):
        m.uc.reg_write(r,0x425000+i*256)
    m.uc.reg_write(AR[5],owner)
    prev={r:m.uc.reg_read(r) for r in DR+AR[:7]}
    m.uc.reg_write(UC_M68K_REG_SR,0x2000)
    m.uc.reg_write(AR[7],STACK)
    m.put(STACK,STOP)
    if not hasattr(m,"_p5lh_watch"):
        m._p5lh_watch=[]
        start=m.frame_base+m.frame_labels["p5lh_b7_retire_chip_128_entry"]
        end=m.frame_base+m.frame_labels["p5lh_success"]+12
        def trace_cpu(uc,address,size,user):
            if start<=address<end:
                m._p5lh_watch.append((
                    address-m.frame_base,
                    bytes(uc.mem_read(address,size)).hex(),
                    m.d(0),m.d(1),m.d(3)))
                if len(m._p5lh_watch)>16:del m._p5lh_watch[0]
        m.uc.hook_add(UC_HOOK_CODE,trace_cpu,begin=start,end=end)
    m._p5lh_watch.clear()
    try:
        m.uc.emu_start(
            m.frame_base+m.frame_labels["p5lh_b7_retire_chip_128_entry"],
            STOP,count=count)
    except Exception as e:
        raise AssertionError(("P5lh MC68020 fault",str(e),
            hex(m.uc.reg_read(UC_M68K_REG_PC)),m.calls[-12:],
            sorted(m.chip_live),sorted(m.metadata))) from e
    assert m.uc.reg_read(UC_M68K_REG_PC)==STOP
    assert m.a(7)==STACK+4,("P5lh SP",hex(m.a(7)))
    for reg,value in prev.items():
        if reg not in (DR[2],DR[3]):
            assert m.uc.reg_read(reg)==value,("P5lh ABI",reg,hex(value),hex(m.uc.reg_read(reg)))
    assert m.d(2)==0 and m.d(3) in (0,1)
    return m.d(3)

def check():
    count=0
    for layout in ("interpreted","compiled"):
        m,meta=loaded(layout)
        assert meta["slots"]==128 and meta["actual_release"].startswith("ORIGINAL B7")
        assert retire(m)==0 # no registered P5k owner
        assert m.public_compat("p5k_boot_entry")==1
        assert retire(m)==1,("P5lh blank cache refused",layout,m._p5lh_watch,
                              m.get(m.entry+m.labels["registry_state"]),
                              m.get(m.entry+m.labels["registry_state"]+4),
                              m.get(m.real_state+8),m.calls[-12:])
        assert retire(m)==1
        assert not m.chip_live and not m.metadata
        count+=4

        assert m.run_select(10)==1
        assert m.public_compat("p5k_bob_set_entry",ident=128,image=1,x=5,y=7)==1
        original=m.bank_payload(10)
        before=signature(m,10)
        assert m.public_compat("p5k_bob_draw_entry")==1
        assert m.status()==READY
        assert m.chip_live and m.metadata
        chip_before=dict(m.chip_live);meta_before=dict(m.metadata)
        # No mutation of Chip buffers while unswapped frame READY.
        assert retire(m)==0
        assert dict(m.chip_live)==chip_before and dict(m.metadata)==meta_before
        assert m.invoke_guard("swap")==1
        assert m.status()==0
        count+=6

        # Exact native B7 registry close must call checked_release WaitBlit
        # before freeing all nodes and clearing owner.
        m.pending_dma=True
        waits_before=m.waits
        assert retire(m,owner=AMOS+0x2000)==0
        assert dict(m.chip_live)==chip_before
        assert retire(m)==1,("P5lh did not retire B7",layout,m.calls[-12:])
        assert not m.pending_dma and m.waits>waits_before
        assert not m.chip_live and not m.metadata
        root=m.entry+m.labels["registry_state"]
        assert m.get(root)==0 and m.get(root+4)==0
        assert retire(m)==1
        count+=7

        # Original B7 painter can repopulate Chip; no stale metadata
        # after a first native retirement.
        assert m.public_compat("p5k_bob_draw_entry")==1
        assert m.status()==READY
        assert m.invoke_guard("swap")==1
        assert m.chip_live
        assert retire(m)==1
        assert not m.chip_live and not m.metadata
        count+=5

        # End-to-end private P1e edit after quiescent release, same P5d
        # object owner and no public RBSR/token changes.
        assert edit_p5lg(m,10,1,1)==1
        assert m.bank_payload(10)==delete_images(original,1,1)
        assert retire(m)==1
        assert edit_p5lg(m,10,4,0,17,9,4)==1
        assert m.bank_payload(10)==insert_blank_image(
            delete_images(original,1,1),4,17,9,4)
        assert edit_p5lf(m,10,5,0,19,7,2)==1
        count+=5

        # Independently reject unsafe graphics base without freeing
        # a live source buffer or altering AMOS banks.
        broken,_=loaded(layout)
        assert broken.public_compat("p5k_boot_entry")==1
        assert broken.run_select(10)==1
        assert broken.public_compat("p5k_bob_set_entry",ident=128,image=1)==1
        assert broken.public_compat("p5k_bob_draw_entry")==1
        assert broken.invoke_guard("swap")==1
        assert broken.chip_live
        original_gfx=broken.get(broken.real_state+8)
        broken.put(broken.real_state+8,0)
        before_chip=dict(broken.chip_live)
        assert retire(broken)==0 and dict(broken.chip_live)==before_chip
        broken.put(broken.real_state+8,original_gfx)
        assert retire(broken)==1 and not broken.chip_live
        count+=4

    print("G5_P5LH_B7_REGISTERED_CHECKED_CHIP_RELEASE_128_MC68020_CPU_PASS",count,
          dict(placements=2,release="Original B7 registry_close -> checked_release WaitBlit",
          owner="P5d/P0f 128 shared",failure="no free under B5 READY or foreign A5",
          P1e="P5lg empty edge and P5lf nonempty after retirement",
          public="NOT BOUND",Gates_B_C_D="NOT EXECUTED"),flush=True)
    return count

if __name__=="__main__":
    check()
