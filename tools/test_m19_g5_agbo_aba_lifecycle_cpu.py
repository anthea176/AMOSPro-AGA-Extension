#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5 AGBO ABA and Chip cache lifetime: targeted native MC68020 diagnostics.

Execute original source-pinned P0f stamp and a source-derived G5 full-registry
candidate. AMOS/Exec/Gfx are *simulated*. The same-address reincarnation is
an EXPLICITLY FORCED ALLOCATOR FIXTURE, not an observed AmigaOS allocator
behaviour. Do not equate interpreted/compiled address layouts with Gates B/C.
Nothing is written to dist/, LAST_GOOD, banks or protected AMOS tests.

The forced ABA alias is a KNOWN FAIL-OPEN CAPABILITY, not a PASS of ABA safety.
"""
from __future__ import annotations

from unittest.mock import patch

from build_m19_p0b_masks_in_memory import build as build_masks
from build_m19_p0c_screen_close_in_memory import build as build_p0c
from m19_g5_agbo_registry_full_source import source_pair, extended_p0j_pair
from m19_p0a_multi_bob_abk import parse_payload
from test_m19_p0a_r88_bank_gate_a import HEAD
from test_m19_p0f_bank_stamp_native import StampMachine, SENTINEL
from test_m19_p0f_object_identity_native import IdentityMachine, CANARY
import test_m19_p0c_bank_registry_native as registry_fixture
import test_m19_p0j_explicit_bank_stage_gate_a as explicit_fixture

BOBS_NAME = b"AGABOBS "


def reincarnate_in_same_address(m, bank: int = 10) -> tuple[int, bytes]:
    """Mock Erase + different Reserve/Load reusing the *same* 24-byte node.

    Preserves bank number, payload length, AGBO generation and Cur_Banks head
    by construction, while replacing one *valid* pixel bit with a different
    value. Every published stamp field is unchanged. This demonstrates why
    those fields are insufficient as an allocation-epoch identity.
    """
    node = m.find(bank)
    assert node != 0 and m.get(HEAD) == node, "requires sole head bank"
    old = m.bank_payload(bank)
    size = m.get(node + 4)
    head = m.get(HEAD)
    old_generation = m.get(node + 24 + 24)
    assert size == 16 + len(old)
    assert parse_payload(old).generation == old_generation
    data_offset = m.get(node + 24 + 16)
    assert 32 <= data_offset < len(old)
    mutated = bytearray(old)
    mutated[data_offset] ^= 0x80  # pixel 0, bit7, inside the legal image width
    changed = bytes(mutated)
    assert changed != old
    assert parse_payload(changed).generation == old_generation
    assert parse_payload(changed).images != parse_payload(old).images

    # An Erase removes the bank from the AMOS list. No implicit callback is
    # invented: actual Lst.Del/Reserve/Load hooks are out of scope here.
    m.put(HEAD, 0)
    assert m.find(bank) == 0
    assert node in m.alive
    m.alive.remove(node)

    # Recreate an AMOS DATA-bank node *at the same address*. The mock makes
    # allocator reuse deterministic, instead of asserting an OS will do so.
    m.uc.mem_write(node, bytes(24 + len(old)))
    m.put(node, 0)
    m.put(node + 4, size)
    m.put(node + 8, bank)
    m.uc.mem_write(node + 12, b"\x00\x01\x00\x00")
    m.uc.mem_write(node + 16, BOBS_NAME)
    m.uc.mem_write(node + 24, changed)
    m.alive.add(node)
    m.put(HEAD, node)

    assert m.get(HEAD) == head and m.find(bank) == node
    assert m.get(node + 24 + 24) == old_generation
    assert len(m.bank_payload(bank)) == len(old)
    assert parse_payload(m.bank_payload(bank)).images != parse_payload(old).images
    return node, old


def stamp_aba_case(source: bytes, layout: str) -> int:
    m = StampMachine(source, layout)
    assert m.run_select(10) == 1
    assert m.run_get(1, 4, 5, 20, 8) == 1
    status, original = m.stamp("capture", bank=10)
    assert status == 1
    assert m.stamp("verify", bank=10, data=original) == (1, original)
    oldnode = m.find(10)

    # Ordinary Get-replacement allocates another AMOS bank and changes ptr.
    assert m.run_get(1, 6, 6, 19, 9) == 1
    assert m.find(10) != oldnode
    assert m.stamp("verify", bank=10, data=original) == (0, original)
    status, current = m.stamp("capture", bank=10)
    assert status == 1 and current != original

    # An actual Erase condition with no bank visible refuses capture/verify.
    node = m.find(10)
    m.put(HEAD, 0)
    assert m.stamp("verify", bank=10, data=current) == (0, current)
    assert m.stamp("capture", bank=10) == (0, SENTINEL)
    m.put(HEAD, node)

    # Forced ABA with the SAME pointer/generation/size/head: source pixels
    # are different, yet the original stamp STILL verifies. This is
    # intentionally an observed LIMITATION, not a safety success.
    reincarnate_in_same_address(m)
    assert m.stamp("verify", bank=10, data=current) == (1, current), (
        layout, "expected stamp ABA false positive did not reproduce"
    )

    # Generation and list-head changes remain detectable independently.
    generation = m.get(node + 24 + 24)
    m.put(node + 24 + 24, generation + 1)
    assert m.stamp("verify", bank=10, data=current) == (0, current)
    m.put(node + 24 + 24, generation)
    assert m.stamp("verify", bank=10, data=current) == (1, current)
    print("G5_P0F_ABA_ALIAS_REPRODUCED",layout,
          "forced same pointer, head, size and generation;",
          "changed pixels ACCEPTED by stamp; UNSAFE for epoch identity",
          flush=True)
    return 8



def persistent_bob_identity_aba_case(source: bytes, layout: str) -> int:
    """A P0f persistent object can also alias a reincarnated source bank."""
    m = IdentityMachine(source,layout)
    assert m.run_select(10) == 1
    assert m.run_get(1,4,5,20,8) == 1
    m.activate_aga_state()
    assert m.identity("bind",ident=1,bank=10,image=1,x=40,y=30)[0] == 1
    before=m.identity("check",ident=1)
    assert before[0] == 1
    assert m.shadows()[:16] != bytes(16)
    node=m.find(10)
    m.put(HEAD,0)
    assert m.identity("check",ident=1) == (0,CANARY)
    m.put(HEAD,node)

    reincarnate_in_same_address(m)
    assert m.identity("check",ident=1) == before, (
        layout,"expected P0f Bob identity ABA alias did not reproduce"
    )
    print("G5_P0F_PERSISTENT_BOB_ABA_ALIAS_REPRODUCED",layout,
          "source image changed; P0f object still accepted unchanged stamp",
          flush=True)

    # Real P0e reset + P0f shadow-table clear reliably refuse stale object.
    assert m.relay_call("reset")[0] == 1
    assert m.identity("check",ident=1) == (0,CANARY)
    assert m.identity("clear")[0] == 1
    assert m.shadows() == bytes(64*16)
    return 7


def registry_aba_case(binary: bytes, fixed: bytes, labels: dict,
                      layout: str) -> int:
    with patch.object(registry_fixture, "emit_bank_registry",
                      return_value=(fixed, labels)):
        m = registry_fixture.RegistryMachine(binary, layout)
    assert m.native == fixed
    assert m.run_select(10) == 1
    assert m.run_get(1, 4, 5, 20, 8) == 1
    assert m.call("registry_prepare_entry", bank=10) == 1
    assert m.call("registry_lookup_entry", bank=10) == 1
    before = m.nodes()[10]
    chip = before[1][0]
    saved = bytes(m.uc.mem_read(chip, before[1][1]))

    # Normal capture writes a freshly allocated bank: source identity
    # changes and stale Chip must not become visible again.
    assert m.run_get(1, 4, 5, 20, 9) == 1
    assert m.call("registry_lookup_entry", bank=10) == 0
    assert m.nodes()[10] == before
    assert chip in m.chip_live
    m.chip_fail = True
    assert m.call("registry_prepare_entry", bank=10) == 0
    assert m.nodes()[10] == before
    assert chip in m.chip_live
    m.chip_fail = False
    m.pending_dma = True
    assert m.call("registry_prepare_entry", bank=10) == 1
    assert not m.pending_dma
    assert chip not in m.chip_live
    assert m.call("registry_lookup_entry", bank=10) == 1
    refreshed = m.nodes()[10]
    old_chip = refreshed[1][0]
    assert old_chip in m.chip_live
    assert bytes(m.uc.mem_read(old_chip, refreshed[1][1])) != saved

    # Erase visibility alone must fail closed even when a Chip cache exists.
    current_node = m.find(10)
    m.put(HEAD, 0)
    assert m.call("registry_lookup_entry", bank=10) == 0
    assert old_chip in m.chip_live
    m.put(HEAD, current_node)

    # Exact same-address reuse cannot be distinguished without an epoch:
    # lookup returns success for the old cached pixels after source changed.
    reincarnate_in_same_address(m)
    assert m.run_select(10) == 1
    assert m.call("registry_lookup_entry", bank=10) == 1, (
        layout, "expected P0c ABA cache alias did not reproduce"
    )
    assert m.nodes()[10] == refreshed
    raw = parse_payload(m.bank_payload(10))
    chip_now = bytes(m.uc.mem_read(old_chip, refreshed[1][1]))
    new_pixels = b"".join(im.planes + (im.mask or b"") for im in raw.images)
    assert chip_now != new_pixels, "ABA should demonstrate stale Chip pixels"
    print("G5_P0C_ABA_STALE_CHIP_REPRODUCED", layout,
          "P0c lookup accepted old Chip for changed source at same address;",
          "mock-forced ABA only; requires lifecycle/epoch fix",flush=True)

    # Once explicitly restaged, old Chip is waited on and freed.
    m.pending_dma = True
    assert m.call("registry_prepare_entry", bank=10) == 1
    assert not m.pending_dma
    assert old_chip not in m.chip_live
    now = m.nodes()[10]
    assert bytes(m.uc.mem_read(now[1][0], now[1][1])) == new_pixels

    # Explicit Free must wait for DMA and never read erased AMOS source.
    m.put(HEAD, 0)
    m.pending_dma = True
    assert m.call("registry_free_entry", bank=10, gfx=0) == 0
    assert m.pending_dma and now[1][0] in m.chip_live
    assert m.call("registry_free_entry", bank=10) == 1
    assert not m.pending_dma
    assert not m.chip_live and not m.metadata
    assert m.root() == (0, 0)
    assert m.call("registry_free_entry", bank=10) == 1
    assert m.call("registry_close_entry") == 1
    assert m.call("registry_close_entry") == 1
    assert m.metadata_allocs == m.metadata_frees
    # The mock counts the deliberately failed AllocVec ATTEMPT in chip_allocs;
    # it never acquired a buffer, hence no matching FreeVec is expected.
    assert m.chip_allocs == m.chip_frees + 1 and not m.chip_live
    print("G5_P0C_FREE_AFTER_ERASE_PASS", layout,
          "failed Gfx preserved; WaitBlit before Free; idempotent",
          flush=True)
    return 22



def explicit_bank_aba_case(source: bytes, fixed: bytes, labels: dict,
                           layout: str) -> int:
    """P0j explicit cached prepare can repeat the stale hit without restaging."""
    with patch.object(explicit_fixture,"emit_explicit_bank_stage",
                      return_value=(fixed,labels)):
        m=explicit_fixture.StageMachine(source,layout)
    assert m.stage_source == fixed
    assert m.run_select(10) == 1
    assert m.run_get(1,4,5,20,8) == 1
    m.activate_aga_state()
    m.configure_real_state()
    selection=m.selected_triple()
    assert m.stage(10) == 1
    ok,old=m.lookup(10)
    assert ok == 1
    chip=int.from_bytes(old[8:12],"big")
    count=int.from_bytes(old[12:16],"big")
    old_pixels=bytes(m.uc.mem_read(chip,count))
    old_allocs=m.chip_allocs
    oldnode=m.find(10)
    m.put(HEAD,0)
    assert m.lookup(10)[0] == 0
    m.put(HEAD,oldnode)

    reincarnate_in_same_address(m)
    assert m.lookup(10)[0] == 1
    new_pixels=b"".join(im.planes+(im.mask or b"")
                        for im in parse_payload(m.bank_payload(10)).images)
    assert new_pixels != old_pixels
    assert bytes(m.uc.mem_read(chip,count)) == old_pixels
    assert m.stage(10) == 1, (layout,"P0j stage cached alias test")
    assert m.chip_allocs == old_allocs, (
        layout,"P0j unexpectedly restaged same-address ABA source"
    )
    assert bytes(m.uc.mem_read(chip,count)) != new_pixels
    assert m.selected_triple() == selection
    assert not m.explicit_shadow_writes
    print("G5_P0J_EXPLICIT_ABA_STALE_HIT_REPRODUCED",layout,
          "lookup and prepare reuse prior Chip buffer after forced ABA",
          "without changing global selected bank",flush=True)
    m.pending_dma=True
    assert m.call("registry_close_entry") == 1
    assert not m.pending_dma
    assert not m.chip_live and not m.metadata
    assert m.root() == (0,0)
    assert m.chip_allocs == m.chip_frees
    assert m.metadata_allocs == m.metadata_frees
    return 11


def registry_close_reopen_case(binary: bytes, fixed: bytes, labels: dict,
                               layout: str) -> int:
    with patch.object(registry_fixture, "emit_bank_registry",
                      return_value=(fixed, labels)):
        m = registry_fixture.RegistryMachine(binary, layout)
    for bank, rect in ((10, (4,5,20,8)), (11, (7,8,16,15))):
        assert m.run_select(bank) == 1
        assert m.run_get(1, *rect) == 1
        assert m.call("registry_prepare_entry", bank=bank) == 1
    assert set(m.nodes()) == {10,11} and len(m.chip_live) == 2

    # Foreign AMOS owner cannot close someone else's current cache.
    m.pending_dma = True
    assert m.call("registry_close_entry", owner=0x50000) == 0
    assert m.pending_dma and len(m.chip_live) == 2
    assert m.call("registry_close_entry", gfx=0) == 0
    assert m.pending_dma
    # Original banks are removed from the mock AMOS list; Close does not
    # dereference their freed source pointers.
    m.put(HEAD, 0)
    assert m.call("registry_close_entry") == 1
    assert not m.pending_dma
    assert not m.chip_live and not m.metadata and m.root() == (0,0)
    assert m.metadata_allocs == m.metadata_frees
    assert m.chip_allocs == m.chip_frees
    assert m.call("registry_close_entry") == 1
    assert m.root() == (0,0)

    # Reopen on new bank allocation; no stale metadata survives Close.
    assert m.run_select(10) == 1
    assert m.run_get(1, 4, 5, 20, 8) == 1
    assert m.call("registry_prepare_entry", bank=10) == 1
    assert len(m.chip_live) == len(m.metadata) == 1
    assert m.root()[0] != 0
    assert m.call("registry_close_entry") == 1
    assert not m.chip_live and not m.metadata and m.root() == (0,0)
    assert m.metadata_allocs == m.metadata_frees
    assert m.chip_allocs == m.chip_frees
    print("G5_P0C_CLOSE_REOPEN_PASS",layout,
          "two-bank Close after Erase, foreign-owner guard,",
          "idempotent Close, next-screen fresh cache, balanced allocations",
          flush=True)
    return 16


def main() -> None:
    old, fixed, labels = source_pair()
    old_explicit,fixed_explicit,explicit_labels=extended_p0j_pair()
    assert old_explicit != fixed_explicit
    assert len(fixed) == len(old) and fixed != old
    binary, metadata = build_masks()
    assert metadata["sha256"] == (
        "f272a98a9d07eb66dc515fc4598b16f9fd64cb55d84c36ec29068f9f074a44d9")
    p0c, p0c_meta = build_p0c()
    assert p0c and p0c_meta
    total=0
    for layout in ("interpreted", "compiled"):
        total += stamp_aba_case(p0c,layout)
        total += persistent_bob_identity_aba_case(p0c,layout)
        total += registry_aba_case(binary,fixed,labels,layout)
        total += explicit_bank_aba_case(p0c,fixed_explicit,explicit_labels,layout)
        total += registry_close_reopen_case(binary,fixed,labels,layout)
    print("G5_AGBO_ABA_AND_CHIP_LIFETIME_GATE_A_COMPLETE",total,
          "assertion groups; ABA limitation REPRODUCED on deterministic mock,",
          "normal replacements and Free/Close PASS native MC68020;",
          "source-only G5 257-bank guard candidate;",
          "per-object P0f identity ABA diagnosed; End tested separately in original P0j End CPU suite;",
          "NO Runtime/real Compiler/physical Amiga",flush=True)


if __name__ == "__main__":
    main()
