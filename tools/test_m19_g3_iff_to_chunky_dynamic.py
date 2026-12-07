#!/usr/bin/env python3
"""G3 IFF -> chunky variable W/H, 1..8 planes: source-backed 68k CPU Gate A.

Executes the actual new source emitter under Unicorn (with simulated DOS,
Exec AllocVec/FreeVec and AMOS Bnk.GetAdr), never writes a .Lib. Oracles:
raw and ByteRun1 ILBM of varying widths, heights, depths, partial bytes,
legacy 320x256, source bank capacity, failure atomicity, leaks and ABI.
The emulator uses a 68000-subset ISA; production policy remains MC68020+.
No claim of AMOS Runtime, real Compiler, or hardware DMA validation.
"""
from __future__ import annotations

import struct
from hashlib import sha256
from pathlib import Path
from unicorn import UC_HOOK_CODE
from unicorn.m68k_const import UC_M68K_REG_PC,UC_M68K_REG_SR
from test_m5_generic import Machine,CODE,EXEC,AMOS,NAME,STOP,STACK,DR,AR
from build_c2p_r79_zoom import build as build_r79
from m19_g3_iff_to_chunky_dynamic_emit import emit_g3_iff_to_chunky,BANK
from test_c2p_r80_iff_chunky_gate_a import chunk,REAL
from test_c2p_iff_showcase import decode_iff

BANK_SERVICE=0x2800
BANKPTR=0xb00000
ARGS=0x58000
CANARY=b'G3_IFF_CHUNKY_END_GUARD'
ROOT=Path(__file__).resolve().parents[1]


