#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Execute exact combined RAM image, independent modeled OS/Copper fields.
No physical display, actual Runtime or Compiler claim.
"""
import argparse
from itertools import product
from pathlib import Path
from unittest.mock import patch
from audit_ap20 import walk_tokens
from compiler_relocation import unpack_ap20
from build_m19_g015_remaining_in_memory import active,build
import test_m19_g015_alpha26_g4_playfield_cpu as old
from test_m19_g015_alpha26_g4_playfield_cpu import (
    Playfield,ST,VP,CM,VIEW,CPR,LOF,DSP,GFX,EXEC,INTUI,generic,
    UC_CPU_M68K_M68020,
)
SHCPR,SHF=0x60500,0x60600

class VariablePlayfield(Playfield):
    def __init__(self,*args):
        super().__init__(*args)
        self.mode_id=0x21000;self.props=0x80040
        self.lace=False;self.sh_stuck=False
        self.high_lo=0x200;self.high_sh=0x400
        self.unavailable=False

    def geometry(self,w,h,depth,mode_id,lace=False):
        self.mode_id=mode_id;self.lace=lace;self.props=0x80040|int(lace)
        for off,val in ((12,w),(16,h),(20,1<<depth),(28,depth)):
            self.put(ST+off,val)
        self.word(VP+24,w);self.word(VP+26,h)
        self.word(VP+32,0x5000|(0x8000 if w>=640 else 0)|(4 if lace else 0))
        self.word(CM+2,max(32,1<<depth))
        self.word(VIEW+16,4 if lace else 0);self.word(GFX+158,4 if lace else 0)
        if lace:
            self.put(VIEW+8,SHCPR);self.put(SHCPR+4,SHF);self.word(SHCPR+8,4)
            self.put(GFX+54,SHF);self.put(DSP+24,SHF)
            self.put(SHF,0x01040000|self.high_sh|36);self.put(SHF+4,0xfffffffe)

    def os_call(self,uc,address,size,user):
        if address==EXEC-534 and SHF<=self.a(1)<SHF+16:
            self.ret(3);return
        if address==GFX-792:
            assert self.a(0)==VP and not self.forbid
            self.ret(self.mode_id);return
        if address==GFX-756:
            assert self.a(0)==0 and self.d(0)==64 and self.d(1)==0x80000000
            assert self.d(2)==self.mode_id
            p=self.a(1);self.put(p,0x80000000);self.word(p+16,int(self.unavailable))
            self.put(p+18,self.props if self.capable else 0)
            self.ret(48);return
        if address==INTUI-390 and self.lace and not self.fail_rethink and not self.copper_stuck and not self.sh_stuck:
            self.put(SHF,0x01040004|self.high_sh|(8*self.threshold))
        return super().os_call(uc,address,size,user)

def run(image):
    tok,parts,_=unpack_ap20(image)
    rows={r["name"]:r for r in walk_tokens(tok) if r["signature"]}
    # Reuse every former strict guard / rollback scenario against new route.
    with patch.object(old,"Playfield",VariablePlayfield):
        old.run(image,parts,rows)
    n=dict(modes=0,guards=0,rollback=0)
    geometries=((320,200,0x11000,False),(352,288,0x21000,False),
                (640,256,0x29000,False),(640,512,0x29004,True),
                (320,400,0x11004,True),(1280,256,0x29020,False))
    for layout,version in product(("runtime","direct"),(39,40,47)):
        def new(g=(352,288,0x21000,False),depth=4):
            w,h,mid,lace=g
            m=VariablePlayfield(image,parts,rows,layout,version)
            m.geometry(w,h,depth,mid,lace)
            return m
        for g,depth in product(geometries,range(1,9)):
            m=new(g,depth)
            for mode in (0,1,2,3,3):
                mark=len(m.events);prior=m.threshold;waits=m.waits
                assert m.pf(mode)==1 and m.threshold==mode+1,(g,depth,mode,m.events)
                assert m.get(LOF)==0x01040204+8*(mode+1)
                if m.lace:assert m.get(SHF)==0x01040404+8*(mode+1)
                assert m.events[mark:]==([] if prior==mode+1 else
                    [("set",mode+1),("make",),("rethink",)])
                assert m.waits-waits==(0 if prior==mode+1 else 2)
                n["modes"]+=1
        for addr,val in ((ST+12,0),(ST+16,32768),(ST+20,7),(ST+28,0),
                         (ST+28,9),(VP+20,0x65000),(GFX+50,LOF+4)):
            m=new();m.put(addr,val)
            assert m.pf(0)==0 and not m.events;n["guards"]+=1
        for mode_bits in (0x7000,0x5800,0x5480,0x5400,0x5002):
            m=new();m.word(VP+32,mode_bits)
            assert m.pf(0)==0 and not m.events;n["guards"]+=1
        for props in (0x40,0x80000,0x80048,0x80042,0x81040,0x80080040,0x80041):
            m=new();m.props=props
            assert m.pf(0)==0 and not m.events;n["guards"]+=1
        m=new();m.word(CM+2,31)
        assert m.pf(0)==0 and not m.events;n["guards"]+=1
        m=new();m.mode_id=0xffffffff
        assert m.pf(0)==0 and not m.events;n["guards"]+=1
        m=new();m.unavailable=True
        assert m.pf(0)==0 and not m.events;n["guards"]+=1
        for addr,val in ((VIEW+8,0),(SHCPR+4,0),(GFX+54,SHF+4),
                         (DSP+24,SHF+4),(SHF,0x01040414),(SHF,0x00010001),
                         (SHF+4,0x00010001)):
            m=new(geometries[3]);m.put(addr,val)
            assert m.pf(0)==0 and not m.events,(hex(addr),m.events);n["guards"]+=1
        m=new(geometries[3]);m.word(GFX+158,0)
        assert m.pf(0)==0 and not m.events;n["guards"]+=1
        m=new(geometries[3]);m.sh_stuck=True
        assert m.pf(0)==0 and m.threshold==4
        assert m.get(LOF)==0x01040224 and m.get(SHF)==0x01040424;n["rollback"]+=1
        m=new(geometries[3]);m.fail_rethink=2
        assert m.pf(0)==-211;n["rollback"]+=1
    print("G015_VARIABLE_PLAYFIELD_CPU_PASS",n,sum(n.values()),flush=True)

if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--vasm",type=Path,required=True)
    args=p.parse_args();parent=active();image,receipt=build(parent,args.vasm.resolve())
    with patch.object(generic,"UC_CPU_M68K_M68000",UC_CPU_M68K_M68020):
        run(image)
        from test_m19_g015_agpc_multiplane_cpu import run as agpc_run
        agpc_run(image)
    assert active()==parent
