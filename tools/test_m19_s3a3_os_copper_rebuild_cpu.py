#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Exercise REAL assembled MC68020 MakeScreen/RethinkDisplay OS bridge.

Exec and Intuition LVOs are mocked; NO WinUAE hardware/display proof.
The OS protocol itself does run through native 68020 instructions, not a
Python-only abstract state machine. No public AP20 command is linked.
"""
import argparse
import hashlib
import pathlib
import tempfile
from struct import pack, unpack
from subprocess import run

from unicorn import Uc, UC_ARCH_M68K, UC_MODE_BIG_ENDIAN, UC_HOOK_CODE
from unicorn.m68k_const import *

SOURCE = "M19_S3A3_OS_COPPER_REBUILD_PROBE_MC68020.s"
BLOB = "c0a7320b62b9f4f33312550cd9526edbf16843f6"
EXEC = 0x40000
INTU = 0x50000
SCREEN = 0x80000
OLD_UCL = 0x91000
NEW_UCL = 0x92000
STACK = 0x1e0000
STOP = 0x30000
D = (UC_M68K_REG_D0,UC_M68K_REG_D1,UC_M68K_REG_D2,
     UC_M68K_REG_D3,UC_M68K_REG_D4,UC_M68K_REG_D5,
     UC_M68K_REG_D6,UC_M68K_REG_D7)
A = (UC_M68K_REG_A0,UC_M68K_REG_A1,UC_M68K_REG_A2,
     UC_M68K_REG_A3,UC_M68K_REG_A4,UC_M68K_REG_A5,
     UC_M68K_REG_A6)
LVO = {EXEC-132: "forbid", EXEC-138: "permit",
       INTU-378: "make_screen", INTU-390: "rethink_display"}
CASES = (
    "success", "make_fail", "rethink_fail", "mismatched_prior",
    "wrong_proof", "null_screen", "null_new", "null_intu",
    "odd_screen", "odd_new", "odd_intu", "same_ucl",
    "old_intuition", "old_exec", "null_exec"
)


def blob(raw):
    return hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()


def assemble(vasm, source_dir):
    raw = (source_dir / SOURCE).read_bytes()
    assert blob(raw) == BLOB, "Native OS bridge provenance changed"
    assert b"AGA_NATIVE_MIN_CPU: MC68020" in raw
    body = raw.split(b"OSCP_PUBLISH:\n",1)[1]
    assert body.count(b"jsr -378(a6)") == 1
    assert body.count(b"jsr -390(a6)") == 1
    assert body.count(b"jsr -132(a6)") == 1
    assert body.count(b"jsr -138(a6)") == 2
    assert body.count(b"move.l a5,64(a4)") == 1
    for bad in (b"FreeVec", b"FreeCopList", b"FreeMem",
                b"jsr -690", b"jsr -606", b"custom.", b"SPR0PT",
                b"jsr -270"):
        assert bad not in body, ("forbidden OS bridge operation",bad)
    with tempfile.TemporaryDirectory(prefix="m19_oscp_") as folder:
        results = []
        for i in range(2):
            dest = pathlib.Path(folder) / ("probe%d.bin" % i)
            run([str(vasm), "-m68020", "-Fbin", "-no-opt", "-quiet",
                 "-o", str(dest), str(source_dir / SOURCE)], check=True)
            results.append(dest.read_bytes())
        assert len(results[0]) > 50 and results[0] == results[1]
        return results[0]


def peek(u,address):
    return unpack(">I",bytes(u.mem_read(address,4)))[0]


def execute(code,base,mode):
    u = Uc(UC_ARCH_M68K,UC_MODE_BIG_ENDIAN)
    u.ctl_set_cpu_model(UC_CPU_M68K_M68020)
    u.mem_map(0,0x200000)
    u.mem_write(base, code)
    u.mem_write(4,pack(">I",0 if mode=="null_exec" else EXEC))
    u.mem_write(EXEC+20,pack(">H",38 if mode=="old_exec" else 40))
    u.mem_write(INTU+20,pack(">H",38 if mode=="old_intuition" else 40))
    u.mem_write(SCREEN,bytes(512))
    u.mem_write(SCREEN+64,pack(">I",OLD_UCL))
    u.mem_write(OLD_UCL,bytes(64))
    u.mem_write(NEW_UCL,bytes(64))
    u.mem_write(STACK,pack(">I",STOP))
    for address in LVO:
        u.mem_write(address,bytes.fromhex("4e75"))
    calls = []
    locked = [False]
    expected_new = NEW_UCL
    def os_call(engine,address,size,unused):
        op=LVO[address]
        calls.append(op)
        if op == "forbid":
            assert not locked[0]
            locked[0] = True
            assert engine.reg_read(UC_M68K_REG_A6) == EXEC
            assert peek(engine,SCREEN+64)==OLD_UCL
        elif op == "permit":
            assert locked[0]
            locked[0] = False
        elif op == "make_screen":
            assert not locked[0] and engine.reg_read(UC_M68K_REG_A6)==INTU
            assert engine.reg_read(UC_M68K_REG_A0)==SCREEN
            assert peek(engine,SCREEN+64)==expected_new
            engine.reg_write(D[0],1 if mode=="make_fail" else 0)
        elif op == "rethink_display":
            assert not locked[0] and engine.reg_read(UC_M68K_REG_A6)==INTU
            assert peek(engine,SCREEN+64)==expected_new
            engine.reg_write(D[0],1 if mode=="rethink_fail" else 0)
    for address in LVO:
        u.hook_add(UC_HOOK_CODE,os_call,begin=address,end=address)
    for j,reg in enumerate(D+A):
        u.reg_write(reg,(0x33000000+j*0x1010101)&0xffffffff)
    a0 = 0 if mode=="null_screen" else SCREEN+1 if mode=="odd_screen" else SCREEN
    a1 = 0 if mode=="null_new" else NEW_UCL+1 if mode=="odd_new" else OLD_UCL if mode=="same_ucl" else NEW_UCL
    a2 = 0 if mode=="mismatched_prior" else OLD_UCL
    a6 = 0 if mode=="null_intu" else INTU+1 if mode=="odd_intu" else INTU
    u.reg_write(A[0],a0)
    u.reg_write(A[1],a1)
    u.reg_write(A[2],a2)
    u.reg_write(A[6],a6)
    u.reg_write(D[2],0 if mode=="wrong_proof" else 1)
    saved_d=tuple(u.reg_read(reg) for reg in D[1:])
    saved_a=tuple(u.reg_read(reg) for reg in A)
    old_screen=bytes(u.mem_read(SCREEN,512))
    old_ucop=bytes(u.mem_read(OLD_UCL,64))
    new_ucop=bytes(u.mem_read(NEW_UCL,64))
    u.reg_write(UC_M68K_REG_SR,0x2000)
    u.reg_write(UC_M68K_REG_A7,STACK)
    u.emu_start(base,STOP,count=1000)
    assert u.reg_read(UC_M68K_REG_PC)==STOP,(mode,"PC")
    assert u.reg_read(UC_M68K_REG_A7)==STACK+4,(mode,"stack")
    assert not locked[0],(mode,"Forbid/Permit imbalance")
    assert tuple(u.reg_read(reg) for reg in D[1:])==saved_d,(mode,"D preservation")
    assert tuple(u.reg_read(reg) for reg in A)==saved_a,(mode,"A preservation")
    assert bytes(u.mem_read(base,len(code)))==code
    assert bytes(u.mem_read(OLD_UCL,64))==old_ucop
    assert bytes(u.mem_read(NEW_UCL,64))==new_ucop
    rc=u.reg_read(D[0])
    if mode in ("success","make_fail","rethink_fail"):
        assert calls==( ["forbid","permit","make_screen","rethink_display"]
                        if mode!="make_fail" else ["forbid","permit","make_screen"] ),(mode,calls)
        assert peek(u,SCREEN+64)==NEW_UCL
        assert bytes(u.mem_read(SCREEN,64))==old_screen[:64]
        assert bytes(u.mem_read(SCREEN+68,512-68))==old_screen[68:]
        want=1 if mode=="success" else 0xffffff2d  # -211
    elif mode=="mismatched_prior":
        assert calls==["forbid","permit"],(mode,calls)
        assert bytes(u.mem_read(SCREEN,512))==old_screen
        want=0
    else:
        assert not calls,(mode,calls)
        assert bytes(u.mem_read(SCREEN,512))==old_screen
        want=0
    assert rc==want,(mode,hex(rc),hex(want))
    return 1


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--vasm",required=True,type=pathlib.Path)
    p.add_argument("--source-dir",type=pathlib.Path,default=pathlib.Path("src/native/m19_s3"))
    a=p.parse_args()
    code=assemble(a.vasm.resolve(),a.source_dir.resolve())
    n=0
    for base in (0x10000,0x18000):
        for mode in CASES:
            n+=execute(code,base,mode)
    assert n==30
    print("M19_OS_COPPER_REAL_68020_LVO_PROTOTYPE_PASS",n,
          "cases, double VASM; no WinUAE or DMA proof",flush=True)


if __name__=="__main__":
    main()
