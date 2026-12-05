#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Retired lower pair followed by actual CORE Close/End hooks."""
import argparse
from pathlib import Path
import m19_s3a3_retired_close_source as source
import test_m19_s3a3_public_mode_gate_a as public

close,prior,logic=public.close,public.prior,public.logic
ROOT,R0,R1=logic.ROOT,logic.R0,logic.R1
PAIR,JOURNAL,SESSION=close.PAIR,close.JOURNAL,close.SESSION
f,w=logic.f,logic.w


def qualify(image,info):
    n=0
    with prior.v14_addresses():
        for width in prior.WIDTHS:
            for relay in (False,True):
                for layout in (((2,2),),((2,4),(4,4),(6,4)),tuple((i,2) for i in range(2,8))):
                    def retired():
                        m=public.Low(width,relay,image=image,info=info,layout=layout,stage=True)
                        p=m.cache(0,2);q=m.cache(1,2)
                        assert m.low(0,10,cache=p,x=70,y=80,channel=1)==1
                        assert m.low(0,11,cache=q,x=90,y=100,channel=0)==1
                        assert m.low(1,10)==1 and m.low(1,11)==1
                        assert m.rl(PAIR)==10 and m.rl(ROOT)==len(layout)
                        assert len(m.live)==6 and m.freed_caches==[p,q]
                        return m
                    m=retired()
                    saved=m.snapshot();assert m.checked(0)==0
                    assert m.snapshot()==saved
                    assert m.core_call('s3x_preclose')==1
                    assert m.rl(ROOT)==0 and m.rl(PAIR)==10
                    assert not m.upper and len(m.live)==6
                    assert m.rl(SESSION+16)==0
                    saved=m.snapshot();freed=list(m.freed_caches)
                    assert m.core_call('s3x_preclose')==1
                    assert m.snapshot()==saved and m.freed_caches==freed
                    m.l(w.STATE+36,0);m.core_call('s3x_close_failed')
                    assert m.rl(SESSION)==3
                    assert m.core_call('s3x_preclose')==1
                    m.close_owned();assert m.core_call('s3x_postclose')==1
                    m.empty();n+=6
                    # Changed UCL, retained pointers, index or lower
                    # reservation cannot license any upper retirement.
                    for addr,val in ((PAIR+32,1),(ROOT+1836,1),(ROOT+1796+24,2),
                                     (PAIR+36,2),(f.VP+20,1),(f.TABLE+4,2)):
                        m=retired();m.l(addr,val);saved=m.snapshot()
                        upper=m.upper_snapshot();freed=list(m.freed_caches)
                        assert m.core_call('s3x_preclose')==-211,(width,relay,layout,addr)
                        assert m.snapshot()==saved and m.upper_snapshot()==upper
                        assert m.freed_caches==freed and len(m.live)==6
                        n+=1
    print('M19_RETIRED_MIXED_CLOSE_CPU_PASS',n,flush=True)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for name in ('vasm','historical-alpha10','exact-alpha14','source-root','cache'):
        p.add_argument('--'+name,required=True,type=Path)
    a=p.parse_args()
    _,_,(image,meta,view,info)=source.build(a.vasm,a.historical_alpha10,
        a.exact_alpha14,a.source_root,a.cache)
    qualify(view,info)
    public.qualify_mode(image,meta,view,info)
    public.qualify_low(view,info)
    with prior.v14_addresses():
        n=close.qualify_close(view,info)
        n2=logic.qualify(lambda width,relay,**kw:close.Geometry(width,relay,image=view,info=info,**kw))
        n3=close.checked.qualify(lambda width,relay,**kw:close.checked.Machine(width,relay,image=view,info=info,**kw))
        n4=close.framed.qualify(lambda width,relay,**kw:close.framed.Machine(width,relay,image=view,info=info,**kw))
        n5=close.leased.qualify(lambda width,relay,**kw:close.leased.Machine(width,relay,image=view,info=info,**kw))
        n6=prior.qualify(lambda width,relay,**kw:prior.Machine(width,relay,image=view,info=info,**kw))
    close.qualify_legacy_hooks(view,info)
    for base in (0x10000,0x18000):public.old_tests.qualify_planner(view,info,base)
    public.old_tests.qualify_backend(view,info)
    print('M19_RETIRED_MIXED_CLOSE_LINK_PASS',n,n2,n3,n4,n5,n6,meta['sha256'],flush=True)


if __name__=='__main__':main()
