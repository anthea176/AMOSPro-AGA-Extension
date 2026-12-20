#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Append two AP20 functions to the verified alpha.28 in RAM only."""
import argparse
from hashlib import sha256
from pathlib import Path
from struct import pack
import subprocess
from tempfile import TemporaryDirectory

from audit_ap20 import inspect, parse, token, token_role_issues, walk_tokens
from ap20_v2_island_dispatch import pc16_displacements
from compiler_bridge_v2_probe import DISPATCH_V2
from compiler_relocation import GETP, RBSR, repack_ap20, unpack_ap20

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "src/native/primitives/AMOS_BRIDGE_MC68020.s"
PARENT_SHA = "393aed699fdb802e1994b68b6e2b929a9b50619cc3f4d4965393813c75cd3fb9"
KERNEL_SHA = "f2dffdf6210c50cfabdfaf6c84a445529c9b4f89ca006d7da06ec7901a5ef634"
LINE, QUAD, GROUP = 264, 266, 267
COMMANDS = (("aga blit line", LINE, 5, 0), ("aga blit quad", QUAD, 9, 4))


def check_parent(raw):
    if len(raw) != 203680 or sha256(raw).hexdigest() != PARENT_SHA:
        raise ValueError("Expected the promoted alpha.28")


ALPHA29_SHA = "3f3cc184aa99ae7024d8db885a2fd79359738780e37c55b62b96e371bef1a6a4"
ALPHA30_SHA = "6f303b9c4d5d69f62b272a969d40b5a4cc9de8ae2574703b52d16f4d0829cac6"
ALPHA31_SHA = "038162c55412a418cb6d27a9cd2ca47e7eb392b8546de91ed0b46407fc335ba4"
ALPHA32_SHA = "9748e1fad408aaee3e4916934485c21c63f33eb5dae08376e72c10b6a34c293c"
ASC32_SHA = "75d490e8b1e5c5151473ccc2c6a5181e7fc8e20850c771dc9fc48cc33e9c8f91"
ASC31_SHA = "9e9bc4ca451b16bdfe6a88a6b8a591fe64f4fb0b1e87384eb861f61246e728a5"
ASC_SHA = "542f50dd985c7655ac369e083a3a9fc2c7b2f2a803bce6e2877e13e5f27cec44"


def active():
    """Read the frozen build parent, independently of the test slot."""
    raw = (ROOT / "dist/AMOSPro_AGA_LAST_GOOD.Lib").read_bytes()
    check_parent(raw)
    return raw


def assemble_file(vasm, source, *options):
    # Only the raw 68020 object is temporary. No HUNK is written.
    with TemporaryDirectory() as work:
        obj = Path(work) / "bridge.bin"
        subprocess.run([vasm, "-Fbin", "-m68020", "-no-opt", "-quiet",
                        *options, "-o", obj, source], cwd=ROOT, check=True)
        return obj.read_bytes()


def assemble(vasm, *options):
    return assemble_file(vasm, SOURCE, *options)

def build(parent, vasm):
    if not __debug__:
        raise RuntimeError("AP20 structural checks require assertions")
    check_parent(parent)
    tokens, old, title = unpack_ap20(parent)
    assert len(old) == 263 and tokens.endswith(bytes(6))
    rows = list(walk_tokens(tokens))
    native = assemble(vasm)
    # Bind the default CPU Quad variant to the Gate A kernel, byte for byte.
    assert sha256(native[-1280:]).hexdigest() == KERNEL_SHA
    parts = old.copy()
    table = tokens[:-6]
    for name, entry, argc, offset in COMMANDS:
        assert len(parts) + 1 == entry and native[offset:offset+2] == b"\x60\x00"
        parts.extend((GETP, RBSR + pack(">HH", GROUP, offset) + b"\x4e\x75"))
        signature = "00" + ",0" * (argc - 1)
        rows.append(dict(offset=len(table), instruction=1, function=entry,
                         name=name, signature=signature))
        table += token(name, 1, entry, signature)
    table += bytes(6)
    assert list(walk_tokens(table)) == rows
    assert len(parts) == GROUP
    parts.append(DISPATCH_V2 + native)
    assert all(len(p) <= 65534 and not len(p) % 2 for p in parts)
    links = pc16_displacements(parts)
    previous = pc16_displacements(old)
    assert links.keys() - previous.keys() == {LINE, QUAD}
    assert previous.items() <= links.items()
    assert title.count(b"alpha.28") == 2
    title = title.replace(b"alpha.28", b"alpha.29")
    image = repack_ap20(parent, table, parts, title)
    assert unpack_ap20(image) == (table, parts, title)
    audit = inspect(parse(image))
    assert not audit["issues"] and not token_role_issues(audit["tokens"])
    signatures = [r for r in rows if r["signature"]]
    assert len(signatures) == 122 and len({r["name"] for r in signatures}) == 121
    return image, dict(bytes=len(image), sha256=sha256(image).hexdigest(),
                       parent=PARENT_SHA, growth=len(image)-len(parent),
                       native_bytes=len(native), line=LINE, quad=QUAD,
                       group=GROUP, units=len(parts), max_pc16=max(map(abs, links.values())),
                       test_only=True)


