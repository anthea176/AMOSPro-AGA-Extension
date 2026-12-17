#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Run the *assembled* M21-P1e helper 68k instructions against mock OS APIs.

Unicorn MC68020 checks registers, stack, plane writes, palette tag ABI and
refusals. It is not AmigaOS/WinUAE/real DMA evidence.
"""
from __future__ import annotations

import argparse
from hashlib import sha256
from pathlib import Path
from struct import pack, unpack
from subprocess import run
from tempfile import TemporaryDirectory
import unittest

from unicorn import Uc, UcError, UC_ARCH_M68K, UC_MODE_BIG_ENDIAN, UC_HOOK_CODE
from unicorn.m68k_const import (
    UC_CPU_M68K_M68020, UC_M68K_REG_PC, UC_M68K_REG_SR,
    UC_M68K_REG_D0,UC_M68K_REG_D1,UC_M68K_REG_D2,UC_M68K_REG_D3,
    UC_M68K_REG_D4,UC_M68K_REG_D5,UC_M68K_REG_D6,UC_M68K_REG_D7,
    UC_M68K_REG_A0,UC_M68K_REG_A1,UC_M68K_REG_A2,UC_M68K_REG_A3,
    UC_M68K_REG_A4,UC_M68K_REG_A5,UC_M68K_REG_A6,UC_M68K_REG_A7,
)

ROOT=Path(__file__).resolve().parents[1]
HELPER=ROOT/"src/native/m21/M21_P1E_PLANES_PALETTE_MC68020.s"
CODE,STOP,GFX,EXEC=0x100000,0x10000,0x24000,0x20000
BM1,BM2,VP,CM=0x58000,0x59000,0x56000,0x57000
P1,P2,STACK=0x800000,0x880000,0xf00000
D=(UC_M68K_REG_D0,UC_M68K_REG_D1,UC_M68K_REG_D2,UC_M68K_REG_D3,
   UC_M68K_REG_D4,UC_M68K_REG_D5,UC_M68K_REG_D6,UC_M68K_REG_D7)
A=(UC_M68K_REG_A0,UC_M68K_REG_A1,UC_M68K_REG_A2,UC_M68K_REG_A3,
   UC_M68K_REG_A4,UC_M68K_REG_A5,UC_M68K_REG_A6,UC_M68K_REG_A7)
BASES={
    "m21d_gfxbase":0x91000,"m21d_context":0x91100,
    "m21e_cm":0x91200,"m21e_cm_count":0x91204,
    "m21e_old_pf1":0x91208,"m21e_old_pf2":0x9120c,
    "m21e_old_fulltag":0x91210,"m21e_bases_changed":0x91214,
    "m21e_setup_result":0x91218,"m21e_get_tags":0x91300,
    "m21e_set_tags":0x91340,"m21e_restore_tags":0x91380,
    "m21e_palette1":0x91400,"m21e_palette2":0x91500,
    "m21e_msg_cm_count":0x91600,"m21e_msg_old_pf1":0x91610,
    "m21e_msg_old_pf2":0x91620,"m21e_msg_setup":0x91630,
    "m21e_msg_config":0x91640,"m21e_msg_config_end":0x91660,
}
VECTORS={(GFX-960):"attr",(EXEC-534):"typeofmem",
         (GFX-708):"video",(GFX-882):"load"}
ENTRY={"fill":0,"setup":4,"restore":8,"load":12}
BINARIES={}


def assemble(vasm:Path,depth:int)->bytes:
    assert HELPER.read_text(encoding="ascii").startswith("; AGA_NATIVE_MIN_CPU: MC68020\n")
    colors=1<<depth
    base=16 if depth==4 else 8
    lines=["; AGA_NATIVE_MIN_CPU: MC68020",
           f"M21_E_DEPTH equ {depth}",f"M21_E_COLORS equ {colors}",
           f"M21_E_PF2BASE equ {base}",f"M21_E_NEED equ {256 if depth==4 else base+colors}"]
    if depth==4:
        lines.append("M21_P1E_AGA44 equ 1")
    lines.extend(f"{name} equ "+chr(36)+f"{address:x}"
                 for name,address in BASES.items())
    source="\n".join(lines)+"""
M21X_FILL:    bra.w m21e_fill_all
M21X_SETUP:   bra.w m21e_setup_palette
M21X_RESTORE: bra.w m21e_restore_palette
M21X_LOAD:    bra.w m21e_load_palette
m21d_write:   rts
m21d_hex8:    rts
    include "src/native/m21/M21_P1E_PLANES_PALETTE_MC68020.s"
