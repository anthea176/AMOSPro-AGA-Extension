# AGA_NATIVE_MIN_CPU: MC68020
"""G3 source-only Aga Iff To Chunky for arbitrary indexed ILBM dimensions.

Derived from checked R80 emitter tools/c2p_r80_iff_chunky_emit.py (Git blob 5bc3cc5d3df411c32698639697bb7a3703eaec84).
Preserves the BMHD/CMAP/CAMG/BODY verified parser, no screen dependency,
the same AP20 ABI, source bank header/TypeOfMem checks, and two full
ByteRun1 preflight/decode passes before the first user-bank write.

NEW: 1..8 indexed planes, W/H from the ILBM, W*H checked vs the user
bank payload, dynamically allocated planar row scratch via Exec AllocVec,
byte-accurate last partial pixel row (including widths not multiple of 8),
and cleanup of all owned memory on every exit. No arbitrary max file bytes:
DOS signed sizes and Exec allocations remain protective. No installed Lib.
"""

from __future__ import annotations
from m68k_emit import Code, D, A, M, POST, I
from amos_main_abi import main_index, rjsr
from build_m5_generic import (
    STR, FORM, SIZE, DEPTH, MASK, COMP, RAWMODE, W, H, BODY, BS, WRITE, RB,
    ctx, begin, end, invoke, fail_if, read_file, inspect_file, cleanup,
)

BANK = rjsr(main_index("Bnk.GetAdr"))
BANKNO = 128
DEST = 132
DESTLEN = 136
ROWPTR = 144
PIXELS = 148
FRAME = 224
LVO_TYPEOFMEM = -534
LVO_ALLOCVEC = -684
LVO_FREEVEC = -690


def dbra(c, reg, label):
    c.word(0x51c8 | reg)
    c.fix.append((len(c.b), label))
    c.word(0)


def format_check(c):
    """No pixel destination writes during format validation."""
    begin(c, "format_check")
    c.imm("cmp", 0, ctx(MASK))
    fail_if(c, 6)
    c.move(ctx(DEPTH), D(0))
    c.imm("cmp", 1, D(0))
    fail_if(c, 13)
    c.imm("cmp", 8, D(0))
    fail_if(c, 14)
    # BMHD width/height are positive UWORDs in the shared M5 inspect.
    # MULU.W is exact for two 16-bit factors and yields 32-bit pixels;
    # reject signed overflow before any pointer or bank arithmetic.
    c.move(ctx(W), D(0))
    c.move(ctx(H), D(1))
    c.word(0xc0c1)             # MULU.W D1,D0 => ULONG W*H
    c.tst(D(0))
    fail_if(c, 15)             # <= 0 or signed overflow
    c.alu("cmp", ctx(DESTLEN), 0)
    fail_if(c, 2)              # W*H > caller-owned bank capacity
    c.move(D(0), ctx(PIXELS))
    c.move(ctx(RAWMODE), D(0))
    c.imm("and", 0x0c80, D(0))  # HAM / EHB / dual playfield
    fail_if(c, 6)
    end(c, "format_check")


