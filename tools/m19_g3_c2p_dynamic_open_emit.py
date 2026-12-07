# AGA_NATIVE_MIN_CPU: MC68020
"""G3 C2P Open for real AGA private screen geometry, 1..8 planes.

Source derived from R74 tools/c2p_r74_open_emit.py blob da2ff937d55957213d5d46947ce6961ac4b2879e.
c2p.library SDK 1.9 documents WIDTH/HEIGHT as context parameters,
1..8 planar formats and up to two million chunky pixels. Reads screen
W/H/Depth and verifies caller bank >= W*H before calling the SDK.
Original Screen/DB lifecycle, cleanup and R74 source stay unchanged.
"""
from __future__ import annotations
from m68k_emit import Code, D, A, M, POST, I
from amos_main_abi import main_index, rjsr

ENTRY_OPEN=70
DB_ALLOC_OLD=24
DB_ALLOC_NEW=48
STATE=0x1c8
LVO_TYPEOFMEM=-534
LVO_OPENLIBRARY=-552
LVO_CLOSELIBRARY=-414
LVO_WAITBLIT=-228
LVO_C2P_CREATE=-48
LVO_C2P_INITIALIZE=-54
LVO_C2P_DESTROY=-60
LVO_C2P_GET=-66
LVO_C2P_SET=-72
BANK= rjsr(main_index('Bnk.GetAdr'))
MAGIC=0x43325031  # ASCII 'C2P1' (cookie DBState+40)
C2P_SDK_MAX_PIXELS=2*1024*1024
F=dict(bank=0,state=4,db=8,base=12,banklen=16,depth=20,lib=24,ctx=28,bmp=32,\n       width=36,height=40,pixels=44)
FRAME=64


