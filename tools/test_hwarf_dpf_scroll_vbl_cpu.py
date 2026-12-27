#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Isolated VBL worker; no claim about real raster time or IRQ registration."""
import argparse, random, struct, subprocess, tempfile
from pathlib import Path
from unicorn import Uc, UC_ARCH_M68K, UC_MODE_BIG_ENDIAN, UC_HOOK_CODE
from unicorn.m68k_const import *
ROOT=Path(__file__).resolve().parents[1]
def pack(*v):return struct.pack('>'+('I'*len(v)),*v)
def bits(seq):
    assert len(seq)%8==0
    return bytes(sum(seq[j+k]<<(7-k) for k in range(8)) for j in range(0,len(seq),8))
def prepare(rows,period,width):
    stride=2*((period+width+15+15)//16)
    phase=bytearray()
    for p in range(16):
        for plane in rows:
            for row in plane:
                phase+=bits([row[(p+x)%period] for x in range(stride*8)])
    return bytes(phase),stride,stride*len(rows)*len(rows[0])
def run(code,base):
    rng=random.Random(37)
    count=0;worst=0
    for depth in (1,2,3,4):
        for width,period,height in ((16,5,1),(48,17,3),(320,321,8),(640,67,5),(352,13,9)):
            rows=[[[rng.randrange(2) for _ in range(period)] for _ in range(height)] for _ in range(depth)]
            source,stride,phase=prepare(rows,period,width)
            u=Uc(UC_ARCH_M68K,UC_MODE_BIG_ENDIAN)
            u.ctl_set_cpu_model(UC_CPU_M68K_M68020)
            u.mem_map(0x10000,0x100000)
            u.mem_write(base,code)
            src=0x20000;ctx=0x18000;stack=0x1f000;ret=0x1e000
            u.mem_write(src,source)
            rb=width//8;ds=rb+10
            planes=[0x90000+i*0x3000 for i in range(depth)]
            dest=[p+ds*2 for p in planes];size=ds*(height+4)
            for p in planes:u.mem_write(p,b'\xa5'*size)
            n=[0]
            u.hook_add(UC_HOOK_CODE,lambda *_:n.__setitem__(0,n[0]+1))
            for offset in sorted(set([0,1,period-1,*range(min(period,20))])):
                # The worker must not mutate bytes outside the reserved band,
                # source, or any registers except D0 and CCR.
                for enabled in (0,1):
                    before=[bytes(u.mem_read(p,size)) for p in planes]
                    u.mem_write(ctx,pack(enabled,offset,period,7,src,stride,phase,rb,ds,height,depth,*dest,*([0]*(4-depth))))
                    u.mem_write(stack,pack(ret))
                    regs=[UC_M68K_REG_D1,UC_M68K_REG_D2,UC_M68K_REG_D3,UC_M68K_REG_D4,UC_M68K_REG_D5,UC_M68K_REG_D6,UC_M68K_REG_D7,UC_M68K_REG_A0,UC_M68K_REG_A1,UC_M68K_REG_A2,UC_M68K_REG_A3,UC_M68K_REG_A4,UC_M68K_REG_A5,UC_M68K_REG_A6]
                    values=[0x123400+i for i in range(len(regs))];values[8]=ctx
                    for reg,val in zip(regs,values):u.reg_write(reg,val)
                    u.reg_write(UC_M68K_REG_A7,stack)
                    n[0]=0
                    u.emu_start(base,ret,count=20000)
                    assert u.reg_read(UC_M68K_REG_PC)==ret
                    assert u.reg_read(UC_M68K_REG_D0)==0
                    assert [u.reg_read(r) for r in regs]==values
                    assert u.reg_read(UC_M68K_REG_A7)==stack+4
                    assert bytes(u.mem_read(ctx+4,4))==pack((offset+enabled)%period)
                    assert bytes(u.mem_read(ctx+12,4))==pack(7+enabled)
                    for k,p in enumerate(planes):
                        expected=bytearray(before[k])
                        if enabled:
                            for y in range(height):
                                pos=ds*(y+2)
                                expected[pos:pos+rb]=bits([rows[k][y][(offset+x)%period] for x in range(width)])
                        assert bytes(u.mem_read(p,size))==expected,(depth,width,offset,k)
                    assert bytes(u.mem_read(src,len(source)))==source
                    count+=1
                    if width==320 and depth==4 and enabled:worst=max(worst,n[0])
    return count,worst
def main():
    p=argparse.ArgumentParser();p.add_argument('--vasm',required=True,type=Path);a=p.parse_args()
    with tempfile.TemporaryDirectory() as d:
        out=Path(d)/'worker.bin'
        subprocess.run([str(a.vasm.resolve()),'-Fbin','-m68020','-no-opt','-quiet','-o',str(out),str(ROOT/'src/native/m21/HWARF_DPF_SCROLL_VBL_MC68020.s')],check=True)
        code=out.read_bytes()
        from hashlib import sha256
        r=[run(code,b) for b in (0x11000,0x12000)]
        print('HWARF_SCROLL_VBL_CPU_PASS',sum(x[0] for x in r),'cases',len(code),'bytes',sha256(code).hexdigest())
        print('320x8x4 modeled instructions/tick',max(x[1] for x in r),'visible write bytes',320//8*8*4)
if __name__=='__main__':main()
