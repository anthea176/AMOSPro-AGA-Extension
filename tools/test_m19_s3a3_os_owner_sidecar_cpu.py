#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Actual MC68020 test of owner-side dual-UCL/P2 fail-closed storage.

This is SOURCE-ONLY owner and backend reconstruction, NOT public AMOS,
WinUAE, SPI DMA retirement, or an installable alpha.18. We require both
the authenticated untouched legacy sources AND the exact opt-in overlays.
"""
import argparse
from hashlib import sha256
from pathlib import Path
from struct import pack
from subprocess import run
from tempfile import TemporaryDirectory

from unicorn import Uc, UC_ARCH_M68K, UC_MODE_BIG_ENDIAN
from unicorn.m68k_const import *
import m19_s3a3_os_owner_source as side

BASES=(0x10000,0x18000)
SIDE=0x80000
STACK=0x1e0000
STOP=0x30000
D=(UC_M68K_REG_D0,UC_M68K_REG_D1,UC_M68K_REG_D2,
   UC_M68K_REG_D3,UC_M68K_REG_D4,UC_M68K_REG_D5,
   UC_M68K_REG_D6,UC_M68K_REG_D7)
A=(UC_M68K_REG_A0,UC_M68K_REG_A1,UC_M68K_REG_A2,
   UC_M68K_REG_A3,UC_M68K_REG_A4,UC_M68K_REG_A5,
   UC_M68K_REG_A6)


def vasm_compile(vasm,source,dest,*,include_dir=None):
    cmd=[str(vasm),"-m68020","-no-opt","-Fbin","-quiet"]
    if include_dir is not None:
        cmd+=["-I",str(include_dir)]
    cmd+=["-o",str(dest),str(source)]
    run(cmd,check=True)
    data=dest.read_bytes()
    assert data and len(data)%2==0
    return data


def real_cpu(blob,base,dirty):
    u=Uc(UC_ARCH_M68K,UC_MODE_BIG_ENDIAN)
    u.ctl_set_cpu_model(UC_CPU_M68K_M68020)
    u.mem_map(0,0x200000)
    u.mem_write(base,blob)
    u.mem_write(STACK,pack(">I",STOP))
    mem=bytearray(84)
    # First UCL may be live and never counts as B/context pollution.
    mem[4:8]=pack(">I",0x90000)
    if dirty is not None:
        mem[dirty:dirty+4]=pack(">I",0xabcd0001)
    u.mem_write(SIDE,bytes(mem))
    u.reg_write(UC_M68K_REG_SR,0x2000)
    for i,reg in enumerate(D+A):
        u.reg_write(reg,(0x33000000+i*0x01010101)&0xffffffff)
    u.reg_write(A[0],SIDE)
    before_d=[u.reg_read(r) for r in D[1:]]
    before_a=[u.reg_read(r) for r in A]
    u.reg_write(UC_M68K_REG_A7,STACK)
    u.emu_start(base,STOP,count=150)
    assert u.reg_read(UC_M68K_REG_PC)==STOP
    assert u.reg_read(UC_M68K_REG_A7)==STACK+4
    assert [u.reg_read(r) for r in D[1:]]==before_d
    assert [u.reg_read(r) for r in A]==before_a
    assert bytes(u.mem_read(SIDE,84))==bytes(mem)
    assert bytes(u.mem_read(base,len(blob)))==blob
    want=1 if dirty is None else 0
    got=u.reg_read(D[0])
    assert got==want,(base,dirty,got,want)
    return 1


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--vasm",required=True,type=Path)
    parser.add_argument("--source-root",required=True,type=Path)
    args=parser.parse_args()
    root=args.source_root.resolve()
    vasm=args.vasm.resolve()
    src=root/"src/native/m19_s3"
    import m19_s3a3_backend_source as base
    owner=side.sources(root)
    original=side.read_verified(root,side.OWNER,side.OWNER_BLOB)
    assert owner!=original
    assert owner.count("moveq #84,")==3
    assert original.count("moveq #84,")==0
    assert "move.l d0,S3X_PAIR+32(a4)" in owner
    assert "    movea.l d0,a1\n    moveq #84,d0\n" in owner
    assert owner.count("jsr -198(a6)")==original.count("jsr -198(a6)")
    assert owner.count("jsr -210(a6)")==original.count("jsr -210(a6)")
    flat=base.flatten(src)
    candidate=side.opt_in_backend_flat(root)
    assert candidate!=flat
    assert "s3r_os_sidecar_empty:" in candidate
    assert "    bsr.w s3r_os_sidecar_empty" in candidate
    assert "s3r_free_header:\n    movea.l 32(a5),a1\n    moveq #84,d0" in candidate
    assert flat.count("s3r_ucl_guard:")==candidate.count("s3r_ucl_guard:")==1
    # Default backend path MUST remain exactly the unchanged legacy source.
    assert base.flatten(src)==flat
    with TemporaryDirectory(prefix="m19_owner84_") as folder:
        out=Path(folder)
        guardsrc=src/side.GUARD
        guardbits=[]
        for i in range(2):
            guardbits.append(vasm_compile(vasm,guardsrc,out/f"guard{i}.bin"))
        assert guardbits[0]==guardbits[1]
        cases=0
        # 18 longs: three in UCL B header + 15 in persistent P2 context.
        for at in (None,)+tuple(range(12,84,4)):
            for loc in BASES:
                cases+=real_cpu(guardbits[0],loc,at)
        assert cases==38
        print("M19_OS_OWNER_SIDECAR_GUARD_REAL_MC68020_PASS",cases,
              "bytes",len(guardbits[0]),sha256(guardbits[0]).hexdigest(),flush=True)
        for width in (16,32,64):
            asm=base.variant(candidate,width)
            assert "s3r_os_sidecar_empty" in asm
            assert "i3c"+str(width)+"_s3r_os_sidecar_empty:" in asm
            source=out/f"os_backend_{width}.s"
            source.write_text(asm,encoding="ascii")
            a=vasm_compile(vasm,source,out/f"backend_{width}_a.bin")
            b=vasm_compile(vasm,source,out/f"backend_{width}_b.bin")
            assert a==b
            print("M19_OS_OWNER_BACKEND_SOURCE_LINK_PASS",width,len(a),
                  sha256(a).hexdigest(),flush=True)
        full=side.engine_life_source(root)
        assert "AGSP_S3A3_OS_BUILD_DETACHED_UCL:" in full
        assert "s3x_ow_os_build:" in full
        assert "AGSP_S3A3_OS_FIRST_REQUEST:" in full
        assert "s3x_ow_os_request:" in full
        assert "s3x_ow_os_confirm:" in full
        assert "AGSP_S3A3_OS_LOF_CONFIRM:" in full
        assert "    cmpi.l #5,d4" in full
        assert "P4_BIND:" in full and "P4_REQUEST:" in full
        assert 'include "M19_S3A3_HANDOFF_P2_MC68020.s"' in full
        assert "    moveq #84,d0" in full
        assert "    jsr -594(a6)" in full
        assert "    jsr -372(a6)" in full
        assert "    jsr -378(a6)" in full
        assert "    jsr -366(a6)" in full
        combined=out/"os_owner_engine.s"
        combined.write_text(full,encoding="ascii")
        a=vasm_compile(vasm,combined,out/"engine_a.bin",include_dir=src)
        b=vasm_compile(vasm,combined,out/"engine_b.bin",include_dir=src)
        assert a==b
        print("M19_OS_OWNER_REAL_ENGINE_MODULE_ASSEMBLED",len(a),
              sha256(a).hexdigest(),flush=True)
    print("M19_OS_OWNER84_SOURCE_ONLY_NO_PUBLIC_NO_DMA_RETIRE_NO_LIB",flush=True)


if __name__=="__main__":
    main()
