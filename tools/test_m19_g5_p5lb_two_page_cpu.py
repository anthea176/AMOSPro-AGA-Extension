#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5-P5l-b private 128-object B8 two physical snapshot CPU regression.

Executes EXACT emitted native P5k/P5l/B8 on Unicorn MC68020, with real
B8 planar copy, SafePort/WaitBlit sequencing and original B7 Close path.
Exec/AMOS/graphics and hardware Blitter are MODELED. NOT B/C/D.
"""
from __future__ import annotations

from struct import unpack
from unicorn.m68k_const import UC_M68K_REG_PC,UC_M68K_REG_SR
from amos_link_test_support import relocate
from build_m19_p0c_screen_close_in_memory import build as build_p0c
from m19_g5_p5lb_two_page_bridge_emit import emit
from m19_b8_page_manager_emit import R as B8
from m19_b8_snapshot_pool_emit import R as POOL
from test_m19_g5_p5k_public_compat_128_cpu import PublicCompatMachine
from test_m19_p0j_swap_barrier_gate_a import DB,SAFE,DISP
from test_m19_p0d_safe_bank_blit_native import BM0,BM1,SIZE
from test_m5_generic import DR,AR,AMOS,EXEC,STACK,STOP

SNAP0=0xb40000
SNAP1=0xb80000
SNAPS=(SNAP0,SNAP1)


class Combined(PublicCompatMachine):
    def __init__(self,source,layout):
        super().__init__(source,layout)
        native,labels,meta=emit(self.bank_delta,self.guard_delta)
        self.uc.mem_write(self.frame_base,relocate(native,self.frame_base,{},self.uc))
        self.uc.ctl_remove_cache(self.frame_base,self.frame_base+len(native))
        self.frame_labels=labels
        self.private_native=native
        self.private_meta=meta
        self.snap_allocs={}
        self.snap_alloc_count=0
        self.snap_frees=[]
        self.fail_snap_at=0

    def os_call(self,uc,address,size,user):
        if address==EXEC-198 and self.d(0)!=3072 and self.d(1)==0x10001:
            self.snap_alloc_count+=1
            if self.fail_snap_at==self.snap_alloc_count:
                return self._os_return(0)
            if self.snap_alloc_count>2:
                raise AssertionError("B8 allocated more than two pages")
            ptr=SNAPS[self.snap_alloc_count-1]
            self.snap_allocs[ptr]=self.d(0)
            self.uc.mem_write(ptr,bytes(self.d(0)))
            return self._os_return(ptr)
        if address==EXEC-210 and self.a(1) in self.snap_allocs:
            ptr,size=self.a(1),self.d(0)
            assert size==self.snap_allocs[ptr],("B8 wrong FreeMem size",ptr,size)
            self.snap_frees.append((ptr,size))
            del self.snap_allocs[ptr]
            return self._os_return(0)
        return super().os_call(uc,address,size,user)

    def page(self,op,owner=AMOS,count=22000000):
        label={
            "bind":"p5lb_b8_bind_entry",
            "capture":"p5lb_b8_capture_entry",
            "restore":"p5lb_b8_restore_entry",
            "retire":"p5lb_b8_retire_after_close_entry",
        }[op]
        for i,r in enumerate(DR):
            self.uc.reg_write(r,0x114400+i)
        for i,r in enumerate(AR[:7]):
            self.uc.reg_write(r,0x425000+i*256)
        self.uc.reg_write(AR[5],owner)
        before={r:self.uc.reg_read(r) for r in DR+AR[:7]}
        self.uc.reg_write(UC_M68K_REG_SR,0x2000)
        self.uc.reg_write(AR[7],STACK)
        self.put(STACK,STOP)
        try:
            self.uc.emu_start(self.frame_base+self.frame_labels[label],
                              STOP,count=count)
        except Exception as error:
            raise AssertionError(("P5lb native fault",op,str(error),
                hex(self.uc.reg_read(UC_M68K_REG_PC)),
                self.snap_allocs,self.snap_frees,self.calls[-12:])) from error
        assert self.uc.reg_read(UC_M68K_REG_PC)==STOP
        assert self.a(7)==STACK+4
        for reg,value in before.items():
            if reg not in (DR[2],DR[3]):
                assert self.uc.reg_read(reg)==value,("AMOS ABI",op,reg)
        assert self.d(2)==0 and self.d(3) in (0,1)
        return self.d(3)

    def b8root(self):
        return self.frame_base+self.frame_labels["b8_service_root"]
    def pool(self):
        return self.frame_base+self.frame_labels["b8_pool_root"]
    def p5lbroot(self):
        return self.frame_base+self.frame_labels["p5lb_state"]
    def bitmap_bytes(self,n):
        addr=BM0 if n==0 else BM1
        bpr,rows=unpack(">HH",self.uc.mem_read(addr,4))
        depth=self.uc.mem_read(addr+5,1)[0]
        assert bpr>0 and rows>0 and 1<=depth<=8
        return b"".join(bytes(self.uc.mem_read(self.get(addr+8+4*p),bpr*rows))
                        for p in range(depth))


def prepare(layout,*,depth=8,rows=None,bpr=None):
    source,_=build_p0c()
    m=Combined(source,layout)
    assert m.run_select(10)==1
    assert m.run_get(1,4,5,20,8)==1
    assert m.mask(True,1,0)==1
    assert m.run_select(11)==1
    assert m.run_get(1,7,8,16,15)==1
    m.activate_aga_state()
    m.configure_real_state()
    m.put(DB+12,SAFE)
    m.put(DB+16,DISP)
    m.put(DB+20,0)
    m.safe=True
    old_bpr,old_rows=unpack(">HH",m.uc.mem_read(BM0,4))
    if rows is None:rows=old_rows
    if bpr is None:bpr=old_bpr
    if depth!=8 or rows!=old_rows or bpr!=old_bpr:
        # Use the actual BitMap BPR/Rows/Depth, not fixture-independent 320x256.
        for bitmap in (BM0,BM1):
            m.uc.mem_write(bitmap,bpr.to_bytes(2,"big")+rows.to_bytes(2,"big"))
            m.uc.mem_write(bitmap+5,bytes([depth]))
        m.put(m.real_state+12,bpr*8)
        m.put(m.real_state+16,rows)
        m.put(m.real_state+28,depth)
    return m


def check():
    count=0
    for layout in ("interpreted","compiled"):
        m=prepare(layout)
        assert m.page("bind")==0  # P5d/P5k owner not booted.
        assert m.public_compat("p5k_boot_entry")==1
        assert m.page("bind",owner=AMOS+0x2000)==0
        assert m.page("bind")==1
        assert len(m.snap_allocs)==2 and m.island_allocs==1
        assert m.page("bind")==0  # No repeated allocation or epoch change.
        count+=5

        root=m.b8root()
        epoch=m.get(root+B8["epoch"])
        assert epoch!=0 and m.get(root+B8["valid"])==0
        assert m.get(m.p5lbroot())==AMOS
        assert m.get(m.p5lbroot()+4)==epoch
        assert m.get(m.pool()+POOL["ptr0"])==SNAP0
        assert m.get(m.pool()+POOL["ptr1"])==SNAP1
        count+=6

        # A true ID 128 uses the SAME P5d/P0f object owner as B8, not a
        # duplicated 64-slot table or a second island allocation.
        assert m.run_select(10)==1
        assert m.public_compat("p5k_bob_set_entry",ident=128,image=1,x=5,y=7)==1
        from test_m19_g5_frame_preflight_128_cpu import ISLAND
        assert m.get(ISLAND+127*24+16)==1
        assert m.island_allocs==1
        assert m.public_compat("p5k_bob_off_entry",ident=128)==1
        count+=4

        # B5 DIRTY / READY prohibit copying either physical page.
        guard=m.entry+m.labels["frame_guard_state"]
        for status in (1,2):
            m.put(guard,status)
            assert m.page("capture")==0
            assert m.get(root+B8["valid"])==0
            m.put(guard,0)
            count+=2

        before=m.bitmap_bytes(1)
        assert m.page("capture",owner=AMOS+0x2000)==0
        assert m.page("capture")==1
        assert m.get(root+B8["valid"])==2
        actual=bytes(m.uc.mem_read(SNAP1,len(before)))
        mismatch=next((i for i,(a,b) in enumerate(zip(actual,before)) if a!=b),None)
        assert actual==before,(
            "B8 captured wrong page or geometry",layout,len(before),
            m.get(root+B8["bytes"]),mismatch,actual[:32].hex(),
            before[:32].hex(),m.get(m.pool()+POOL["ptr0"]),
            m.get(m.pool()+POOL["ptr1"]))
        count+=4

        # Exact byte restoration on the selected hidden physical BitMap.
        m.uc.mem_write(m.back_planes[0],bytes([0xA5])*SIZE)
        assert m.page("restore")==1
        assert m.bitmap_bytes(1)==before
        count+=2

        # Switch physical front/back and obtain a distinct snapshot.
        m.put(DB+8,1)
        before0=m.bitmap_bytes(0)
        assert m.page("capture")==1
        assert m.get(root+B8["valid"])==3
        assert bytes(m.uc.mem_read(SNAP0,len(before0)))==before0
        m.uc.mem_write(m.screen_planes[0],bytes([0x5A])*SIZE)
        assert m.page("restore")==1
        assert m.bitmap_bytes(0)==before0
        assert m.bitmap_bytes(1)==before
        count+=6

        # Stale epoch/BitMap identity must refuse before any CPU pixel copy.
        m.put(m.p5lbroot()+4,epoch+1)
        assert m.page("capture")==0
        m.put(m.p5lbroot()+4,epoch)
        old=m.get(root+B8["bitmap0"])
        m.put(root+B8["bitmap0"],old+4)
        assert m.page("restore")==0
        m.put(root+B8["bitmap0"],old)
        assert m.page("capture")==1
        count+=3

        # The still-live AGA Screen prevents snapshot release and P5d free.
        assert m.page("retire")==0
        assert len(m.snap_allocs)==2 and m.island_live
        assert m.page("retire",owner=AMOS+0x2000)==0
        count+=3

        # Real source B7 Close (OS completion MODELED); only then retire B8,
        # P5d exactly once, and P5l guarded unbind.
        m.invoke_guard("close")
        assert m.get(m.real_state)==0
        assert m.page("retire")==1
        assert not m.snap_allocs and len(m.snap_frees)==2
        assert m.island_frees==1 and not m.island_live
        assert m.get(m.p5lbroot())==0
        assert m.get(m.frame_base+m.frame_labels["p5k_registration_state"])==0
        assert m.page("retire")==0
        assert len(m.snap_frees)==2 and m.island_frees==1
        count+=8

        # Failure of SECOND B8 allocation must free the FIRST without
        # publishing any two-page owner, preserving P5d live state.
        n=prepare(layout,depth=4,rows=32,bpr=10)
        assert n.public_compat("p5k_boot_entry")==1
        n.fail_snap_at=2
        assert n.page("bind")==0
        assert len(n.snap_frees)==1 and not n.snap_allocs
        assert n.get(n.p5lbroot())==0
        assert n.island_live
        count+=4
        n.fail_snap_at=0
        n.snap_alloc_count=0
        assert n.page("bind")==1
        assert n.get(n.b8root()+B8["bytes"])==10*32*4
        assert n.page("capture")==1
        assert n.get(n.b8root()+B8["valid"])==2
        count+=4

    print("G5_P5LB_NATIVE_B8_TWO_PHYSICAL_PAGES_128_SHARED_OWNER_MC68020_CPU_PASS",
          count,dict(placements=2,source="P5k+P5l-a+B8 EXACT native",
                     page_geometry="Bitmap BytesPerRow*Rows*Depth",
                     B8_snapshot_count=2,public="NOT REBOUND",
                     Safe_WaitBlit="NATIVE WITH OS MODELED",
                     Screen_Close="NATIVE B7; OS COMPLETION MODELED",
                     B_C_D="NOT EXECUTED"),flush=True)
    return count


if __name__=="__main__":
    check()
