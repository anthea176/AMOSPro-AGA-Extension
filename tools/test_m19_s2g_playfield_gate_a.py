#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Native playfield AP20 entry, both relocation layouts. OS behavior modeled."""
from struct import pack,unpack_from
from itertools import product
from unicorn import UC_HOOK_MEM_WRITE
from unicorn.m68k_const import *
from compiler_relocation import unpack_ap20,GETP,RBSR
from compiler_bridge_v2_probe import DISPATCH_V2
from test_m19_s2g_priority_gate_a import Layered
from test_m19_s1p2i_gate_a import STATE,INTUI
from test_m19_s1p2j_gate_a import WIN
from test_m19_s1p1c_pipeline import SCREEN,GFX,COLORMAP,DB
from test_m19_s1p1c_amos_bank_commit import EXEC
from test_m19_s2a_public_gate_a import VIEW
from audit_ap20 import walk_tokens

NATIVE=0x300000
STUB=NATIVE-0x100
VP=SCREEN+44
LOF=0x97000
CPR=0x98000
DSP=0x98100
HIDDEN=0x98200
class Playfield(Layered):
    def __init__(self,image,info,layout,version):
        super().__init__(image,info,layout,64,version)
        tok,parts,_=unpack_ap20(image)
        row=next(r for r in walk_tokens(tok) if r['name']=='aga sprite playfield')
        i=row['function'];g,off=unpack_from('>HH',parts[i],2)
        assert parts[i-1]==GETP and parts[i][:2]==RBSR and off==0
        assert g==info['playfield_group']
        raw=parts[g][len(DISPATCH_V2):]
        self.pf_end=NATIVE+len(raw)
        self.uc.mem_write(NATIVE,raw)
        if layout=='runtime':
            # Same adjacent stub geometry as the actual AP20 Runtime table.
            self.pf_pc=NATIVE-len(DISPATCH_V2)-sum(map(len,parts[i:g]))
            target=NATIVE-len(DISPATCH_V2)
            self.uc.mem_write(target,DISPATCH_V2)
            self.uc.mem_write(self.pf_pc,pack('>Hh',0x6100,target-(self.pf_pc+2))+parts[i][4:])
        else:
            self.pf_pc=STUB
            self.uc.mem_write(STUB,pack('>HIH',0x4eb9,NATIVE-len(DISPATCH_V2),off)+b'\x4e\x75')
            self.uc.mem_write(NATIVE-len(DISPATCH_V2),DISPATCH_V2)
        self.put32(STATE+36,WIN);self.put32(WIN+46,SCREEN)
        self.put16(INTUI+16,800);self.put16(INTUI+20,version)
        self.put32(VIEW,VP);self.put32(VIEW+4,CPR)
        self.put32(VP,HIDDEN);self.put32(HIDDEN,0);self.put16(HIDDEN+32,0xe000)
        self.put32(VP+8,DSP);self.put32(DSP+20,LOF)
        self.put32(CPR+4,LOF);self.put16(CPR+8,4)
        self.put32(GFX+50,LOF)
        self.put32(LOF,0x01040224);self.put32(LOF+4,0xfffffffe)
        self.uc.mem_write(VP+34,b'\x24')
        self.threshold=4
        self.events=[];self.fail_set=0;self.fail_make=0;self.fail_rethink=0
        self.fail_get=False;self.capable=True;self.copper_stuck=False
        for base,offs in ((GFX,(792,756)),(INTUI,(378,390))):
            for off in offs:self.uc.mem_write(base-off,b'\x4e\x75')
    def on_code(self,uc,address,size,user):
        if hasattr(self,'pf_end'):
            if NATIVE-len(DISPATCH_V2)<=address<self.pf_end or self.pf_pc<=address<self.pf_pc+10:return
            a0=uc.reg_read(UC_M68K_REG_A0);a1=uc.reg_read(UC_M68K_REG_A1)
            d0=uc.reg_read(UC_M68K_REG_D0);d1=uc.reg_read(UC_M68K_REG_D1)
            rc=0
            if address==EXEC-534 and LOF<=a1<LOF+16:
                rc=3
            elif address==GFX-792:
                assert a0==VP;rc=0x21000
            elif address==GFX-756:
                assert a0==0 and d0==64 and d1==0x80000000
                assert uc.reg_read(UC_M68K_REG_D2)==0x21000
                self.put32(a1,0x80000000)
                self.put32(a1+18,0x80000 if self.capable else 0)
                rc=48
            elif address==GFX-708 and self.get(a1) in (0x80000034,0x80000035):
                assert a0==COLORMAP and self.depth==0
                if self.get(a1)==0x80000034:
                    assert self.get(a1+8)==0x80000036 and self.get(a1+16)==0
                    self.put32(a1+4,4);self.put32(a1+12,self.threshold)
                    rc=int(self.fail_get)
                else:
                    assert self.get(a1+8)==0x80000037 and self.get(a1+16)==0
                    v=self.get(a1+4);assert 1<=v<=4
                    self.events.append(('set',v));self.threshold=v
                    self.uc.mem_write(VP+34,bytes([4+8*v]))
                    self.put32(self.get(a1+12),1)
                    if self.fail_set:
                        self.fail_set-=1;rc=1
            elif address==INTUI-378:
                assert a0==SCREEN and self.depth==0
                self.events.append(('make',))
                if self.fail_make:
                    self.fail_make-=1;rc=1
            elif address==INTUI-390:
                assert self.depth==0
                self.events.append(('rethink',))
                if self.fail_rethink:
                    self.fail_rethink-=1;rc=1
                elif not self.copper_stuck:
                    self.put32(LOF,0x01040204+8*self.threshold)
            elif address==GFX-270:
                assert self.depth==0
            else:
                return super().on_code(uc,address,size,user)
            self.volatile(uc,rc)
            return
        return super().on_code(uc,address,size,user)
    def pf(self,mode):
        d=self.invoke_any(self.pf_pc,mode)
        return d-(1<<32) if d&0x80000000 else d

