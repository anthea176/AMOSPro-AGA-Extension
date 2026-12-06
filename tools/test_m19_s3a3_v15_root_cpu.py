#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""P6 v15 root owner boundary: exact 68020 instructions, two relocations.

Exercises both legacy empty guards with the new +2076 owner pointer.
No AP20 wiring, no WinUAE run and no proof of Copper/DMA retirement.
"""
import argparse
from hashlib import sha256
from pathlib import Path
from struct import pack
from subprocess import run
from tempfile import TemporaryDirectory
from unicorn import Uc,UC_ARCH_M68K,UC_MODE_BIG_ENDIAN,UC_HOOK_MEM_WRITE
from unicorn.m68k_const import *
import m19_s3a3_v15_root_source as v15
import m19_s3a3_slot0_source as v14
import m19_s3a3_registry_source as v13
from m19_s3a1_lifecycle_source import S2,S3

ROOT,ANCHOR,STACK,STOP=0x80000,0x80000-56,0x1e0000,0x25000
NATIVE=Path("src/native/m19_s3")
D=(UC_M68K_REG_D0,UC_M68K_REG_D1,UC_M68K_REG_D2,UC_M68K_REG_D3,
   UC_M68K_REG_D4,UC_M68K_REG_D5,UC_M68K_REG_D6,UC_M68K_REG_D7)
A=(UC_M68K_REG_A0,UC_M68K_REG_A1,UC_M68K_REG_A2,UC_M68K_REG_A3,
   UC_M68K_REG_A4,UC_M68K_REG_A5,UC_M68K_REG_A6)

def actual_source():
    tail=(NATIVE/v13.TAIL).read_text(encoding="ascii")
    guard=(NATIVE/v14.GUARD).read_text(encoding="ascii")
    root=v15.transform(v13.ROOT,(S2/v13.ROOT).read_text(encoding="ascii"))
    reg=v15.transform(v13.REG,(S2/v13.REG).read_text(encoding="ascii"))
    check=v15.check_source((S3/v13.CHECK).read_text(encoding="ascii"),tail)
    plan=v15.plan_source((NATIVE/v14.PLAN).read_bytes())
    nt=v15.tail_source(tail)
    ng=v15.guard_source(guard)
    assert "move.l #2136,d0" in root
    assert "move.w #506,d0" in root
    assert "move.l #$000f0858,52(a3)" in root
    assert "cmpi.l #$000f0858,52(a4)" in root
    assert "addi.l #2135,d0" in root
    assert "addi.l #2080,d0" in reg
    assert "cmpi.l #$000f0858,52(a0)" in check
    assert "move.l #2136,d1" in check
    assert "S3X_OWNER_PTR equ 2076" in check
    assert "S3X_OWNER_PTR equ 2076" in nt
    assert "S3X_SLOT0_BYTES equ 228" in nt
    assert "moveq #(S3X_SLOT0_BYTES/4)+1,d1" in ng
    assert "moveq #(S3X_TAIL_BYTES/4)-1,d1" in nt
    assert "S3A_REC_END equ S3X_ROOT_BYTES" in plan
    assert "cmpi.l #$000f0858,-4(a0)" in plan
    assert "S3A_REC_BASE equ 52" in plan
    p5=(NATIVE/"M19_S3A3_FIRST_LOW_UCL_OWNER_MC68020.s").read_text(encoding="ascii")
    assert "P5_SLOT     equ 2076" in p5
    assert "P5_TAG      equ $000f0858" in p5
    print("M19_P6_V15_REAL_EMITTER_SOURCE_PASS",len(root),len(reg),len(check),len(plan),flush=True)
    return ("; AGA_NATIVE_MIN_CPU: MC68020\n"
            "    bra.w s3x_tail_zero\n"
            "    bra.w s3x_slot0_empty\n"+nt+"\n"+ng+"\n")

def binary(vasm):
    with TemporaryDirectory(prefix="m19_p6_v15_") as tmp:
        folder=Path(tmp)
        f=folder/"p6_source.s"
        f.write_text(actual_source(),encoding="ascii")
        images=[]
        for i in range(2):
            out=folder/("asm%d.bin"%i)
            run([str(vasm),"-m68020","-Fbin","-no-opt","-quiet","-o",
                 str(out),str(f)],check=True)
            images.append(out.read_bytes())
        assert len(images[0])>20 and images[0]==images[1]
        return images[0]

def machine(code,base,mode):
    u=Uc(UC_ARCH_M68K,UC_MODE_BIG_ENDIAN)
    u.ctl_set_cpu_model(UC_CPU_M68K_M68020)
    u.mem_map(0,0x200000)
    u.mem_write(base,code)
    u.mem_write(ROOT,bytes(v15.ROOT_BYTES))
    offsets={
        "owner":2076,"owner_max":2076,"slot0":1848,
        "slot0_last":2072,"reserved":1844,"session":1656,
        "tail_last":2076,
    }
    if mode in offsets:
        u.mem_write(ROOT+offsets[mode],pack(">I",0xffffffff if mode=="owner_max" else 0x12345678))
    expect_tail=int(mode is None)
    expect_slot=int(mode is None or mode=="session")
    before=bytes(u.mem_read(ROOT,v15.ROOT_BYTES))
    def write_hook(uc,access,address,size,value,user):
        assert STACK-2048<=address and address+size<=STACK+4,(
            "foreign DMA/root write",hex(address),size)
    u.hook_add(UC_HOOK_MEM_WRITE,write_hook)
    out=[]
    for entry,expect in ((0,expect_tail),(1,expect_slot)):
        u.mem_write(STACK,pack(">I",STOP))
        for i,reg in enumerate(D+A):u.reg_write(reg,0x1000000+4*i)
        u.reg_write(UC_M68K_REG_A0,ANCHOR)
        u.reg_write(UC_M68K_REG_A4,ROOT)
        # SR first: MC68020 switches to the supervisor stack bank.
        u.reg_write(UC_M68K_REG_SR,0x2000)
        u.reg_write(UC_M68K_REG_A7,STACK)
        saved={r:u.reg_read(r) for r in D[1:]+A}
        u.emu_start(base+4*entry,STOP,count=100000)
        assert u.reg_read(UC_M68K_REG_PC)==STOP
        assert u.reg_read(UC_M68K_REG_A7)==STACK+4
        assert all(u.reg_read(r)==v for r,v in saved.items()),"ABI corruption"
        rc=u.reg_read(D[0])
        assert rc==expect,(base,mode,entry,rc,expect)
        out.append(rc)
    assert bytes(u.mem_read(ROOT,v15.ROOT_BYTES))==before
    return out

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--vasm",required=True,type=Path)
    opt=p.parse_args()
    code=binary(opt.vasm)
    count=0
    for base in (0x10000,0x18000):
        for mode in (None,"owner","owner_max","slot0","slot0_last",
                     "reserved","session","tail_last"):
            rc=machine(code,base,mode)
            count+=2
            print("M19_P6_V15_GUARD_CASE",hex(base),mode or "clean",rc,flush=True)
    print("M19_P6_V15_ROOT_GUARDS_PASS",count,len(code),sha256(code).hexdigest(),flush=True)