def synthetic(width,height,depth,compressed,*,camg=0x21000,tail_nops=0):
    """Pure Python independent reference ILBM fixture with canonical padding."""
    if not (1<=width<=32767 and 1<=height<=32767 and 1<=depth<=8):
        raise ValueError('unsupported test fixture geometry')
    mask=(1<<depth)-1
    pix=bytes(((x*3+y*5+(x//11)*7+(x*y//9))&mask)
              for y in range(height) for x in range(width))
    rb=((width+15)//16)*2
    body=bytearray()
    for y in range(height):
        row=pix[y*width:(y+1)*width]
        for plane in range(depth):
            bits=bytearray(rb)
            for x,colour in enumerate(row):
                if colour & (1<<plane):
                    bits[x//8] |= 0x80>>(x&7)
            if compressed:
                for off in range(0,rb,128):
                    part=bits[off:off+128]
                    body.append(len(part)-1)  # ByteRun1 literal, 1..128 bytes
                    body.extend(part)
            else:
                body.extend(bits)
    if compressed:
        body.extend(b'\x80'*tail_nops) # legal ByteRun1 no-ops after rows
    bmhd=struct.pack('>HHhhBBBBHBBhh',
                     width,height,0,0,depth,0,int(compressed),0,
                     0,1,1,width,height)
    cmap=bytes((17*i)&255 for i in range(3*(1<<depth)))
    payload=b'ILBM'+chunk(b'BMHD',bmhd)+chunk(b'CMAP',cmap)
    payload+=chunk(b'CAMG',struct.pack('>I',camg))
    payload+=chunk(b'BODY',bytes(body))
    return b'FORM'+struct.pack('>I',len(payload))+payload,pix


def replace_chunk_body(form,body):
    data=bytearray(form)
    pos=data.index(b'BODY')
    payload=data[:pos]+chunk(b'BODY',body)
    struct.pack_into('>I',payload,4,len(payload)-8)
    return bytes(payload)


def invalidate(form,tag,off,buf):
    data=bytearray(form)
    at=data.index(tag)+8+off
    data[at:at+len(buf)]=buf
    return bytes(data)


class NativeMachine(Machine):
    def __init__(self,data,*,capacity,flags=1,bank=12,
                 bank_present=True,allocation_failure=0):
        parent,_=build_r79()
        super().__init__(parent,data,meta=None,
                         allocation_failure=allocation_failure)
        assert 1<=capacity<0x200000
        self.bank=bank
        self.capacity=capacity
        self.bank_present=bank_present
        self.bank_calls=0
        self.type_calls=0
        self.uc.mem_write(BANKPTR-24,
             struct.pack('>IIIHH8s',0,capacity+16,bank,flags,0,b'C2PRAW  '))
        self.uc.mem_write(BANKPTR,b'\x9e'*capacity)
        self.uc.mem_write(BANKPTR+capacity,CANARY)
        emitted,_=emit_g3_iff_to_chunky()
        assert emitted.count(BANK)==1
        self.uc.mem_write(CODE,emitted.replace(
            BANK,b'\x4e\xb9'+struct.pack('>I',BANK_SERVICE)))
        self.uc.mem_write(BANK_SERVICE,b'\x4e\x75')
        self.uc.hook_add(UC_HOOK_CODE,self.bank_lookup,
                         begin=BANK_SERVICE,end=BANK_SERVICE)

    def return_call(self,value,*,ptr=None):
        pc=self.get(self.a(7))
        self.uc.reg_write(AR[7],self.a(7)+4)
        self.uc.reg_write(UC_M68K_REG_PC,pc)
        self.uc.reg_write(DR[0],value&0xffffffff)
        self.uc.reg_write(DR[1],0xdeadbeef)
        self.uc.reg_write(AR[0],0xbad000 if ptr is None else ptr)
        self.uc.reg_write(AR[1],0xbad100)

    def bank_lookup(self,uc,address,size,user):
        self.bank_calls+=1
        assert self.a(5)==AMOS,'bank lookup destroyed AMOS base'
        ptr=BANKPTR if self.bank_present and self.d(0)==self.bank else 0
        self.return_call(0,ptr=ptr)

    def os_call(self,uc,address,size,user):
        if address==EXEC-534:
            self.type_calls+=1
            ptr=self.a(1)
            ok=BANKPTR-24<=ptr<BANKPTR+self.capacity
            self.return_call(1 if ok else 0)
            return
        super().os_call(uc,address,size,user)

    def run_chunky(self,*,requested=None):
        for i,reg in enumerate(DR):
            self.uc.reg_write(reg,0x1200+i)
        for i,reg in enumerate(AR[:7]):
            self.uc.reg_write(reg,0x40000+i*256)
        self.uc.reg_write(AR[5],AMOS)
        self.uc.reg_write(AR[3],ARGS)
        self.put(ARGS,NAME)
        self.uc.reg_write(DR[3],self.bank if requested is None else requested)
        before={r:self.uc.reg_read(r) for r in DR+AR[:7]}
        self.uc.reg_write(UC_M68K_REG_SR,0x2000)
        self.uc.reg_write(AR[7],STACK)
        self.put(STACK,STOP)
        self.uc.emu_start(CODE,STOP,count=65_000_000)
        assert self.uc.reg_read(UC_M68K_REG_PC)==STOP,'native CPU stalled'
        assert self.a(7)==STACK+4,'stack imbalance'
        assert self.a(3)==ARGS+4,'AMOS string argument not consumed exactly once'
        for reg,initial in before.items():
            if reg in (DR[2],DR[3],AR[3]):
                continue
            assert self.uc.reg_read(reg)==initial,('ABI register corruption',reg)
        assert self.d(2)==0
        assert not self.owned and self.open_files==0 and self.open_libraries==0,(
            'leaked resources',self.owned,self.open_files,self.open_libraries)
        assert self.uc.mem_read(BANKPTR+self.capacity,len(CANARY))==CANARY
        return self.d(3),bytes(self.uc.mem_read(BANKPTR,self.capacity))


def valid(name,form,pixels,*,extra=0):
    m=NativeMachine(form,capacity=len(pixels)+extra)
    status,result=m.run_chunky()
    assert status==1,(name,'unexpected rejection',m.bank_calls,m.alloc_calls)
    assert result==pixels+b'\x9e'*extra,(
        name,'wrong index',next((i for i,(a,b) in enumerate(zip(
            result,pixels+b'\x9e'*extra)) if a!=b),None))
    assert m.bank_calls==1 and m.type_calls>=3,(name,'memory check skipped')
    assert m.alloc_calls==3,(name,'row scratch not allocated')
    return 1


def rejected(name,form,*,capacity=256,**kwargs):
    m=NativeMachine(form,capacity=capacity,**kwargs)
    status,result=m.run_chunky()
    assert status==0,(name,'unexpected success')
    assert result==b'\x9e'*capacity,(name,'modified bank on failed preflight')
    return 1


def main():
    raw,labels=emit_g3_iff_to_chunky()
    assert raw==emit_g3_iff_to_chunky()[0]
    assert len(raw)%2==0 and raw.count(BANK)==1
    assert {'read_file','inspect','format_check','chunky_decode',
            'zero_longs','zero_bytes','partial_pixels','plane_done',
            'cleanup','row_freed','dosname'} <= set(labels)
    cases=0
    fixtures=((1,1,1,0),(2,2,2,1),(7,3,3,0),(8,2,4,1),
              (9,3,5,0),(15,2,6,1),(16,2,7,0),(17,5,8,1),
              (31,3,3,1),(32,3,8,0),(39,5,4,1),(40,2,1,0),
              (41,4,2,1),(127,2,5,0),(128,2,6,1),
              (129,3,8,1),(160,8,4,1),(321,4,2,0),
              (640,3,8,1),(320,256,8,0),(320,200,4,1),
              (640,128,5,1))
    for width,height,depth,compressed in fixtures:
        form,pixels=synthetic(width,height,depth,compressed)
        cases+=valid(f'{width}x{height}x{depth} compression={compressed}',
                     form,pixels,extra=13)
    for depth in range(1,9):
        form,pixels=synthetic(23,5,depth,1,tail_nops=3)
        cases+=valid('ByteRun1 trailing NOPs '+str(depth),form,pixels)
    real=REAL.read_bytes()
    expected,_=decode_iff(real)
    cases+=valid('real repository 320x256x8 IFF',real,expected)
    good,pixels=synthetic(17,5,5,1)
    # Negative cases assert a complete unchanged user bank AND no leak.
    for name,payload in (
        ('no file',None),
        ('truncated form',good[:-1]),
        ('truncated body',good[:-11]),
        ('BMHD width zero',invalidate(good,b'BMHD',0,b'\x00\x00')),
        ('BMHD height zero',invalidate(good,b'BMHD',2,b'\x00\x00')),
        ('BMHD depth zero',invalidate(good,b'BMHD',8,b'\x00')),
        ('BMHD depth nine',invalidate(good,b'BMHD',8,b'\x09')),
        ('masking unimplemented',invalidate(good,b'BMHD',9,b'\x01')),
        ('bad compression',invalidate(good,b'BMHD',10,b'\x02')),
        ('HAM (not indexed)',invalidate(good,b'CAMG',0,b'\x00\x02\x18\x00')),
        ('EHB (not indexed)',invalidate(good,b'CAMG',0,b'\x00\x00\x00\x80')),
        ('dual playfield',invalidate(good,b'CAMG',0,b'\x00\x00\x04\x00')),
        ('bad run greater than line',
         invalidate(good,b'BODY',0,b'\x7f')),
        ('invalid NOP tail',replace_chunk_body(good,
           good[good.index(b'BODY')+8:]+b'\x01x')),
    ):
        cases+=rejected(name,payload,capacity=len(pixels)+13)
    for opts in (
        dict(bank_present=False),
        dict(flags=4),
        dict(allocation_failure=1),
        dict(allocation_failure=2),
        dict(allocation_failure=3),
    ):
        cases+=rejected('bank/alloc failure '+str(opts),good,
                        capacity=len(pixels)+13,**opts)
    cases+=rejected('bank size only 84 pixels instead of 85',
                    good,capacity=len(pixels)-1)
    print('G3 IFF->CHUNKY VARIABLE MC68020 SOURCE CPU GATE A PASS',
          cases,'native-oracle/ABI/refusal/leak cases; no Runtime B/Compiler C')
    print('SOURCE_BYTES',len(raw),'SHA256',sha256(raw).hexdigest(),
          'two-pass atomic decode and source bank unchanged on failures')

if __name__=='__main__':
    main()
