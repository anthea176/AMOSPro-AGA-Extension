#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G6 owner/epoch model, NOT native OS locking or an AMOS validation.

Check the authenticated R18/G6 *source* ordering, then test a proposed
private-resource transaction. A successful test does NOT prove that an
external Intuition RethinkDisplay cannot invalidate OS-owned structures.
No Lib, no native code emission, no Copper DMA, no AP20 modifications.
"""
import ast
from dataclasses import dataclass
from pathlib import Path
import unittest


@dataclass(frozen=True)
class Ticket:
    owner: int
    generation: int
    sequence: int


class OwnerViolation(RuntimeError):
    pass


class OwnedCopper:
    """Cooperative extension-side lease; DOES NOT serialize AmigaOS."""
    def __init__(self, owner_id):
        self.owner_id = owner_id
        self.generation = 0
        self.sequence = 0
        self.state = "idle"
        self.payload = None
        self.published = None
        self.leases = set()
        self.free_count = 0
        self.external_version = 0
        self.known_external_version = 0

    def on(self, instructions):
        if self.state != "idle" or self.leases:
            raise OwnerViolation("cannot publish while active or retiring")
        self.generation += 1
        self.payload = bytearray(instructions)
        self.published = bytes(instructions)
        self.known_external_version = self.external_version
        self.state = "active"

    def append(self, value):
        if self.state != "idle":
            raise OwnerViolation("active or sealed Copper list")
        raise OwnerViolation("model does not build real CopIns")

    def begin_sprite(self):
        if self.state != "active" or self.payload is None:
            return None
        if self.payload != self.published:
            self.retire()
            return None
        self.sequence += 1
        ticket = Ticket(self.owner_id, self.generation, self.sequence)
        self.leases.add(ticket)
        return ticket

    def commit_allowed(self, ticket):
        return (ticket in self.leases
                and ticket.owner == self.owner_id
                and ticket.generation == self.generation
                and self.state == "active"
                and self.payload is not None
                and self.payload == self.published)

    def release(self, ticket):
        if ticket not in self.leases:
            raise OwnerViolation("unknown, duplicate or stale lease")
        self.leases.remove(ticket)
        if self.state == "retiring" and not self.leases:
            self._free()

    def retire(self):
        if self.state == "idle":
            return
        self.state = "retiring"   # revoke before release of any allocation
        if not self.leases:
            self._free()

    off = retire
    close = retire
    end = retire

    def _free(self):
        assert self.state == "retiring" and not self.leases
        self.payload = self.published = None
        self.state = "idle"
        self.free_count += 1

    def external_rethink_display(self):
        """Uncooperative Intuition mutation, beyond extension's lease."""
        self.external_version += 1

    def os_coherency_proven(self):
        return self.external_version == self.known_external_version


def source_function(source, name):
    tree = ast.parse(source)
    matched = [n for n in tree.body if isinstance(n, ast.FunctionDef)
               and n.name == name]
    assert len(matched) == 1, name
    return ast.get_source_segment(source, matched[0])


def verify_actual_source(root):
    r18 = (root / "tools/build_m7_copper_raster_r18.py").read_text()
    cap = (root / "tools/m19_g6_copper_capacity_source.py").read_text()
    relative = (root / "tools/m19_g6_rgb4_relative_source.py").read_text()
    ucop = (root / "tools/m19_g6_alpha21_ucopins_native_source.py").read_text()
    on = source_function(r18, "emit_on")
    off = source_function(r18, "emit_off")
    append = source_function(r18, "emit_append")
    assert 'owned(c, require_unsealed=True)' in append
    assert 'FLAG_ACTIVE | FLAG_SEALED' in source_function(r18, "owned")
    assert (on.index('c.imm("or", FLAG_ACTIVE')
            < on.index('c.call_os(INTUI_MAKESCREEN)')
            < on.index('c.call_os(INTUI_RETHINK)'))
    assert (off.index('c.move(I(0), M(4, SC_UCOPINS))')
            < off.index('c.call_os(INTUI_MAKESCREEN)')
            < off.index('c.call_os(INTUI_RETHINK)')
            < off.index('c.call_os(GFX_WAITTOF)')
            < off.index('c.call_os(GFX_FREECOPLIST)')
            < off.index('c.call_os(EXEC_FREEMEM)'))
    assert "CAPACITY = 1024" in cap and "large.COUNT_MAX = CAPACITY" in cap
    assert "g6_pin:" in relative
    for label, jump in (("g6_off:", "G6_ORIGINAL_OFF"),
                        ("g6_close:", "G6_ORIGINAL_CLOSE"),
                        ("g6_end:", "G6_ORIGINAL_END")):
        assert relative.count(label) == 1
        body = relative.split(label, 1)[1].split("\ng6_", 1)[0]
        assert "clr.l" in body and body.index("clr.l") < body.index(jump)
    guard = ucop.split('G6_UCOPINS_GUARD = r"""', 1)[1].split('"""', 1)[0]
    assert "addi.w #558" not in guard
    return 7


