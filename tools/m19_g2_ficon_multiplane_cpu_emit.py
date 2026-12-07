# AGA_NATIVE_MIN_CPU: MC68020
"""G2 native FICON8 16x16 renderer for a 1..8-plane AGA back bitmap.

Source extension of historical M18/P3 emitter blob 3d74211fdf4e71b4383e9fd679a5e696832f2107.
The historical emitter and the alpha.14 linked bytes are left untouched.
A0=validated 288-byte FICON8 slot, A1=array of validated back-plane pointers;
D0=X, D1=Y, D2=even stride, D3=mode (0 opaque, 1 index-zero transparent);
D4=logical width, D5=height, D6=destination depth (1..8).
D3=1 success/no-op, 0 refusal; D2=0, A3 and all other caller registers kept.
Nonzero source bitplanes ABOVE the target depth reject before ANY pixel write.
The 18-byte FICON8 row pitch is maintained for backwards compatibility.
No AP20 entry or library activation here; integrate after independent CPU gate.
"""
from m68k_emit import Code, D, A, M, POST, I
from opt020_p1_bitfield_emit import bitfield_020

F = dict(x=0,y=4,stride=8,width=12,height=16,mode=20,
         shift=24,backshift=28,baseword=32,lastword=36,lastmask=40,
         offset0=44,offset1=48,mask0=52,mask1=56,
          p3_byte=60,p3_bit=64,depth=68)
FRAME = 96

def _lsrw(count_reg, dest_reg):
    """LSR.W Dcount,Ddest, register count (Motorola 68000)."""
    return 0xe068 | (count_reg << 9) | dest_reg

def _lslw(count_reg, dest_reg):
    """LSL.W Dcount,Ddest, register count (Motorola 68000)."""
    return 0xe168 | (count_reg << 9) | dest_reg