"""
    with TemporaryDirectory(prefix="m21e_cpu_") as folder:
        src=Path(folder)/"m21e_cpu.s"
        src.write_text(source,encoding="ascii")
        blobs=[]
        for i in range(2):
            out=Path(folder)/f"variant{i}.bin"
            run([str(vasm),"-Fbin","-m68020","-no-opt","-quiet",
                 "-o",str(out),str(src)],cwd=ROOT,check=True,timeout=100)
            blobs.append(out.read_bytes())
        assert blobs[0]==blobs[1],f"P1e CPU {depth}: non reproducible"
        assert all(blobs[0][i:i+2]==b"\x60\x00" for i in (0,4,8,12))
        print(f"M21_P1E_CPU_VASM_REPRO_PASS depth={depth} bytes={len(blobs[0])} sha256={sha256(blobs[0]).hexdigest()}",flush=True)
        return blobs[0]


class Machine:
    def __init__(self,depth:int):
        self.depth=depth
        self.cm_count=256 if depth==4 else 32
        self.cm_bases=[0,8]
        self.fullpalette=False
        self.events=[]
        self.loaded=[]
        self.fail_chip_addr=None
        self.fail_vc=0
        self.uc=Uc(UC_ARCH_M68K,UC_MODE_BIG_ENDIAN)
        self.uc.ctl_set_cpu_model(UC_CPU_M68K_M68020)
        self.uc.mem_map(0,0x1000000)
        self.uc.mem_write(CODE,BINARIES[depth])
        self.uc.mem_write(STOP,b"\x4e\x71")
        for addr in VECTORS:self.uc.mem_write(addr,b"\x4e\x75")
        self.memput(4,EXEC)  # real Amiga ExecBase pointer lives at absolute address 4
        self.memput(BASES["m21d_gfxbase"],GFX)
        self.memput(BASES["m21d_context"]+12,VP)
        self.memput(VP+4,CM)
        self.uc.mem_write(CM+2,pack(">H",self.cm_count))
        for bm,start,stride,height in ((BM1,P1,40,200),(BM2,P2,44,224)):
            self.uc.mem_write(bm,pack(">HHBBH",stride,height,0,depth,0))
            for plane in range(depth):
                ptr=start+plane*0x3000
                self.memput(bm+8+plane*4,ptr)
                self.uc.mem_write(ptr,b"\xee"*(stride*height))
                self.uc.mem_write(ptr+stride*height,b"\xcc") # allocation guard byte
        self.init_tags()
        self.uc.hook_add(UC_HOOK_CODE,self.os_call,begin=min(VECTORS),end=max(VECTORS))

    def init_tags(self):
        for addr,items in (
            (BASES["m21e_get_tags"],((0x80000026,0),(0x80000027,0),
                                     (0x80000039,0),(0,0))),
            (BASES["m21e_set_tags"],((0x8000002A,0),(0x8000002B,16 if self.depth==4 else 8),
                                     (0x80000038,0),(0,0))),
            (BASES["m21e_restore_tags"],((0x8000002A,0),(0x8000002B,0),
                                         (0x8000003A,0),(0,0)))):
            for idx,(tag,data) in enumerate(items):
                self.memput(addr+idx*8,tag)
                self.memput(addr+idx*8+4,data)

    def memput(self,addr:int,value:int):
        self.uc.mem_write(addr,pack(">I",value&0xffffffff))

    def memget(self,addr:int):
        return unpack(">I",self.uc.mem_read(addr,4))[0]

    def set(self,reg:int,value:int):
        self.uc.reg_write(reg,value&0xffffffff)

    def reg(self,reg:int):
        return self.uc.reg_read(reg)

    def os_call(self,uc,addr,size,user):
        if addr not in VECTORS:return
        name=VECTORS[addr]
        self.events.append(name)
        assert self.reg(A[6]) == (EXEC if name=="typeofmem" else GFX)
        if name=="attr":
            bm=self.reg(A[0])
            assert bm in (BM1,BM2)
            result={0:200 if bm==BM1 else 224,
                    4:self.depth,8:320 if bm==BM1 else 352,
                    12:10}[self.reg(D[1])]
        elif name=="typeofmem":
            ptr=self.reg(A[1])
            chip=(P1<=ptr<P1+0x10000) or (P2<=ptr<P2+0x10000)
            result=2 if chip and ptr!=self.fail_chip_addr else 0
        elif name=="video":
            assert self.reg(A[0])==CM
            tags=self.reg(A[1])
            if self.fail_vc:
                result=self.fail_vc
            elif tags==BASES["m21e_get_tags"]:
                assert [self.memget(tags+i*8) for i in range(3)]==[
                    0x80000026,0x80000027,0x80000039]
                self.memput(tags,0x8000002A)
                self.memput(tags+4,self.cm_bases[0])
                self.memput(tags+8,0x8000002B)
                self.memput(tags+12,self.cm_bases[1])
                # V40 returns SET even when the flag is off.
                if self.depth==4:
                    self.memput(tags+16,0x80000038)
                    self.memput(tags+20,-1 if self.fullpalette else 0)
                else:
                    self.memput(tags+16,0x80000038 if self.fullpalette else 0x8000003A)
                result=0
            elif tags in (BASES["m21e_set_tags"],BASES["m21e_restore_tags"]):
                self.cm_bases=[self.memget(tags+4),self.memget(tags+12)]
                tag3=self.memget(tags+16)
                assert tag3 in (0x80000038,0x8000003A)
                self.fullpalette=tag3==0x80000038
                result=0
            else:
                raise AssertionError(("unknown videocontrol taglist",hex(tags)))
        elif name=="load":
            assert self.reg(A[0])==VP
            ptr=self.reg(A[1])
            header=self.memget(ptr)
            count=header>>16
            first=header&0xffff
            assert count==1<<self.depth
            assert first in (0,16 if self.depth==4 else 8)
            assert first+count<=self.cm_count
            self.loaded.append((first,count,
                                tuple(self.memget(ptr+4+i*4) for i in range(count*3))))
            assert self.memget(ptr+4+count*12)==0
            result=0
        else: raise AssertionError(name)
        self.set(D[0],result)
        self.set(D[1],0xbad100)
        self.set(A[0],0xbad000)
        self.set(A[1],0xbad100)

    def call(self,kind:str,*,bm=BM1,pf=0):
        for i,reg in enumerate(D):self.set(reg,0x12340000+i)
        for i,reg in enumerate(A[:7]):self.set(reg,0x56780000+i)
        self.set(A[0],bm)
        self.set(D[0],pf)
        self.set(A[6],GFX)
        self.set(UC_M68K_REG_SR,0x2000)
        self.set(A[7],STACK)
        self.memput(STACK,STOP)
        keep={reg:self.reg(reg) for reg in D[2:]+A[2:7]}
        try:
            self.uc.emu_start(CODE+ENTRY[kind],STOP,count=1500000)
        except UcError as error:
            pc=self.reg(UC_M68K_REG_PC)
            sp=self.reg(A[7])
            raise AssertionError(
                f"helper={kind} depth={self.depth} PC={pc:08X} "
                f"SP={sp:08X} A6={self.reg(A[6]):08X} "
                f"last_events={self.events[-12:]} "
                f"stack={self.memget(sp):08X} "
                f"entry={BINARIES[self.depth][:20].hex()}"
            ) from error
        assert self.reg(UC_M68K_REG_PC)==STOP
        assert self.reg(A[7])==STACK+4
        for reg,expected in keep.items():
            assert self.reg(reg)==expected,(kind,reg,hex(expected),hex(self.reg(reg)))
        value=self.reg(D[0])
        return value if value<0x80000000 else value-0x100000000


class CPUProof(unittest.TestCase):
    def test_fill_distinct_chip_bitplanes(self):
        for depth in (2,3,4):
            for pf,bm in ((0,BM1),(1,BM2)):
                with self.subTest(depth=depth,pf=pf):
                    m=Machine(depth)
                    self.assertEqual(m.call("fill",bm=bm,pf=pf),1)
                    stride=40 if bm==BM1 else 44
                    start=P1 if pf==0 else P2
                    pat=((0x55,0x33,0x0F,0xFF) if pf==0 else
                         (0xF0,0xCC,0xAA,0xFF))
                    for plane in range(depth):
                        ptr=start+plane*0x3000
                        self.assertEqual(m.uc.mem_read(ptr,1)[0],pat[plane])
                        self.assertEqual(m.uc.mem_read(ptr+39,1)[0],pat[plane])
                        expect=pat[plane]^0xFF if plane==3 else pat[plane]
                        self.assertEqual(m.uc.mem_read(ptr+stride,1)[0],expect)
                        self.assertEqual(m.uc.mem_read(ptr+stride*199+39,1)[0],
                                         pat[plane]^0xFF if plane==3 else pat[plane])
                        self.assertEqual(m.uc.mem_read(ptr+stride*200,1)[0],
                                         0xCC if bm==BM1 else 0xEE)
                        self.assertEqual(m.uc.mem_read(ptr+stride*(200 if bm==BM1 else 224),1)[0],0xCC)
                    otherptr=P2 if pf==0 else P1
                    self.assertEqual(m.uc.mem_read(otherptr,1)[0],0xEE)

    def test_no_write_when_later_plane_fails_chip_check(self):
        m=Machine(4)
        m.fail_chip_addr=P2+3*0x3000
        self.assertEqual(m.call("fill",bm=BM2,pf=1),0)
        for plane in range(4):
            self.assertEqual(m.uc.mem_read(P2+plane*0x3000,1)[0],0xEE)
        self.assertIn("typeofmem",m.events)

    def test_setup_load_restore_real_instructions(self):
        for depth in (2,3,4):
            with self.subTest(depth=depth):
                m=Machine(depth)
                self.assertEqual(m.call("setup"),1)
                self.assertEqual(m.cm_bases,[0,16 if depth==4 else 8])
                self.assertTrue(m.fullpalette)
                self.assertEqual(m.memget(BASES["m21e_bases_changed"]),1)
                self.assertEqual(m.memget(BASES["m21e_cm_count"]),m.cm_count)
                self.assertEqual(m.memget(BASES["m21e_old_pf2"]),8)
                self.assertEqual(m.call("load"),0)  # helper is VOID ABI
                self.assertEqual(len(m.loaded),2)
                self.assertEqual(m.loaded[0][0:2],(0,1<<depth))
                self.assertEqual(m.loaded[1][0:2],(16 if depth==4 else 8,1<<depth))
                self.assertEqual(m.call("restore"),1)
                self.assertEqual(m.cm_bases,[0,8])
                self.assertFalse(m.fullpalette)
                self.assertEqual(m.memget(BASES["m21e_bases_changed"]),0)
                self.assertEqual(m.call("restore"),1)

    def test_aga44_restores_v40_and_normal_bases_and_flag(self):
        for old in ([8,0],[0,8]):
            for full in (False,True):
                with self.subTest(old=old,full=full):
                    m=Machine(4)
                    m.cm_bases=old
                    m.fullpalette=full
                    self.assertEqual(m.call("setup"),1)
                    self.assertEqual(m.cm_bases,[2*x for x in old])
                    self.assertTrue(m.fullpalette)
                    self.assertEqual(m.call("restore"),1)
                    self.assertEqual((m.cm_bases,m.fullpalette),(old,full))

    def test_aga44_rejects_bad_get_and_unknown_layout_before_set(self):
        for rc,bases in ((1,[8,0]),(-1,[8,0]),(0,[0,0]),(0,[8,8]),(0,[17,0])):
            m=Machine(4)
            m.cm_bases=bases
            m.fail_vc=rc
            self.assertEqual(m.call("setup"),0)
            self.assertEqual(m.events,["video"])
            self.assertEqual(m.memget(BASES["m21e_bases_changed"]),0)

    def test_small_colormap_fail_closed_no_video(self):
        for depth,insufficient in ((2,11),(3,15),(4,31),(4,32),(4,255)):
            with self.subTest(depth=depth):
                m=Machine(depth)
                m.cm_count=insufficient
                m.uc.mem_write(CM+2,pack(">H",insufficient))
                self.assertEqual(m.call("setup"),0)
                self.assertNotIn("video",m.events)
                self.assertEqual(m.memget(BASES["m21e_bases_changed"]),0)


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--vasm",type=Path,required=True)
    opt=parser.parse_args()
    for depth in (2,3,4):BINARIES[depth]=assemble(opt.vasm,depth)
    suite=unittest.defaultTestLoader.loadTestsFromTestCase(CPUProof)
    result=unittest.TextTestRunner(verbosity=2).run(suite)
    if not result.wasSuccessful():raise SystemExit(1)
    print("M21_P1E_NATIVE_MC68020_HELPER_MOCK_PASS",result.testsRun,
          "real 68k instructions, fake OS, no WinUAE",flush=True)


if __name__=="__main__":
    main()
