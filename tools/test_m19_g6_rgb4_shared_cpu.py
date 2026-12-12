#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G6 private single-address-space experiment on exact alpha.20.

Reuse the source-built, fixed-pattern RGB4 guard, but stop copying Copper
lists between CPU emulators. Execute all six real Copper bodies and native
Sprite commands in ONE Unicorn MC68020. The On/Off adapter reads the actual
registry cell, and creates the private receipt from the live OS structures
only after successful On. OS memory blocks come from the same allocator.
The fixed PIN is still a TEST slot, not a production AMOS state allocation.
Copper entries here execute their exact native bodies, not new AP20 tokens.
No installable output, real Intuition merge, DMA or AMOS B/C/D claim.
"""
import argparse
import gc
import shutil
from hashlib import sha256
from pathlib import Path
from struct import pack, unpack_from
from tempfile import TemporaryDirectory
from unittest.mock import patch

from unicorn.m68k_const import (UC_M68K_REG_D0, UC_M68K_REG_D1,
                                UC_M68K_REG_A0, UC_M68K_REG_A1)
from audit_ap20 import inspect, parse, token_role_issues
from ap20_v2_island_dispatch import pc16_displacements
from compiler_relocation import unpack_ap20, repack_ap20
from m19_g6_copper_capacity_source import build, route, pairs, version_test_candidate
from m19_g6_bob_blit_end_source import link as fix_blit, PREFIX, CONTEXT_DELTA
from m19_p2d_bob_auto_update_emit import emit_bob_auto_update
from test_m19_g4_sprite_public_api_cpu import G4Public, model_info, GFX, VP
from test_m19_s3a2_public_pointer_gate_a import VIEW, LOF
from test_m19_s1p2i_gate_a import GROUP, INTUI
from test_m19_s1p1c_amos_bank_commit import EXEC
from test_m19_s1p1c_pipeline import SCREEN
import test_m19_g6_rgb4_sprite_cpu as old
import build_m19_g4_sprite_public_link as g
import build_m19_g5_bob_geometry_link as g5

SHA20 = "24905aa5b62a9468d91ec6f46a674c3b11b8253f820599361595ceaadc68a33d"
PIN = old.PIN
CODE_ADAPTERS = 0x400000  # private disjoint VM code mapping
SIZE = 6 * 1024
END = pack(">HHH", 1, 10000, 255)
SENTINEL = b"G6END\x5a\xa5\x00"

# The old fixture's mirrored G6_COUNT and fixed G6_VP are absent.
# G6_ROOT addresses the real native registry cell in this CPU model.
# Do NOT use it or G6_PIN as an AMOS production address.
ADAPTER = r"""
; AGA_NATIVE_MIN_CPU: MC68020
    movem.l d0-d1/a0-a2/a6,-(sp)
    movea.l G6_ROOT,a0
    move.l a0,d0
    beq.s g6_idle
    tst.l (a0)
    bne.w g6_busy
g6_idle:
    clr.l G6_PIN
    movem.l (sp)+,d0-d1/a0-a2/a6
    ifne G6_ON
    bsr.w g6_original
    cmpi.l #1,d3
    bne.w g6_return
    movem.l d0-d1/a0-a2/a6,-(sp)
    movea.l 456(a5),a0
    movea.l (a0),a1
    lea 44(a1),a1
    movea.l 8(a0),a6
    lea G6_PIN,a2
    move.l 20(a1),d0
    beq.s g6_no_pin
    move.l d0,4(a2)
    movea.l d0,a0
    move.l 4(a0),d0
    beq.s g6_no_pin
    move.l d0,8(a2)
    movea.l d0,a0
    move.l 12(a0),d0
    beq.s g6_no_pin
    move.l d0,12(a2)
    move.l a6,16(a2)
    move.l 34(a6),d0
    beq.s g6_no_pin
    move.l d0,20(a2)
    movea.l d0,a0
    move.l 4(a0),d0
    beq.s g6_no_pin
    move.l d0,24(a2)
    move.l 50(a6),d0
    beq.s g6_no_pin
    move.l d0,28(a2)
    ; Last store publishes the receipt. Before this VP is zero.
    move.l a1,(a2)
g6_no_pin:
    movem.l (sp)+,d0-d1/a0-a2/a6
g6_return:
    rts
    else
    bra.w g6_original
    endc