def chunky_decode(c):
    """Two identical BODY passes: scan only, then materialize indices.

    ByteRun1 control 128 is a legal NOP. Every run is bounded to its own
    planar scanline; no packet can spill into the next plane. The second
    pass runs only once the entire first pass has accepted the BODY.
    """
    begin(c, "chunky_decode")
    c.move(ctx(BODY), A(0))
    c.move(A(0), D(0))
    c.alu("add", ctx(BS), 0)
    c.move(D(0), A(2))           # first byte beyond BODY
    c.move(ctx(DEST), A(1))     # first chunky destination pixel
    c.tst(ctx(WRITE))
    c.branch(7, "scan_start")
    # Clear the whole destination only after strict preflight succeeded.
    # Clear exactly W*H chunky pixels; LONG loop avoids DBRA's 65536
    # iteration wrap. Process final 1..3 bytes for any non-4 width.
    c.move(A(1), A(4))
    c.move(ctx(PIXELS), D(0))
    c.shift(0, 2)              # floor(W*H/4)
    c.tst(D(0))
    c.branch(7, "zero_tail")
    c.label("zero_longs")
    c.word(0x429c)             # CLR.L (A4)+
    c.quick(1, D(0), sub=True)
    c.branch(6, "zero_longs")
    c.label("zero_tail")
    c.move(ctx(PIXELS), D(0))
    c.imm("and", 3, D(0))
    c.tst(D(0))
    c.branch(7, "scan_start")
    c.label("zero_bytes")
    c.word(0x421c)             # CLR.B (A4)+
    c.quick(1, D(0), sub=True)
    c.branch(6, "zero_bytes")
    c.label("scan_start")
    c.move(ctx(H), D(4))
    c.quick(1, D(4), sub=True)  # real height, DBRA fits BMHD UWORD
    c.label("row_start")
    c.move(I(0), D(6))          # bitplane 0..depth-1
    c.label("plane_start")
    c.move(ctx(RB), D(7))      # word-aligned ILBM row bytes
    c.move(ctx(ROWPTR), A(3))  # allocated scratch (RB bytes)

    c.label("packet_start")
    c.tst(ctx(COMP))
    c.branch(7, "raw_packet")
    # A0 must point before BODY end before reading ByteRun1 opcode.
    c.move(A(0), D(0))
    c.alu("cmp", A(2), 0)
    fail_if(c, 4)
    c.move(I(0), D(1))
    c.move(POST(0), D(1), "b")
    c.imm("cmp", 128, D(1))
    c.branch(7, "packet_start")    # -128 is a no-op
    c.branch(2, "repeat_packet")   # 129..255
    c.quick(1, D(1))
    c.move(D(1), D(2))            # literal count 1..128
    c.branch(0, "literal_packet")
    c.label("raw_packet")
    c.move(D(7), D(2))            # exact remaining RAW row
    c.label("literal_packet")
    c.alu("cmp", D(7), 2)
    fail_if(c, 2)                 # packet crosses planar row
    c.move(A(2), D(0))
    c.alu("sub", A(0), 0)
    c.alu("cmp", D(2), 0)
    fail_if(c, 5)                 # truncated source
    c.alu("sub", D(2), 7)
    c.label("literal_loop")
    c.move(POST(0), POST(3), "b")
    c.quick(1, D(2), sub=True)
    c.branch(6, "literal_loop")
    c.branch(0, "next_packet")

    c.label("repeat_packet")
    c.move(I(257), D(2))
    c.alu("sub", D(1), 2)
    c.alu("cmp", D(7), 2)
    fail_if(c, 2)
    c.move(A(0), D(0))
    c.alu("cmp", A(2), 0)
    fail_if(c, 4)
    c.alu("sub", D(2), 7)
    c.move(POST(0), D(0), "b")
    c.label("repeat_loop")
    c.move(D(0), POST(3), "b")
    c.quick(1, D(2), sub=True)
    c.branch(6, "repeat_loop")
    c.label("next_packet")
    c.tst(D(7))
    c.branch(6, "packet_start")

    c.tst(ctx(WRITE))
    c.branch(7, "plane_done")
    # Unpack MSB-first planar bytes into bank indices, plane p -> bit p.
    c.move(ctx(ROWPTR), A(3))
    c.move(A(1), A(4))
    # Fast full-byte path: the old unrolled BTST/BSET loop is conserved.
    # DBRA is skipped for widths under eight pixels (never wrap to 65536).
    c.move(ctx(W), D(2))
    c.shift(2, 3)               # floor(W/8) complete pixel bytes
    c.tst(D(2))
    c.branch(7, "partial_pixels")
    c.quick(1, D(2), sub=True)
    c.label("byte_start")
    c.move(POST(3), D(0), "b")
    for bit in range(7, -1, -1):
        next_label = "pixel_skip_" + str(bit)
        c.word(0x0800)          # BTST #bit,D0
        c.word(bit)
        c.branch(7, next_label)
        c.word(0x0dd4)          # BSET D6,(A4)
        c.label(next_label)
        c.quick(1, A(4))
    dbra(c, 2, "byte_start")
    # Partial byte: only actual pixels of the final byte are materialized.
    # The source padding cannot spill into the next destination row.
    c.label("partial_pixels")
    c.move(ctx(W), D(2))
    c.imm("and", 7, D(2))
    c.tst(D(2))
    c.branch(7, "plane_done")
    c.move(POST(3), D(0), "b")
    for bit in range(7, -1, -1):
        next_label = "partial_skip_" + str(bit)
        c.tst(D(2))
        c.branch(7, "plane_done")
        c.word(0x0800)
        c.word(bit)
        c.branch(7, next_label)
        c.word(0x0dd4)
        c.label(next_label)
        c.quick(1, A(4))
        c.quick(1, D(2), sub=True)
    c.label("plane_done")
    c.quick(1, D(6))
    c.alu("cmp", ctx(DEPTH), 6)
    c.branch(5, "plane_start")
    c.move(A(1), D(0))
    c.alu("add", ctx(W), 0)    # destination chunky row stride = actual W
    c.move(D(0), A(1))
    dbra(c, 4, "row_start")

    # Accept exactly consumed BODY, with optional trailing ByteRun1 NOPs.
    c.label("tail_check")
    c.move(A(0), D(0))
    c.alu("cmp", A(2), 0)
    c.branch(7, "body_ok")
    c.tst(ctx(COMP))
    fail_if(c, 7)
    c.move(I(0), D(0))
    c.move(POST(0), D(0), "b")
    c.imm("cmp", 128, D(0))
    fail_if(c, 6)
    c.branch(0, "tail_check")
    c.label("body_ok")
    end(c, "chunky_decode")