def build_p2(parent, vasm):
    previous, receipt = build(parent, vasm)
    assert receipt["sha256"] == ALPHA29_SHA
    table, parts, title = unpack_ap20(previous)
    native = assemble(vasm, "-DPRIM_P2=1")
    assert native[:-1494] == parts[GROUP][len(DISPATCH_V2):-1280]
    parts[GROUP] = DISPATCH_V2 + native
    title = title.replace(b"alpha.29", b"alpha.30")
    image = repack_ap20(previous, table, parts, title)
    assert unpack_ap20(image) == (table, parts, title)
    assert not inspect(parse(image))["issues"]
    assert sha256(image).hexdigest() == ALPHA30_SHA
    receipt.update(bytes=len(image), sha256=ALPHA30_SHA, parent=ALPHA29_SHA,
                   growth=len(image)-len(previous), native_bytes=len(native),
                   max_pc16=max(map(abs, pc16_displacements(parts).values())))
    return image, receipt


def build_p3a(parent, vasm):
    previous, receipt = build_p2(parent, vasm)
    assert receipt["sha256"] == ALPHA30_SHA
    table, parts, title = unpack_ap20(previous)
    native = assemble(vasm, "-DPRIM_P2=1", "-DPRIM_BLITTER=1",
                      "-DPRIM_HYBRID=1", "-DPRIM_MANAGED=1")
    parts[GROUP] = DISPATCH_V2 + native
    title = title.replace(b"alpha.30", b"alpha.31")
    image = repack_ap20(previous, table, parts, title)
    assert unpack_ap20(image) == (table, parts, title)
    audit = inspect(parse(image))
    assert not audit["issues"] and not token_role_issues(audit["tokens"])
    assert max(map(abs, pc16_displacements(parts).values())) < 32768
    assert len(parts) == 268
    assert sha256(image).hexdigest() == ALPHA31_SHA
    # All pre-existing AP20 units, tokens and dispatch entries remain identical.
    old_table, old_parts, _ = unpack_ap20(previous)
    assert table == old_table and parts[:GROUP] == old_parts[:GROUP]
    receipt.update(bytes=len(image), sha256=sha256(image).hexdigest(),
                   parent=ALPHA30_SHA, growth=len(image)-len(previous),
                   native_bytes=len(native),
                   max_pc16=max(map(abs, pc16_displacements(parts).values())))
    return image, receipt


CORE = 145
CORE31_SHA = "3a46f4a2b407b7910a77987a8c0b727463b88d4f0c6b7dd0e90d16ed1b95d44e"
DB_OPEN = ROOT / "src/native/m19_p2d/M19_UNIT142_BLOCK_00A80_MC68020.s"
DB_OPEN_SHA = "3cf437f232f7aed7384a3a19a2d6195e442d2ccc7dce2fdb04eb1114d6c3c98b"


P3B_OWNER = ROOT / "src/native/primitives/P3B_DBSTATE_OWNER_MC68020.s"