def cases(image,info,layout):
    n=0
    for version in (39,40):
        def new():return Playfield(image,info,layout,version)
        m=new()
        for mode in (0,1,2,3,3,0,2):
            old=m.threshold;before=len(m.events)
            assert m.pf(mode)==1,(layout,version,mode,m.events)
            assert m.threshold==mode+1 and m.get(LOF)==0x01040204+8*(mode+1)
            assert m.events[before:]==([] if old==mode+1 else [('set',mode+1),('make',),('rethink',)])
            n+=1
        assert m.sprite5(layer=1,image=1)==1
        before=list(m.events)
        assert m.pf(0)==0 and m.events==before
        assert m.off(1)==1
        n+=1
        for mode in (-2147483648,-1,4,2147483647):
            m=new();assert m.pf(mode)==0 and not m.events;n+=1
        for addr,val in ((STATE,0),(STATE+32,DB),(VP+20,0x99000),(HIDDEN+32,0),(CPR+4,0),(DSP+20,LOF+4),(LOF,0x01040214)):
            m=new()
            if addr==HIDDEN+32:m.put16(addr,val)
            else:m.put32(addr,val)
            assert m.pf(0)==0 and not m.events,(hex(addr),m.events);n+=1
        m=new();m.capable=False
        assert m.pf(0)==0 and not m.events;n+=1
        for attr in ('fail_set','fail_make','fail_rethink'):
            m=new();setattr(m,attr,1)
            assert m.pf(0)==0 and m.threshold==4 and m.get(LOF)==0x01040224,(attr,m.events)
            n+=1
        m=new();m.fail_rethink=2
        assert m.pf(0)==-211;n+=1
        m=new();m.copper_stuck=True
        assert m.pf(0)==0 and m.threshold==4;n+=1
    print('S2GPF_NATIVE_GATE_A_PASS',layout,n,flush=True)