def emit_g3_iff_to_chunky():
    c = Code()
    B, L = c.branch, c.label

    def fail_if_early(cc):
        B(cc, "early_failure")

    def require_mem(reg):
        c.move(reg, A(1))
        c.raw("2c780004")       # ExecBase = *(ULONG *)4
        c.call_os(LVO_TYPEOFMEM)
        c.tst(D(0))
        fail_if_early(7)

    # Standard AP20 integer-function ABI: last param Bank arrives in D3,
    # File$ descriptor is popped ONCE from the AMOS A3 argument stack.
    c.raw("48e7efee")  # exclude A3: AMOS parameters consumed by (A3)+
    c.move(POST(3), A(1))
    c.raw("4fefff20")          # LEA -224(SP),SP
    c.move(A(7), A(2))
    for off in range(0, FRAME, 4):
        c.move(I(0), M(2, off))
    c.move(A(1), M(2, STR))
    c.move(D(3), M(2, BANKNO))
    c.move(I(0), D(3))

    # Resolve the caller-owned DATA/WORK bank while A5 is still AMOS Base.
    c.move(M(2, BANKNO), D(0))
    c.imm("cmp", 5, D(0))
    fail_if_early(5)
    c.imm("cmp", 65535, D(0))
    fail_if_early(2)
    c.raw(BANK.hex())
    c.move(A(0), D(5))
    c.imm("cmp", 24, D(5))
    fail_if_early(3)
    c.move(D(5), D(0))
    c.imm("and", 1, D(0))
    fail_if_early(6)
    c.move(D(5), M(2, DEST))
    require_mem(D(5))
    c.move(D(5), D(0))
    c.imm("sub", 24, D(0))
    require_mem(D(0))
    c.move(D(5), A(4))
    c.move(M(4, -16), D(0))
    c.alu("cmp", M(2, BANKNO), 0)
    fail_if_early(6)
    c.move(I(0), D(0))
    c.move(M(4, -12), D(0), "w")
    c.tst(D(0))
    B(7, "flags_ok")
    c.imm("and", 0xfffd, D(0), "w")
    c.imm("cmp", 1, D(0), "w")
    fail_if_early(6)
    L("flags_ok")
    c.move(M(4, -20), D(0))
    c.imm("cmp", 17, D(0))   # at least one pixel + 16-byte header
    fail_if_early(5)
    c.imm("sub", 16, D(0))
    c.tst(D(0))
    fail_if_early(13)           # reject negative capacity
    c.move(D(0), M(2, DESTLEN))
    c.alu("add", D(5), 0)
    fail_if_early(5)            # overflow pointer+capacity
    c.quick(1, D(0), sub=True)
    require_mem(D(0))          # destination final byte is allocated

    # Borrow validated generic M5 ILBM file parsing and resource cleanup.
    c.move(A(2), A(5))
    invoke(c, "read_file")
    invoke(c, "inspect")
    invoke(c, "format_check")
    # Shared inspect checked RB against the BMHD UWORD. Allocate exactly
    # RB public scratch bytes, before either decode pass; every failure
    # later releases this resource via FreeVec (no fixed stack row buffer).
    c.move(ctx(RB), D(0))
    c.move(I(0x10001), D(1))   # MEMF_PUBLIC | MEMF_CLEAR
    c.raw("2c780004")
    c.call_os(LVO_ALLOCVEC)
    c.tst(D(0))
    fail_if_early(7)
    c.move(D(0), ctx(ROWPTR))
    invoke(c, "chunky_decode") # full BODY preflight, NO bank write
    c.move(I(1), ctx(WRITE))
    invoke(c, "chunky_decode") # writes exactly W*H indices
    c.move(I(1), D(3))
    B(0, "done")

    L("early_failure")
    c.move(A(2), A(5))         # context even for rejected bank input
    L("failure")
    c.move(I(0), D(3))
    L("done")
    c.move(ctx(ROWPTR), D(0))
    c.tst(D(0))
    B(7, "row_freed")
    c.move(D(0), A(1))
    c.raw("2c780004")
    c.call_os(LVO_FREEVEC)
    L("row_freed")
    B(1, "cleanup")
    c.raw("4fef00e04cdf77f774004e75")  # do not restore A3

    read_file(c)
    inspect_file(c)
    format_check(c)
    chunky_decode(c)
    cleanup(c)
    L("dosname")
    c.b.extend(b"dos.library\0")
    if len(c.b) & 1:
        c.b.append(0)
    return c.out(), c.labels