g6_busy:
    movem.l (sp)+,d0-d1/a0-a2/a6
    moveq #0,d3
    moveq #0,d2
    rts
g6_original:
"""


def make_adapters(vasm, work, info):
    result = {}
    for key in ("on", "off"):
        source = work / ("g6_shared_" + key + ".s")
        source.write_text(
            "G6_ROOT equ $%x\nG6_PIN equ $%x\nG6_ON equ %d\n" %
            (GROUP+info["root"],PIN,int(key=="on")) + ADAPTER)
        result[key] = g.assemble_bin(vasm, work, source, source.stem+".bin")
    assert sum(map(len, result.values())) <= 512
    return result


def candidate(vasm, ref, active, work):
    z = {}
    source_dir = work/"source"
    assemble = g.assemble_bin

    def capture(*args, **kwargs):
        image, report = g.build(*args, **kwargs)
        z.update(report=report, p11=image)
        return image, report

    def observe(v, folder, master, name, *args, **kwargs):
        if name == "g4_sprite.bin":
            shutil.copytree(folder, source_dir)
            z["master"] = master.name
        return assemble(v, folder, master, name, *args, **kwargs)

    with patch.object(g,"assemble_bin",observe), patch.object(g5,"build_p11",capture):
        z["image"] = build(vasm,ref)
    z["info"] = model_info(z["p11"],z["report"],vasm,ref)
    alpha19 = version_test_candidate(z["image"])
    tokens, groups, _ = unpack_ap20(alpha19)
    _, labels, _ = emit_bob_auto_update(CONTEXT_DELTA)
    geometry = dict(bob_sha256=sha256(groups[248]).hexdigest(),
                    symbols={name:PREFIX+offset for name,offset in labels.items()})
    assert fix_blit(alpha19,geometry)==active
    assert sha256(active).hexdigest()==SHA20
    # Reuse the earlier source relink only for the Sprite unit. The old
    # two-VM adapters are assembled for its size assertions, never run.
    native = Path(__file__).resolve().parents[1]/"src/native/m19_g6"
    old.adapters(source_dir,native/"G6_COPPER_ADAPTER_MC68020.s",vasm)
    private, info = old.link(z,source_dir,native/"G6_RGB4_SPRITE_MC68020.s",vasm)
    ptoken, pgroups, _ = unpack_ap20(private)
    tok, parts, title = unpack_ap20(active)
    assert ptoken==tok==tokens and len(parts)==257
    assert pgroups[202]!=parts[202]
    assert all(a==b for i,(a,b) in enumerate(zip(pgroups,groups)) if i!=202)
    revised = list(parts)
    revised[202] = pgroups[202]
    result = repack_ap20(active,tok,revised,title)
    assert unpack_ap20(result)==(tok,revised,title)
    assert pc16_displacements(revised)==pc16_displacements(parts)
    audit = inspect(parse(result))
    assert not audit["issues"] and not token_role_issues(audit["tokens"])
    wrappers = make_adapters(vasm,work,info)
    native_added = len(revised[202])-len(parts[202])+sum(map(len,wrappers.values()))
    assert 0<info["g6_delta"]<=1536 and native_added<=2048
    print("G6_SHARED_SOURCE",sha256(active).hexdigest(),"sprite bytes",info["g6_delta"],
          "adapter bytes",sum(map(len,wrappers.values())),"total native",native_added,
          "private Sprite image bytes",len(result),flush=True)
    return result,info,wrappers


class Shared(G4Public):
    def __init__(self,image,info,wrappers,placement,width,w,h,base_bplcon3):
        self.shared_ready=False
        self.SOURCE_SYMBOLS=info["source_symbols"]
        self.copper_blocks={}
        self.copper_events=[]
        self.copper_fail=None
        self.ucl=self.coplist=self.data=0
        self.merge=self.retired=None
        self.base_bplcon3=base_bplcon3
        self.origin=44
        super().__init__(image,info,"runtime" if placement=="runtime" else "compiled",
                         width,40,placement)
        self.screen_geometry(w,h,256)
        self.put32(VIEW+8,0)
        self.put16(VIEW+16,0)
        self.put16(GFX+158,0)
        self.put32(SCREEN+342,0)
        self.base_view=(self.get(VIEW+4),self.get(GFX+50),self.get(GFX+54))
        self.base_lof=self.read(LOF,16)
        self.uc.mem_write(PIN,bytes(32))
        self.uc.mem_map(CODE_ADAPTERS,0x10000)
        tokens,parts,_=unpack_ap20(image)
        self.copper_entries={}
        for i,(key,(_,body)) in enumerate(pairs().items()):
            group,pos=route(tokens,parts,key)
            assert group==info["core_group"]
            assert parts[group][pos:pos+len(body)]==body
            assert self.read(GROUP+pos,len(body))==body
            if key in wrappers:
                pc=CODE_ADAPTERS+i*1024
                raw=wrappers[key]+body
                assert len(raw)<1024
                self.uc.mem_write(pc,raw)
                self.copper_entries[key]=pc
            else:
                self.copper_entries[key]=GROUP+pos
        for library,offsets in ((EXEC,(198,210)),(GFX,(594,378,372,366,546)),
                                (INTUI,(378,390))):
            for offset in offsets:
                self.uc.mem_write(library-offset,b"\x4e\x75")
        self.uc.ctl_remove_cache(0,0x410000)
        self.shared_ready=True

    def allocate_copper(self,n,kind):
        p=self.allocate(n+len(SENTINEL))
        # Same allocator as Sprite records, not fixed addresses over CORE.
        assert p>=0x210000
        self.copper_blocks[p]=(n,kind)
        self.uc.mem_write(p+n,SENTINEL)
        return p

    def release_copper(self,p,kind):
        n,k=self.copper_blocks.pop(p)
        assert k==kind and self.read(p+n,len(SENTINEL))==SENTINEL
        assert self.allocations.pop(p)==n+len(SENTINEL)
        self.uc.mem_write(p,b"\xa5"*(n+len(SENTINEL)))

    def synthesize_merge(self):
        # Explicit Intuition model, not an actual OS fusion proof.
        # Derive the raster suffix from the LIVE source-produced CopIns,
        # not a copy from another emulator or hard-coded color values.
        assert self.get(VP+20)==self.ucl
        assert self.word(self.coplist+28)==9
        assert self.word(self.coplist+30)==1024
        assert self.get(self.coplist+16)==self.data+54
        bpl=self.base_bplcon3
        words=[0x2201fffe]
        for bank in range(8):
            for low in (0,512):
                words.append(0x01060000 | bank<<13 | low | bpl)
                words.extend(reg<<16 for reg in range(384,448,2))
        words.extend([0x010c0011,0x008e0081|self.origin<<8,0x01000210,
                      0x0104000c,0x01060000|bpl])
        words.extend(reg<<16 for reg in
                     [144,146,148,258,264,266,*range(224,256,2),484])
        words.append(0x01fc0003|self.word(GFX+446))
        for i in range(0,48,12):
            op,line,hpos,mop,reg,rgb=unpack_from(">6H",self.read(self.data+i,12))
            assert op==1 and hpos==0 and mop==0 and reg==384
            assert line<self.word(VP+26) and line+self.origin<=255 and rgb<=4095
            words.extend([((line+self.origin)<<24)|0x1fffe,reg<<16|rgb])
        assert self.read(self.data+48,6)==END
        words.append(0xfffffffe)
        assert len(words)==567
        stream=self.allocate_copper(580*4,"LOF")
        desc=self.allocate_copper(12,"CprList")
        self.uc.mem_write(stream,pack(">567I",*words)+pack(">13I",*([0x00880000]*13)))
        self.put32(desc+4,stream)
        self.put16(desc+8,580)
        assert self.merge is None
        self.merge=(desc,stream)
        self.put32(VIEW+4,desc)
        self.put32(GFX+50,stream)

    def retire_merge(self):
        self.put32(VIEW+4,self.base_view[0])
        self.put32(GFX+50,self.base_view[1])
        self.put32(GFX+54,self.base_view[2])
        assert self.retired is None
        self.retired,self.merge=self.merge,None

    def on_code(self,uc,address,size,user):
        if not getattr(self,"shared_ready",False):
            return super().on_code(uc,address,size,user)
        if CODE_ADAPTERS<=address<CODE_ADAPTERS+0x10000:
            return  # real MC68020 wrapper and original native body
        a0=uc.reg_read(UC_M68K_REG_A0)
        a1=uc.reg_read(UC_M68K_REG_A1)
        d0=uc.reg_read(UC_M68K_REG_D0)
        d1=uc.reg_read(UC_M68K_REG_D1)
        result=0
        name=None
        if address==EXEC-534:
            for p,(n,kind) in self.copper_blocks.items():
                if p<=a1<p+n:
                    self.volatile(uc,3 if kind=="LOF" else 1)
                    return
            return super().on_code(uc,address,size,user)
        if address==EXEC-198:
            name="alloc"
            assert (d0,d1)==(12,0x10001) and not self.ucl
            if self.copper_fail!=name:
                self.ucl=result=self.allocate_copper(12,"UCopList")
        elif address==GFX-594:
            name="init"
            assert a0==self.ucl and d0==1024 and not self.coplist
            if self.copper_fail!=name:
                self.coplist=self.allocate_copper(32,"CopList")
                self.data=self.allocate_copper(SIZE,"CopIns")
                self.put32(self.ucl+4,self.coplist)
                self.put32(self.ucl+8,self.coplist)
                self.put32(self.coplist+12,self.data)
                self.put32(self.coplist+16,self.data)
                self.put16(self.coplist+30,d0)
                result=self.coplist
        elif address in (GFX-378,GFX-372,GFX-366):
            name={GFX-378:"wait",GFX-372:"move",GFX-366:"bump"}[address]
            assert a1==self.ucl and self.data
            count=self.word(self.coplist+28)
            ptr=self.get(self.coplist+16)
            assert count<1024 and ptr==self.data+6*count
            if name=="bump":
                self.put16(self.coplist+28,count+1)
                self.put32(self.coplist+16,ptr+6)
            elif name=="wait":
                self.uc.mem_write(ptr,pack(">HHH",1,d0,d1))
            else:
                assert 0xdff180<=d0<=0xdff1be and d0%2==0 and d1<=4095
                self.uc.mem_write(ptr,pack(">HHH",0,d0-0xdff000,d1))
        elif address==INTUI-378:
            name="make"
            assert a0==SCREEN
            result=int(self.copper_fail==name)
        elif address==INTUI-390:
            name="rethink"
            result=int(self.copper_fail==name)
            if not result:
                if self.get(VP+20):
                    if self.merge is None:
                        self.synthesize_merge()
                elif self.merge:
                    self.retire_merge()
        elif address==GFX-270 and self.retired:
            self.copper_events.append("tof")
            self.release_copper(self.retired[1],"LOF")
            self.release_copper(self.retired[0],"CprList")
            self.retired=None
            return super().on_code(uc,address,size,user)
        elif address==GFX-546:
            name="release"
            assert a0==self.coplist and self.get(VP+20)==0
            assert self.merge is self.retired is None
            self.release_copper(self.data,"CopIns")
            self.release_copper(self.coplist,"CopList")
            self.data=self.coplist=0
        elif address==EXEC-210:
            name="free"
            assert a1==self.ucl and d0==12 and not self.coplist
            self.release_copper(self.ucl,"UCopList")
            self.ucl=0
        else:
            return super().on_code(uc,address,size,user)
        self.copper_events.append(name)
        self.volatile(uc,result)

    def copper_call(self,key,*args,want=1):
        before=len(self.copper_events)
        rc=self.invoke_any(self.copper_entries[key],args[-1] if args else 0,
                           args[:-1])
        assert rc==want,(key,args,rc,want,self.copper_events[before:])
        for p,(n,_) in self.copper_blocks.items():
            assert self.read(p+n,len(SENTINEL))==SENTINEL
        return self.copper_events[before:]

    def prepare_list(self):
        assert self.copper_call("clear")==["alloc","init","wait","bump"]
        assert self.get(PIN)==0 and self.get(VP+20)==self.ucl
        for line,rgb in old.BANDS:
            assert self.copper_call("wait",line,0)==["wait","bump","wait","bump"]
            assert self.copper_call("move",384,rgb)==["move","bump","wait","bump"]
        assert self.copper_call("end")==[]
        assert self.word(self.coplist+28)==9

    def receipt(self):
        assert self.merge
        expected=pack(">8I",VP,self.ucl,self.coplist,self.data,GFX,VIEW,*self.merge)
        assert self.read(PIN,32)==expected

    def detached(self):
        assert self.get(PIN)==0 and not self.get(VP+20) and not self.get(SCREEN+342)
        assert not self.copper_blocks and self.merge is self.retired is None
        assert (self.get(VIEW+4),self.get(GFX+50),self.get(GFX+54))==self.base_view
        assert self.read(LOF,16)==self.base_lof


def exercise(image,info,wrappers,placement,width,w,h,base_bplcon3,*,fixed):
    m=Shared(image,info,wrappers,placement,width,w,h,base_bplcon3)
    pointer=m.os_pointer()
    before_alloc=dict(m.allocations)
    # Live registry count is read by On/Off, without a mirrored slot.
    assert m.sprite5(n=17,image=1,layer=1)==1
    assert m.get(m.cell) and m.get(m.get(m.cell))==1
    assert m.copper_call("on",want=0)==[]
    assert m.copper_call("off",want=0)==[]
    assert not m.get(PIN)
    assert m.off(17)==1
    assert not m.get(m.cell)
    m.prepare_list()
    assert m.copper_call("on")==["make","rethink"]
    m.receipt()
    stable=m.read(PIN,32)
    result=m.sprite5(n=17,image=1,layer=1,x=30,y=60)
    if fixed:
        assert result==1,(result,m.native_trace[-8:],m.ext_events[-5:])
        m.published(2,1,30,60)
        assert m.get(m.get(m.cell))==1
        assert m.copper_call("on",want=0)==[]
        assert m.copper_call("off",want=0)==[]
        assert m.read(PIN,32)==stable
        assert m.sprite5(n=17,image=1,layer=1,x=35,y=65)==1
        m.published(2,1,35,65)
        assert m.sprite5(n=17,image=2,layer=1,x=40,y=70)==1
        m.published(2,2,40,70)
        assert m.sprite5(n=42,image=3,layer=2)!=1
        assert m.off(17)==1
    else:
        assert result!=1 and not m.ext
    assert m.copper_call("off")==["make","rethink","tof","release","free"]
    m.detached()
    m.empty_wide()
    assert m.os_pointer()==pointer
    assert m.allocations==before_alloc
    # A failed publication MUST NOT acquire a receipt even if the native
    # Copper code conservatively leaves the active bit set.
    for failure in ("make","rethink"):
        m.prepare_list()
        m.copper_fail=failure
        m.copper_call("on",want=0)
        assert not m.get(PIN)
        assert m.sprite5(n=17,image=1,layer=1)!=1 and not m.ext
        m.copper_fail=None
        m.copper_call("off")
        m.detached()
        m.empty_wide()
        assert m.allocations==before_alloc
    # Same VM, new actual allocations and a new receipt, no stale pointer.
    m.prepare_list()
    m.copper_call("on")
    m.receipt()
    assert m.read(PIN,32)!=stable
    m.copper_fail="rethink"
    m.copper_call("off",want=0)
    assert not m.get(PIN) and m.get(VP+20)==m.ucl
    assert m.sprite5(n=17,image=1,layer=1)!=1 and not m.ext
    m.copper_fail=None
    m.copper_call("off")
    m.detached()
    assert m.allocations==before_alloc and m.os_pointer()==pointer
    print("G6_SHARED_VM_PASS",placement,width,w,h,hex(base_bplcon3),
          "private guard",fixed,"no mirrored root; native receipt",flush=True)
    del m
    gc.collect()


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--vasm",type=Path,required=True)
    parser.add_argument("--reference-alpha14",type=Path,required=True)
    parser.add_argument("--candidate-alpha20",type=Path,required=True)
    args=parser.parse_args()
    active=args.candidate_alpha20.read_bytes()
    assert sha256(active).hexdigest()==SHA20
    with TemporaryDirectory(prefix="g6_shared_vm_") as folder:
        private,info,wrappers=candidate(args.vasm.resolve(),args.reference_alpha14.resolve(),
                                        active,Path(folder))
        # For unchanged alpha.20, use the unextended Sprite receipt.
        stock=dict(info)
        stock["sprite_unit_bytes"]-=info["g6_delta"]
        stock["mixed_site"]-=info["g6_delta"]
        for placement,width,w,h,bpl in (("runtime",16,320,256,0xc40),
                                       ("direct",32,352,288,0x840)):
            exercise(active,stock,wrappers,placement,width,w,h,bpl,fixed=False)
            exercise(private,info,wrappers,placement,width,w,h,bpl,fixed=True)
    print("G6_SHARED_CPU_PASS 4 cycles; private PIN still fixture-only; "
          "OS merge modeled, no real Swap/Close/End proof or installable Lib",flush=True)


if __name__=="__main__":
    main()
