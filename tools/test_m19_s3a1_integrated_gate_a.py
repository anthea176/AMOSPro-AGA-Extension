#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Exact candidate execution. CPU placement and OS models, not AMOS B/C."""
import argparse,os,json,unittest,gc
from time import monotonic
from pathlib import Path
from struct import pack,unpack_from
from itertools import product
from unicorn.m68k_const import *
from build_m19_s3a1_in_memory import build_s3a1,CORE,LIFE,protected
from compiler_relocation import unpack_ap20,RBSR
from compiler_bridge_v2_probe import DISPATCH_V2
from m19_s2k_gate_identity import protected_identity
from test_m19_s1p2i_gate_a import GROUP,STATE,CI
from test_m19_s1p1c_amos_bank_commit import CODE
import test_m19_s2d_public_display_gate_a as display
from test_m19_s2k_mixed_gate_a import Mixed,bob_bridge_cases
from test_m19_s2k_sprite_gate_a import sprite_view
from m19_s2k_collision import collision
from m19_s2j_geometry import SCREEN,geometry,plane as raster
from test_m19_s2d_ext_prepare_cpu import plane
from test_m19_s2f_public_gate_a import agapic_cases,regress

CHANNELS=range(2,8)
GFX,VP,NEUTRAL,FAST_TABLE=display.GFX,display.VP,display.NEUTRAL,display.FAST_TABLE
FAR=0x42000000
OFFSETS=(4,8,52,56,72,76)
EXACT_SHA='53307d958554be08d8cb399291d02aeade542d45873bf028234701b9a9253ecf'
CPU_PLACEMENTS=('runtime','direct','relay')
WIDTHS=(16,32,64)
OS_VERSIONS=(39,40)