def emit_g3_c2p_open():
    """Return (native bytes, Code labels). No AP20 GetP marker."""
    c=Code();B,L=c.branch,c.label
    def get(k,d): c.move(M(2,F[k]),d)
    def put(s,k): c.move(s,M(2,F[k]))
    def ensure_type_mem(reg, fail='reject'):
        c.move(reg,A(1))
        c.raw('2c780004')
        c.call_os(LVO_TYPEOFMEM)
        c.tst(D(0));B(7,fail)
    def set_param(p, v):
        get('ctx',A(0))
        c.move(I(p),D(0))
        if isinstance(v,int): c.move(I(v),D(1))
        else: get(v,D(1))
        get('lib',A(6))
        c.call_os(LVO_C2P_SET)
        c.tst(D(0));B(6,'release')

    # Standard AP20 integer-function ABI: D3 is Bank; D2=0 on return.
    c.raw('48e7efee')             # MOVEM D0-D1/D4-D7/A0-A2/A4-A6
    c.raw('4fefffc0')             # LEA -64(SP),SP
    c.move(A(7),A(2))
    put(D(3),'bank')
    c.move(I(0),D(3))
    c.move(I(0),D(0));put(D(0),'lib');put(D(0),'ctx')

    # Guard using only plain 68000 instructions.  ExecBase.AttnFlags bit 1.
    c.raw('20780004')            # MOVEA.L 4.W,A0
    c.move(A(0),D(0));c.tst(D(0));B(7,'reject')
    c.move(I(0),D(0));c.move(M(0,0x128),D(0),'w')
    c.word(0x0800);c.word(1)     # BTST #AFF_68020,D0
    B(7,'reject')

    get('bank',D(0));c.imm('cmp',5,D(0));B(5,'reject')
    c.imm('cmp',65535,D(0));B(2,'reject')
    c.move(M(5,STATE),A(4));c.move(A(4),D(0));c.tst(D(0));B(7,'reject')
    put(A(4),'state')
    c.move(M(4),D(0));c.tst(D(0));B(7,'reject') # screen exists
    # Get actual physical screen dimensions and depth.
    for offset,key in ((12,'width'),(16,'height')):
        c.move(M(4,offset),D(0))
        c.tst(D(0));B(15,'reject')
        c.imm('cmp',32767,D(0));B(14,'reject')
        put(D(0),key)
    c.move(M(4,28),D(0))
    c.imm('cmp',1,D(0));B(5,'reject')
    c.imm('cmp',8,D(0));B(2,'reject')
    put(D(0),'depth')
    get('width',D(0));get('height',D(1))
    c.word(0xc0c1)             # MULU.W H,W -> ULONG pixels
    c.tst(D(0));B(7,'reject')
    c.imm('cmp',C2P_SDK_MAX_PIXELS,D(0));B(14,'reject')
    put(D(0),'pixels')
    c.move(M(4,32),A(4));c.move(A(4),D(0));c.tst(D(0));B(7,'reject')
    put(A(4),'db')
    # Check that allocated 48-byte DBState is not already attached to C2P.
    for offset in (24,28,40):
        c.move(M(4,offset),D(0));c.tst(D(0));B(6,'reject')
    for offset in (0,4):
        c.move(M(4,offset),D(0));c.tst(D(0));B(7,'reject')

    # AMOS bank lookup and full native header validation. No raw bank number
    # may be interpreted as a memory pointer.  Only DATA/WORK accepted.
    get('bank',D(0));c.raw(BANK.hex())
    c.move(A(0),D(5))
    c.imm('cmp',24,D(5));B(3,'reject')
    c.move(D(5),D(0));c.imm('and',1,D(0));B(6,'reject')
    put(D(5),'base')
    ensure_type_mem(D(5))
    get('base',D(0));c.imm('sub',24,D(0));ensure_type_mem(D(0))
    get('base',A(0))
    c.move(M(0,-16),D(0));get('bank',D(1))
    c.alu('cmp',D(1),0);B(6,'reject')
    c.move(I(0),D(0));c.move(M(0,-12),D(0),'w')
    c.imm('and',0xfffd,D(0),'w')
    c.imm('cmp',1,D(0),'w');B(6,'reject')
    get('base',A(0));c.move(M(0,-20),D(0))
    get('pixels',D(1));c.imm('add',16,D(1))
    c.alu('cmp',D(1),0);B(5,'reject')
    c.imm('sub',16,D(0));put(D(0),'banklen')
    get('base',D(0));get('pixels',D(1))
    c.quick(1,D(1),sub=True)
    c.alu('add',D(1),0);B(5,'reject')
    ensure_type_mem(D(0)

    # The SDK explicitly permits a user-provided chunky pointer at init.
    c.raw('2c780004');c.lea(1,'c2p_library_name')
    c.move(I(1),D(0));c.call_os(LVO_OPENLIBRARY)
    c.tst(D(0));B(7,'reject')
    put(D(0),'lib')
    get('lib',A(6));c.call_os(LVO_C2P_CREATE)
    c.tst(D(0));B(7,'release')
    put(D(0),'ctx')

    set_param(1,1)              # TYPE=BITMAP, SDK owns Chip bitmap
    set_param(2,'width')        # WIDTH from private screen
    set_param(3,'height')       # HEIGHT from private screen
    set_param(9,'depth')        # SDK permits 1..8 planar depths
    set_param(4,'base')         # caller bank >= W*H
    get('ctx',A(0));get('lib',A(6))
    c.call_os(LVO_C2P_INITIALIZE)
    c.tst(D(0));B(6,'release')
    get('ctx',A(0));c.move(I(5),D(0));get('lib',A(6))
    c.call_os(LVO_C2P_GET)      # output bitmap from SDK
    c.tst(D(0));B(7,'release')
    put(D(0),'bmp')
    ensure_type_mem(D(0),'release')
    get('bmp',A(0))
    # SDK-provided internal BitMap must cover the actual logical screen.
    c.move(I(0),D(0));c.move(M(0,0),D(0),'w')
    get('width',D(1));c.imm('add',15,D(1))
    c.shift(1,4)
    c.shift(1,1,left=True)       # min stride = 2*ceil(W/16)
    c.alu('cmp',D(1),0);B(13,'release')
    c.move(I(0),D(0));c.move(M(0,2),D(0),'w')
    get('height',D(1))
    c.alu('cmp',D(1),0);B(13,'release')
    c.move(I(0),D(0));c.move(M(0,5),D(0),'b')
    get('depth',D(1));c.alu('cmp',D(1),0);B(6,'release')

    # Success: place pointers in the CLEAR-allocated 48-byte DBState.
    # The cookie is written LAST; Screen Close must never free partial data.
    get('db',A(4))
    get('lib',D(0));c.move(D(0),M(4,24))
    get('ctx',D(0));c.move(D(0),M(4,28))
    get('bank',D(0));c.move(D(0),M(4,32))
    get('depth',D(0));c.move(D(0),M(4,36))
    c.move(I(MAGIC),M(4,40))
    c.move(I(1),D(3))
    B(0,'finish')

    # All partial failures are transactionally cleaned.
    L('release')
    get('ctx',D(0));c.tst(D(0));B(7,'release_lib')
    get('ctx',A(0));get('lib',A(6));c.call_os(LVO_C2P_DESTROY)
    L('release_lib')
    get('lib',D(0));c.tst(D(0));B(7,'reject')
    get('lib',A(1));c.raw('2c780004');c.call_os(LVO_CLOSELIBRARY)
    L('reject')
    c.move(I(0),D(3))
    L('finish')
    c.raw('4fef0040')
    c.raw('4cdf77f7')
    c.raw('74004e75')
    L('c2p_library_name')
    c.raw(b'c2p.library\0'.hex())
    code=c.out()
    assert len(code)%2==0
    assert code.count(BANK)==1
    return code,c.labels


def emit_cleanup_hooks():
    """Two close paths and one shared idempotent DBState cleanup routine.

    The builder patches jmp_normal to original entry08 +0x126 and
    jmp_program_exit to original entry00 +0x1C8.
    """
    c=Code();B,L=c.branch,c.label
    L('screen_hook')
    B(1,'cleanup_core')
    L('jmp_normal')
    c.raw('60000000')              # patched absolute within monolith
    L('program_exit_hook')
    B(1,'cleanup_core')
    L('jmp_program_exit')
    c.raw('60000000')              # patched absolute within monolith
    L('cleanup_core')
    c.raw('48e7fffe')              # save all D0-D7/A0-A6
    c.move(A(2),D(0));c.tst(D(0));B(7,'done')
    c.move(M(2,32),A(4));c.move(A(4),D(0));c.tst(D(0));B(7,'done')
    c.move(M(4,40),D(0));c.imm('cmp',MAGIC,D(0));B(6,'done')
    c.move(M(4,28),D(5));c.move(M(4,24),D(6))
    # Clear ownership before calling any OS function (safe on reentrancy).
    for offset in (24,28,32,36,40):
        c.raw('42ac'+format(offset,'04x'))
    c.move(D(6),D(0));c.tst(D(0));B(7,'done')
    # Ensure future C2P Convert cannot leave a blit pending at destruction.
    c.move(M(2,8),A(6));c.move(A(6),D(0));c.tst(D(0));B(7,'destroy')
    c.call_os(LVO_WAITBLIT)
    L('destroy')
    c.move(D(5),D(0));c.tst(D(0));B(7,'close_library')
    c.move(D(5),A(0));c.move(D(6),A(6));c.call_os(LVO_C2P_DESTROY)
    L('close_library')
    c.move(D(6),A(1));c.raw('2c780004');c.call_os(LVO_CLOSELIBRARY)
    L('done')
    c.raw('4cdf7fff')
    c.raw('4e75')
    return c.out(),c.labels
