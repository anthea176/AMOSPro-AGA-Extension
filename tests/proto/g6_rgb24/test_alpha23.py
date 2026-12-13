# AGA_NATIVE_MIN_CPU: MC68020
"""One native AP20 image per run. Mock OS services, never real DMA."""
from pathlib import Path
from struct import pack, unpack_from, iter_unpack
from tempfile import TemporaryDirectory
from unittest.mock import patch
import sys

from alpha23 import build, ENTRY, UNIT
from compiler_relocation import unpack_ap20, RBSR
from rgb24 import Context, moves, verify_merge
import test_m19_g6_alpha21_integrated_cpu as old
import test_m19_g6_rgb4_shared_cpu as shared
from test_m19_g6_rgb4_relative_cpu import Variable, PIN, VIEW, GFX, SCREEN, LOF, CPR1, STATE

BANDS = [(20,0,0x123456),(80,0,0x1f3e5d),(140,32,0xabcdef),(200,255,0xfff)]


class RGB(old.Integrated):
    def __init__(self,image,info,placement,geometry=(320,256)):
        # Only replace the geometry selected by the inherited OS fixture.
        init = Variable.__init__
        def resized(machine,img,meta,where,w,h,bpl):
            init(machine,img,meta,where,*geometry,bpl)
        with patch.object(Variable,"__init__",resized):
            super().__init__(image,info,"baseline",placement)
        assert (self.screen_w,self.screen_h)==geometry
        self.bands = BANDS
        self.raw = placement == "direct"
        self.origin = 38 if self.raw else 44
        self.base_bplcon3 = 0xc00 if self.raw else 0xc40
        self.fault = None
        self.put32(VIEW,SCREEN+44)
        self.reset_display()
        parts = unpack_ap20(image)[1]
        stub = parts[ENTRY]
        assert stub[:2] == RBSR and unpack_from(">HH",stub,2) == (UNIT,0)
        base = 0x408000 if self.raw else 0x401000
        if self.raw:
            pc = 0x404000
            call = pack(">HI",0x4eb9,base)+stub[4:]
        else:
            pc = base-len(stub)
            call = pack(">Hh",0x6100,base-pc-2)+stub[4:]
        self.uc.mem_write(pc,call)
        self.uc.mem_write(base,parts[UNIT])
        self.uc.ctl_remove_cache(0x400000,0x410000)
        self.copper_entries["rgb"] = pc

    def reset_display(self):
        # A compact, pre-On OS fixture with independently observed register state.
        pre = [0x2201fffe,0x010c0011,0x008e0081 | self.origin<<8,0x01060000 |
               self.base_bplcon3,0x01fc0003,0xfffffffe]
        self.uc.mem_write(LOF,pack(">6I",*pre))
        self.put16(CPR1+8,len(pre))
        self.base_lof = self.read(LOF,16)

    def on_code(self,uc,address,size,user):
        if getattr(self,"in_copper",False) and address == GFX-372:
            r,v = self.d(0)-0xdff000,self.d(1)
            assert self.a(1)==self.ucl
            assert r==0x106 or (r in range(384,448,2) and v<=4095)
            cl = self.coplist
            ptr = self.get(cl+16)
            assert ptr==self.data+6*self.word(cl+28)
            self.uc.mem_write(ptr,pack(">3H",0,r | (0xf000 if self.raw else 0),v))
            self.copper_events.append("move")
            self.volatile(uc,0)
            return
        return super().on_code(uc,address,size,user)

    def synthesize_merge(self):
        # Read native CopIns. The model supplies the OS prefix, updates
        # plane pointers on Swap and optionally perturbs the merged list.
        n = self.word(self.coplist+28)
        assert self.get(self.coplist+16)==self.data+n*6
        words = [0x2201fffe]
        for bank in range(8):
            for low in (0,512):
                words.append(0x01060000 | bank<<13 | low | self.base_bplcon3)
                words.extend(reg<<16 for reg in range(384,448,2))
        words.extend([0x010c0011,0x008e0081 | self.origin<<8,0x01000210,
                      0x0104000c,0x01060000 | self.base_bplcon3])
        words.extend(r<<16 for r in [144,146,148,258,264,266,*range(224,256,2),484])
        words.append(0x01fc0003 | self.word(GFX+446))
        assert len(words)==558
        bridge = None
        for op,x,y in iter_unpack(">3H",self.read(self.data,6*(n-1))):
            assert op in (0,1)
            if op:
                row = x+self.origin
                if row > 255 and bridge is None:
                    bridge = len(words)
                    words.append(0xffdffffe)
                words.append((row%256)<<24 | 0x1fffe)
            else:
                words.append((x & 4095)<<16 | y)
        assert self.read(self.data+6*(n-1),6)==shared.END
        words.append(0xfffffffe)
        if bridge is not None:
            if self.fault=="missing":
                del words[bridge]
            elif self.fault=="double":
                words.insert(bridge,0xffdffffe)
            elif self.fault=="early":
                words.insert(bridge-6,words.pop(bridge))
            elif self.fault=="mask":
                words[bridge] ^= 2
            elif self.fault=="wrong_row":
                words[bridge+1] ^= 1<<24
        if self.fault=="interleave":
            words.insert(561,0x01060000 | self.base_bplcon3)
        if self.fault=="restore":
            words[563] ^= 1
        if self.fault=="bank":
            words[529] ^= 1
        if self.fault=="context":
            words[533] ^= 1
        if self.raw:
            self.put32(self.coplist+16,self.data+6*(n-1))
        stream = self.allocate_copper(len(words)*4,"LOF")
        desc = self.allocate_copper(12,"CprList")
        self.uc.mem_write(stream,pack(f">{len(words)}I",*words))
        self.put32(desc+4,stream)
        self.put16(desc+8,len(words)-int(self.fault=="short"))
        self.merge = desc,stream
        self.put32(VIEW+4,desc)
        self.put32(GFX+50,stream)

    def prepare_rgb(self):
        self.copper_call("clear")
        for y,pen,value in self.bands:
            self.copper_call("wait",y,0)
            if y == 20:
                for addr in (self.ucl+11,self.coplist+31,self.data+41,LOF+23):
                    self.span_refused.add(addr)
                    self.reject(pen,value)
                    assert self.span_refused_hits[-1] == addr
                    self.span_refused.clear()
            self.reject(21,value)
            self.reject(256,value)
            self.reject(pen,0x1000000)
            events = self.copper_call("rgb",pen,value)
            assert events==["move","bump"]*5+["wait","bump"]
            expected = moves(Context(self.base_bplcon3,17),pen,value)
            tail = self.get(self.coplist+16)-36
            assert self.read(tail,30)==b"".join(pack(">3H",0,r | (0xf000 if self.raw else 0),v)
                                                     for r,v in expected)
            self.reject(pen,value)
        self.copper_call("end")
        self.reject(0,0)
        assert self.word(self.coplist+28)==6*len(self.bands)+1

    def reject(self,pen,value):
        def snapshot():
            return self.read(self.coplist,32),self.read(self.data,6144)
        before = snapshot()
        assert self.copper_call("rgb",pen,value,want=0)==[]
        assert before == snapshot()

    def check_merge(self):
        desc,stream = self.merge
        raw = self.read(stream,4*self.word(desc+8))
        extra = 0
        for i,(y,pen,value) in enumerate(self.bands):
            line = y+self.origin
            if line>=256 and not extra:
                assert self.get(stream+4*(558+6*i))==0xffdffffe
                extra = 1
            verify_merge(raw,558+6*i+extra,((line & 255)<<24)|0x1fffe,
                         Context(self.base_bplcon3,17),pen,value)
        assert len(raw)==4*(559+6*len(self.bands)+extra)
        self.mirror_verified()


