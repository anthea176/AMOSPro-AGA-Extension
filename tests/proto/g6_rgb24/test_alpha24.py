# AGA_NATIVE_MIN_CPU: MC68020
"""Exercise the actual diagnostic CORE in alpha.23's unchanged CPU suite."""
import re
import sys
from pathlib import Path
from hashlib import sha256
from struct import pack
from unittest.mock import patch

import test_alpha23 as suite
from test_alpha23 import PIN, shared, STATE
from test_m19_s1p1c_amos_bank_commit import EXEC
from alpha24 import build

BUF = 0xe80000
CANARY = b'G6-DIAG!'
REASONS = dict(interleave=42,restore=42,bank=17,context=44,alloc=1,
               missing=37,double=39,early=39,mask=38,wrong_row=39,short=37,
               unavailable=5,oversize=4,empty=3,corrupt=53,no_ram=38,
               prefix=11,wrong_addr=2)


class Diagnosis(suite.RGB):
    observed = None
    live = 0
    captured = b''
    refused_ram = False

    def on_code(self,uc,address,size,user):
        if getattr(self,"shared_ready",False):
            if address==EXEC-534 and self.observed and 0xe70000<=self.a(1)<0xe70000+len(self.observed):
                self.volatile(uc,3)
                return
            if address==EXEC-198 and self.word(PIN+52)>=10:
                assert not self.live and self.merge and not self.get(PIN)
                n=self.d(0)
                assert self.d(1)==0 and n==len(self.captured) and 0<n<=32768
                if self.fault=="no_ram":
                    self.refused_ram=True
                    self.volatile(uc,0)
                else:
                    self.live=n
                    uc.mem_write(BUF-8,CANARY+bytes(n)+CANARY)
                    self.volatile(uc,BUF)
                return
            if address==EXEC-210 and self.a(1)==BUF:
                assert self.live and self.d(0)==self.live
                assert not self.get(PIN+44) and not self.get(PIN+48)
                self.bounds()
                self.live=0
                self.volatile(uc,0)
                return
        return super().on_code(uc,address,size,user)

    def bounds(self):
        assert self.read(BUF-8,8)==self.read(BUF+self.live,8)==CANARY

    def synthesize_merge(self):
        super().synthesize_merge()
        desc,p=self.merge
        size=4*self.word(desc+8)
        if self.observed:
            self.uc.mem_write(p,self.observed[:-4])
        if self.fault=="unavailable":
            self.span_refused.add(p+size-1)
        elif self.fault=="oversize":
            self.put16(desc+8,8193)
        elif self.fault=="empty":
            self.put16(desc+8,0)
        elif self.fault=="wrong_addr":
            self.put32(desc+4,p+4)
        elif self.fault=="prefix":
            self.put32(p,0x2201fffc)
        elif self.fault=="corrupt":
            self.put32(p+size-4,0)
        elif self.fault=="no_ram":
            self.put32(p+4*582,0xffddfffe)
        self.captured=self.read(p,size)

    def retire_merge(self):
        # Before the modeled OS retires its stream, the private copy must exist.
        if self.live:
            assert self.get(PIN+44)==BUF and self.get(PIN+48)==self.live
            assert self.read(BUF,self.live)==self.captured
        super().retire_merge()

    def detached(self):
        super().detached()
        reason=self.word(PIN+52)
        assert reason==REASONS.get(self.fault,0),(self.fault,reason)
        if reason>=10 and self.fault!="no_ram":
            assert self.live==len(self.captured) and self.live
            self.bounds()
            assert self.read(BUF,self.live)==self.captured
            assert 0<self.word(PIN+54)<=self.live
        else:
            assert not self.live and not self.get(PIN+44) and not self.get(PIN+48)
        if self.fault=="no_ram":
            assert self.refused_ram
        self.span_refused.clear()

    def empty_wide(self):
        super().empty_wide()
        assert not self.live and self.read(PIN+44,12)==bytes(12)


def evidence(path):
    data=path.read_bytes()
    assert sha256(data).hexdigest()=='3aa575b2f125c1d99fb7685f603f860d8e60882f687eab067e60346ac56a2dc1'
    s=data.decode('ascii').replace('\r\n','\n')
    assert 'EXIT MODE  1 STAGE  305 RC  0 ERR  51' in s and 'VERDICT FAIL' in s
    assert 'D23 FIELD END  0' in s and 'PHASE  1' not in s
    rows=[(int(i),int(v)&0xffffffff) for i,v in re.findall(r'D23 LOF +(\d+) +(-?\d+)',s)]
    assert [i for i,v in rows]==list(range(559))
    assert rows[-1][1]==0xfffffffe and rows[530][1]==0x008e2c81
    bands=[(int(y),0,int(c)) for y,c in re.findall(
        r'STAGE +\d+ WAIT +(\d+)\nRC +1\nSTAGE +\d+ RGB24 PEN 0 VALUE +(\d+)\nRC +1',s)]
    assert [y for y,p,c in bands]==[20,80,140,200,230,255]
    return pack('>559I',*(v for i,v in rows)),bands


def recorded(image,info,path):
    prefix,bands=evidence(path)
    with patch.object(shared,'PIN',PIN):
        m=Diagnosis(image,info,'runtime')
        m.observed=prefix
        m.uc.mem_write(0xe70000,prefix)
        m.put32(suite.CPR1+4,0xe70000)
        m.put32(suite.GFX+50,0xe70000)
        m.base_view=(suite.CPR1,0xe70000,m.base_view[2])
        m.put16(suite.CPR1+8,559)
        m.bands=bands
        for fault in (None,'empty','oversize','wrong_addr','unavailable','prefix',
                      'no_ram','mask','wrong_row','corrupt'):
            print('G6_ALPHA24_TRACE',fault,flush=True)
            m.fault=fault
            m.copper_call("clear")
            for y,pen,value in bands:
                m.copper_call("wait",y,0)
                m.copper_call("rgb",pen,value)
            m.copper_call("end")
            assert m.word(m.coplist+28)==37
            assert not m.live and not m.get(PIN+52)
            m.copper_call('on',want=int(fault is None))
            if fault is None:
                m.check_merge()
                m.copper_call('off')
            m.detached()
            m.cleared()
            print('G6_ALPHA24_REPORT',fault,m.word(PIN+52),m.word(PIN+54),m.live,flush=True)
        assert m.live
        m.bob_token('aga screen close')
        assert not m.get(STATE)
        m.empty_wide()


def main():
    active,path=map(Path,sys.argv[-2:])
    del sys.argv[-2:]
    def relink(vasm,ref,twenty,active22,work):
        image,info=build(vasm,ref,twenty,active22,active.read_bytes(),work)
        recorded(image,info,path)
        import zlib
        from compiler_relocation import unpack_ap20
        old=unpack_ap20(active.read_bytes())[1]
        for n,b in enumerate(unpack_ap20(image)[1]):
            if b==old[n]:
                continue
            assert n in (36,38,40,145)
            z=zlib.compress(bytes(x^y for x,y in zip(b,old[n].ljust(len(b),b'\0'))),9)
            for i in range(0,len(z),512):
                print("G6_D24_DELTA",n,len(b),i,z[i:i+512].hex())
        return image,info
    with patch.object(suite,'RGB',Diagnosis),patch.object(suite,'build',relink):
        suite.main()
    print('G6_ALPHA24_PASS 10 phase-0 cases + 68 regressions, OS modeled, no B/C/D')


if __name__=='__main__':
    main()
