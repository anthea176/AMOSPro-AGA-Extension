#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Exercise exact dispatcher routing (not OS/AMOS integration)."""
import argparse
from pathlib import Path
from struct import pack,unpack_from
from unicorn import Uc, UC_ARCH_M68K, UC_MODE_BIG_ENDIAN
from unicorn.m68k_const import UC_CPU_M68K_M68020, UC_M68K_REG_PC, UC_M68K_REG_SR
from build_m21_g3a_banks_in_memory import build,ROUTES
from compiler_relocation import unpack_ap20,RBSR
from compiler_bridge_v2_probe import DISPATCH_V2
from audit_ap20 import walk_tokens
from test_m21_alpha36_db_cpu import A,D

BASE,PUB,STUB,STATE,OWNER,AMOS,STACK=0x20000,0x50000,0x1f000,0x70000,0x82000,0x90000,0xa0000

def run(image):
    t,p,_=unpack_ap20(image)
    routes={unpack_from('>I',p[280],i)[0]:1398+unpack_from('>i',p[280],i+4)[0] for i in range(1398,1398+123*8,8)}
    count=0
    for r in walk_tokens(t):
        if not r['signature']:continue
        idx=r['instruction'] if r['signature'][0]=='I' else r['function']
        stub=p[idx]
        if not stub.startswith(RBSR):continue
        g,o=unpack_from('>HH',stub,2)
        if g not in (146,251):continue
        key=(g<<16)|o
        for live in (False,True):
            target=BASE+len(DISPATCH_V2)+o if not live or r['name'] in ROUTES else PUB+routes[key]
            for layout in ('runtime','direct'):
                m=Uc(UC_ARCH_M68K,UC_MODE_BIG_ENDIAN);m.ctl_set_cpu_model(UC_CPU_M68K_M68020);m.mem_map(0,0x100000)
                m.mem_write(BASE,p[g]);m.mem_write(PUB,p[280])
                b=pack('>HhHH',0x6100,BASE-STUB-2,o,0x4e75) if layout=='runtime' else pack('>HIHH',0x4eb9,BASE,o,0x4e75)
                m.mem_write(STUB,b)
                put=lambda a,v:m.mem_write(a,pack('>I',v))
                put(AMOS+456,STATE);put(STATE+64926,OWNER if live else 0);put(OWNER+540,PUB+42)
                for i,reg in enumerate(A+D):m.reg_write(reg,0x12340000+i)
                m.reg_write(UC_M68K_REG_SR,0);m.reg_write(A[5],AMOS);m.reg_write(A[7],STACK)
                keep={reg:m.reg_read(reg) for reg in D+A[:7]}
                m.emu_start(STUB,target,count=1000)
                assert m.reg_read(UC_M68K_REG_PC)==target,(r['name'],layout,live,hex(m.reg_read(UC_M68K_REG_PC)),hex(target))
                assert all(m.reg_read(reg)==v for reg,v in keep.items()),r['name']
                assert m.reg_read(A[7])==STACK-4
                assert int.from_bytes(m.mem_read(STACK-4,4),'big')==STUB+(6 if layout=='runtime' else 8)
                count+=1
    print('M21_G3A1_EXACT_GATE_PASS',count,'targets; both runtime/direct, owner present/absent')

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--vasm',required=True,type=Path);a=p.parse_args();run(build(a.vasm.resolve()))
