#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Replay exact alpha.26 mixed and residual public Sprite/Bob routes.

G14 authenticates all 260 units and P2e callback/Close offsets. The P11
test executes native capture, mask, mixed collisions, limit, flip,
B8 back-buffer restore, pending Safe rejection, and Close/End. No DMA/B/C.
"""
import test_m19_g015_alpha26_g14_cpu as g14
import test_m19_g4_sprite_bob_active_cpu as mixed


def run(image,info):
    count=mixed.run(image,info)
    assert count==2
    print("G4_ALPHA26_MIXED_NATIVE_PASS",count,
          "true native Sprite/Bob code; two placements; OS mocked",flush=True)



def layer_suite(image, info, layout):
    """Prove the public overload, not only the historical private helper."""
    import gc
    from struct import pack, unpack_from
    from audit_ap20 import walk_tokens
    from compiler_relocation import unpack_ap20, RBSR, GETP
    from compiler_bridge_v2_probe import DISPATCH_V2
    from test_m19_s1p1c_amos_bank_commit import CODE
    from test_m19_g015_alpha26_g4_bank_cpu import new

    tok, parts, _ = unpack_ap20(image)
    rows = [r for r in walk_tokens(tok) if r["name"] == "aga sprite"]
    assert [r["signature"] for r in rows] == ["00,0,0,0", "00,0,0,0,0"]
    assert rows[1]["continuation"] and rows[1]["function"] == 177
    entry = rows[1]["function"]
    stub = parts[entry]
    assert parts[entry-1] == GETP and stub[:2] == RBSR
    assert stub[6:] == b"\x4e\x75"
    group, offset = unpack_from(">HH", stub, 2)
    assert (group, offset+len(DISPATCH_V2)) == (202, 0x190e)
    assert (info["private_entry"], info["sprite_group"], info["private_offset"]) == (entry, group, offset)
    counts = dict(show=0, move=0, refusal=0, off=0)
    for width in (16, 32, 64):
        for version in (39, 40):
            m = new(image, info, layout, width, version)
            if layout == "runtime":
                pc = CODE-sum(map(len, parts[entry:group]))
                expected = pack(">Hh", 0x6100, CODE-pc-2)+stub[4:]
            else:
                pc = CODE-0x400+3*0x20
                expected = pack(">HIH", 0x4eb9, CODE, offset)+b"\x4e\x75"
            assert m.layer_entry == pc and m.read(pc, len(expected)) == expected
            pointer, bank = m.os_pointer(), m.bank_bytes()
            for layer in (-1, 4):
                m.refuse(lambda: m.sprite5(n=17, image=7, layer=layer), result=-210)
                counts["refusal"] += 1
            # Explicit layer 3 for attached, layer 1 for simple.
            assert m.sprite5(n=42, image=7, layer=3, x=68, y=72) == 1
            assert m.channel(42) == 6 and m.coords(42) == (68,72,7,3)
            m.check_sprite(42,7,68,72)
            assert m.sprite5(n=17, image=1, layer=1, x=50, y=60) == 1
            assert m.channel(17) == 2 and m.coords(17) == (50,60,1,1)
            m.check_sprite(17,1,50,60)
            counts["show"] += 2
            peer = m.peer(6)
            m.refuse(lambda: m.sprite5(n=17,image=1,layer=2,x=55,y=60),result=-206)
            m.refuse(lambda: m.sprite5(n=64,image=7,layer=3),result=-206)
            counts["refusal"] += 2
            for x,y,layer in ((-1,-1,1),(352+width,288+20,0),(50,60,1)):
                assert m.sprite5(n=17,image=2,layer=layer,x=x,y=y) == 1
                assert m.channel(17) == 2 and m.coords(17) == (x,y,2,1)
                m.check_sprite(17,2,x,y)
                assert m.peer(6) == peer
                counts["move"] += 1
            assert m.off(17)==1 and m.off(42)==1
            counts["off"] += 2
            m.empty_wide()
            assert m.os_pointer()==pointer and m.bank_bytes()==bank
            del m
            gc.collect()
    assert counts == dict(show=12,move=18,refusal=24,off=12)
    print("G4_ALPHA26_PUBLIC_SPRITE5_PASS", layout, counts, sum(counts.values()), flush=True)


def bob_machine(image, info, placement, colors):
    from unittest.mock import patch
    # Use the same exact AP20 resolver and ABI/canary checks as the
    # already qualified ActiveBobs fixture, adding only public routes.
    extra = ("no aga bob mask","aga bob blit","aga del bob","aga ins bob")
    with patch.object(mixed,"BOB_NAMES",mixed.BOB_NAMES+extra):
        m = mixed.ActiveBobs(image,info,placement,352,288,colors)
    bank = mixed.BOB_BANK
    assert m.bynum(bank)==0
    assert m.bob_token("aga bob bank",bank)==1
    assert m.bob_token("get aga bob",17,(20,9,4,1))==1
    assert m.bob_token("make aga bob mask",0,(1,))==1
    im = m.bank_image(bank)
    assert (im.width,im.height,im.depth)==(17,9,m.nplanes)
    assert im.mask is not None and not im.mask[0]&128 and im.mask[0]&64
    return m


def close_bob(m, placement):
    from test_m19_g4_sprite_bob_active_cpu import STATE, SB0, SB1, SAFE, DISP
    if placement=="direct":
        m.native_call(m.callbacks()[0],preserve_all=True)
    else:
        m.bob_token("aga screen close")
    assert m.get(STATE)==0 and not m.bob_allocations and not m.db_live
    assert not m.pending_blit and m.queue=={SAFE:0,DISP:0}
    assert sorted(m.closed_buffers)==[SB0,SB1]
    assert sorted(m.closed_ports)==[SAFE,DISP]
    m.empty_wide()
    freed=(len(m.bob_frees),tuple(m.closed_buffers),tuple(m.closed_ports))
    m.bob_token("aga screen close")
    assert freed==(len(m.bob_frees),tuple(m.closed_buffers),tuple(m.closed_ports))


def bob_mask_suite(image,info,placement):
    import gc
    from m19_p0a_multi_bob_abk import no_mask
    from test_m19_g4_sprite_bob_active_cpu import BobView, painted, BOB_BANK
    n=0
    for colors in (16,256):
        for opaque in (False,True):
            m=bob_machine(image,info,placement,colors)
            before=m.page(0),m.page(1)
            bank=m.bank(BOB_BANK)
            if opaque:
                expected=no_mask(bank,1)
                assert m.bob_token("no aga bob mask",1)==1
                assert m.bank(BOB_BANK)==expected
                assert m.bank_image(BOB_BANK).mask is None
                # Idempotence is a byte-level contract.
                m.bob_token("no aga bob mask",1)
                assert m.bank(BOB_BANK)==expected
                assert (m.page(0),m.page(1))==before
            im=m.bank_image(BOB_BANK)
            assert (im.mask is None)==opaque
            x,y=31,33
            assert m.bob_token("aga bob blit",y,(x,1))==1
            want=painted(before[1],(BobView(im,x,y),),m.stride,m.screen)
            assert m.page(0)==before[0] and m.page(1)==want
            assert m.back()==1 and m.paint_blits and not m.pending_blit
            # The captured zero pen must leave background with a mask,
            # and must actually overwrite it when the mask is removed.
            assert m.bank_image(BOB_BANK).colour(0,0)==0
            stable=(m.page(0),m.page(1),len(m.paint_blits))
            assert m.bob_token("aga bob blit",y,(x,0))==0
            assert stable==(m.page(0),m.page(1),len(m.paint_blits))
            close_bob(m,placement)
            n+=1
            del m
            gc.collect()
    assert n==4
    print("G5_ALPHA26_PUBLIC_MASK_BLIT_PASS",placement,n,"pixel oracle, zero opaque/masked, invalid ID, cleanup",flush=True)


def bob_edit_suite(image,info,placement):
    import gc
    from m19_p0a_multi_bob_abk import insert_blank_image,delete_images
    from test_m19_g4_sprite_bob_active_cpu import BOB_BANK
    n=0
    for colors in (16,256):
        m=bob_machine(image,info,placement,colors)
        original=m.bank(BOB_BANK)
        before=m.page(0),m.page(1)
        # Bank, image, width, height, depth; D3 carries the last argument.
        args=(m.nplanes,(7,19,3,BOB_BANK))
        for bad in ((m.nplanes,(7,19,1,BOB_BANK)),(9,(7,19,3,BOB_BANK))):
            assert m.bob_token("aga ins bob",*bad)==0
            assert m.bank(BOB_BANK)==original
        m.fail_alloc=True
        try:
            assert m.bob_token("aga ins bob",*args)==0
        finally:
            m.fail_alloc=False
        assert m.bank(BOB_BANK)==original
        want=insert_blank_image(original,3,19,7,m.nplanes)
        assert m.bob_token("aga ins bob",*args)==1
        assert m.bank(BOB_BANK)==want
        im=m.bank_image(BOB_BANK,3)
        assert (im.width,im.height,im.depth)==(19,7,m.nplanes)
        assert im.mask is not None and not any(im.mask) and not any(im.planes)
        assert m.bob_token("aga del bob",2,(2,BOB_BANK))==0
        assert m.bank(BOB_BANK)==want
        expected=delete_images(want,3,3)
        assert m.bob_token("aga del bob",3,(3,BOB_BANK))==1
        assert m.bank(BOB_BANK)==expected
        assert (m.page(0),m.page(1))==before
        assert m.bob_token("aga bob bank",BOB_BANK)==1
        assert m.set_bob(17,50,60)==1
        assert m.bob_token("aga i bob",17)==1
        assert m.bob_token("aga bob bank free",BOB_BANK)==1
        assert m.bob_token("aga i bob",17)==-32769
        assert m.bank(BOB_BANK)==expected
        m.bob_token("aga bob bank free",BOB_BANK)
        assert m.bank(BOB_BANK)==expected
        assert (m.page(0),m.page(1))==before
        close_bob(m,placement)
        assert m.bank(BOB_BANK)==expected
        n+=1
        del m
        gc.collect()
    assert n==2
    print("G5_ALPHA26_PUBLIC_EDIT_FREE_PASS",placement,n,"exact bank bytes, invalid edits, rollback, private free",flush=True)


if __name__=="__main__":
    from functools import partial
    suites={"mixed":run}
    for layout,placement in (("runtime","runtime"),("compiled","direct")):
        suites["layer-"+layout]=partial(layer_suite,layout=layout)
        suites["bob-mask-"+layout]=partial(bob_mask_suite,placement=placement)
        suites["bob-edit-"+layout]=partial(bob_edit_suite,placement=placement)
    g14.main(suites)
