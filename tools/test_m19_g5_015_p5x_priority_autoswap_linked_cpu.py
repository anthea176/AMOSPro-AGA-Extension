#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Actual G5 RAM candidate: source P5t-b End + P5x AutoSwap -> G5 Flip painter.

Loads the EXACT candidate B7 group249 and native group349 into the
existing source P5aa/P5tb MC68020 physical-B8 and OS/Blitter mock.
Runs source P5s/P5z Open ARM BEFORE setting public AutoUpdate mode1.
Mode1 calls the patched P5x authentic P5r->Priority Update+Swap path
and must restore P5tb End, clean B5 after original guarded B7 Swap.
No true AMOS Interpreter/Compiler/hardware DMA is claimed.
"""
from __future__ import annotations

from unicorn import UC_HOOK_CODE
from amos_link_test_support import relocate
from compiler_bridge_v2_probe import DISPATCH_V2
from m19_g5_p5aa_colocated_open_128_emit import source_parts
from m19_g5_p5t_private_close_split_128_emit import _source as standalone_p5s
from m19_g5_p5tb_dirty_ready_end_128_emit import ROOT as P5TB_ROOT, R as P5TB_R

from m19_g5_p5ah_rjsr_witness_b7_getter_emit import RJSR
from m19_g5_p5x_auto_update_swap_128_emit import MODE,SWAP
from m19_g5_015_p5x_priority_swap_link import undo as unpatch_p5x
from m19_g5_015_p5x_b7_delta_link import undo as unpatch_b7_deltas
from m19_g5_015_p5tb_chip_scope_end_guard_link import (
    undo as unpatch_p5tb_scope_guard,
)
from m19_g5_015_flip_b7_scope_emit import (
    MAGIC as FLIP_MAGIC, S as FLIP_SCOPE,
)
from m19_g5_p5tb_dirty_ready_end_128_emit import CALLBACK
from m19_g5_015_priority_mode_128_emit import SET as PRIORITY_SET
from m19_g5_015_bob_flip_128_emit import SET as FLIP_SET
from m19_g5_015_flip_source_to_chip_128_emit import ENTRY as CHIP_CHAIN
from test_m19_g5_015_flip_source_to_chip_128_cpu import (
    stage as make_chip_variant, OUT as CHIP_OUT,
)
from test_m19_g5_015_flip_b7_scope_linked_cpu import scope_call
from m19_p0j_swap_barrier_emit import STATE_A5
from m19_p0a_multi_bob_abk import set_hotspot
from m19_b8_page_manager_emit import R as B8
from m19_g5_015_limit_b7_scope_emit import SCOPE_BYTES
from test_m19_g5_p5aa_colocated_open_128_cpu import (
    loaded as opened_fixture,invoke as source_open,
)
from test_m19_g5_p5z_open_arm_rollback_128_cpu import (
    close_and_done as source_close_and_done,
)
from test_m19_g5_p5tb_dirty_ready_end_128_cpu import (
    invoke as invoke_tb, done as done_tb,
)
from test_m19_g5_p5y_public_close_128_cpu import (
    close as source_close,
)
from test_m19_g5_p5x_auto_update_swap_128_cpu import invoke as source_swap
from test_m19_g5_015_priority_mode_128_cpu import invoke as set_priority
from test_m19_g5_015_bob_flip_128_cpu import invoke as set_flip
from test_m19_g5_015_flip_priority_mixed_cpu import oracle as flip_oracle
from test_m19_g5_015_limit_b7_linked_cpu import OBJECTS,HOT
from test_m19_g5_p5k_ap20_private_cpu import linked_bank_select
from test_m19_p0j_swap_barrier_gate_a import DB,DIRTY
from test_m5_generic import AMOS

def bounded_swap(m, entry, **kwargs):
    # The source P5x test historically uses 80M instructions. Here the
    # FIRST candidate integration may loop if its external B7 owner
    # is mislinked. Bound each native MODE/Swap execution to 5M so the
    # emulator reports a precise failing PC rather than spinning. The
    # actual 128 source and all historical CPU tests are unchanged.
    return source_swap(m,entry,count=5000000,**kwargs)


def prepared(layout,parts,meta,b7_source):
    m,_=opened_fixture(layout)
    group=meta["open_new_group"]
    assert group==349 and len(parts)==350
    p5s_default,src_labels,p5z,zlabels,_,_=source_parts()
    p5s_integrated,integrated_labels,p5z_integrated,zlabels_integrated,_,_=(
        source_parts(meta["source_p5s_args"]))
    assert (len(p5s_default)==len(p5s_integrated)
            and src_labels==integrated_labels
            and p5z==p5z_integrated
            and zlabels==zlabels_integrated)
    native=parts[group][len(DISPATCH_V2):]
    # The fresh candidate intentionally changes exactly 12 bytes inside
    # historical P5x. The source PREFIX proof must compare the UNPATCHED
    # reversible witness; execution below must use the PATCHED bytes.
    source=unpatch_p5x(
        unpatch_b7_deltas(
            unpatch_p5tb_scope_guard(parts[group],
                meta["p5tb_chip_scope_end_guard_source"]),
            meta["p5x_b7_delta_source_patch"]),
        meta["p5x_priority_swap_source_patch"])
    assert source[len(DISPATCH_V2):].startswith(p5s_integrated+p5z)
    assert native!=source[len(DISPATCH_V2):]
    end=meta["open_witness_offset"]-len(DISPATCH_V2)
    after=end+len(RJSR)
    assert native[end:after]==RJSR and len(p5s_default)<end
    # The original CPU fixture P5s has the same source offsets, but its
    # B7 callback/registry immediate deltas come from a standalone B7
    # fixture. Our candidate B7 group249 is source-emitted by P4b and
    # may have different deltas. Rebase the EXACT integrated P5s source
    # instead of mixing the two contexts and falsely refusing Open.
    # All roots are unarmed at this point. Only the P5ah Rjsr DATA
    # marker remains non-executable and is copied without relocation.
    head=relocate(p5s_integrated,m.frame_base,{},m.uc)
    tail=(relocate(native[len(p5s_integrated):end],
                   m.frame_base+len(p5s_integrated),{},m.uc)
          +RJSR+relocate(native[after:],
                   m.frame_base+after,{},m.uc))
    assert len(head)+len(tail)==len(native)
    m.uc.mem_write(m.frame_base,head+tail)
    m.uc.ctl_remove_cache(m.frame_base,m.frame_base+len(native))
    m.frame_labels=dict(integrated_labels)
    m.p5tb_base=m.frame_base+len(p5s_default)
    m.p5tb_labels=dict(zlabels)
    # P5aa fixture P5s and P5z code currently share this SAME memory.
    m.p5aa_base=m.frame_base

    # Authenticate B7 source, install exact Limit+Flip P0d scoped code.
    bob=parts[249][len(DISPATCH_V2):]
    m.uc.mem_write(m.entry,relocate(bob,m.entry,{},m.uc))
    m.uc.ctl_remove_cache(m.entry,m.entry+len(bob))
    m.labels.update({k:v-len(DISPATCH_V2) for k,v in b7_source.items()})
    m.bridge_ptr=m.entry+m.labels["p5i_b7_callback_entry"]
    m.uc.hook_del(m.callback_hook)
    m.callback_hook=m.uc.hook_add(UC_HOOK_CODE,m._bridge_hook,
                                 begin=m.bridge_ptr,end=m.bridge_ptr)
    m.run_select=lambda bank:linked_bank_select(m,bank)
    scope=(m.entry+meta["flip_b7_scope_source"]["scope_offset"]
           -len(DISPATCH_V2))
    assert m.get(scope)==0x47354621
    m.frame_labels.update({
        PRIORITY_SET:meta["priority_private_mode"]["entries"][PRIORITY_SET],
        FLIP_SET:meta["flip_128_private_source"]["entries"][FLIP_SET],
    })
    for bank,(hx,hy) in HOT.items():
        new=set_hotspot(m.bank_payload(bank),1,hx,hy)
        assert len(new)==len(m.bank_payload(bank))
        m.uc.mem_write(m.find(bank)+24,new)
    # Source P5s opens the P5k/B8 owner, P5z installs real P5tb End.
    opened=source_open(m)
    if opened!=1:
        baseline,_=opened_fixture(layout)
        # Control: original standalone P5s/P5z and B7 must Open.
        original_pass=source_open(baseline)
        assert original_pass==1,("G5 fixture baseline broke",layout)
        tbbase=m.p5tb_base+zlabels[P5TB_ROOT]
        root=tuple(hex(m.get(tbbase+P5TB_R[key]))
                   for key in ("owner","p5r","epoch"))
        standalone_args=tuple(standalone_p5s()[3])
        raise AssertionError((
           "G5 candidate source P5s/P5z/B7 Open/ARM refused",
           layout,"candidate_open",opened,"baseline_open",original_pass,
           "p5s_source_args_candidate",meta["source_p5s_args"],
           "p5s_source_args_standalone",standalone_args,
           "p5s_native_prefix_identical",p5s_integrated==p5s_default,
           "p5tb_root",root,
           "B7 callback",hex(m.bridge_ptr),
           "callback marker",hex(m.get(m.bridge_ptr-4)),
           "B5 status",m.status(),
           "P5r end pair",hex(m.get(AMOS+0x1cc)),hex(m.get(AMOS+0x1d0)),
           "original AGA end",hex(m.old_end),
           "P5r owner",hex(m.get(m.frame_base+
                                    integrated_labels["p5r_end_root"])),
           "state",hex(m.get(m.real_state)),
           "snap allocs/frees",len(m.snap_allocs),len(m.snap_frees),
           "island alloc/free",m.island_allocs,m.island_frees,
           "source OS calls",m.calls[-12:]))

    p5tb=m.p5tb_base+zlabels[CALLBACK]
    assert m.get(AMOS+0x1cc)==m.get(AMOS+0x1d0)==p5tb
    assert len(m.snap_allocs)==2 and m.island_allocs==1
    for ident,(bank,x,y) in OBJECTS.items():
        assert m.run_select(bank)==1
        assert m.public_compat("p5k_bob_set_entry",
             ident=ident,image=1,x=x,y=y)==1
    assert bounded_swap(m,MODE,mode=1)==1
    return m,scope,p5tb

def check(parts,meta,b7_source):
    checks=0
    receipt=meta["p5x_priority_swap_source_patch"]
    assert receipt["patch_bytes"]==12
    assert receipt["exact_b7_end_pair_unchanged"]
    guard=meta["p5tb_chip_scope_end_guard_source"]
    assert guard["end_refuses_with_live_chip"]
    assert guard["close_refuses_with_live_chip"]
    for layout in ("interpreted","compiled"):
        m,scope,owner=prepared(layout,parts,meta,b7_source)
        for priority,flips in (
                (0,{1:0,65:1,128:0}),
                (2,{1:3,65:2,128:1})):
            assert set_priority(m,PRIORITY_SET,priority)==1
            for ident,mode in flips.items():
                assert set_flip(m,FLIP_SET,ident,mode)==1
            front=m.get(DB+8)
            shown=m.bitmap_bytes(front)
            back=[p[:] for p in m.read_back()]
            expected=flip_oracle(m,back,flips,priority)
            swaps=m.swap_count
            assert bounded_swap(m,SWAP)==1,(
                layout,priority,m.calls[-12:],m.guard_visits[-8:])
            assert m.get(DB+8)==1-front
            assert m.bitmap_bytes(1-front)==b"".join(expected)
            assert m.bitmap_bytes(front)==shown
            assert m.status()==0 and m.swap_count==swaps+1
            assert m.get(AMOS+0x1cc)==m.get(AMOS+0x1d0)==owner
            assert m.get(m.b8root()+B8["valid"]) & (2 if front==0 else 1)
            assert m.get(scope+4)==0
            checks+=9
        # Auto 0 uses source original guarded Swap only, no redraw.
        assert bounded_swap(m,MODE,mode=0)==1
        front=m.get(DB+8)
        valid=m.get(m.b8root()+B8["valid"])
        assert bounded_swap(m,SWAP)==1
        assert m.get(DB+8)==1-front and m.status()==0
        assert m.get(m.b8root()+B8["valid"])==valid
        assert m.get(AMOS+0x1cc)==m.get(AMOS+0x1d0)==owner
        checks+=5
        # Foreign owner/half-patched End pair MUST refuse unchanged.
        front=m.get(DB+8)
        assert bounded_swap(m,MODE,mode=1,owner=AMOS+0x1000)==0
        assert bounded_swap(m,SWAP,owner=AMOS+0x1000)==0
        old=m.get(AMOS+0x1d0)
        m.put(AMOS+0x1d0,m.old_end)
        assert bounded_swap(m,SWAP)==0
        assert m.get(DB+8)==front
        m.put(AMOS+0x1d0,old)
        checks+=4

        # Real G5 P5y -> source P5tb/P5t-a -> B7/P0c guarded Close
        # after BOTH physical pages were swapped with Flip materialized.
        # This is NOT a callback-pointer-only or static root check:
        # source Close must actually retire both B8 snapshots, the
        # original 128 P5d owner and P5r/P5tb/Auto roots exactly once.
        before_frees=m.chip_frees
        assert before_frees>=2,("temporary Flip Chip not retired",layout)
        source_close_and_done(m)
        assert not m.snap_allocs and len(m.snap_frees)==2
        assert not m.island_live and m.island_frees==1
        assert m.chip_frees>=before_frees
        assert bounded_swap(m,SWAP)==0
        assert bounded_swap(m,MODE,mode=1)==0
        checks+=7

        # Simulate the fail-closed condition of a refused P0d CLEAR:
        # a live (or nonzero pending) B7 scope MUST prevent even a valid
        # source P5tb End/Close from discarding B8/Chip ownership. The
        # next test resets only this fixture's synthetic payload; real
        # P0f/P0j/AGBO->P2b retirement is tested below.
        pending,scope_pending,owner_pending=prepared(
            layout,parts,meta,b7_source)
        assert pending.get(scope_pending+FLIP_SCOPE["magic"])==FLIP_MAGIC
        assert all(pending.get(scope_pending+off)==0
                   for off in range(4,104,4))
        for offset,value in (
                (FLIP_SCOPE["owner"],AMOS),
                (FLIP_SCOPE["mirror"],0x00cafe02),
                (FLIP_SCOPE["magic"],0)):
            original=pending.get(scope_pending+offset)
            pending.put(scope_pending+offset,value)
            assert not source_close(pending),(
                layout,"End/Close freed borrowed Chip scope",offset)
            assert pending.get(pending.real_state)!=0
            assert pending.get(AMOS+0x1cc)==pending.get(AMOS+0x1d0)==owner_pending
            assert len(pending.snap_allocs)==2 and not pending.snap_frees
            invoke_tb(pending,CALLBACK,callback=True)
            assert pending.get(pending.real_state)!=0
            assert pending.get(AMOS+0x1cc)==pending.get(AMOS+0x1d0)==owner_pending
            assert len(pending.snap_allocs)==2 and not pending.snap_frees
            pending.put(scope_pending+offset,original)
            checks+=7
        source_close_and_done(pending)
        checks+=3

        def borrowed_chip():
            # One GENUINE P0f/P0j/AGBO->P2b 116-byte private receipt,
            # B7 scope ARM and deliberately REFUSED P0d CLEAR. NO
            # fabricated CHIP pointer, FreeMem call or fake owner data.
            rec,sc,cb=prepared(layout,parts,meta,b7_source)
            assert bounded_swap(rec,SWAP)==1 and rec.status()==0
            assert set_flip(rec,FLIP_SET,65,1)==1
            rec.frame_labels[CHIP_CHAIN]=meta[
                "flip_source_to_chip_private_source"]["entry"]
            before_chip=dict(rec.chip_live)
            yes,payload=make_chip_variant(rec,65)
            assert yes==1 and len(payload)==116
            variant=rec.get(CHIP_OUT+80)
            assert variant not in before_chip and variant in rec.chip_live
            assert scope_call(rec,meta,"arm_offset",
                              ident=65,where=CHIP_OUT)==1
            assert rec.get(sc+FLIP_SCOPE["owner"])==AMOS
            # A foreign owner makes the real native P0d CLEAR refuse.
            assert scope_call(rec,meta,"clear_offset",
                              owner=AMOS+0x2000)==0
            assert rec.get(sc+FLIP_SCOPE["owner"])==AMOS
            assert rec.get(sc+FLIP_SCOPE["mirror"])==variant
            return rec,sc,variant

        # On End/Close, authentically disarm the P0d borrower,
        # WaitBlit then FreeMem via the ORIGINAL canonical P2b retire,
        # scrub the 104B scope, and only then complete P5tb teardown.
        rec,sc,variant=borrowed_chip()
        rec.pending_dma=True
        waits,frees=rec.waits,rec.chip_frees
        assert source_close(rec)
        done_tb(rec)
        assert rec.waits>=waits+1 and rec.chip_frees>=frees+1
        assert variant not in rec.chip_live and not rec.pending_dma
        assert rec.get(sc+FLIP_SCOPE["magic"])==FLIP_MAGIC
        assert bytes(rec.uc.mem_read(sc+4,100))==bytes(100)
        checks+=7

        # Failure AFTER disarming: no FreeMem without valid graphics
        # library; persist trusted B7 mirror and retry on restored OS.
        retry,sc2,variant2=borrowed_chip()
        state=retry.get(AMOS+STATE_A5)
        gfx=retry.get(state+8)
        retry.put(state+8,0)
        frees=retry.chip_frees
        assert not source_close(retry)
        assert retry.get(sc2+FLIP_SCOPE["owner"])==0
        assert retry.get(sc2+FLIP_SCOPE["mirror"])==variant2
        assert variant2 in retry.chip_live and retry.chip_frees==frees
        assert retry.get(retry.real_state)!=0 and not retry.snap_frees
        retry.put(state+8,gfx)
        retry.pending_dma=True
        assert source_close(retry)
        done_tb(retry)
        assert retry.chip_frees>=frees+1
        assert variant2 not in retry.chip_live and not retry.pending_dma
        assert bytes(retry.uc.mem_read(sc2+4,100))==bytes(100)
        checks+=11

        # The SAME authenticated P0d CLEAR-refused Chip receipt must also
        # retire through the real AMOS End callback, not just explicit Close.
        end_rec,end_scope,end_variant=borrowed_chip()
        end_rec.pending_dma=True
        waits,frees=end_rec.waits,end_rec.chip_frees
        invoke_tb(end_rec,CALLBACK,callback=True)
        done_tb(end_rec)
        assert end_rec.waits>=waits+1 and end_rec.chip_frees>=frees+1
        assert end_variant not in end_rec.chip_live and not end_rec.pending_dma
        assert end_rec.get(end_scope+FLIP_SCOPE["magic"])==FLIP_MAGIC
        assert bytes(end_rec.uc.mem_read(end_scope+4,100))==bytes(100)
        checks+=7

        # A temporary graphics.library loss after End disarms the P0d
        # borrower must preserve the descriptor for a SECOND real End.
        end_retry,end_scope2,end_variant2=borrowed_chip()
        state=end_retry.get(AMOS+STATE_A5)
        gfx=end_retry.get(state+8)
        end_retry.put(state+8,0)
        frees=end_retry.chip_frees
        invoke_tb(end_retry,CALLBACK,callback=True)
        assert end_retry.get(end_scope2+FLIP_SCOPE["owner"])==0
        assert end_retry.get(end_scope2+FLIP_SCOPE["mirror"])==end_variant2
        assert end_variant2 in end_retry.chip_live
        assert end_retry.chip_frees==frees
        assert end_retry.get(end_retry.real_state)!=0
        assert not end_retry.snap_frees
        end_retry.put(state+8,gfx)
        end_retry.pending_dma=True
        waits=end_retry.waits
        invoke_tb(end_retry,CALLBACK,callback=True)
        done_tb(end_retry)
        assert end_retry.waits>=waits+1
        assert end_retry.chip_frees>=frees+1
        assert end_variant2 not in end_retry.chip_live
        assert not end_retry.pending_dma
        assert bytes(end_retry.uc.mem_read(end_scope2+4,100))==bytes(100)
        checks+=13

        fault,scope2,owner2=prepared(layout,parts,meta,b7_source)
        assert set_priority(fault,PRIORITY_SET,2)==1
        for ident,mode in ((1,1),(65,2),(128,3)):
            assert set_flip(fault,FLIP_SET,ident,mode)==1
        front=fault.get(DB+8);shown=fault.bitmap_bytes(front)
        # Actual source B7 Safe event after one Bob was painted.
        safe_blit=fault.entry+fault.labels["explicit_safe_blit_entry"]
        paints=[0]
        def fail_second(uc,pc,size,user):
            paints[0]+=1
            if paints[0]==2:
                fault.safe=False
                fault.put(DB+20,3)
        h=fault.uc.hook_add(UC_HOOK_CODE,fail_second,
                           begin=safe_blit,end=safe_blit)
        try:
            assert bounded_swap(fault,SWAP)==0
        finally:
            fault.uc.hook_del(h)
        assert paints[0]==2
        assert fault.get(DB+8)==front
        assert fault.bitmap_bytes(front)==shown
        assert fault.status()==DIRTY
        assert fault.get(AMOS+0x1cc)==fault.get(AMOS+0x1d0)==owner2
        assert fault.get(scope2+4)==0
        assert bounded_swap(fault,SWAP)==0
        # After real partial paint + P0d refusal, B5 DIRTY protects
        # visible front and AutoSwap. The original source P5tb End
        # callback must still be able to quiesce B7/OS, retire the
        # two original B8 snapshots, and restore the old AGA End pair.
        # This does NOT simulate a refused P0d CLEAR: that remaining
        # debt requires a separate durable Chip receipt.
        fault.safe=True
        invoke_tb(fault,CALLBACK,callback=True)
        done_tb(fault)
        assert not fault.snap_allocs and len(fault.snap_frees)==2
        assert not fault.island_live and fault.island_frees==1
        checks+=12
    print("G5_015_SOURCE_P5X_AUTOSWAP_PRIORITY_FLIP_END_LINKED_MC68020_CPU_PASS",
          checks,dict(layouts=2,auto0_source_swap=True,auto1_priority=(0,2),
          flip=(0,1,2,3),source_B7=True,physical_pages=2,
          source_P5tb_end_rearmed=True,scope_104_byte_guard_refusal=True,
          actual_refused_CLEAR_recovers_Chip=True,
          transient_retire_failure_retried=True,
          actual_WaitBlit_before_FreeMem=True,
          source_P5y_close_retired=True,
          source_dirty_end_retired=True,source_chip_end_retired=True,
          source_chip_end_retry=True,dirty_prevents_publication=True,
          public_tokens_unchanged=True,source_patch_bytes=12,
          installable=False,gates="MODELED CPU; B/C/D/REAL DMA NOT EXECUTED"),
          flush=True)
    return checks
