#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""P8 actual MC68020 CPU merged-LOF snapshot verifier with OS mocks.

P8 is deliberately NOT a Copper PC / DMA-fetch / WinUAE visual witness.
Entry+0 P8; +4 P7; +8 P5_PREPARE; +12 P5_REQUEST; +16 RETIRE.
"""
import argparse
from hashlib import sha256
from pathlib import Path
from struct import pack
from test_m19_s3a3_first_low_ucl_cancel_cpu import (
    CancelMachine,OWNER,SLOT,PENDING,NEW_UCL,OLD_UCL,
    VP,ROOT,GFX,STACK,LOF,BANKS,D,A)
from test_m19_s3a3_first_low_os_bridge_cpu import VIEW,ul

SNAP,CPRL,NEW_LOF=0xb0000,0xc0000,0xe0000
MAGIC=0x50384c46
CASES=(
    "none","staged","success","again","old_lof","zero_lof",
    "no_lof_node","lof_chain","lof_start","other_view","shf",
    "wrong_vp_ucl","bad_magic","wrong_epoch","wrong_view",
    "wrong_vp","wrong_snapshot_ucl","wrong_snap_lof",
    "wrong_snap_start","snap_shf","wrong_s0","wrong_s1",
    "reserved","short_count","too_many","capacity",
    "no_moves","one_missing","override_later","wait_only",
    "early_end","no_end","invalid_end","invalid_ptr",
    "sent_ctx_corrupt","sent_owner_held","make","rethink",
)

def copper(front,which):
    s0,s1=BANKS[2-2*front:4-2*front]
    seq=[
        (0x0120,0),(0x0122,0x1111),
        (0x2c01,0xfffe),
        (0x0120,s0>>16),(0x0122,s0&0xffff),
        (0x0124,s1>>16),(0x0126,s1&0xffff),
        (0xffff,0xfffe)]
    if which=="no_moves":
        seq=[(0x2c01,0xfffe)]*4+[(0xffff,0xfffe)]
    if which=="one_missing":
        seq=[p for p in seq if p[0]!=0x0124]
    if which=="override_later":
        seq.insert(-1,(0x0122,0x9999))
    if which=="wait_only":
        seq=[(0x2c01,0xfffe)]*4+[(0xffff,0xfffe)]
    if which=="early_end":
        seq.insert(3,(0xffff,0xfffe))
    if which=="no_end":
        seq[-1]=(0x2c01,0xfffe)
    if which=="invalid_end":
        seq[-1]=(0xffff,0xffff)
    return seq

class WitnessMachine(CancelMachine):
    def __init__(self,code,base,front,scenario):
        super().__init__(code,base,front,scenario if scenario in ("make","rethink") else "success")
        self.scenario=scenario

    def setup_snapshot(self):
        u=self.u
        case=self.scenario
        seq=copper(self.front,case)
        s0,s1=BANKS[2-2*self.front:4-2*self.front]
        self.setl(GFX+50,0 if case=="zero_lof" else LOF if case=="old_lof" else NEW_LOF)
        self.setl(GFX+54,NEW_LOF+256 if case=="shf" else 0)
        if case=="other_view":
            self.setl(GFX+34,0xd2000)
        self.setl(VIEW+4,0 if case=="no_lof_node" else CPRL)
        self.setl(VIEW+8,0)
        self.setl(CPRL,0xa8000 if case=="lof_chain" else 0)
        self.setl(CPRL+4,NEW_LOF+4 if case=="lof_start" else NEW_LOF)
        u.mem_write(CPRL+8,pack(">H",5 if case=="capacity" else 32))
        self.setl(VP+20,OLD_UCL if case=="wrong_vp_ucl" else NEW_UCL)
        n=len(seq)
        h=[MAGIC,1,VIEW,VP,NEW_UCL,NEW_LOF,0,s0,s1,n,NEW_LOF,0]
        if case=="bad_magic":h[0]^=1
        if case=="wrong_epoch":h[1]=2
        if case=="wrong_view":h[2]=0xa8000
        if case=="wrong_vp":h[3]=0xa8000
        if case=="wrong_snapshot_ucl":h[4]=OLD_UCL
        if case=="wrong_snap_lof":h[5]=NEW_LOF+32
        if case=="wrong_snap_start":h[10]=NEW_LOF+32
        if case=="snap_shf":h[6]=NEW_LOF
        if case=="wrong_s0":h[7]^=2
        if case=="wrong_s1":h[8]^=2
        if case=="reserved":h[11]=1
        if case=="short_count":h[9]=4
        if case=="too_many":h[9]=2049
        if case=="sent_ctx_corrupt":self.setl(OWNER+16+56,2)
        if case=="sent_owner_held":self.setl(OWNER+4,7)
        data=pack(">12I",*h)+b"".join(pack(">HH",*x) for x in seq)
        u.mem_write(SNAP,data)
        u.mem_write(NEW_LOF,bytes(4*40))
        return data

    def exercise(self):
        u=self.u
        before=bytes(u.mem_read(LOF,128))
        old=bytes(u.mem_read(OLD_UCL,12))
        bank=[bytes(u.mem_read(b,80)) for b in BANKS]
        if self.scenario=="none":
            assert self.invoke(0,a1=SNAP)==0
            return 0
        assert self.invoke(2)==1
        if self.scenario=="staged":
            assert self.invoke(0,a1=SNAP)==0
            assert ul(u,OWNER+4)==2
            return 0
        rc=self.invoke(3)
        if self.scenario in ("make","rethink"):
            assert rc==PENDING
            assert self.invoke(0,a1=SNAP)==PENDING
            assert self.allocated=={OWNER,NEW_UCL}
            return PENDING
        assert rc==1,(self.scenario,rc)
        self.setup_snapshot()
        case=self.scenario
        expect_good=case in ("success","again")
        expect_no=case in (
            "old_lof","zero_lof","no_lof_node","lof_chain",
            "no_moves","one_missing","override_later","wait_only")
        rc=self.invoke(0,a1=0 if case=="invalid_ptr" else SNAP)
        expected=1 if expect_good else 0 if expect_no else PENDING
        assert rc==expected,(case,rc,expected)
        assert not self.freed and not self.freedcop
        assert self.allocated=={OWNER,NEW_UCL}
        if expect_good:
            assert ul(u,OWNER+4)==3
            assert ul(u,OWNER+16+4)==3
            assert self.invoke(0,a1=SNAP)==1
        elif expect_no:
            assert ul(u,OWNER+4)==3,"not yet is not quarantine"
            assert ul(u,OWNER+16+4)==3
        else:
            assert ul(u,OWNER+4)==7
            assert ul(u,OWNER+16+4)==(3 if case=="sent_owner_held" else 7)
            assert self.invoke(0,a1=SNAP)==PENDING
        assert self.invoke(4)==0,"no DMA retirement"
        assert bytes(u.mem_read(LOF,128))==before
        assert bytes(u.mem_read(OLD_UCL,12))==old
        assert [bytes(u.mem_read(b,80)) for b in BANKS]==bank
        return rc

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--binary",required=True,type=Path)
    code=p.parse_args().binary.read_bytes()
    n=0
    for base in (0x10000,0x18000):
        for front in (0,1):
            for case in CASES:
                m=WitnessMachine(code,base,front,case)
                rc=m.exercise()
                n+=1
                print("M19_P8_LOF_CPU_CASE",hex(base),front,case,rc,flush=True)
    print("M19_P8_LOF_CPU_PASS",n,len(code),sha256(code).hexdigest(),flush=True)
