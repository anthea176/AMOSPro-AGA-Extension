# AGA_NATIVE_MIN_CPU: MC68020
"""Exercise the same recorded OS merge on the diagnostic and corrected images."""
import sys
import zlib
from pathlib import Path
from unittest.mock import patch
import test_alpha23 as suite
import test_alpha24 as diag
from test_alpha23 import PIN, shared, STATE, unpack_ap20
from test_m19_s1p1c_amos_bank_commit import EXEC
from alpha25 import build
from trace25 import read_trace, OBSERVED

BASE=0xe70000


class Replay:
    def on_code(self,uc,address,size,user):
        if getattr(self,'shared_ready',False) and address==EXEC-534 and BASE<=self.a(1)<BASE+571*4:
            self.volatile(uc,3)
            return
        return super().on_code(uc,address,size,user)

    def synthesize_merge(self):
        assert self.word(self.coplist+28)==37 and self.get(self.coplist+16)==self.data+6*37
        assert self.read(self.data+6*36,6)==shared.END
        stream=self.allocate_copper(2432,"LOF")
        desc=self.allocate_copper(12,"CprList")
        # Only the words through CEND were captured. Model unused capacity as zero.
        self.captured=self.recorded.ljust(2432,b'\0')
        self.uc.mem_write(stream,self.captured)
        self.put32(desc+4,stream)
        self.put16(desc+8,608)
        self.merge=desc,stream
        self.put32(suite.VIEW+4,desc)
        self.put32(suite.GFX+50,stream)
        self.put32(self.coplist+16,self.data+6*36)


class Old(Replay,diag.Diagnosis):
    pass


class Fixed(Replay,suite.RGB):
    pass


def replay(cls,image,info,placement,trace,cases):
    prefix,merged,bands=trace
    m=cls(image,info,placement)
    m.uc.mem_write(BASE,prefix.ljust(571*4,b'\0'))
    m.put32(suite.CPR1+4,BASE)
    m.put32(suite.GFX+50,BASE)
    m.base_view=(suite.CPR1,BASE,m.base_view[2])
    m.put16(suite.CPR1+8,571)
    m.bands=bands
    m.raw=True
    m.origin=44
    m.base_bplcon3=0xc40
    base=dict(m.allocations)
    for case in cases:
        m.recorded=merged
        if isinstance(case,int):
            bad=OBSERVED^(1<<case)
            m.recorded=merged[:2328]+bad.to_bytes(4,'big')+merged[2332:]
        m.fault='mask' if cls is Old else None
        m.copper_call("clear")
        for y,pen,value in bands:
            m.copper_call("wait",y,0)
            m.copper_call("rgb",pen,value)
        m.copper_call("end")
        ok=case in ('pass','drift')
        m.copper_call("on",want=int(ok))
        if cls is Old:
            assert m.word(PIN+52)==38 and m.word(PIN+54)==2332 and m.get(PIN+48)==2432
        if ok:
            m.mirror_verified()
            p=m.merge[1]
            assert m.read(p,len(merged))==merged
            if case=='drift':
                m.put32(p+2328,0xffdbfffe)
                assert m.sprite(n=17,image=1,x=96,y=80)==-115
                assert not m.get(PIN)
            else:
                assert m.sprite(n=17,image=1,x=96,y=80)==1
                m.published(2,1,96,80)
                assert m.bob_token("aga swap")==1
                m.mirror_verified()
                assert m.read(p+2232,len(merged)-2232)==merged[2232:]
                assert m.sprite(n=17,image=1,x=104,y=84)==1
                m.published(2,1,104,84)
                assert m.off(17)==1
            m.copper_call("off")
        m.detached()
        m.cleared()
        assert m.allocations==base and m.read(BASE,len(prefix))==prefix
    m.bob_token("aga screen close")
    assert not m.get(STATE) and not m.ext and not m.copper_blocks
    m.empty_wide()
    print('G6_ALPHA25_REPLAY',cls.__name__,placement,cases,flush=True)


def main():
    active23,path23,active24,path24=map(Path,sys.argv[-4:])
    del sys.argv[-4:]
    def relink(vasm,ref,twenty,active22,work):
        original=active23.read_bytes()
        parent=active24.read_bytes()
        image,info,previous=build(vasm,ref,twenty,active22,original,parent,work)
        trace=read_trace(path24)
        assert trace[2]==diag.evidence(path23)[1]
        with patch.object(shared,'PIN',PIN):
            replay(Old,parent,previous,'runtime',trace,['reason38'])
            for mode in ('runtime','direct'):
                replay(Fixed,image,info,mode,trace,['pass','drift'])
            for i in range(0,32,8):
                replay(Fixed,image,info,'runtime',trace,range(i,i+8))
        old=unpack_ap20(original)[1]
        for n,b in enumerate(unpack_ap20(image)[1]):
            if b==old[n]:
                continue
            assert n in (145,202)
            z=zlib.compress(bytes(x^y for x,y in zip(b,old[n].ljust(len(b),b'\0'))),9)
            for i in range(0,len(z),512):
                print("G6_A25_DELTA",n,len(b),i,z[i:i+512].hex())
        return image,info
    with patch.object(suite,'build',relink):
        suite.main()
    print('G6_ALPHA25_PASS old refusal + 4 corrected cases + 32 bit flips + 68 regressions, OS modeled, no B/C/D')


if __name__=='__main__':
    main()