def patch_p3b_core(vasm, core):
    size = assemble_file(vasm, P3B_OWNER, "-DPRIM_P3B_SIZE_PATCH=1")
    call = assemble_file(vasm, P3B_OWNER, "-DPRIM_P3B_CALL_PATCH=1")
    owner = assemble_file(vasm, P3B_OWNER)
    assert core[0xa9c:0xa9e] == bytes.fromhex("7030") and len(size) == 2
    assert core[0xb40:0xb48] == bytes.fromhex("21400036254c0020") and len(call) == 8
    assert len(core) == 0xff60 and 0 < len(owner) <= 158 and not len(owner) % 2
    return core[:0xa9c] + size + core[0xa9e:0xb40] + call + core[0xb48:] + owner


def build_p3b(parent, vasm):
    previous, receipt = build_p3a(parent, vasm)
    assert receipt["sha256"] == ALPHA31_SHA
    table, parts, title = unpack_ap20(previous)
    old_parts = parts.copy()
    core = parts[CORE]
    assert len(core) == 65376 and sha256(core).hexdigest() == CORE31_SHA
    opened = assemble_file(vasm, DB_OPEN)
    assert sha256(opened).hexdigest() == DB_OPEN_SHA
    assert core[0xa80:0xb9e] == opened
    parts[CORE] = patch_p3b_core(vasm, core)
    native = assemble(vasm, "-DPRIM_P2=1", "-DPRIM_BLITTER=1",
                      "-DPRIM_HYBRID=1", "-DPRIM_P3B=1")
    parts[GROUP] = DISPATCH_V2 + native
    assert [i for i,(before,after) in enumerate(zip(old_parts,parts))
            if before != after] == [CORE, GROUP]
    assert all(len(p) <= 65534 and not len(p) % 2 for p in parts)
    title = title.replace(b"alpha.31", b"alpha.32")
    image = repack_ap20(previous, table, parts, title)
    assert unpack_ap20(image) == (table, parts, title)
    audit = inspect(parse(image))
    assert not audit["issues"] and not token_role_issues(audit["tokens"])
    assert len(parts) == 268
    assert sha256(image).hexdigest() == ALPHA32_SHA
    receipt.update(bytes=len(image), sha256=ALPHA32_SHA,
                   parent=ALPHA31_SHA, growth=len(image)-len(previous),
                   native_bytes=len(native), core_bytes=len(parts[CORE]),
                   max_pc16=max(map(abs, pc16_displacements(parts).values())))
    return image, receipt


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--vasm", type=Path, required=True)
    parser.add_argument("--p3a", action="store_true", help="Verify P3A by rebuilding twice in RAM")
    parser.add_argument("--p3b", action="store_true", help="Verify active P3B by rebuilding twice in RAM")
    args = parser.parse_args()
    assembler = args.vasm.resolve()
    parent = active()
    image, receipt = build_p2(parent, assembler)
    if build_p2(parent, assembler) != (image, receipt) or active() != parent:
        raise RuntimeError("Non-reproducible build or changed parent")
    if receipt["sha256"] != ALPHA30_SHA:
        raise RuntimeError("Test Lib differs from the approved alpha.30")
    print("PRIMITIVES_SOURCE_LINK_PASS", receipt)
    installed=(ROOT / "dist/AMOSPro_AGA.Lib").read_bytes()
    installed_sha=sha256(installed).hexdigest()
    if args.p3a or args.p3b or installed_sha in (ALPHA31_SHA, ALPHA32_SHA):
        candidate, p3 = build_p3a(parent, assembler)
        assert build_p3a(parent, assembler) == (candidate, p3)
        assert active() == parent
        if installed_sha == ALPHA31_SHA:
            assert installed == candidate
        print("PRIMITIVES_P3A_SOURCE_LINK_PASS", p3)
    else:
        assert (ROOT / "dist/AMOSPro_AGA.Lib").read_bytes() == image

    if args.p3b or installed_sha == ALPHA32_SHA:
        candidate, p3b = build_p3b(parent, assembler)
        assert build_p3b(parent, assembler) == (candidate, p3b)
        assert active() == parent
        assert installed == candidate and installed_sha == ALPHA32_SHA
        print("PRIMITIVES_P3B_SOURCE_LINK_PASS", p3b)