class TestModel(unittest.TestCase):
    def setUp(self):
        self.o = OwnedCopper(22)
        self.o.on(bytes([0, 0x18, 0, 0xF0, 0x0F, 0x00]))

    def test_normal_sprite_and_off(self):
        t = self.o.begin_sprite()
        self.assertTrue(self.o.commit_allowed(t))
        self.o.release(t)
        self.o.off()
        self.assertEqual(self.o.free_count, 1)

    def test_off_during_lease_revokes_and_defers_free(self):
        t = self.o.begin_sprite()
        self.o.off()
        self.assertFalse(self.o.commit_allowed(t))
        self.assertEqual(self.o.free_count, 0)
        self.o.release(t)
        self.assertEqual(self.o.free_count, 1)

    def test_close_during_lease_is_not_premature_free(self):
        t = self.o.begin_sprite()
        self.o.close()
        self.assertEqual(self.o.free_count, 0)
        self.assertFalse(self.o.commit_allowed(t))
        self.o.release(t)
        self.assertEqual(self.o.state, "idle")

    def test_rebuild_while_borrowed_waits_for_retirement(self):
        t = self.o.begin_sprite()
        self.o.retire()
        with self.assertRaises(OwnerViolation):
            self.o.on(b"new")
        self.o.release(t)
        self.o.on(b"new")
        self.assertEqual(self.o.generation, 2)

    def test_aba_same_contents_cannot_revalidate_old_ticket(self):
        t = self.o.begin_sprite()
        self.o.release(t)
        original = bytes(self.o.payload)
        self.o.off()
        self.o.on(original)
        self.assertFalse(self.o.commit_allowed(t))

    def test_content_change_revokes_and_is_sticky(self):
        self.o.payload[5] ^= 1
        self.assertIsNone(self.o.begin_sprite())
        self.assertEqual(self.o.state, "idle")
        self.assertEqual(self.o.free_count, 1)

    def test_append_active_refused(self):
        with self.assertRaises(OwnerViolation):
            self.o.append(b"x")

    def test_repeated_close_no_double_free(self):
        self.o.close()
        self.o.close()
        self.assertEqual(self.o.free_count, 1)

    def test_foreign_owner_ticket_refused(self):
        t = self.o.begin_sprite()
        self.assertFalse(self.o.commit_allowed(Ticket(23, t.generation, t.sequence)))
        self.o.release(t)

    def test_external_rethink_race_remains_unsafe(self):
        t = self.o.begin_sprite()
        self.o.external_rethink_display()
        self.assertTrue(self.o.commit_allowed(t))  # negative witness
        self.assertFalse(self.o.os_coherency_proven())
        print("G6_OS_EXTERNAL_RETHINK_UNPROTECTED_WITNESS", flush=True)
        self.o.release(t)

    def test_independent_simulated_owners(self):
        other = OwnedCopper(42)
        other.on(bytes(self.o.payload))
        t = other.begin_sprite()
        self.o.off()
        self.assertTrue(other.commit_allowed(t))
        other.release(t)
        other.close()
        self.assertEqual((self.o.free_count, other.free_count), (1, 1))


class TestLiveSource(unittest.TestCase):
    def test_r18_private_g6_ordering(self):
        num = verify_actual_source(Path(__file__).resolve().parents[1])
        self.assertEqual(num, 7)
        print("G6_OS_OWNER_SOURCE_CONTRACT_PASS", num, "source invariants", flush=True)


if __name__ == "__main__":
    unittest.main(verbosity=2)