def emit_g2_ficon16_multiplane_cpu(*, opt020=False):
    c = Code()
    B, L = c.branch, c.label
    c.raw('48e7efee')                  # Save D0/D1,D4..D7,A0..A2/A4..A6.
    c.raw('4fefffa0')                  # LEA -96(SP),SP
    c.move(A(7),A(2))
    c.move(D(6),M(2,F['depth']))   # preserve incoming depth before AFF_68020 probe
    if opt020:
        # Standalone core must also refuse CPU000 before BFINS.
        # Preserve incoming A0 icon source and A1 bitplane array.
        c.raw("28780004")          # MOVEA.L (4).W,A4: ExecBase
        c.move(A(4),D(6));c.tst(D(6));B(7,'invalid')
        c.move(M(4,0x128),D(6),"w")
        c.word(0x0806);c.word(1)   # BTST #AFF_68020,D6
        B(7,'invalid')
    for key,reg in [('x',0),('y',1),('stride',2),('width',4),
                    ('height',5),('mode',3)]:
        c.move(D(reg),M(2,F[key]))
    # Input D6 is the bitmap depth, even when opt020 checks AttnFlags.
    c.move(M(2,F['depth']),D(6))
    c.imm('cmp',1,D(6));B(5,'invalid')
    c.imm('cmp',8,D(6));B(2,'invalid')
    # Reject all malformed geometric and pointer metadata before painting.
    for addr in (0,1):
        c.move(A(addr),D(6));c.tst(D(6));B(7,'invalid')
        c.imm('and',1,D(6));B(6,'invalid')
    for reg in (0,1):
        c.imm('cmp',-32768,D(reg));B(13,'invalid')
        c.imm('cmp',32767,D(reg));B(14,'invalid')
    c.imm('cmp',1,D(3));B(14,'invalid') # 0/1 only
    c.tst(D(3));B(11,'invalid')
    for reg in (4,5):
        c.tst(D(reg));B(15,'invalid')
        c.imm('cmp',4096,D(reg));B(14,'invalid')
    c.tst(D(2));B(15,'invalid')
    c.imm('cmp',65535,D(2));B(14,'invalid')
    c.move(D(2),D(6));c.imm('and',1,D(6));B(6,'invalid')
    c.move(D(4),D(6));c.imm('add',15,D(6))
    c.shift(6,4)
    c.shift(6,1,left=True)
    c.alu('cmp',D(6),2);B(5,'invalid') # stride < ceil(width/16)*2
    c.move(A(1),A(4));c.move(M(2,F['depth']),D(6))
    L('check_planes')
    c.move(POST(4),D(7));c.tst(D(7));B(7,'invalid')
    c.imm('cmp',-1,D(7));B(7,'invalid')
    c.imm('and',1,D(7));B(6,'invalid')
    c.quick(1,D(6),sub=True);B(6,'check_planes')

    # Reject non-representable colours in all 16 rows before painting.
    # This scan happens only on shallow screens, not on the 8-plane fast path.
    c.move(M(2,F['depth']),D(6))
    c.imm('cmp',8,D(6));B(7,'source_prechecked')
    c.move(A(0),A(4))
    c.move(I(16),D(5))
    L('check_source_row')
    c.move(A(4),A(5))
    c.quick(2,A(5))               # skip the preserve mask WORD
    c.move(M(2,F['depth']),D(6))
    c.shift(6,1,left=True)
    c.word(0xdbc6)                # ADDA.L D6,A5: first unused colour plane
    c.move(I(8),D(7))
    c.alu('sub',M(2,F['depth']),7)
    L('check_source_high')
    c.move(POST(5),D(6),'w')
    c.tst(D(6),'w');B(6,'invalid')
    c.quick(1,D(7),sub=True);B(6,'check_source_high')
    c.raw('49ec0012')            # LEA 18(A4),A4: next FICON8 row
    c.quick(1,D(5),sub=True);B(6,'check_source_row')
    L('source_prechecked')

    def advance_unused_planes():
        # One FICON8 row always stores eight plane words even if the target
        # bitmap has fewer planes. Leave A6 at the NEXT row, not mid-row.
        c.move(M(2,F['depth']),D(7))
        c.imm('cmp',8,D(7));B(7,'next_row')
        c.move(I(8),D(6));c.alu('sub',D(7),6)
        c.shift(6,1,left=True)
        c.word(0xddc6)            # ADDA.L D6,A6

    # Entire image outside the visible X range? Valid no-op.
    c.move(D(0),D(6));c.imm('add',16,D(6))
    c.tst(D(6));B(15,'success')    # x+16 <= 0
    c.alu('cmp',D(4),0);B(12,'success') # x >= width

    # Divmod signed X by 16. Arithmetic shift is essential for negative X.
    c.move(D(0),D(6))
    c.word(0xe886)                 # ASR.L #4,D6: floor(x/16)
    c.move(D(6),M(2,F['baseword']))
    c.move(D(0),D(6));c.imm('and',15,D(6))
    c.move(D(6),M(2,F['shift']))
    c.move(I(16),D(7));c.alu('sub',D(6),7)
    c.move(D(7),M(2,F['backshift']))

    c.move(D(4),D(6));c.quick(1,D(6),sub=True)
    c.shift(6,4)                  # (width-1)//16
    c.move(D(6),M(2,F['lastword']))
    c.move(I(0xffff),D(6))
    c.move(D(4),D(7));c.imm('and',15,D(7))
    c.tst(D(7));B(7,'lastmask_done')
    c.move(I(16),D(0));c.alu('sub',D(7),0)
    L('mask_shift')
    c.word(0xe34e)                # LSL.W #1,D6
    c.quick(1,D(0),sub=True);B(6,'mask_shift')
    L('lastmask_done')
    # Keep the 16-bit mask at the FIRST word of this local slot:
    # AND.W <disp>(A2),D7 reads the high half of a MOVE.L slot.
    c.move(D(6),M(2,F['lastmask']),'w')

    c.move(A(0),A(6))            # Source 18-byte rows
    c.move(I(0),D(2))            # Row index 0..15
    L('row')
    c.move(M(2,F['y']),D(7));c.alu('add',D(2),7)
    c.tst(D(7));B(11,'skip_row')
    c.alu('cmp',M(2,F['height']),7);B(12,'skip_row')
    c.move(M(2,F['stride']),D(6))
    c.word(0xcec6)                # MULU.W D6,D7 -> y*stride
    c.move(M(2,F['baseword']),D(6))
    c.shift(6,1,left=True)       # word index to byte offset
    c.alu('add',D(6),7)
    c.move(D(7),M(2,F['offset0']))
    c.quick(2,D(7))
    c.move(D(7),M(2,F['offset1']))

    # Prepare visible mask. For opaque, all 16 source bits replace pixels.
    c.move(POST(6),D(4),'w')      # Unity preserve mask
    c.tst(M(2,F['mode']));B(7,'opaque_mask')
    c.word(0x4644)               # NOT.W D4 => source visible bits
    B(0,'have_visible')
    L('opaque_mask')
    c.move(I(0xffff,'w'),D(4),'w')
    L('have_visible')
    if opt020:
        # Full 16-pixel rows only: clipped and negative X use original code.
        # BFINS of width 16 at an arbitrary bit offset never changes pixels
        # outside the sprite, including the last partial screen word.
        c.move(M(2,F['x']),D(6))
        c.tst(D(6));B(11,'p3_fallback')
        c.imm('add',16,D(6))
        c.alu('cmp',M(2,F['width']),6)
        B(14,'p3_fallback')
        c.tst(D(4),'w');B(7,'skip_planes')
        c.move(M(2,F['x']),D(6))
        c.imm('and',15,D(6))
        c.shift(6,3)
        c.move(D(6),M(2,F['p3_byte']))
        c.move(M(2,F['x']),D(6))
        c.imm('and',7,D(6))
        c.move(D(6),M(2,F['p3_bit']))
        c.move(A(1),A(5))
        c.move(M(2,F['depth']),D(1))
        L('p3_plane')
        c.move(POST(6),D(5),'w')
        c.move(POST(5),A(0))
        c.move(A(0),A(4))
        c.move(M(2,F['offset0']),D(7))
        c.word(0xd9c7)
        c.move(M(2,F['p3_byte']),D(7))
        c.word(0xd9c7)
        c.move(M(2,F['p3_bit']),D(7))
        c.tst(M(2,F['mode']))
        B(7,'p3_opaque')
        # Masked: old 16-bit span survives where preserve is set.
        c.raw(bitfield_020(0xe9c0,4,0,offset_reg=7,width=16).hex())
        c.move(D(4),D(6),'w')
        c.word(0x4646)  # NOT.W D6 -> preserve bitmask
        c.alu('and',D(6),0,'w')
        c.alu('and',D(4),5,'w')
        c.alu('or',D(5),0,'w')
        c.raw(bitfield_020(0xefc0,4,0,offset_reg=7,width=16).hex())
        B(0,'p3_next_plane')
        L('p3_opaque')
        c.raw(bitfield_020(0xefc0,4,5,offset_reg=7,width=16).hex())
        L('p3_next_plane')
        c.quick(1,D(1),sub=True);B(6,'p3_plane')
        advance_unused_planes()
        B(0,'next_row')
        L('p3_fallback')
    c.move(D(4),D(5),'w')
    c.move(M(2,F['shift']),D(7))
    c.word(_lsrw(7,5))
    c.move(D(5),M(2,F['mask0']),'w')
    c.move(D(4),D(5),'w')
    c.move(M(2,F['backshift']),D(7))
    c.word(_lslw(7,5))
    c.move(D(5),M(2,F['mask1']),'w')

    # Restrict first and second halves to valid physical screen words.
    c.move(M(2,F['baseword']),D(6))
    c.tst(D(6));B(11,'drop_mask0')
    c.alu('cmp',M(2,F['lastword']),6);B(14,'drop_mask0')
    B(6,'mask0_clipped')          # if index != last word
    c.move(M(2,F['mask0']),D(7),'w')
    c.alu('and',M(2,F['lastmask']),7,'w')
    c.move(D(7),M(2,F['mask0']),'w')
    B(0,'mask0_clipped')
    L('drop_mask0')
    c.move(I(0),M(2,F['mask0']))
    L('mask0_clipped')
    c.quick(1,D(6))
    c.tst(D(6));B(11,'drop_mask1')
    c.alu('cmp',M(2,F['lastword']),6);B(14,'drop_mask1')
    B(6,'mask1_clipped')
    c.move(M(2,F['mask1']),D(7),'w')
    c.alu('and',M(2,F['lastmask']),7,'w')
    c.move(D(7),M(2,F['mask1']),'w')
    B(0,'mask1_clipped')
    L('drop_mask1')
    c.move(I(0),M(2,F['mask1']))
    L('mask1_clipped')
    c.move(M(2,F['mask0']),D(6),'w')
    c.alu('or',M(2,F['mask1']),6,'w')
    c.tst(D(6),'w');B(7,'skip_planes')

    c.move(A(1),A(5))            # eight Chip plane pointers
    c.move(M(2,F['depth']),D(1))
    L('plane')
    c.move(POST(6),D(5),'w')      # 16 source pixels of this bitplane
    c.move(POST(5),A(0))          # Chip plane base (not modified)
    c.move(M(2,F['mask0']),D(6),'w')
    c.tst(D(6),'w');B(7,'half1')
    c.move(D(5),D(0),'w')
    c.move(M(2,F['shift']),D(7))
    c.word(_lsrw(7,0))
    c.alu('and',D(6),0,'w')
    c.word(0x4646)               # NOT.W D6 => preserve unmasked bits
    c.move(A(0),A(4))
    c.move(M(2,F['offset0']),D(7))
    c.word(0xd9c7)               # ADDA.L D7,A4
    c.move(M(4),D(4),'w')
    c.alu('and',D(6),4,'w')
    c.alu('or',D(0),4,'w')
    c.move(D(4),M(4),'w')
    L('half1')
    c.move(M(2,F['mask1']),D(6),'w')
    c.tst(D(6),'w');B(7,'next_plane')
    c.move(D(5),D(0),'w')
    c.move(M(2,F['backshift']),D(7))
    c.word(_lslw(7,0))
    c.alu('and',D(6),0,'w')
    c.word(0x4646)
    c.move(A(0),A(4))
    c.move(M(2,F['offset1']),D(7))
    c.word(0xd9c7)
    c.move(M(4),D(4),'w')
    c.alu('and',D(6),4,'w')
    c.alu('or',D(0),4,'w')
    c.move(D(4),M(4),'w')
    L('next_plane')
    c.quick(1,D(1),sub=True);B(6,'plane')
    advance_unused_planes()
    B(0,'next_row')
    L('skip_planes')
    c.raw('4dee0010')           # LEA 16(A6),A6
    B(0,'next_row')
    L('skip_row')
    c.raw('4dee0012')           # LEA 18(A6),A6
    L('next_row')
    c.quick(1,D(2))
    c.imm('cmp',16,D(2));B(6,'row')
    L('success')
    c.move(I(1),D(3));B(0,'done')
    L('invalid')
    c.move(I(0),D(3))
    L('done')
    c.raw('4fef0060')           # LEA 96(SP),SP
    c.raw('4cdf77f7')           # Restore all except D2/D3, A3 untouched
    c.raw('74004e75')           # D2=0, RTS
    raw=c.out()
    assert raw[:2]==bytes.fromhex('48e7') and raw[-2:]==b'\x4e\x75'
    assert len(raw)%2==0 and len(raw)<32768
    return raw,c.labels

if __name__=='__main__':
    from hashlib import sha256
    native, labels=emit_g2_ficon16_multiplane_cpu()
    print('G2 FICON MULTIPLANE MC68020 CORE (NO AP20/WinUAE)',
          len(native),sha256(native).hexdigest(),len(labels),'labels')
