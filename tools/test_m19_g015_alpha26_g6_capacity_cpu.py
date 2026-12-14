#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Exact alpha.26 public RGB4 and capacity in the same source-proved G6 VM.

No new Copper API or direct hardware access. Verify native CopIns bytes,
guards and resource lifetime; actual OS merge/DMA remain modeled.
"""
import gc
from struct import pack
import test_m19_g015_alpha26_g14_cpu as g14
from test_alpha23 import RGB, PIN, STATE
from test_m19_g6_rgb4_shared_cpu import END


def run(image,info):
    counts=dict(rgb4_wait=0,rgb4_move=0,refusal=0,lifecycle=0,rgb24_capacity=0)
    for layout in ("runtime","direct"):
        m=RGB(image,info,layout,geometry=(352,288))
        base=dict(m.allocations)
        pointer=m.os_pointer()
        def snapshot():
            return (m.read(m.coplist,32),m.read(m.data,6144))
        def refuse(name,*args):
            before=snapshot()
            assert m.copper_call(name,*args,want=0)==[]
            assert snapshot()==before
            counts["refusal"]+=1
        def append(name,a,b):
            events=m.copper_call(name,a,b)
            assert events==[name,"bump","wait","bump"]
            counts["rgb4_"+name]+=1
        def cleanup():
            m.copper_call("off")
            m.detached();m.cleared()
            assert m.allocations==base and m.os_pointer()==pointer
            counts["lifecycle"]+=1

        # Exact argument boundaries and all RGB4 color-register offsets.
        m.copper_call("clear")
        refuse("end")
        for a,b in ((-1,0),(288,0),(0,-1),(0,223),(0,65536)):
            refuse("wait",a,b)
        for a,b in ((0x17e,0),(0x181,0),(0x1c0,0),(0x180,-1),(0x180,4096)):
            refuse("move",a,b)
        append("wait",20,0)
        refuse("wait",20,0)
        refuse("wait",19,0)
        for i in range(32):
            append("move",0x180+2*i,(i*137)&4095)
        append("wait",21,0)
        refuse("rgb",0,0x123456)
        append("move",0x180,0x456)
        expected=pack(">3H",1,20,0)+b"".join(
            pack(">3H",0,(0x180+2*i)|(0xf000 if m.raw else 0),(i*137)&4095)
            for i in range(32))+pack(">6H",1,21,0,0,0x180|(0xf000 if m.raw else 0),0x456)+END
        assert m.read(m.data,len(expected))==expected
        m.copper_call("end")
        refuse("end");refuse("wait",22,0);refuse("move",0x180,0)
        m.copper_call("on")
        m.mirror_verified()
        cleanup()

        # 1022 useful entries and exactly one CEND. Refuse the next
        # append without changing even the unused tail of the buffer.
        m.copper_call("clear")
        append("wait",1,0)
        for i in range(1021):
            append("move",0x180,i&4095)
        assert m.word(m.coplist+28)==1023
        assert m.read(m.data+6*1022,6)==END
        refuse("move",0x180,0);refuse("wait",2,0)
        m.copper_call("end")
        m.copper_call("on")
        m.mirror_verified()
        cleanup()

        # Exact RGB24 maximum whole groups: 170 WAIT+5 MOVE pairs.
        # Start at local 60 and cross physical line 255 during the list.
        m.bands=[(60+i,(0,32,255)[i%3],(0x10203*i+0x123456)&0xffffff)
                 for i in range(170)]
        m.fault=None
        m.copper_call("clear")
        for y,pen,rgb in m.bands:
            m.copper_call("wait",y,0)
            assert m.copper_call("rgb",pen,rgb)==["move","bump"]*5+["wait","bump"]
            counts["rgb24_capacity"]+=1
        assert m.word(m.coplist+28)==1021
        m.copper_call("end")
        m.copper_call("on")
        m.check_merge()
        cleanup()
        # A final list on the same VM shows no stale RGB4/RGB24 mode.
        m.copper_call("clear");append("wait",10,0);append("move",0x180,0xf00)
        m.copper_call("end");m.copper_call("on");m.mirror_verified();cleanup()
        m.bob_token("aga screen close")
        assert not m.get(STATE) and not m.get(PIN) and not m.copper_blocks
        m.empty_wide()
        del m;gc.collect()
    print("G6_ALPHA26_RGB4_CAPACITY_PASS",counts,sum(counts.values()),
          "1022 useful RGB4 entries; 170 complete RGB24 groups per placement;"
          " no mixed list; OS merge modeled",flush=True)


if __name__=="__main__":
    g14.main({"capacity":run})
