# AGA_NATIVE_MIN_CPU: MC68020
"""Private G6 staging routine. Source base 97dd8f32, no AP20 or OS access.

D0.L pen, D1.L RGB, A0 exclusive 16 + 1024*6 byte scratch block.
D0.L returns 1/0. Caller validates the allocation, CPU and preceding program.
Header: count.w, max.w, cursor.l, DHeight.w, state.w, BPLCON3.w, BPLCON4.w.
Only state 1 (private, open, known register snapshot, simple Sprites) accepted.
"""
from m68k_emit import A, Code, D, I, M, POST
from m19_g6_ucopins_palette_oracle import COP_MAX, CEND

HEADER = 16
SIZE = HEADER + COP_MAX * 6
HI, LS, CS, NE, EQ = 2, 3, 5, 6, 7


def emit():
    c = Code()
    c.raw("48e77e40")                 # MOVEM.L D1-D6/A1,-(SP)

    def check(src, value, condition=NE, size="w"):
        c.imm("cmp", value, src, size)
        c.branch(condition, "bad")

    check(D(0), 255, HI, "l")
    check(D(1), 0xffffff, HI, "l")
    c.move(A(0), D(2))
    c.branch(EQ, "bad")
    check(D(2), (1 << 32)-SIZE, HI, "l")
    c.imm("and", 1, D(2), "w")
    c.branch(NE, "bad")
    check(M(0, 10), 1)
    check(M(0, 2), COP_MAX)
    c.move(M(0), D(2), "w")
    check(D(2), 2, CS)
    check(D(2), COP_MAX-1-5, HI)
    c.raw("c4fc0006")                 # MULU.W #6,D2 (Count includes CEND)
    c.alu("add", A(0), 2)
    c.imm("add", HEADER-6, D(2))
    c.move(D(2), A(1))                # start of CEND
    c.alu("cmp", M(0, 4), 2)
    c.branch(EQ, "cursor_ok")
    c.quick(6, D(2))
    c.alu("cmp", M(0, 4), 2)
    c.branch(NE, "bad")
    c.label("cursor_ok")
    check(M(1), CEND[0])
    check(M(1, 2), CEND[1] << 16 | CEND[2], NE, "l")
    check(M(1, -6), 1)
    c.move(M(0, 8), D(2), "w")
    check(D(2), 32767, HI)
    c.alu("cmp", M(1, -4), 2, "w")   # unsigned height must exceed y
    c.branch(LS, "bad")                # BLS
    c.move(M(1, -2), D(2), "w")
    check(D(2), 222, HI)
    c.imm("and", 1, D(2), "w")
    c.branch(NE, "bad")

    # All simple pairs use offsets 1..3 modulo 4 in either Sprite bank.
    c.move(D(0), D(2))
    c.imm("and", 3, D(2), "w")
    c.branch(EQ, "free")
    c.move(D(0), D(2))
    c.shift(2, 4)
    c.move(M(0, 14), D(3), "w")
    c.imm("and", 255, D(3))
    c.move(D(3), D(4))
    c.imm("and", 15, D(4), "w")
    c.alu("cmp", D(4), 2, "w")
    c.branch(EQ, "bad")
    c.shift(3, 4)
    c.alu("cmp", D(3), 2, "w")
    c.branch(EQ, "bad")

    c.label("free")
    c.move(M(0, 12), D(2), "w")
    c.imm("and", 0x1dff, D(2), "w")
    c.move(D(0), D(3))
    c.imm("and", 0xe0, D(3), "w")
    c.shift(3, 8, left=True)
    c.alu("or", D(3), 2, "w")         # BPLCON3 high plane
    c.imm("and", 31, D(0), "w")
    c.alu("add", D(0), 0, "w")
    c.imm("add", 0x180, D(0), "w")     # COLORxx

    # Pack each component into two separate 12-bit values.
    # D4 = high nibbles, D5 = low nibbles.
    c.move(D(1), D(4))
    c.shift(4, 4)
    c.imm("and", 15, D(4), "w")
    c.move(D(1), D(5))
    c.imm("and", 15, D(5), "w")
    for mask in (0xf0, 0xf00):
        c.shift(1, 4)
        c.move(D(1), D(6))
        c.imm("and", mask, D(6), "w")
        c.alu("or", D(6), 5, "w")
        c.move(D(1), D(6))
        c.shift(6, 4)
        c.imm("and", mask, D(6), "w")
        c.alu("or", D(6), 4, "w")

    # No refusal after the first store. Keep the spare entry untouched.
    c.move(M(1), M(1, 30))
    c.move(M(1, 4), M(1, 34), "w")
    def move_pair(reg, value):
        c.move(reg, POST(1))           # LONG = MOVE opcode 0 and destination
        c.move(value, POST(1), "w")

    move_pair(I(0x106), D(2))
    move_pair(D(0), D(4))
    c.imm("or", 0x200, D(2), "w")
    move_pair(I(0x106), D(2))
    move_pair(D(0), D(5))
    move_pair(I(0x106), M(0, 12))
    c.imm("add", 30, M(0, 4))
    c.quick(5, M(0), size="w")
    c.word(0x7001)
    c.branch(0, "done")
    c.label("bad")
    c.word(0x7000)
    c.label("done")
    c.raw("4cdf027e4e75")              # MOVEM.L (SP)+,D1-D6/A1 / RTS
    return c.out()