def exercise(image,info,placement):
    with patch.object(shared,"PIN",PIN):
        m = RGB(image,info,placement)
        base = dict(m.allocations)
        pointer = m.os_pointer()
        # Count 8 could describe one RGB24 band followed by a WAIT.
        # Reject the same shape made from three ordinary RGB4 pairs.
        m.copper_call("clear")
        for y in (5,10,15):
            m.copper_call("wait",y,0)
            m.copper_call("move",384,0x123)
        m.copper_call("wait",20,0)
        assert m.word(m.coplist+28)==8
        m.reject(0,0x123456)
        m.copper_call("move",384,0x456)
        m.copper_call("end")
        m.copper_call("on")
        m.copper_call("off")
        m.detached()
        m.cleared()
        for fault in (None,"interleave","restore","bank","context","alloc","drift"):
            print("G6_ALPHA23_CASE",placement,fault,flush=True)
            m.fault = fault
            m.mirror_fail = fault=="alloc"
            m.prepare_rgb()
            if fault in ("interleave","restore","bank","context","alloc"):
                m.copper_call("on",want=0)
            else:
                m.copper_call("on")
                m.check_merge()
                m.reject(0,0)
                if fault=="drift":
                    addr = m.merge[1]+4*562
                    value = m.get(addr)
                    before = len(m.ext_events)
                    m.put32(addr,value^1)
                    assert m.sprite(n=17,image=1,x=96,y=80)==-115
                    m.put32(addr,value)
                    assert m.sprite(n=17,image=1,x=96,y=80)!=1
                    assert not m.get(PIN) and len(m.ext_events)==before
                else:
                    assert m.sprite(n=17,image=1,x=96,y=80)==1
                    m.published(2,1,96,80)
                    m.copper_call("off",want=0)
                    assert m.bob_token("aga swap")==1
                    m.check_merge()
                    assert m.sprite(n=17,image=1,x=104,y=84)==1
                    m.published(2,1,104,84)
                    assert m.off(17)==1
                m.copper_call("off")
            m.detached()
            m.cleared()
            assert m.allocations==base and m.os_pointer()==pointer
        m.bob_token("aga screen close")
        assert not m.get(STATE) and not m.ext and not m.copper_blocks
        m.empty_wide()
        print("G6_ALPHA23_RGB24_PASS",placement,flush=True)


