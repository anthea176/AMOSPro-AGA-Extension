#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Native G6 relative-state and public-stub lifecycle CPU prototype.

Use existing qualified ActiveBobs and Shared OS models in one address
space. Only AmigaOS services and display merging are modeled. Execute
actual AP20 Open/DoubleBuffer, Swap, Copper, Sprite, public Close, native
End, and LIFE. No runtime-installed binary and no actual Amiga DMA.
"""
import argparse
import gc
from pathlib import Path
from struct import pack, unpack_from
from tempfile import TemporaryDirectory
from unittest.mock import patch

from audit_ap20 import walk_tokens
from compiler_relocation import unpack_ap20, RBSR
from test_m19_g4_sprite_bob_active_cpu import (
    ActiveBobs, GROUP, STATE, AMOS, EXEC, INTUI, SCREEN, GFX, STUBS,
    DB, SAFE, DISP, SB0, SB1, BM0, BM1,
)
from test_m19_s3a2_public_pointer_gate_a import VIEW, LOF, SHF, CPR1
from test_m19_s1p2i_gate_a import IDLE
from test_m19_g6_rgb4_shared_cpu import Shared, SENTINEL, pairs
import test_m19_g6_rgb4_shared_cpu as shared
from m19_g6_rgb4_relative_source import build, CORE, PIN_AT, PIN_BYTES, SHA20

PIN=GROUP+PIN_AT


class Relative(Shared,ActiveBobs):
    def __init__(self,image,info,placement,w,h,bpl):
        self.shared_ready=False
        self.in_copper=False
        self.copper_blocks={}
        self.copper_events=[]
        self.copper_fail=None
        self.ucl=self.coplist=self.data=0
        self.merge=self.retired=None
        self.base_bplcon3=bpl
        self.origin=44
        self.swap_words=0
        self.os_copper_closes=0
        self.closed_pin_witness=[]
        self.span_refused=set()
        self.span_refused_hits=[]
        # ActiveBobs uses actual source-authenticated Open and DB entries.
        ActiveBobs.__init__(self,image,info,placement,w,h,256)
        self.configure_display()
        assert self.read(PIN,PIN_BYTES)==bytes(PIN_BYTES)
        tokens,parts,_=unpack_ap20(image)
        self.copper_entries={}
        for i,key in enumerate(pairs()):
            row,=[r for r in walk_tokens(tokens)
                  if r["name"]=="aga copper "+key and r["signature"]]
            index=row["function"]
            stub=parts[index]
            group,offset=unpack_from(">HH",stub,2)
            assert stub[:2]==RBSR and group==CORE
            if placement=="runtime":
                pc=GROUP-sum(map(len,parts[index:group]))
                raw=pack(">Hh",0x6100,GROUP-pc-2)+stub[4:]
            else:
                pc=STUBS+0x1000+i*0x20
                raw=pack(">HIH",0x4eb9,GROUP,offset)+b"\x4e\x75"
            self.uc.mem_write(pc,raw)
            self.copper_entries[key]=pc
        for library,offsets in ((EXEC,(198,210)),(GFX,(594,378,372,366,546)),
                                (INTUI,(378,390))):
            for offset in offsets:
                self.uc.mem_write(library-offset,b"\x4e\x75")
        self.uc.ctl_remove_cache(0,0x400000)
        self.shared_ready=True

    def configure_display(self):
        # OS fixture only; never initialize or repair the native PIN.
        self.put32(VIEW+8,0)
        self.put16(VIEW+16,0)
        self.put16(GFX+158,0)
        self.put32(SCREEN+342,0)
        self.put32(SCREEN+64,0)
        self.put32(GFX+34,VIEW)
        self.put32(VIEW+4,CPR1)
        self.put32(GFX+50,LOF)
        self.put32(GFX+54,SHF)
        self.base_view=(CPR1,LOF,SHF)
        self.base_lof=self.read(LOF,16)

    def update_bitplane_words(self,page):
        assert self.merge
        stream=self.merge[1]
        used=558+self.word(self.coplist+28)
        before=self.read(stream,used*4)
        after=bytearray(before)
        found=set()
        for i in range(used):
            reg=unpack_from(">H",before,4*i)[0]
            if 0xe0<=reg<=0xfe and reg%2==0:
                plane=(reg-0xe0)//4
                pointer=self.pages[page][plane]
                word=(pointer>>16) if reg%4==0 else pointer&65535
                after[4*i+2:4*i+4]=pack(">H",word)
                found.add(reg)
        assert found==set(range(0xe0,0x100,2))
        # OS model derived from the native Safe/Disp Swap call and the
        # author's observation of 16 bitplane pointer words. No host
        # writes to PIN, Sprite registry, or any extension code.
        self.uc.mem_write(stream,bytes(after))
        self.swap_words+=len(found)

    def on_code(self,uc,address,size,user):
        if not getattr(self,"shared_ready",False):
            return ActiveBobs.on_code(self,uc,address,size,user)
        if address==EXEC-534 and self.a(1) in self.span_refused:
            self.span_refused_hits.append(self.a(1))
            self.volatile(uc,0)
            return
        if address==INTUI-66:
            if self.ucl:
                assert self.get(PIN)==0, "native close must invalidate before OS frees"
                self.closed_pin_witness.append(self.get(PIN))
            # The inherited OS Close/retirement assertions remain active.
            ActiveBobs.on_code(self,uc,address,size,user)
            if self.close_ok and self.ucl:
                # Intuition owns the attached list at successful Close.
                # This is deliberately separate from the public Off path.
                assert self.get(SCREEN+64)==self.ucl
                assert not self.pending_view
                for ptr,(_,kind) in list(self.copper_blocks.items()):
                    self.release_copper(ptr,kind)
                self.ucl=self.coplist=self.data=0
                self.merge=self.retired=None
                self.put32(SCREEN+64,0)
                self.put32(SCREEN+342,0)
                self.os_copper_closes+=1
            return
        if address==INTUI-780:
            page=0 if self.a(1)==SB0 else 1
            ActiveBobs.on_code(self,uc,address,size,user)
            if self.swap_accept and self.merge:
                self.update_bitplane_words(page)
            return
        if self.in_copper or address==EXEC-534:
            return Shared.on_code(self,uc,address,size,user)
        return ActiveBobs.on_code(self,uc,address,size,user)

    def copper_call(self,key,*args,want=1):
        before=len(self.copper_events)
        self.in_copper=True
        try:
            rc=self.native_call(self.copper_entries[key],
                                args[-1] if args else 0,args[:-1])
        finally:
            self.in_copper=False
        assert rc==want,(key,args,rc,want,self.copper_events[before:])
        for p,(n,_) in self.copper_blocks.items():
            assert self.read(p+n,len(SENTINEL))==SENTINEL
        return self.copper_events[before:]

    def reopen(self):
        # Real native Open/DB again, no AMOS Init and no host PIN reset.
        assert not self.get(STATE) and not self.db_live and not self.bob_allocations
        assert not self.get(PIN) and not self.copper_blocks
        assert self.queue=={SAFE:0,DISP:0}
        self.configure_display()
        self.buffer_calls=self.port_calls=0
        self.closed_buffers.clear()
        self.closed_ports.clear()
        assert self.bob_token("aga screen open",0x21000,
                              (256,self.screen_h,self.screen_w))==1
        assert self.bob_token("aga double buffer")==1
        assert self.get(STATE)==SCREEN and self.get(STATE+32)==DB


def exercise(image,info,placement,w,h,bpl,*,end):
    with patch.object(shared,"PIN",PIN):
        m=Relative(image,info,placement,w,h,bpl)
        pointer=m.os_pointer()
        base_alloc=dict(m.allocations)
        assert m.sprite(n=17,image=1,x=30,y=60)==1
        # Clear/On/Off must not disturb a live registry. Deny a linked root
        # without dereferencing an unborrowed count, even if count zero.
        assert m.get(m.cell)
        before=(dict(m.allocations),m.read(PIN,PIN_BYTES),m.os_pointer())
        assert m.copper_call("clear",want=0)==[]
        assert (dict(m.allocations),m.read(PIN,PIN_BYTES),m.os_pointer())==before
        assert not m.ucl and not m.get(SCREEN+64)
        assert m.copper_call("on",want=0)==[]
        assert m.copper_call("off",want=0)==[]
        assert m.off(17)==1
        m.prepare_list()
        assert m.copper_call("on")==["make","rethink"]
        m.receipt()
        first=m.read(PIN,PIN_BYTES)
        assert m.sprite(n=17,image=1,x=30,y=60)==1
        m.published(2,1,30,60)
        assert m.copper_call("clear",want=0)==[]
        assert m.copper_call("on",want=0)==[]
        assert m.copper_call("off",want=0)==[]
        assert m.read(PIN,PIN_BYTES)==first
        # Real AP20 Swap/DB, OS pointer-word updates, next Sprite call.
        for i in range(3):
            assert m.bob_token("aga swap")==1
            assert m.read(PIN,PIN_BYTES)==first
            assert m.sprite(n=17,image=1+i%2,x=31+i,y=61+i)==1
            m.published(2,1+i%2,31+i,61+i)
            assert m.os_pointer()==pointer
        assert m.swap_words==48
        # A second object is now allowed. A pair overlapping channel 2
        # must still fail, and releasing channel 4 must preserve its peer.
        peer=m.peer(2)
        assert m.sprite5(n=42,image=7,layer=1)!=1
        assert m.sprite5(n=42,image=3,layer=2)==1
        m.published(4,3,30,40)
        assert m.off(42)==1 and m.peer(2)==peer
        m.life_visits.clear()
        # Direct Close (not manual Off) with the attached list and
        # active Sprite. End is also called through its real callback.
        if end:
            m.native_call(m.callbacks()[0],preserve_all=True)
        else:
            m.bob_token("aga screen close")
        assert m.get(PIN)==0 and m.get(STATE)==0 and not m.db_live
        assert m.os_copper_closes==1 and m.closed_pin_witness==[0]
        assert not m.copper_blocks and not m.bob_allocations
        assert sorted(m.closed_buffers)==[SB0,SB1]
        assert sorted(m.closed_ports)==[SAFE,DISP]
        assert m.life_visits==[0,4]
        m.empty_wide()
        assert m.allocations==base_alloc and m.os_pointer()==pointer
        # Repeated close must not free a second time.
        m.bob_token("aga screen close")
        assert m.os_copper_closes==1 and m.get(PIN)==0
        if not end:
            m.reopen()
            m.prepare_list()
            m.copper_call("on")
            m.receipt()
            assert m.read(PIN,PIN_BYTES)!=first
            assert m.sprite(n=17,image=1,x=30,y=60)==1
            m.published(2,1,30,60)
            assert m.off(17)==1
            m.copper_call("off")
            m.detached()
            # No Copper: same native guard must still allow Sprite.
            assert m.sprite(n=17,image=1,x=30,y=60)==1
            assert m.off(17)==1
            m.bob_token("aga screen close")
            assert m.get(STATE)==0 and not m.get(PIN)
            assert m.allocations==base_alloc
        print("G6_RELATIVE_LIFECYCLE_PASS",placement,w,h,
              "End" if end else "Close/reopen", "swaps 3",
              "native PIN invalidation and OS-owned list cleanup",flush=True)
        del m
        gc.collect()


def refusals(image,info,placement,w,h,bpl):
    with patch.object(shared,"PIN",PIN):
        m=Relative(image,info,placement,w,h,bpl)
        base_alloc=dict(m.allocations)
        pointer=m.os_pointer()
        def rejected_sprite():
            assert m.sprite(n=17,image=1,x=30,y=60)!=1
            assert not m.ext and not m.get(m.cell)
            assert m.os_pointer()==pointer
        def publish():
            m.prepare_list()
            m.copper_call("on")
            m.receipt()
        def off():
            m.copper_call("off")
            m.detached()
            m.empty_wide()
            assert m.allocations==base_alloc
        for failure in ("make","rethink"):
            m.prepare_list()
            m.copper_fail=failure
            m.copper_call("on",want=0)
            assert not m.get(PIN)
            rejected_sprite()
            m.copper_fail=None
            off()
        publish()
        m.copper_fail="rethink"
        m.copper_call("off",want=0)
        assert not m.get(PIN) and m.ucl
        rejected_sprite()
        m.copper_fail=None
        off()
        # A detected external change is not cured by restoring the word.
        # Corrupt only the final COLOR31 write in the first palette bank.
        publish()
        stream=m.merge[1]
        address=stream+33*4
        original=m.get(address)
        assert original>>16==0x1be
        m.put32(address,original|0x1000)
        rejected_sprite()
        assert not m.get(PIN)
        m.put32(address,original)
        rejected_sprite()
        off()
        # Exercise the actual TypeOfMem failure at the last USED byte,
        # not a MaxCount-only claim. Revoke before walking the stream.
        publish()
        last=m.merge[1]+2267
        m.span_refused.add(last)
        rejected_sprite()
        assert last in m.span_refused_hits and not m.get(PIN)
        m.span_refused.clear()
        rejected_sprite()
        off()
        # Successful publication remains possible after explicit recovery.
        publish()
        assert m.sprite(n=17,image=1,x=30,y=60)==1
        m.published(2,1,30,60)
        assert m.off(17)==1
        off()
        # Real native Close, OS returns FALSE; Copper must not be freed.
        publish()
        blocks=dict(m.copper_blocks)
        m.close_ok=False
        m.bob_token("aga screen close")
        assert m.get(STATE)==SCREEN and not m.get(PIN)
        assert m.copper_blocks==blocks and m.os_copper_closes==0
        assert m.get(SCREEN+64)==m.ucl
        rejected_sprite()
        m.close_ok=True
        m.bob_token("aga screen close")
        assert not m.get(STATE) and not m.copper_blocks
        assert m.os_copper_closes==1 and not m.get(PIN)
        m.empty_wide()
        assert m.allocations==base_alloc
        print("G6_RELATIVE_REFUSALS_PASS",placement,
              "On make/rethink, Off rethink, palette drift, unreadable end, Close FALSE",
              "sticky revocation, explicit recovery",flush=True)
        del m
        gc.collect()



def external_drift(image,info,placement,w,h,bpl):
    """Observe genuine native Sprite calls after synthetic OS-side drift.

    Keep both old and replacement allocations live during the pointer
    test. The model never writes the native PIN and never calls On to
    repair it. Restoring the OS fields is NOT a fresh publication.
    The detached case represents an inconsistent intermediate snapshot,
    not proof that Intuition actually exposes that snapshot on hardware.
    """
    failures=[]
    with patch.object(shared,"PIN",PIN):
        for kind in ("relocated_merge","detached_user_list","active_palette"):
            m=Relative(image,info,placement,w,h,bpl)
            base_alloc=dict(m.allocations)
            pointer=m.os_pointer()
            m.prepare_list()
            m.copper_call("on")
            m.receipt()
            assert m.get(PIN)
            active=kind=="active_palette"
            if active:
                assert m.sprite(n=17,image=1,x=30,y=60)==1
                m.published(2,1,30,60)
            old_desc,old_stream=m.merge
            replacement=None
            if kind=="relocated_merge":
                # Preserve the old allocation and its contents. A new
                # descriptor/stream with identical words still has a
                # different publication identity.
                desc=m.allocate_copper(12,"CprList")
                stream=m.allocate_copper(580*4,"LOF")
                m.uc.mem_write(desc,m.read(old_desc,12))
                m.uc.mem_write(stream,m.read(old_stream,580*4))
                m.put32(desc+4,stream)
                m.put32(VIEW+4,desc)
                m.put32(GFX+50,stream)
                replacement=(desc,stream)
            elif kind=="detached_user_list":
                assert m.get(SCREEN+64)==m.ucl
                m.put32(SCREEN+64,0)
            else:
                address=old_stream+33*4
                original=m.get(address)
                assert original>>16==0x1be
                m.put32(address,original|0x1000)

            def probe(x,y):
                before=len(m.ext_events)
                rc=m.sprite(n=17,image=1,x=x,y=y)
                pin=m.get(PIN)
                assert m.os_pointer()==pointer
                if rc!=1 and not active and not first_accepted[0]:
                    assert not m.ext and not m.get(m.cell)
                return rc,pin,tuple(m.ext_events[before:])

            first_accepted=[False]
            repeated=None
            try:
                first=probe(35,65)
                first_accepted[0]=first[0]==1
                if kind=="detached_user_list":
                    # PIN must now be zero, but Screen.UserData still
                    # identifies an unresolved owned Copper list.
                    repeated=probe(35,66)
                    first_accepted[0]|=repeated[0]==1
            finally:
                # Restore only OS-owned fields, even when a native call
                # raises. Do not repair PIN or Sprite state from Python.
                if replacement:
                    m.put32(VIEW+4,old_desc)
                    m.put32(GFX+50,old_stream)
                    m.release_copper(replacement[1],"LOF")
                    m.release_copper(replacement[0],"CprList")
                elif kind=="detached_user_list":
                    m.put32(SCREEN+64,m.ucl)
                else:
                    m.put32(address,original)
            second=probe(36,66)
            # Record defects without aborting the remaining diagnostic
            # matrix. The caller makes them fatal to this qualification.
            gaps=[]
            if first[0]==1:
                gaps.append("accepted_drift")
            if first[1]:
                gaps.append("receipt_not_revoked")
            if second[0]==1:
                gaps.append("accepted_restored_identity")
            if second[1]:
                gaps.append("receipt_restored_without_on")
            if repeated is not None:
                if repeated[0]==1:
                    gaps.append("accepted_still_detached")
                if repeated[1]:
                    gaps.append("receipt_live_while_detached")
            for stage,call in (("first",first),("repeated",repeated),
                               ("restored",second)):
                if call is not None and call[0]!=1 and call[2]:
                    gaps.append("sprite_os_activity_on_refusal_"+stage)
            off_rc=None
            if m.ext:
                off_rc=m.off(17)
            print("G6_EXTERNAL_DRIFT",placement,kind,
                  "first",first,"repeated",repeated,"restored",second,
                  "off",off_rc,"gaps",gaps,flush=True)
            if kind=="detached_user_list" and not gaps:
                # The OS fields have been restored, but the native PIN
                # is still zero. Explicit Off must release the old
                # list; ordinary no-Copper Sprite works again. Then
                # publish a new list through Clear/Wait/Move/End/On.
                m.copper_call("off")
                m.detached()
                assert m.allocations==base_alloc
                assert m.sprite(n=17,image=1,x=30,y=60)==1
                m.published(2,1,30,60)
                assert m.off(17)==1
                m.prepare_list()
                m.copper_call("on")
                m.receipt()
                assert m.sprite(n=17,image=1,x=30,y=60)==1
                m.published(2,1,30,60)
                print("G6_DETACH_RECOVERY_PASS",placement,
                      "explicit Off, no-Copper Sprite, new On and Sprite",
                      flush=True)
            # Even a failed update must leave an explicit close route.
            # Do not fake retirement or zero the registry from Python.
            m.bob_token("aga screen close")
            assert not m.get(STATE) and not m.get(PIN)
            assert m.os_copper_closes==1 and not m.copper_blocks
            assert not m.bob_allocations and not m.ext
            m.empty_wide()
            assert m.allocations==base_alloc and m.os_pointer()==pointer
            failures.extend((placement,kind,gap) for gap in gaps)
            del m
            gc.collect()
    return failures



class Variable(Relative):
    """Independent progressive merge oracle. One LOF instruction per entry."""
    def synthesize_merge(self):
        count=self.word(self.coplist+28)
        assert self.get(SCREEN+64)==self.ucl and 2<=count<=1023
        assert self.word(self.coplist+30)==1024
        assert self.get(self.coplist+16)==self.data+6*count
        words=[0x2201fffe]
        for bank in range(8):
            for low in (0,512):
                words.append(0x01060000 | bank<<13 | low | self.base_bplcon3)
                words.extend(reg<<16 for reg in range(384,448,2))
        words.extend([0x010c0011,0x008e0081|self.origin<<8,0x01000210,
                      0x0104000c,0x01060000|self.base_bplcon3])
        words.extend(reg<<16 for reg in
                     [144,146,148,258,264,266,*range(224,256,2),484])
        words.append(0x01fc0003|self.word(GFX+446))
        assert len(words)==558
        for i in range(count-1):
            op,x,y=unpack_from(">3H",self.read(self.data+6*i,6))
            if op==1:
                assert x+self.origin<=255 and y%2==0 and y<=222
                words.append(((x+self.origin)<<24)|(y<<16)|0x1fffe)
            else:
                assert op==0 and x in range(384,448,2) and y<=4095
                words.append(x<<16|y)
        assert self.read(self.data+6*(count-1),6)==shared.END
        words.append(0xfffffffe)
        stream=self.allocate_copper(len(words)*4,"LOF")
        desc=self.allocate_copper(12,"CprList")
        self.uc.mem_write(stream,pack(f">{len(words)}I",*words))
        self.put32(desc+4,stream)
        self.put16(desc+8,len(words))
        assert self.merge is None
        self.merge=(desc,stream)
        self.put32(VIEW+4,desc)
        self.put32(GFX+50,stream)


def variable_lists(image,info,placement,w,h,bpl):
    from unicorn import UC_HOOK_CODE, UC_HOOK_MEM_READ
    from test_m19_g4_sprite_public_api_cpu import CODE
    # Exact edc9217, job 150737873424, same hook range and items.
    baseline={1:(22769,9330),2:(22913,9394),5:(23543,9674),8:(23975,9866),
              63:(31895,13386),64:(32039,13450),1021:(169847,74698),
              1022:(169991,74762)}
    mixed=[("wait",0,0),("move",384,0),("move",446,4095),
           ("wait",0,222),("wait",211,0)]
    def publish(items):
        m=Variable(image,info,placement,w,h,bpl)
        base=dict(m.allocations)
        m.copper_call("clear")
        for item in items:
            m.copper_call(*item)
        if len(items)==1022:
            m.copper_call("move",384,0,want=0)
        m.copper_call("end")
        m.copper_call("on")
        m.receipt()
        assert m.word(m.coplist+28)==len(items)+1
        return m,base

    def cleanup(m,base):
        m.copper_call("off")
        m.detached()
        m.empty_wide()
        assert m.allocations==base
        m.bob_token("aga screen close")
        assert not m.get(STATE)

    with patch.object(shared,"PIN",PIN):
        for n in (1,2,5,8,63,64,1021,1022):
            items=mixed[:n]+[("move",384+2*(i%32),i&4095) for i in range(5,n)]
            m,base=publish(items)
            hits=[0]
            def tick(uc,a,size,user):
                hits[0]+=1
            stop=CODE+info["mixed_site"]
            m.uc.hook_add(UC_HOOK_CODE,tick,begin=stop-info["g6_delta"],end=stop-1)
            reads=[]
            for addr,used in ((m.data,6*(n+1)),(m.merge[1],4*(559+n))):
                m.uc.hook_add(UC_HOOK_MEM_READ,lambda uc,t,a,s,v,u: reads.append(a),
                              begin=addr+used,end=addr+used+len(SENTINEL)-1)
            counts=[]
            for x in (30,31):
                hits[0]=0
                assert m.sprite(n=17,image=1,x=x,y=60)==1,(placement,n,x)
                m.published(2,1,x,60)
                assert hits[0]>0 and not reads,(hits,reads[:4])
                counts.append(hits[0])
                if x==30:
                    assert m.bob_token("aga swap")==1
            print("G6_VARIABLE_PASS",placement,n,"guard instructions show/move",counts,flush=True)
            assert all(0<now<old for now,old in zip(counts,baseline[n])),(
                placement,n,counts,baseline[n])
            assert m.off(17)==1
            cleanup(m,base)
            del m
            gc.collect()

        invalid=("last_move","last_wait","last_h","negative_v","count_zero","count_one","count_over","cursor","short_lof",
                     "source_end","lof_end","opcode","reg","rgb","order","odd_h",
                     "outside","wrap","merged","bplcon3","data_span","lof_span",
                     "reg_low","reg_high","reg_alias","palette_first","palette_pair",
                     "palette_last","palette_last_rgb")
        for kind in invalid:
            m,base=publish(mixed[:2] if kind=="last_move" else mixed)
            desc,stream=m.merge
            suffix=stream+558*4
            # Invalid values must fail even when both streams agree.
            changes={
                "last_move":[(m.data+10,4096),(suffix+6,4096)],
                "last_wait":[(suffix+18,0xfffc)],
                "last_h":[(m.data+28,224),(suffix+16,0xffe1)],
                "negative_v":[(m.data+26,0xffff),(suffix+16,0x2b01)],
                "count_zero":[(m.coplist+28,0)],"count_one":[(m.coplist+28,1)],
                "count_over":[(m.coplist+28,1024)],"cursor":[(m.coplist+18,0xffff)],
                "short_lof":[(desc+8,563)],"source_end":[(m.data+34,0)],
                "lof_end":[(suffix+22,0)],"opcode":[(m.data,2)],
                "reg_low":[(m.data+8,382),(suffix+4,382)],
                "reg_high":[(m.data+8,448),(suffix+4,448)],
                "reg_alias":[(m.data+8,0x8180),(suffix+4,0x8180)],
                "palette_first":[(stream+2*4,386)],
                # Two equal XOR errors must not cancel in the accumulator.
                "palette_pair":[(stream+2*4,386),(stream+3*4,384)],
                "palette_last":[(stream+528*4,444)],
                "palette_last_rgb":[(stream+528*4+2,0x8000)],
                "reg":[(m.data+8,385),(suffix+4,385)],
                "rgb":[(m.data+10,4096),(suffix+6,4096)],
                "order":[(m.data+22,0),(suffix+12,0x2c01)],
                "odd_h":[(m.data+22,221),(suffix+12,0x2cdd)],
                "outside":[(m.data+26,h)],"wrap":[(m.data+26,212),(suffix+16,1)],
                "merged":[(suffix+10,1)],"bplcon3":[(stream+533*4+2,bpl|512)],
            }
            saved=[]
            for addr,value in changes.get(kind,[]):
                saved.append((addr,m.word(addr)))
                m.put16(addr,value)
            if kind.endswith("_span"):
                m.span_refused.add(m.data+35 if kind=="data_span" else suffix+23)
            before=len(m.ext_events)
            for attempt in range(2):
                assert m.sprite(n=17,image=1,x=30,y=60)!=1,(placement,kind,attempt)
                assert not m.get(PIN) and not m.ext and len(m.ext_events)==before,kind
                if attempt==0:
                    assert m.span_refused.issubset(m.span_refused_hits)
                    m.span_refused.clear()
                    for addr,value in saved:
                        m.put16(addr,value)
            cleanup(m,base)
            del m
            gc.collect()
        print("G6_VARIABLE_REFUSALS_PASS",placement,len(invalid),flush=True)
        return len(invalid)


def intra_call_drift(image,info,placement,w,h,bpl):
    """Inject on the first LOF fetch of each scan during one public move.

    The word flipped is later in the stream. Record actual target moves
    separately from any hide/release events during failure cleanup.
    """
    from unicorn import UC_HOOK_MEM_READ
    with patch.object(shared,"PIN",PIN):
        for phase in range(1,5):
            m=Relative(image,info,placement,w,h,bpl)
            base=dict(m.allocations)
            pointer=m.os_pointer()
            m.prepare_list()
            m.copper_call("on")
            m.receipt()
            assert m.sprite(n=17,image=1,x=30,y=60)==1
            m.published(2,1,30,60)
            stream=m.merge[1]
            addr=stream+4*(558+3)+2
            original=m.word(addr)
            before=len(m.ext_events)
            scans=[]
            def inject(uc,access,a,size,value,user):
                scans.append(len(m.ext_events)-before)
                if len(scans)==phase:
                    m.put16(addr,original^1)
            hook=m.uc.hook_add(UC_HOOK_MEM_READ,inject,begin=stream,end=stream)
            try:
                rc=m.sprite(n=17,image=1,x=31,y=61)
                assert m.word(addr)==original^1
            finally:
                m.uc.hook_del(hook)
                m.put16(addr,original)
            events=m.ext_events[before:]
            moves=[e for e in events if e[0]=="move"]
            print("G6_INTRA_PROBE",placement,phase,"events at scans",scans,
                  "rc",rc,"PIN",m.get(PIN),"moves",moves,flush=True)
            assert len(scans)==phase and rc!=1 and not m.get(PIN)
            assert scans==[0,0,0,1][:phase]
            assert m.os_pointer()==pointer
            before=len(m.ext_events)
            retry=m.sprite(n=17,image=1,x=32,y=62)
            assert retry!=1 and not m.get(PIN) and len(m.ext_events)==before
            m.bob_token("aga screen close")
            assert not m.get(STATE) and not m.copper_blocks and not m.ext
            assert m.os_copper_closes==1 and m.closed_pin_witness==[0]
            m.empty_wide()
            assert m.allocations==base and m.os_pointer()==pointer
            print("G6_INTRA_PASS",placement,phase,"retry",retry,flush=True)
            del m
            gc.collect()


def inter_call_drift(m,objects,length,kind,placement):
    """Test a shared-validation proposal without enabling a native cache.

    Two different public Sprite moves, with no Swap, Copper call or
    WaitTOF between them. The modeled OS can change a word in place.
    Keep the real guard active as the independent refusal oracle.
    """
    desc,stream=m.merge
    def key():
        return (m.read(PIN,PIN_BYTES),m.read(SCREEN+64,4),m.get(SCREEN+342),
                m.read(m.ucl,12),m.read(m.coplist,32),m.read(desc,10),
                m.get(GFX+50),m.get(VIEW+4),m.swap_words,m.tofs,
                m.read(m.data+6*length,6),m.get(stream+4*(558+length)))
    # The first object was just re-published with image ident+1.
    ch,n,ident,_=objects[0]
    target,other,other_image,_=objects[-1]
    assert ch!=target and n!=other
    assert m.sprite(n=n,image=ident+1,x=73,y=93)==1
    m.published(ch,ident+1,73,93)
    m.receipt()
    witness=key()
    before=len(m.ext_events)
    peers={c:m.peer(c) for c in range(2,8)}
    pointer=m.os_pointer()
    # Modify only an interior word. Both ends of the streams, ownership,
    # capacities and all descriptor bytes in the proposed key stay equal.
    if kind=="palette":
        addr=stream+4*33+2
        mask=0x1000
    elif kind=="restore":
        addr=stream+4*533+2
        mask=0x0200
    elif kind=="source":
        addr=m.data+6*3+4
        mask=1
    else:
        assert kind=="merged" and length==8
        addr=stream+4*(558+3)+2
        mask=1
    original=m.word(addr)
    m.put16(addr,original^mask)
    try:
        assert m.word(addr)!=original and witness==key()
        first=m.sprite(n=other,image=other_image,x=74,y=96)
        assert first!=1 and not m.get(PIN)
    finally:
        m.put16(addr,original)
    restored=m.sprite(n=other,image=other_image,x=74,y=96)
    assert restored!=1 and not m.get(PIN)
    assert len(m.ext_events)==before and pointer==m.os_pointer()
    assert all(m.peer(c)==v for c,v in peers.items())
    print("G6_INTERCALL_PASS",placement,kind,length,ch,target,
          "same key, refused then restored",first,restored,flush=True)


def multi_sprites(image,info,placement,w,h,bpl):
    """Saturate channels 2..7 via public Sprite, never claim pointer channels."""
    from itertools import product
    from unicorn import UC_HOOK_CODE, UC_HOOK_MEM_READ
    from test_m19_g4_sprite_public_api_cpu import CODE

    layouts=[(k,8) for k in product((2,4),repeat=3)]+[((2,2,2),1022)]
    drift={(2,2,2):"palette",(2,4,2):"restore",(4,4,4):"source",(4,2,4):"merged"}
    with patch.object(shared,"PIN",PIN):
        # Run the original 9 lifecycles intact before separate injections.
        cases=[(k,n,None) for k,n in layouts]+[(k,8,v) for k,v in drift.items()]
        for kinds,length,injection in cases:
            m=Variable(image,info,placement,w,h,bpl)
            base=dict(m.allocations)
            pointer=m.os_pointer()
            if length==8:
                m.prepare_list()
            else:
                prepare_long_list(m,length)
            m.copper_call("on")
            m.receipt()
            pin=m.read(PIN,PIN_BYTES)
            hits=[0]
            def tick(uc,a,size,user):
                hits[0]+=1
            stop=CODE+info["mixed_site"]
            m.uc.hook_add(UC_HOOK_CODE,tick,begin=stop-info["g6_delta"],end=stop-1)
            objects=[]
            for pair,depth in enumerate(kinds,1):
                for part in range(2 if depth==2 else 1):
                    ch=2*pair+part
                    ident=2*pair-1 if depth==2 else 7
                    objects.append((ch,15+ch,ident,depth))
            print("G6_MULTI_BEGIN",placement,kinds,length,flush=True)
            for ch,n,ident,depth in objects:
                rc=m.sprite(n=n,image=ident,x=60+ch,y=80+ch)
                assert rc==1,(placement,kinds,ch,rc)
                assert m.channel(n)==ch
                m.published(ch,ident,60+ch,80+ch)
                assert m.os_pointer()==pointer and m.read(PIN,PIN_BYTES)==pin
            assert m.get(m.root())==len(objects) and m.read(GFX+166,1)==b'\xfd'
            # The seventh simple sprite is conditional outside G6. Even a
            # matching palette must not grant channel 1 with UCopIns live.
            before=len(m.ext_events)
            assert m.sprite(n=64,image=11,x=50,y=64)!=1
            assert len(m.ext_events)==before and m.get(m.root())==len(objects)
            for op in ("clear","on","off"):
                assert m.copper_call(op,want=0)==[]
            assert m.read(PIN,PIN_BYTES)==pin and m.os_pointer()==pointer
            assert m.bob_token("aga swap")==1 and m.swap_words==16
            # Observe live reads, without adding any native instruction.
            # Use two individual addresses so tracing stays independent
            # of the total length and does not count unrelated data.
            probes=[0,0]
            def sample(uc,access,addr,size,value,index):
                probes[index]+=1
            hooks=[m.uc.hook_add(UC_HOOK_MEM_READ,sample,user_data=i,
                                  begin=addr,end=addr)
                   for i,addr in enumerate((m.merge[1]+8,m.merge[1]+4*(558+length)))]
            counts=[]
            scans=[]
            for ch,n,ident,depth in objects:
                others={c:m.peer(c) for c in range(2,8)
                        if c!=ch and not (depth==4 and c==ch+1)}
                hits[0]=0
                probes[:]=[0,0]
                assert m.sprite(n=n,image=ident,x=64+ch,y=84+ch)==1
                scans.append(tuple(probes))
                counts.append(hits[0])
                m.published(ch,ident,64+ch,84+ch)
                assert all(m.peer(c)==v for c,v in others.items())
                assert m.os_pointer()==pointer and m.read(PIN,PIN_BYTES)==pin
            for hook in hooks:
                m.uc.hook_del(hook)
            print("G6_SCAN_PROFILE",placement,kinds,length,scans,flush=True)
            assert all((palette,end)==(2,4) for palette,end in scans),scans
            # Same sequences and measured code region as job 150769875352.
            assert max(counts)<{8:5794,1022:42094}[length],counts
            assert min(counts)>0
            print("G6_MULTI_MOVE",placement,kinds,length,counts,sum(counts),flush=True)
            ch,n,ident,depth=objects[0]
            peers={c:m.peer(c) for c in range(4,8)}
            assert m.off(n)==1
            assert m.copper_call("off",want=0)==[]
            assert m.sprite(n=n,image=ident+1,x=72,y=92)==1
            m.published(ch,ident+1,72,92)
            assert all(m.peer(c)==v for c,v in peers.items())
            assert m.get(m.root())==len(objects) and m.read(PIN,PIN_BYTES)==pin
            if length==1022:
                # The last MOVE must be checked with all six slots live.
                addr=m.merge[1]+4*(558+length-1)
                word=m.get(addr)
                assert word>>16==0x180
                before=len(m.ext_events)
                peers={c:m.peer(c) for c in range(2,8)}
                for value in (word^1,word):
                    m.put32(addr,value)
                    assert m.sprite(n=objects[-1][1],image=5,x=74,y=96)!=1
                    assert not m.get(PIN) and len(m.ext_events)==before
                    assert all(m.peer(c)==v for c,v in peers.items())
                assert m.copper_call("off",want=0)==[]
            elif injection:
                inter_call_drift(m,objects,length,injection,placement)
            m.life_visits.clear()
            if placement=="direct":
                m.native_call(m.callbacks()[0],preserve_all=True)
            else:
                m.bob_token("aga screen close")
            assert m.life_visits==[0,4]*len(objects)
            assert not m.get(STATE) and not m.get(PIN) and not m.db_live
            assert m.os_copper_closes==1 and m.closed_pin_witness==[0]
            assert not m.copper_blocks and not m.bob_allocations and not m.ext
            m.empty_wide()
            assert m.allocations==base and m.os_pointer()==pointer
            print("G6_MULTI_PASS",placement,kinds,length,len(objects),flush=True)
            del m
            gc.collect()
    return len(cases)


def prepare_long_list(m,length):
    m.copper_call("clear")
    m.copper_call("wait",20,0)
    for i in range(length-1):
        m.copper_call("move",384,i&4095)
    m.copper_call("end")
    assert m.word(m.coplist+28)==length+1


def regressions(image,info):
    # Reuse the unchanged tests, not a new reduced interpretation of them.
    from test_m19_g4_sprite_public_api_cpu import transactions
    from test_m19_g4_sprite_commands_cpu import run as commands
    from test_m19_g4_sprite_lifecycle_cpu import run as lifecycle
    from test_m19_g4_sprite_bob_active_cpu import run as active_bobs
    from test_m19_g4_sprite_bob_cpu import run as mixed
    counts=(transactions(image,info),commands(image,info),lifecycle(image,info),
            active_bobs(image,info),mixed(image,info))
    assert counts==(25,6,18,2,2),counts
    print("G6_RELATIVE_NO_COPPER_REGRESSION_PASS",sum(counts),counts,flush=True)


def copper_bob_cycle(image,info,placement,w,h,bpl):
    """Run the complete G4 two-page Bob/Sprite oracle under live G6 Copper."""
    import test_m19_g4_sprite_bob_active_cpu as bob

    m=Variable(image,info,placement,w,h,bpl)
    pointer=m.os_pointer()
    m.prepare_list()
    m.copper_call("on")
    m.receipt()
    pin=m.read(PIN,PIN_BYTES)
    program=m.read(m.data,9*6)
    suffix=m.read(m.merge[1]+558*4,9*4)
    swaps=[]

    # Reuse G4's unmodified capture, mask, collision, Safe refusal,
    # pixel restoration and double-close checks. Only supply its VM.
    def machine(binary,layout,mode,width,height,colors):
        assert binary is image and layout is info
        assert (mode,width,height,colors)==(placement,w,h,256)
        return m

    swap_update=m.update_bitplane_words
    def watch_swap(page):
        swap_update(page)
        m.receipt()
        assert m.read(PIN,PIN_BYTES)==pin
        assert m.read(m.data,9*6)==program
        assert m.read(m.merge[1]+558*4,9*4)==suffix
        assert m.os_pointer()==pointer
        swaps.append(page)

    end=placement=="direct"
    print("G6_COPPER_BOB_BEGIN",placement,w,h,flush=True)
    with patch.object(bob,"ActiveBobs",machine), \
         patch.object(m,"update_bitplane_words",watch_swap):
        assert bob.cycle(image,info,placement,w,h,256,end=end)==1
    assert swaps==[1,0] and m.swap_words==32,swaps
    assert not m.get(PIN) and not m.copper_blocks and not m.ucl
    assert m.os_copper_closes==1 and m.closed_pin_witness==[0]
    assert m.os_pointer()==pointer and not m.ext and not m.bob_allocations
    print("G6_COPPER_BOB_PASS",placement,w,h,"End" if end else "Close",
          "2 Sprites, masked Bob, collisions, Safe refusal, swaps",swaps,
          "Copper suffix unchanged, one retirement",flush=True)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--vasm",required=True,type=Path)
    parser.add_argument("--reference-alpha14",required=True,type=Path)
    parser.add_argument("--candidate-alpha20",required=True,type=Path)
    args=parser.parse_args()
    active=args.candidate_alpha20.read_bytes()
    with TemporaryDirectory(prefix="g6_relative_") as folder:
        image,info,_=build(args.vasm.resolve(),args.reference_alpha14.resolve(),
                           active,Path(folder))
        gaps=[]
        refused=multi=0
        for placement,w,h,bpl in (("runtime",320,256,0xc40),
                                  ("direct",352,288,0x840)):
            with patch.object(shared,"PIN",PIN):
                copper_bob_cycle(image,info,placement,w,h,bpl)
            gc.collect()
            intra_call_drift(image,info,placement,w,h,bpl)
            multi+=multi_sprites(image,info,placement,w,h,bpl)
            for end in (False,True):
                exercise(image,info,placement,w,h,bpl,end=end)
            refusals(image,info,placement,w,h,bpl)
            refused+=variable_lists(image,info,placement,w,h,bpl)
            gaps.extend(external_drift(image,info,placement,w,h,bpl))
        regressions(image,info)
        assert not gaps, ("G6_EXTERNAL_DRIFT_UNRESOLVED",gaps)
    print(f"G6_RELATIVE_CPU_PASS 2 Copper+Bob cycles, 8 intra-call probes, {multi} multi-Sprite cycles, 4 lifecycle cycles, 2 refusal matrices, "
          f"6 external drift cases, 53 historical regression cases; 16 variable lists, {refused} variable refusals, private progressive "
          "guard, OS merge modeled, B/C/D NOT RUN, no installable output",flush=True)


if __name__=="__main__":
    main()
