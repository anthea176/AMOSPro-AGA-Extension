#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""G5-P5d-b: source-pinned 128-slot P0f identity with guarded P5d objects.

Private source composition only: 128 stamps x 16 bytes, object pointer in
Exec-owned 3072-byte island. AGA bridge and public P1e/P2d/B8/Close are NOT
rewired. Never claim this P0f preview as an installed/linked .Lib.
"""
from __future__ import annotations

from hashlib import sha1, sha256
from pathlib import Path
from types import ModuleType
import sys

from m19_g5_object_lifecycle_probe import emit as emit_lifecycle, COUNT
from m19_p0e_object_table_emit import emit_object_table as emit_original_object
from m19_p0f_object_identity_emit import (
    emit_object_identity as emit_original_identity,
    AGA_CORE, STAMP, STAMP_BYTES,
)

ROOT = Path(__file__).resolve().parents[1]
P0F_PIN = "3e629b3478c36e72277d054fa0c230c5eb66fb5f"
OLD = 64
assert COUNT == 128 and STAMP_BYTES == 16


def emit() -> tuple[bytes, dict[str, int], dict]:
    obj, object_labels = emit_lifecycle()
    old_obj, old_obj_labels = emit_original_object()
    old_identity, old_labels = emit_original_identity()
    assert len(old_obj) == 2332 and len(obj) == 1446
    assert old_obj_labels["object_put_entry"] == 0
    assert len(old_identity) == old_labels["identity_stamp_table"] + OLD * STAMP_BYTES

    path = ROOT / "tools/m19_p0f_object_identity_emit.py"
    source_bytes = path.read_bytes()
    blob = sha1(b"blob " + str(len(source_bytes)).encode() +
                b"\0" + source_bytes).hexdigest()
    assert blob == P0F_PIN, ("historical P0f emitter changed", blob)
    text = source_bytes.decode("utf8")
    assert text.count("len(OBJ)==2332") == 1

    # Restrict the replacement to a private, source-verified execution
    # of the pinned P0f emitter. The old module remains unchanged on disk.
    fake = ModuleType("m19_p0e_object_table_emit")
    fake.MAX_OBJECTS = COUNT
    fake.SLOT_BYTES = 24
    fake.emit_object_table = lambda: (obj, object_labels)
    backup = sys.modules.get(fake.__name__)
    try:
        sys.modules[fake.__name__] = fake
        namespace = {"__name__": "_g5_p5d_private_p0f",
                     "__file__": str(path)}
        text = text.replace("len(OBJ)==2332", "len(OBJ)==1446")
        exec(compile(text, str(path), "exec"), namespace)
        new_identity, new_labels = namespace["emit_object_identity"]()
        assert namespace["OBJ"] == obj
        assert namespace["MAX_OBJECTS"] == COUNT
        assert namespace["STAMP_TABLE_BYTES"] == COUNT * STAMP_BYTES
        assert namespace["AGA_CORE"] == AGA_CORE
    finally:
        if backup is None:
            del sys.modules[fake.__name__]
        else:
            sys.modules[fake.__name__] = backup

    assert new_identity.startswith(STAMP)
    assert old_identity.startswith(STAMP)
    assert new_labels["identity_stamp_table"] == old_labels["identity_stamp_table"]
    assert new_identity[new_labels["identity_stamp_table"]:] == bytes(COUNT * STAMP_BYTES)
    assert len(new_identity) - len(old_identity) == (COUNT - OLD) * STAMP_BYTES
    # Apart from capacity immediates, the P0f executable body MUST stay the
    # same size, with original stamp-capture/verify native source unchanged.
    end = old_labels["identity_stamp_table"]
    differences = [i for i in range(end)
                   if old_identity[i] != new_identity[i]]
    assert 1 <= len(differences) <= 16, differences
    assert new_labels["identity_old_object_put"] == (
        -len(AGA_CORE) - len(obj) + object_labels["object_put_entry"]
    )
    assert new_labels["identity_old_object_read"] == (
        -len(AGA_CORE) - len(obj) + object_labels["object_read_entry"]
    )
    assert all(-32768 <= new_labels[name] <= 32767 for name in (
        "identity_old_object_put", "identity_old_object_read"))
    # Structural estimate only. No full AP20 replacement or PCI6 proof.
    source_only_core = 64042 - len(old_obj) + len(obj) + (
        len(new_identity) - len(old_identity)
    )
    return new_identity, new_labels, dict(
        pinned_identity_blob=P0F_PIN,
        guarded_p0e_bytes=len(obj),
        identity_bytes=len(new_identity),
        object_id_max=COUNT,
        stamp_slots=COUNT,
        stamp_bytes=COUNT * STAMP_BYTES,
        p0f_code_differences=differences,
        group_CORE145_arithmetic_only=source_only_core,
        group_limit=65534,
        margin_arithmetic_only=65534 - source_only_core,
        p0f_sha256=sha256(new_identity).hexdigest(),
        public_api="NOT LINKED; P1e/P2d/B8/Close still 64",
        qualification="P0f SOURCE ONLY; gates B/C/D not executed",
    )


if __name__ == "__main__":
    print("G5_P5D_P0F_128_STAMPS_SOURCE", emit()[2], flush=True)