class V11(Mixed):
    def __init__(self,image,info,layout,width,version,placement):
        self.case_label=(placement,width,version,'init')
        super().__init__(image,info,layout,width,version)
        _,parts,_=unpack_ap20(image)
        core_group=info.get('core_group',CORE)
        life_group=info.get('lifecycle_group',LIFE)
        core,child=parts[core_group],parts[life_group]
        assert self.get(STATE)==display.SCREEN
        expected=bytearray(self.read(GROUP,len(core)))
        self.life_start=FAR if placement=='relay' else GROUP+len(core)
        self.relay_start=0
        if placement=='relay':
            self.uc.mem_map(FAR,0x10000)
            self.relay_start=GROUP+len(core)
            self.uc.mem_write(self.relay_start,pack('>HI',0x4ef9,FAR))
        self.life_end=self.life_start+len(child)
        self.life_bytes=child
        self.life_entries={self.life_start+len(DISPATCH_V2)+i:i for i in (0,4)}
        self.life_visits=[]
        self.uc.mem_write(self.life_start,child)
        for site,offset in zip(info['lifecycle_sites'],info['lifecycle_offsets']):
            assert self.read(GROUP+site,8)==RBSR+pack('>HH',life_group,offset)+b'\x4e\x75'
            disp=(self.relay_start or self.life_start)-(GROUP+site+2)
            assert disp==info['lifecycle_pc16'][offset//4]
            raw=pack('>Hh',0x6100,disp)
            self.uc.mem_write(GROUP+site,raw);expected[site:site+4]=raw
        assert self.read(GROUP,len(core))==bytes(expected)
        self.uc.ctl_remove_cache(GROUP,GROUP+len(core))

    def _timed_call(self, callback, pc, *args, **kwargs):
        # The inherited emulator calls retain their original instruction
        # budgets (20M/80M), STOP, register and ABI assertions. No thread
        # timers, no replacement of Uc.emu_start, no async traceback.
        # The CI job timeout is the independent wall-clock guard.
        start=monotonic()
        try:
            return callback(pc,*args,**kwargs)
        except Exception:
            print('S3A1_CALL_FAIL',self.case_label,hex(pc),args,
                  'PC',hex(self.uc.reg_read(UC_M68K_REG_PC)),flush=True)
            raise
        finally:
            elapsed=monotonic()-start
            if elapsed>=5:
                print('S3A1_SLOW_CALL',self.case_label,hex(pc),args,
                      'seconds',round(elapsed,2),
                      'PC',hex(self.uc.reg_read(UC_M68K_REG_PC)),flush=True)

    def _invoke(self,pc,bank_or_pen,rest=()):
        return self._timed_call(super()._invoke,pc,bank_or_pen,rest)

    def invoke_any(self,pc,last=0,rest=(),legacy=False):
        return self._timed_call(super().invoke_any,pc,last,rest,legacy=legacy)

    def record(self,ch):
        assert self.named and ch in CHANNELS
        return self.named+108+228*(ch-2)

    def owner(self,c):
        r=self.record(c)
        if self.get(r+96):
            assert self.get(r+20)==c
            return r,0
        assert c&1 and c>2
        r=self.record(c-1)
        assert self.get(r+96) and self.get(r+16)==4
        return r,1

    def snapshot_channel(self,c):
        p=self.get(FAST_TABLE+4*c)
        return (p,self.pointer(c),self.read(p,12) if p in self.ext else b'')

    def peer(self,ch):
        r=self.record(ch)
        return self.read(r,228),self.snapshot_channel(ch)

    def owned(self):
        expected={self.named} if self.named else set()
        if self.named:
            for c in CHANNELS:
                r=self.record(c)
                if not self.get(r+96):continue
                cur=self.get(r+172);stage=self.get(r+180)
                assert cur and cur not in expected
                expected.add(cur)
                if stage:
                    assert self.get(r+80) and stage not in expected
                    expected.add(stage)
        assert self.temp_live==expected,(self.temp_live,expected)

    def rendered(self,ch,ident,x,y,mode,clip=SCREEN):
        r=self.record(ch);im=self.original(ch,ident)
        g=geometry(x,y,im.hotspot_x,im.hotspot_y,im.width,im.height,mode,clip)
        assert self.get(r+196)==mode
        assert self.get(r+176)==(0x80000000 if g.status==3 else
                               (g.dx&65535)<<16|(g.dy&65535))
        l,t,rr,b=g.clip
        assert self.get(r+200)==l<<16|rr and self.get(r+204)==t<<16|b
        assert self.get(r+24)==31 and self.get(r+104)==ident
        assert self.coords(self.get(r+96))==(x,y,ident,ch//2)
        stride=im.width//8
        planes=[raster(plane(im,i),im.width,im.height,mode,g.dx,g.dy,g.clip)
                for i in range(im.depth)]
        for part,offset in enumerate((52,56) if im.depth==4 else (52,)):
            ext=self.get(r+offset);data,w,h,att=self.ext[ext]
            assert (w,h,att)==(im.width,im.height,bool(part))
            assert self.get(FAST_TABLE+4*(ch+part))==ext
            assert self.pointer(ch+part)==data
            assert (self.word(ext+6),self.word(ext+8))==(g.x,g.y)
            want=b''.join(planes[2*part][row*stride:(row+1)*stride]+
                          planes[2*part+1][row*stride:(row+1)*stride] for row in range(h))
            assert self.read(data+2*stride,len(want))==want
            assert self.read(data+3,1)[0]>>7==int(att)
            assert self.read(data+stride+1,1)[0]>>7==int(att)
        if im.depth==2:
            assert all(not self.get(r+i) for i in (8,56,76))
        self.owned()

    def on_code(self,uc,address,size,user):
        if hasattr(self,'life_start'):
            if self.life_start<=address<self.life_end:
                if address in self.life_entries:self.life_visits.append(self.life_entries[address])
                return
            if self.relay_start and self.relay_start<=address<self.relay_start+6:return
        if not hasattr(self,'pseudo_sites'):
            return super().on_code(uc,address,size,user)
        # Same native-instruction fast exits as WidePublic.on_code,
        # before traversing Editor/ClipBase/TransactionMachine callbacks.
        # OS vectors, AMOS pseudo-calls, lifecycle entry witnesses and
        # the independent Bob callbacks still execute their exact checks.
        if CODE<=address<CODE+len(self.code) and address not in self.pseudo_sites:return
        if GROUP<=address<GROUP+self.unit142:return
        if address==GFX-1032 and self.named:
            p=uc.reg_read(UC_M68K_REG_A2)
            assert all(p not in tuple(self.get(self.record(c)+off) for off in OFFSETS)
                       for c in CHANNELS)
        if address not in (GFX-930,GFX-426,GFX-1026,GFX-414):
            return super().on_code(uc,address,size,user)
        a0=uc.reg_read(UC_M68K_REG_A0);a1=uc.reg_read(UC_M68K_REG_A1)
        a2=uc.reg_read(UC_M68K_REG_A2)
        d0=uc.reg_read(UC_M68K_REG_D0);d1=uc.reg_read(UC_M68K_REG_D1)
        mask=self.read(GFX+166,1)[0];result=0
        if address==GFX-930:
            tags=unpack_from('>6I',self.read(a1,24));c=tags[1]
            assert tags==(0x82000020,c,0,0,0,0) and a2 in self.ext
            r,part=self.owner(c)
            assert self.get(r+24)==(5 if part else 4)
            assert self.get(r+4+4*part)==a2
            if c==self.reject_channel or mask&(1<<c):result=0xffffffff
            else:
                _,w,_,_=self.ext[a2]
                assert self.word(GFX+444)==w//16 or mask==1
                self.put16(GFX+444,w//16);self.put16(a2+10,c)
                self.uc.mem_write(GFX+166,bytes([mask|1<<c]))
                self.ext_events.append(('get',c));result=c
        elif address in (GFX-426,GFX-1026):
            assert a0==VP and a1 in self.ext and self.depth==0
            c=self.word(a1+10);r,part=self.owner(c)
            assert self.get(r+24)==15 and mask&(1<<c)
            primary=self.get(r+20)
            affected=(primary,primary+1) if self.get(r+16)==4 else (primary,)
            peers={i:self.snapshot_channel(i) for i in CHANNELS if i not in affected}
            if address==GFX-426:
                self.model_move(a1,d0,d1)
                self.ext_events.append(('move',c,d0,d1))
            else:
                assert a2 in self.ext and a1!=a2
                assert self.read(uc.reg_read(UC_M68K_REG_A3),8)==bytes(8)
                assert all(self.pointer(i)==NEUTRAL for i in affected)
                assert self.word(a1+6)==0 and self.word(a1+8)==257
                if not self.change_fail:
                    self.put16(a2+10,c);self.model_move(a2,0,257)
                    self.ext_events.append(('change',c));result=0xffffffff
            assert all(self.snapshot_channel(i)==v for i,v in peers.items())
        else:
            c=d0;r,part=self.owner(c)
            assert self.depth==0 and mask&(1<<c)
            assert not self.get(r+24)&(1<<part) and self.get(r+84)&0x80000000
            peers={i:self.snapshot_channel(i) for i in CHANNELS if i!=c}
            mask&=~(1<<c);self.uc.mem_write(GFX+166,bytes([mask]))
            if c!=self.stale_free:
                self.put32(FAST_TABLE+4*c,0);self.copper(c,NEUTRAL)
            if mask==1:self.put16(GFX+444,1)
            self.ext_events.append(('release',c))
            assert all(self.snapshot_channel(i)==v for i,v in peers.items())
        self.volatile(uc,result)

    def close(self,end=False):
        result=super().close(end)
        assert self.read(self.life_start,len(self.life_bytes))==self.life_bytes
        return result

def exercise(image,info,placement,widths=WIDTHS,versions=OS_VERSIONS):
    layout='runtime' if placement=='runtime' else 'compiled'
    assert widths and all(w in WIDTHS for w in widths)
    assert versions and all(v in OS_VERSIONS for v in versions)
    count=0
    for w,ver in product(widths,versions):
        before_count=count
        for kinds in product((2,4),repeat=3):
            case=(placement,w,ver,kinds)
            start=monotonic()
            print('S3A1_LAYOUT_BEGIN',case,flush=True)
            m=V11(image,info,layout,w,ver,placement)
            m.case_label=case+('show',)
            print('S3A1_FIXTURE_READY',case,flush=True)
            objs=[]
            for pair,k in enumerate(kinds,1):
                for part in range(2 if k==2 else 1):
                    ch=pair*2+part;n=15+ch
                    ident=2*pair-1 if k==2 else 7
                    x,y=60+ch,80+ch
                    assert m.sprite5(n=n,image=ident,layer=pair,x=x,y=y)==1,('show',placement,w,ver,kinds,ch)
                    m.rendered(ch,ident,x,y,0);objs.append((ch,n,ident))
            print('S3A1_LAYOUT_SHOWN',case,len(objs),flush=True)
            m.case_label=case+('animation',)
            assert m.get(m.root())==len(objs)
            assert m.read(GFX+166,1)[0]==253
            assert m.sprite5(n=64,image=7,layer=0)<0
            for ch,n,ident in objs:
                m.case_label=case+('animation',ch)
                peers={c:m.peer(c) for c in CHANNELS if c!=ch and
                       not (m.get(m.record(ch)+16)==4 and c==ch+1)}
                for k in range(3):
                    x,y=76+k,84+ch
                    assert m.sprite5(n=n,image=ident+1,layer=ch//2,x=x,y=y)==1
                    m.rendered(ch,ident+1,x,y,0)
                    assert m.sprite(n=n,image=ident,x=x+1,y=y+1)==1
                    m.rendered(ch,ident,x+1,y+1,0)
                assert m.flip(n,1)==1;m.rendered(ch,ident,x+1,y+1,1)
                assert all(m.peer(c)==v for c,v in peers.items())
                count+=7
            print('S3A1_LAYOUT_ANIMATED',case,flush=True)
            m.case_label=case+('collision',)
            # Independent sibling and same rank, both collision commands.
            ch,n,ident=objs[0]
            other=objs[1]
            av=sprite_view(m.payload,ident,79,85+ch,1)
            bv=sprite_view(m.payload,other[2],79,85+other[0],1)
            for mode in (0,1):
                assert m.col(n,other[1],mode)==collision(av,bv,mode)
            if n==17:m.check_mixed(av)
            m.case_label=case+('reuse',)
            # Fragment and reuse without moving the survivor.
            ch,n,ident=objs[0]
            peers={c:m.peer(c) for c in CHANNELS if c!=ch and
                   not (m.get(m.record(ch)+16)==4 and c==ch+1)}
            assert m.off(n)==1
            assert all(m.peer(c)==v for c,v in peers.items())
            assert m.sprite5(n=n,image=ident,layer=ch//2,x=60+ch,y=80+ch)==1
            m.rendered(ch,ident,60+ch,80+ch,0)
            assert all(m.peer(c)==v for c,v in peers.items())
            m.case_label=case+('close',)
            # Actual relocated Close/End with Sprite code inaccessible.
            m.uc.mem_write(CODE,b'\x4a\xfc'*(len(m.code)//2))
            m.uc.ctl_remove_cache(CODE,CODE+len(m.code))
            m.life_visits.clear()
            m.close(end=(ver==39))
            assert m.get(STATE)==0
            assert m.life_visits==[0,4]*len(objs)
            m.empty_wide();count+=5
            print('S3A1_LAYOUT_PASS',case,'seconds',round(monotonic()-start,2),flush=True)
            del m
            gc.collect()
        print('S3A1_NEGATIVE_BEGIN',placement,w,ver,flush=True)
        # Reserve a foreign odd descriptor: do not touch or dereference it.
        m=V11(image,info,layout,w,ver,placement)
        m.put32(FAST_TABLE+12,0x40000000)
        m.uc.mem_write(GFX+166,b'\x09')
        m.put16(GFX+444,w//16)
        p=m.snapshot_channel(3)
        assert m.sprite5(n=17,image=1,layer=1)<0
        assert m.snapshot_channel(3)==p
        m.put32(FAST_TABLE+12,0);m.uc.mem_write(GFX+166,b'\x01')
        m.empty_wide()
        # Get refusal and OOM on a single independent channel.
        for fail in (1,2):
            m=V11(image,info,layout,w,ver,placement)
            m.fail_ext_at=fail
            assert m.sprite5(n=17,image=1,layer=1)<0
            m.empty_wide()
        m=V11(image,info,layout,w,ver,placement);m.reject_channel=2
        assert m.sprite5(n=17,image=1,layer=1)<0;m.empty_wide()
        count+=4
        assert count-before_count==296
        print('S3A1_WIDTH_VERSION_PASS',placement,w,ver,count-before_count,flush=True)
        del m
        gc.collect()
    assert count==296*len(widths)*len(versions)
    print('S3A1_V11_PUBLIC_CPU_PASS',placement,tuple(widths),tuple(versions),count,flush=True)

SUITES=('link','runtime','direct','relay','agapic','pattern','safeport','bob','capture','chain')
SUITES+=tuple(f'{p}-{w}' for p in CPU_PLACEMENTS for w in WIDTHS)
SUITES+=tuple(f'{p}-64-{v}' for p in CPU_PLACEMENTS for v in OS_VERSIONS)
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--vasm',type=Path,required=True)
    p.add_argument('--historical',type=Path,required=True)
    p.add_argument('--suite',choices=SUITES,required=True)
    a=p.parse_args()
    for k in ('AGSP_GET_BIN','AGSP_PUBLISH_BIN','AGSP_PIPELINE_BIN'):os.environ[k]=str(a.historical)
    before=protected();witnesses=protected_identity()
    image,info=build_s3a1(a.vasm)
    print('S3A1_V11_BUILT '+json.dumps(info,sort_keys=True),flush=True)
    assert info['sha256']==EXACT_SHA,'unexpected candidate bytes'
    entries=(info['sprite_select_entry'],info['sprite_capture_entry'])
    if a.suite=='link':
        assert (image,info)==build_s3a1(a.vasm)
    elif a.suite.split('-')[0] in CPU_PLACEMENTS:
        parts=a.suite.split('-')
        widths=(int(parts[1]),) if len(parts)>=2 else WIDTHS
        versions=(int(parts[2]),) if len(parts)==3 else OS_VERSIONS
        exercise(image,info,parts[0],widths,versions)
    elif a.suite=='agapic':
        for layout in ('runtime','compiled'):agapic_cases(image,layout)
    elif a.suite=='pattern':
        prior,_=regress.build_l2(a.vasm)
        regress.verify_linked_source(a.vasm,before[1])
        assert regress.run_pattern_cases(prior,image)==184
    elif a.suite=='safeport':assert regress.run_cases(image,info)==172
    elif a.suite=='capture':
        from test_m19_s2d_public_capture_gate_a import capture_cases,wide_cases
        for layout in ('runtime','compiled'):
            capture_cases(image,layout,entry_indices=entries)
            wide_cases(image,layout,entry_indices=entries)
    elif a.suite=='chain':
        from test_m19_s2c_public_gate_a import chain
        chain(image,entry_indices=entries)
    else:
        _,meta=regress.build_l2(a.vasm)
        regress.l2_gate.IMAGE,regress.l2_gate.META=image,meta
        class RemappedBobGateA(regress.l2_gate.L2GateA):
            candidate_group=info['bob_group']
        result=unittest.TextTestRunner(verbosity=2).run(
            unittest.defaultTestLoader.loadTestsFromTestCase(RemappedBobGateA))
        assert result.wasSuccessful() and result.testsRun==10
        bob_bridge_cases(image,info)
    assert protected()==before and protected_identity()==witnesses
    print('S3A1_V11_SUITE_PASS',a.suite,info['sha256'],flush=True)
if __name__=='__main__':main()
