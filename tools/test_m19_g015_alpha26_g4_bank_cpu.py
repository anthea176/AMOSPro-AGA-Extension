#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G4 alpha26 exact public AGSP transactions, wide sprites and capacity.

Reuse the G14 source proof for all 260 units, and independent historical
AGSP byte/pixel oracles. AMOS/Exec/Gfx/Intuition remain models. No B/C/D,
no new Sprite contract, no changes to native instructions or delivered Lib.
"""
from __future__ import annotations

import gc
from itertools import product

from audit_ap20 import walk_tokens
from compiler_relocation import unpack_ap20, RBSR
from compiler_bridge_v2_probe import DISPATCH_V2
from m19_s1_agsp_bank import parse_payload, set_hotspot, empty_bank
from m19_s2i_agsp_edit import insert_blank, delete_range, palette_rgb
from test_m19_g4_sprite_commands_cpu import Commands, command_cycle, seventh_channel
from test_m19_s2i_native_gate_a import Editor
from test_m19_s1p1c_amos_bank_commit import EXEC, CUR_BANKS, HEAD
from test_m19_s1p1i_contract_gate_a import switch_owner, bump_generation
from test_m19_s1p1c_pipeline import GFX
import test_m19_g015_alpha26_g14_cpu as g14


def new(image, info, layout, width, version=40):
    Commands.SOURCE_SYMBOLS = info["source_symbols"]
    placement = "runtime" if layout == "runtime" else "direct"
    m = Commands(image,info,layout,width,version,placement)
    m.screen_geometry(352,288,256)
    m.case_label = ("G4-alpha26 bank/capacity",layout,width,version)
    return m


def bank_transactions(image, info, layouts=("runtime","compiled"), widths=(16,32,64)):
    counts = dict(rgb=0,edit=0,hotspot=0,refusal=0,rollback=0,live=0)
    for layout,width,version in product(layouts,widths,(39,40)):
        m = new(image,info,layout,width,version)
        pointer = m.os_pointer()
        raw = m.bank_bytes()
        assert raw == m.payload
        # Every local palette entry is independent of the screen palette.
        original_cmap = m.cmap
        for im in parse_payload(raw).images:
            for pen in range(16):
                assert m.palette(im.image_id,pen) == palette_rgb(raw,im.image_id,pen)
                counts["rgb"] += 1
        for ident,pen in ((0,0),(4097,1),(4096,1),(1,-1),(1,16)):
            assert m.palette(ident,pen) == -1
            counts["refusal"] += 1
        assert m.bank_bytes() == raw and m.cmap == original_cmap
        for args in ((0,width,1,2),(4097,width,1,2),(1,width,1,2),
                     (4096,8,1,2),(4096,width,0,2),(4096,width,257,2),
                     (4096,width,1,3)):
            Editor.refuse(m,m.insert,args)
            counts["refusal"] += 1
        for args in ((0,1),(2,1),(1,4097),(4096,4096)):
            Editor.refuse(m,m.delete,args)
            counts["refusal"] += 1
        other = m.make_bank(30,b"DATA    ",bytes(range(32)))
        m.put16(m.node+12,3)
        want = delete_range(raw,2,4,registry_present=False)
        Editor.published(m,m.delete,(2,4),want)
        counts["edit"] += 1
        assert m.bynum(30)==other and m.bank(30)==bytes(range(32))
        assert m.word(m.node+12)==3 and m.list_alloc_flags[-1]==0x10003
        for ident,w,h,d in ((2,width,1,2),(3,16,1,4),(4096,width,256,4)):
            want = insert_blank(m.bank_bytes(),ident,w,h,d,registry_present=False)
            Editor.published(m,m.insert,(ident,w,h,d),want)
            assert m.palette(ident,0)==m.palette(ident,15)==0
            counts["edit"] += 1
        for hx,hy in ((-3,4),(-3,4),(32767,-32768),(width//2,8)):
            want = set_hotspot(m.bank_bytes(),1,hx,hy)
            assert m.hot(1,hx,hy)==1 and m.bank_bytes()==want
            m.payload = want
            counts["hotspot"] += 1
        before = m.bank_bytes()
        for args in ((0,0,0),(4097,0,0),(1,-32769,0),(1,0,32768)):
            assert m.hot(*args)==0 and m.bank_bytes()==before
            counts["refusal"] += 1
        for first,last in ((3,4096),(1,4096)):
            want = delete_range(m.bank_bytes(),first,last,registry_present=False)
            Editor.published(m,m.delete,(first,last),want)
            counts["edit"] += 1
        assert len(m.bank_bytes())==32
        assert not parse_payload(m.bank_bytes()).images
        Editor.published(m,m.insert,(4096,width,1,4),
                         insert_blank(m.bank_bytes(),4096,width,1,4,registry_present=False))
        counts["edit"] += 1
        assert m.bynum(30)==other and m.bank(30)==bytes(range(32))
        assert m.os_pointer()==pointer and m.cmap==original_cmap
        m.empty_wide()
        del m
        gc.collect()

        m = new(image,info,layout,width,version)
        raw = m.bank_bytes()
        assert m.sprite(n=17,image=1,x=50,y=60)==1
        m.check_sprite(17,1,50,60)
        peer = m.peer(m.channel(17))
        assert m.insert(4096,width,1,2)==0
        assert m.delete(7,8)==0
        assert m.hot(1,5,6)==0
        assert m.palette(1,1)==palette_rgb(raw,1,1)
        assert m.bank_bytes()==raw and m.peer(m.channel(17))==peer
        assert m.coords(17)==(50,60,1,1)
        counts["live"] += 1
        assert m.off(17)==1 and m.coords(17)==(-32769,)*4
        m.empty_wide()
        assert m.sprite(n=17,image=1,x=50,y=60)==1
        assert m.bankfree(29)==1 and m.coords(17)==(-32769,)*4
        m.empty_wide()
        counts["live"] += 1
        del m
        gc.collect()

        m = new(image,info,layout,width,version)
        m.fail_temp_at=m.temp_tries+1
        Editor.refuse(m,m.insert,(4096,width,1,2),no_alloc=False)
        m.fail_temp_at=0
        m.alloc_fail=True
        Editor.refuse(m,m.delete,(1,1),no_alloc=False)
        m.alloc_fail=False
        m.empty_wide()
        counts["rollback"] += 2
        del m
        gc.collect()

        # External drift at the detached-node commit boundary. Restore
        # only explicitly injected external changes for cleanup.
        for hook in (switch_owner,bump_generation):
            m = new(image,info,layout,width,version)
            old=m.bynum(29); nodes=set(m.allocations)
            raw=m.bank_bytes(); notes=list(m.notes)
            m.mutate_on_publish=hook
            assert m.insert(4096,width,1,2)==0
            assert m.bynum(29)==old and set(m.allocations)==nodes and m.notes==notes
            if hook is bump_generation:
                from struct import pack
                raw=raw[:24]+pack(">I",int.from_bytes(raw[24:28],"big")+1)+raw[28:]
            assert m.bank_bytes()==raw
            m.put32(CUR_BANKS,HEAD)
            m.empty_wide()
            counts["rollback"] += 1
            del m
            gc.collect()
        print("G4_BANK_WIDTH_PASS",layout,width,version,counts,flush=True)
    cases = len(layouts)*len(widths)*2
    assert counts == dict(rgb=192*cases, edit=7*cases, hotspot=4*cases,
                          refusal=20*cases, rollback=4*cases, live=2*cases)
    print("G4_ALPHA26_BANK_SHARD_PASS",layouts,widths,cases,sum(counts.values()),flush=True)
    print("G4_ALPHA26_BANK_TRANSACTIONS_PASS",counts,
          "exact AGSP bytes, unchanged peers, rollback, OS modeled",flush=True)


def capture_transactions(image,info):
    from test_m19_s2c_public_gate_a import capture_cases
    from test_m19_s2d_public_capture_gate_a import wide_cases
    tok,parts,_ = unpack_ap20(image)
    rows = {r["name"]:r for r in walk_tokens(tok) if r["signature"]}
    select = rows["aga sprite bank"]["instruction"]
    get = rows["get aga sprite"]["instruction"]
    group = info["sprite_group"]
    assert parts[select][:4] == parts[get][:4] == RBSR+group.to_bytes(2,"big")
    assert parts[group].startswith(DISPATCH_V2)
    # The historical S1 test refused a fourth opaque color. The actual
    # S2d public contract is 16/32/64, up to 15 opaque colors, and
    # automatic 2/4 planes. Replay the appropriate proven S2c/S2d
    # matrices on the exact current public entry indices, not S1.
    for layout in ("runtime","compiled"):
        capture_cases(image,layout,entry_indices=(select,get))
        wide_cases(image,layout,entry_indices=(select,get))
    print("G4_ALPHA26_CAPTURE_TRANSACTIONS_PASS",
          "57 narrow + 116 wide per layout; actual counts in legacy PASS lines;"
          " source-authenticated active Sprite group, mocked OS",flush=True)


def wide_capacity(image,info):
    Commands.SOURCE_SYMBOLS = info["source_symbols"]
    n = dict(wide=0,simple_capacity=0,attached_capacity=0)
    for layout in ("runtime","compiled"):
        for width,geometry in ((32,(352,288)),(64,(640,480))):
            n["wide"] += command_cycle(image,info,layout,width,geometry,256)
        for width in (16,32,64):
            n["simple_capacity"] += seventh_channel(
                image,info,layout,width,(352,288),256)
            m=new(image,info,layout,width)
            pointer=m.os_pointer()
            for ch in (2,4,6):
                assert m.sprite(n=ch,image=7,x=60+ch,y=80)==1
                assert m.channel(ch)==ch
                m.check_sprite(ch,7,60+ch,80)
            assert m.get(m.root())==3
            m.refuse(lambda:m.sprite(n=64,image=7,x=70,y=80))
            # Three attached consume 2..7; the independent conditional
            # simple channel can coexist if the pointer palette permits.
            assert m.sprite(n=1,image=11,x=64,y=96)==1
            assert m.channel(1)==1 and m.get(m.root())==4
            m.check_sprite(1,11,64,96)
            m.refuse(lambda:m.sprite(n=64,image=11,x=70,y=80))
            assert m.os_pointer()==pointer
            for n_id in (1,2,4,6):
                assert m.off(n_id)==1
            m.empty_wide()
            assert m.os_pointer()==pointer
            n["attached_capacity"]+=1
            del m
            gc.collect()
    assert n==dict(wide=4,simple_capacity=6,attached_capacity=6)
    print("G4_ALPHA26_WIDE_CAPACITY_PASS",n,
          "16/32/64; 7 simple or 3 attached+1 conditional; no real DMA",flush=True)


if __name__=="__main__":
    from functools import partial
    suites={"bank":bank_transactions,"capture":capture_transactions,
            "wide":wide_capacity}
    for layout,width in product(("runtime","compiled"),(16,32,64)):
        suites[f"bank-{layout}-{width}"]=partial(bank_transactions,
                                                 layouts=(layout,),widths=(width,))
    g14.main(suites)