def boundary(image,info,placement,geometry):
    with patch.object(shared,"PIN",PIN):
        m = RGB(image,info,placement,geometry)
        base = dict(m.allocations)
        pointer = m.os_pointer()
        first = 256-m.origin
        rows = [first-2,first-1,first,first+1,255]
        if m.screen_h>256:
            rows.extend([256,266])
        for fault in (None,"missing","double","early","mask","wrong_row","short","first","drift"):
            print("G6_ALPHA23_WRAP",placement,geometry,fault,flush=True)
            selected = rows[2:] if fault=="first" else rows
            m.bands = [(y,32,0x123400+y) for y in selected]
            m.fault = fault
            m.prepare_rgb()
            ok = fault in (None,"first","drift")
            m.copper_call("on",want=int(ok))
            if ok:
                m.check_merge()
                if fault=="drift":
                    addr = m.merge[1]+4*(558+12)
                    assert m.get(addr)==0xffdffffe
                    m.put32(addr,0xffddfffe)
                    before = len(m.ext_events)
                    assert m.sprite(n=17,image=1,x=96,y=80)==-115
                    m.put32(addr,0xffdffffe)
                    assert not m.get(PIN) and len(m.ext_events)==before
                elif fault is None:
                    assert m.sprite(n=17,image=1,x=96,y=80)==1
                    assert m.bob_token("aga swap")==1
                    m.check_merge()
                    assert m.sprite(n=17,image=1,x=104,y=84)==1
                    assert m.off(17)==1
                m.copper_call("off")
            m.detached()
            m.cleared()
            assert m.allocations==base and m.os_pointer()==pointer
        m.bob_token("aga screen close")
        assert not m.get(STATE) and not m.ext and not m.copper_blocks
        m.empty_wide()
        print("G6_ALPHA23_WRAP_PASS",placement,geometry,rows,flush=True)


def main():
    vasm,ref,twenty,active,prior,trace = map(Path,sys.argv[1:])
    with TemporaryDirectory() as work:
        image,info = build(vasm.resolve(),ref.resolve(),twenty.read_bytes(),
                           active.read_bytes(),Path(work))
        old.phase_replay(prior.read_bytes(),image,old.read_trace(trace.read_bytes()))
        for placement in ("runtime","direct"):
            for geometry in ((320,256),(352,288)):
                boundary(image,info,placement,geometry)
            exercise(image,info,placement)
            old.trace_lifecycle(image,info,old.read_trace(trace.read_bytes()),placement)
            for kind in ("baseline","repeat_bplcon3","repeat_user_wait","interleave_user_move"):
                old.full_lifecycle(image,info,kind,placement)
            old.valid_drift(image,info,placement)
            old.allocation_failure(image,info,placement)
            old.close_abort(image,info,placement)
    print("G6_ALPHA23_DONE 36 wrap + 14 RGB24 + 2 mixed refusals + 16 RGB4 scenarios, modeled OS, no B/C/D")


if __name__ == "__main__":
    main()
