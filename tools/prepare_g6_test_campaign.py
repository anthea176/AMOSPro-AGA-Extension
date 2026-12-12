#!/usr/bin/env python3
"""One G6 B/C campaign, generated and preflighted in RAM.

No activation, no new current ASC or resource. Copper and Sprite are
tested separately; this is not the canceled S3c campaign. The public
G6 base does not include the two-VM RGB4/Sprite experiment.
Sources: README.md, examples/fast_icons/FAST_ICON_LAB.asc,
examples/c2p_iff_showcase/C2P_IFF_SHOWCASE.asc,
examples/cblock_chip/CBLOCK_CHIP_LAB.asc,
examples/aga_bob_bank_get/BANK_GET_MULTI.asc, tests/current/SPRITE_PUBLIC.asc.
"""
import argparse
import base64
import re
from hashlib import sha256
from pathlib import Path
from struct import pack
from tempfile import TemporaryDirectory
from amos_preflight import analyze_source
from test_current_ram_log import verify
from test_current_amos_blocks import scan
from test_amos_log_modes import verify as verify_modes

BANKS = (11, 12, 13, 14, 15, 16, 17, 20, 24, 29)
MODES = ((320, 200, 16, 4, "$21000"), (640, 256, 2, 1, "$29000"),
         (320, 200, 256, 8, "$21000"))


def fixture():
    # RAW ILBM 17x3x1, 4 padded bytes per row; oracle (x+y)&1.
    def chunk(name, body):
        return name + pack(">I", len(body)) + body + bytes(len(body)%2)
    bmhd = pack(">HHhhBBBBHBBhh",17,3,0,0,1,0,0,0,0,1,1,17,3)
    data = b"ILBM" + chunk(b"BMHD",bmhd) + chunk(b"CMAP",b"\0\0\0\xff\xff\xff")
    data += chunk(b"CAMG",pack(">I",0x21000))
    data += chunk(b"BODY",bytes.fromhex("55550000aaaa800055550000"))
    raw = b"FORM"+pack(">I",len(data))+data
    assert len(raw)%2==0
    return raw


def bob_trace(stage,depth):
    # Read-only diagnostics. The original drawing and refusal checks stay.
    # AGBO v1: header 32 bytes, one directory entry 40 bytes,
    # inclusive 16x16 unmasked capture = 32 bytes per plane.
    source = """_STAGE=@S0@ : Print #1,"STAGE ";_STAGE;" AGBO BANK SELECT"
Aga Bob Bank 24
Print #1,"BOB BANK LEN ";Length(24)
_STAGE=@S1@ : Print #1,"STAGE ";_STAGE;" GET AGA BOB"
Get AGA Bob 1,17,17,32,32
_BLEN=Length(24)
Print #1,"BOB GET LEN ";_BLEN;" EXPECTED ";@SIZE@
If _BLEN>=72
   _BP=Start(24)
   Print #1,"AGBO MAGIC ";Leek(_BP);" COUNT ";Deek(_BP+8);" TOTAL ";Leek(_BP+20)
   Print #1,"AGBO ID ";Deek(_BP+32);" W ";Deek(_BP+34);" H ";Deek(_BP+36)
   Print #1,"AGBO DEPTH ";Deek(_BP+38);" STRIDE ";Deek(_BP+40);" FLAGS ";Deek(_BP+42)
   Print #1,"AGBO PIXOFF ";Leek(_BP+44);" PIXLEN ";Leek(_BP+48)
   If Leek(_BP)=$4147424F and Leek(_BP+44)=72 and _BLEN=@SIZE@
      _BADROW=-1 : _BADWORD=0
      For _BR=0 To 15
         _BW=Deek(_BP+72+2*_BR) and $FFFF
         If _BW<>$5555 and _BADROW=-1
            _BADROW=_BR : _BADWORD=_BW
         End If
      Next _BR
      Print #1,"AGBO FIRST BAD ROW ";_BADROW;" WORD ";_BADWORD;" EXPECTED 21845"
   End If
End If
If Length(24)<=32
   _ERR=_STAGE : Goto _CLEANUP
End If
_STAGE=@S2@ : Print #1,"STAGE ";_STAGE;" AGA BOB BLIT"
_RC=Aga Bob Blit(1,208,17)
Print #1,"BOB BLIT RC ";_RC
If _RC<>1
   _ERR=_STAGE : Goto _CLEANUP
End If
_STAGE=@S3@ : Print #1,"STAGE ";_STAGE;" BOB PIXEL READBACK"
_RC=Aga F Icon Capture(12,1,208,17)
Print #1,"BOB READBACK RC ";_RC
If _RC<>1
   _ERR=_STAGE : Goto _CLEANUP
End If
For _ROW=0 To 15
   _P=Start(12)+12+18*_ROW
   If (Deek(_P) and $FFFF)<>$AAAA or (Deek(_P+2) and $FFFF)<>$5555
      Print #1,"BAD ROW ";_ROW;" MASK ";(Deek(_P) and $FFFF);" P0 ";(Deek(_P+2) and $FFFF)
      _ERR=_STAGE : Goto _CLEANUP
   End If
   For _PL=1 To 7
      If Deek(_P+2+2*_PL)<>0
         Print #1,"BAD ROW ";_ROW;" PLANE ";_PL;" WORD ";(Deek(_P+2+2*_PL) and $FFFF)
         _ERR=_STAGE : Goto _CLEANUP
      End If
   Next _PL
Next _ROW
Print #1,"BOB PIXELS PASS"
_STAGE=@S4@ : Print #1,"STAGE ";_STAGE;" AGA BOB SET ID64"
Aga Bob 64,240,17,1
_BI=Aga I Bob(64) : _BX=Aga X Bob(64) : _BY=Aga Y Bob(64)
Print #1,"BOB SET I ";_BI;" X ";_BX;" Y ";_BY
If _BI<>1 or _BX<>240 or _BY<>17
   _ERR=_STAGE : Goto _CLEANUP
End If
_STAGE=@S5@ : Print #1,"STAGE ";_STAGE;" AGA BOB UPDATE"
_RC=Aga Bob Update
Print #1,"BOB UPDATE RC ";_RC
If _RC<>1
   _ERR=_STAGE : Goto _CLEANUP
End If
_STAGE=@S6@ : Print #1,"STAGE ";_STAGE;" AGA SWAP"
_SW=0 : _ATTEMPTS=0
For _TRY=1 To 40
   If _SW=0
      _ATTEMPTS=_ATTEMPTS+1
      _SW=Aga Swap
      If _SW=0
         Aga Wait Vbl
      End If
   End If
Next _TRY
Print #1,"BOB SWAP RC ";_SW;" ATTEMPTS ";_ATTEMPTS
If _SW<>1
   _ERR=_STAGE : Goto _CLEANUP
End If
Aga Wait Vbl
Aga Wait Vbl
_STAGE=@S7@ : Print #1,"STAGE ";_STAGE;" AGA BOB OFF"
Aga Bob Off 64
_BI=Aga I Bob(64)
Print #1,"BOB OFF I ";_BI
If _BI<>-32769
   _ERR=_STAGE : Goto _CLEANUP
End If
_BOB_OK=_BOB_OK+1"""
    for i in range(8):
        source=source.replace(f"@S{i}@",str(stage+i))
    return source.replace("@SIZE@",str(72+32*depth))


def campaign(candidate_sha=None):
    if candidate_sha is not None:
        assert re.fullmatch(r"[a-f0-9]{64}",candidate_sha)
    lines = []
    def add(s):
        lines.extend(s.strip("\n").splitlines())
    def stage(n,name):
        add(f'_STAGE={n} : Print #1,"STAGE ";_STAGE;" {name}"')
    def require(test):
        add(f"If {test}\n   _ERR=_STAGE : Goto _CLEANUP\nEnd If")
    def call(command, expected=1):
        add("_RC="+command)
        require(f"_RC<>{expected}")
    def reserve(bank,size):
        add(f"Trap Reserve As Data {bank},{size}\n_IO=Errtrap")
        require(f"_IO<>0 or Length({bank})<>{size}")
    def pixels(x,y):
        call(f"Aga F Icon Capture(12,1,{x},{y})")
        add("""For _ROW=0 To 15
   _P=Start(12)+12+18*_ROW
   If (Deek(_P) and $FFFF)<>$AAAA or (Deek(_P+2) and $FFFF)<>$5555
      _ERR=_STAGE : Goto _CLEANUP
   End If
   For _PL=1 To 7
      If Deek(_P+2+2*_PL)<>0
         _ERR=_STAGE : Goto _CLEANUP
      End If
   Next _PL
Next _ROW""")
    def present():
        add("""_SW=0
For _TRY=1 To 40
   If _SW=0
      _SW=Aga Swap
      If _SW=0
         Aga Wait Vbl
      End If
   End If
Next _TRY""")
        require("_SW<>1")
        add("Aga Wait Vbl\nAga Wait Vbl")
    def release(indent=""):
        for bank in BANKS:
            add(f"{indent}If Length({bank})<>0\n{indent}   Erase {bank}\n{indent}End If")

    add("""' G6 ALPHA.19: V2 Bob diagnostic, same transversal B/C test.
' Empty program; banks 11..17,20,24,29 free; c2p.library v1.9 in LIBS:.
' Existing AGSP_HOTSPOT_TEST.ABK beside the program.
Set Buffer 200
Cls
_PRG=Prg State : _MODE$="UNKNOWN" : _LOG$="RAM:G6_TEST_UNKNOWN.TXT"
If _PRG=0
   _MODE$="INTERPRETED" : _LOG$="RAM:G6_TEST_INTERPRETED.TXT"
End If
If _PRG=1
   _MODE$="RUNTIME" : _LOG$="RAM:G6_TEST_RUNTIME.TXT"
End If
If _PRG=-1
   _MODE$="COMPILED" : _LOG$="RAM:G6_TEST_COMPILED.TXT"
End If
_ERR=0 : _CLEAN_ERR=0 : _RESULT=0 : _STAGE=1
_OPEN=0 : _OPENED=0 : _CLOSED=0 : _BANKS_OK=0
_C2P=0 : _COP=0 : _SPR=0 : _HIDDEN=0 : _FIXTURE_OWN=0
_MODES=0 : _IFF_OK=0 : _ICON_OK=0 : _PIC_OK=0 : _C2P_OK=0
_BATCH_OK=0 : _BOB_OK=0 : _CBLOCK_OK=0 : _COP_OK=0 : _SPR_OK=0
_CHIP0=Chip Free : _FAST0=Fast Free
_DIR$=Dir$
If Len(_DIR$)>0
   _LAST$=Right$(_DIR$,1)
   If _LAST$<>":" and _LAST$<>"/"
      _DIR$=_DIR$+"/"
   End If
End If
_ABK$=_DIR$+"AGSP_HOTSPOT_TEST.ABK"
_IFF$="RAM:G6_ALPHA19_FIXTURE.IFF"
Trap Open Out 1,_LOG$
_IO=Errtrap
If _IO<>0
   Print "LOG OPEN FAILED ";_IO
   End
End If
Print #1,"SOURCE_TAG G6_ALPHA19_TRANSVERSAL_V2"
Print #1,"PRG_STATE ";_PRG;" RUN_MODE ";_MODE$
Print #1,"EXPECTED LIBRARY 0.15.0-alpha.19" """.rstrip())
    add(f'Print #1,"EXPECTED LIB SHA256 {candidate_sha or "PENDING"}"')
    require("_PRG<>0 and _PRG<>1 and _PRG<>-1")
    require("Aga Detect=0")
    for bank in BANKS:
        require(f"Length({bank})<>0")
    add("_BANKS_OK=1")

    stage(10,"IFF DYNAMIC 17X3X1 RAW")
    require("Exist(_IFF$)<>0")
    raw=fixture()
    reserve(15,len(raw))
    for offset in range(0,len(raw),2):
        word=int.from_bytes(raw[offset:offset+2],"big")
        add("Doke Start(15)+%d,$%04X"%(offset,word))
    add("Trap Bsave _IFF$,Start(15) To Start(15)+Length(15)\n_IO=Errtrap")
    add("If Exist(_IFF$)<>0\n   _FIXTURE_OWN=1\nEnd If")
    require("_IO<>0 or _FIXTURE_OWN<>1")
    reserve(16,52)
    add("Poke Start(16)+51,$A5")
    call("Aga Iff To Chunky(_IFF$,16)")
    add("""For _Y=0 To 2
   For _X=0 To 16
      If Peek(Start(16)+17*_Y+_X)<>((_X+_Y) and 1)
         _ERR=_STAGE : Goto _CLEANUP
      End If
   Next _X
Next _Y""")
    require("Peek(Start(16)+51)<>$A5")
    add("_IFF_OK=1\nErase 15\nErase 16")

    for index,(w,h,colours,depth,mode) in enumerate(MODES,1):
        b=100*index
        stage(b,f"OPEN {w}X{h} {colours} COLOURS")
        add(f"_W={w} : _H={h}\n_OPEN=Aga Screen Open(_W,_H,{colours},{mode})")
        require("_OPEN<>1")
        add("_OPENED=_OPENED+1\nAmos To Back\nAga Wait Vbl\nAga Wait Vbl")
        call("Aga Double Buffer")
        call("Aga Palette Set(0,0,0,0)")
        call("Aga Palette Set(1,255,255,255)")
        require("Aga Palette Get(1)<>$FFFFFF")
        call("Aga Blit Fill(0,0,_W,_H,0)")

        stage(b+10,"FICON FICHIP SINGLE SLOT AND PIXELS")
        call("Aga F Icon Bank Create(12,1)")
        require("Length(12)<>300")
        call("Aga F Chip Bank Create(11,1)")
        require("Length(11)<>301")
        reserve(13,256)
        add("""For _Y=0 To 15
   For _X=0 To 15
      Poke Start(13)+16*_Y+_X,_X and 1
   Next _X
Next _Y""")
        call("Aga F Icon Bank Put(12,1,13,0)")
        call("Aga F Chip Stage(12,11,1)")
        call("Aga F Icon(12,1,17,17,0)")
        pixels(17,17)
        call("Aga F Blit(11,1,48,17,0)")
        pixels(48,17)
        call("Aga F Blit(11,2,48,17,0)",0)
        add("_ICON_OK=_ICON_OK+1")

        stage(b+20,"CBLOCK CPU BLITTER")
        call("Aga C Block Capture(17,48,17,16,16,2)")
        call("Aga C Block Draw(17,80,17,1)")
        pixels(80,17)
        call("Aga C Block Draw(17,112,17,0)")
        pixels(112,17)
        call("Aga C Block Restore(17,2)")
        pixels(48,17)
        add("_CBLOCK_OK=_CBLOCK_OK+1")

        stage(b+30,"AGAPIC V2 CAPTURE PALETTE AND DRAW")
        call("Aga Bank Image Capture(16,17,17,16,16,-1,2)")
        require("Aga Bank Image Info(16,1)<>16 or Aga Bank Image Info(16,2)<>16")
        require(f"Aga Bank Image Info(16,3)<>{depth} or Aga Bank Image Info(16,4)<>{colours}")
        call("Aga Bank Palette Apply(16,0)")
        call("Aga Bank Image Draw(16,144,17,0)")
        pixels(144,17)
        add("_PIC_OK=_PIC_OK+1")

        stage(b+40,"BATCH 513 DESCRIPTORS")
        reserve(20,16+20*513)
        add("""_P=Start(20)
Loke _P,$424F4231
Doke _P+4,1 : Doke _P+6,20
Loke _P+8,513 : Loke _P+12,0
For _I=0 To 512
   _P=Start(20)+16+20*_I
   Loke _P,17 : Loke _P+4,176
   Loke _P+8,16 : Loke _P+12,0
   Doke _P+16,1 : Doke _P+18,0
Next _I""")
        call("Aga Bob Batch(20,65536)",0)
        call("Aga Bob Batch(20,65535)",0)
        call("Aga Bob Batch(20,513)")
        pixels(176,17)
        add("_BATCH_OK=_BATCH_OK+1")

        stage(b+50,"C2P DYNAMIC BANK BLIT ZOOM CONVERT")
        reserve(14,w*h)
        add(f"For _I=0 To {w*h//4-1}\n   Loke Start(14)+4*_I,0\nNext _I")
        call("Aga C2P Open(14)")
        add("_C2P=1")
        call("Aga C2P Blit(13,16,0,0,16,16,17,17)")
        call("Aga C2P Zoom(13,16,0,0,16,16,48,17,32,32)")
        add("""For _Y=0 To 15
   For _X=0 To 15
      If Peek(Start(14)+(17+_Y)*_W+17+_X)<>(_X and 1)
         _ERR=_STAGE : Goto _CLEANUP
      End If
      If Peek(Start(14)+(17+2*_Y)*_W+48+2*_X)<>(_X and 1)
         _ERR=_STAGE : Goto _CLEANUP
      End If
   Next _X
Next _Y""")
        call("Aga C2P Convert")
        pixels(17,17)
        call("Aga C2P Close")
        add("_C2P=0 : _C2P_OK=_C2P_OK+1")

        # V2: isolate the Runtime V1 ERR260 without dropping any test.
        add(bob_trace(b+60,depth))

        if index==3:
            stage(b+70,"SPRITE CLASSIC ON SHORT SCREEN")
            add("Trap Load _ABK$,29\n_IO=Errtrap")
            require("_IO<>0 or Length(29)<>8288")
            add("Aga Sprite Bank 29")
            for pen,rgb in ((21,(255,32,32)),(22,(255,144,32)),(23,(255,255,0))):
                call(f"Aga Palette Set({pen},{rgb[0]},{rgb[1]},{rgb[2]})")
            call("Aga Mouse Cursor(0)")
            add("_HIDDEN=1")
            call("Aga Sprite(17,96,80,1,1)")
            add("_SPR=1")
            call("Aga Sprite(17,110,80,2,1)")
            require("Aga X Sprite(17)<>110 or Aga I Sprite(17)<>2 or Aga Sprite Layer(17)<>1")
            add("For _I=1 To 50\n   Aga Wait Vbl\nNext _I")
            call("Aga Sprite Off(17)")
            add("_SPR=0")
            call("Aga Sprite Bank Free(29)")
            call("Aga Mouse Cursor(1)")
            add("_HIDDEN=0 : _SPR_OK=1")

            stage(b+80,"COPPER MORE THAN 62 INSTRUCTIONS")
            call("Aga Blit Clear(0,0,_W,_H)")
            call("Aga Copper Clear")
            add("_COP=1")
            call("Aga Copper Wait(_H,0)",0)
            add("""For _I=0 To 39
   _RC=Aga Copper Wait(4*_I,0)
   If _RC<>1
      _ERR=_STAGE : Goto _CLEANUP
   End If
   _RC=Aga Copper Move($180,(_I and 15)*$111)
   If _RC<>1
      _ERR=_STAGE : Goto _CLEANUP
   End If
Next _I""")
            call("Aga Copper Wait(_H-1,0)")
            call("Aga Copper Move($180,0)")
            call("Aga Copper End")
            call("Aga Copper On")
            present()
            add("For _I=1 To 50\n   Aga Wait Vbl\nNext _I")
            call("Aga Copper Off")
            add("_COP=0 : _COP_OK=1")

        stage(b+90,"CLOSE AND RELEASE OWNED BANKS")
        add("Aga Screen Close\nAmos To Front\n_OPEN=0 : _CLOSED=_CLOSED+1")
        require("Aga Mouse X<>-1")
        release()
        add("_MODES=_MODES+1")

    add("""_CLEANUP:
If _OPEN=1
   If _SPR=1
      _RC=Aga Sprite Off(17)
      If _RC<>1
         _CLEAN_ERR=_CLEAN_ERR+1
      End If
   End If
   If _HIDDEN=1
      _RC=Aga Mouse Cursor(1)
      If _RC<>1
         _CLEAN_ERR=_CLEAN_ERR+1
      End If
   End If
   If _COP=1
      _RC=Aga Copper Off
      If _RC<>1
         _CLEAN_ERR=_CLEAN_ERR+1
      End If
   End If
   If _C2P=1
      _RC=Aga C2P Close
      If _RC<>1
         _CLEAN_ERR=_CLEAN_ERR+1
      End If
   End If
   Aga Screen Close
   Amos To Front
   _OPEN=0 : _CLOSED=_CLOSED+1
End If
If _BANKS_OK=1""")
    release("   ")
    add("""End If
If _FIXTURE_OWN=1
   Trap Kill _IFF$
   If Errtrap<>0
      _CLEAN_ERR=_CLEAN_ERR+1
   End If
End If
If _ERR=0 and _CLEAN_ERR=0 and _MODES=3 and _OPENED=3 and _CLOSED=3
   If _IFF_OK=1 and _ICON_OK=3 and _CBLOCK_OK=3 and _PIC_OK=3
      If _C2P_OK=3 and _BATCH_OK=3 and _BOB_OK=3 and _SPR_OK=1 and _COP_OK=1
         _RESULT=1
      End If
   End If
End If
_VERDICT$="FAIL"
If _RESULT=1
   _VERDICT$="FUNCTIONAL_PASS_VISUAL_CONFIRMATION_REQUIRED"
End If
Print #1,"MODES ";_MODES;" IFF_OK ";_IFF_OK;" ICON_OK ";_ICON_OK;" CBLOCK_OK ";_CBLOCK_OK
Print #1,"PIC_OK ";_PIC_OK;" C2P_OK ";_C2P_OK;" BATCH_OK ";_BATCH_OK;" BOB_OK ";_BOB_OK
Print #1,"SPR_OK ";_SPR_OK;" COP_OK ";_COP_OK;" OPENED ";_OPENED;" CLOSED ";_CLOSED
Print #1,"CLOSE_RETURNED ";_CLOSED
Print #1,"CHIP_BEFORE ";_CHIP0;" CHIP_AFTER ";Chip Free
Print #1,"FAST_BEFORE ";_FAST0;" FAST_AFTER ";Fast Free
Print #1,"RESULT ";_RESULT;" ERR ";_ERR;" CLEAN_ERR ";_CLEAN_ERR;" VERDICT ";_VERDICT$
Trap Close 1
_IO=Errtrap
Print "G6 TEST ";_VERDICT$;" ERR ";_ERR;" CLEAN ";_CLEAN_ERR
Print "RAM LOG ";_LOG$;" IO ";_IO
End""")
    source="\n".join(lines)+"\n"
    # Preserve the exact alpha.19 V2 generator; alpha.20 only changes
    # identification and the private temporary IFF filename.
    if candidate_sha=="24905aa5b62a9468d91ec6f46a674c3b11b8253f820599361595ceaadc68a33d":
        assert source.count("' G6 ALPHA.19: V2 Bob diagnostic, same transversal B/C test.")==1
        source=source.replace("' G6 ALPHA.19: V2 Bob diagnostic, same transversal B/C test.","' G6 ALPHA.20: V3 Bob fix, same transversal B/C test.")
        assert source.count("G6_ALPHA19_TRANSVERSAL_V2")==1
        source=source.replace("G6_ALPHA19_TRANSVERSAL_V2","G6_ALPHA20_TRANSVERSAL_V3")
        assert source.count("EXPECTED LIBRARY 0.15.0-alpha.19")==1
        source=source.replace("EXPECTED LIBRARY 0.15.0-alpha.19","EXPECTED LIBRARY 0.15.0-alpha.20")
        assert source.count("RAM:G6_ALPHA19_FIXTURE.IFF")==1
        source=source.replace("RAM:G6_ALPHA19_FIXTURE.IFF","RAM:G6_ALPHA20_FIXTURE.IFF")
    assert all(len(line)<=220 for line in source.splitlines())
    assert source.count("Aga Screen Open(")==3
    assert source.count("Aga Sprite(17,")==2
    assert source.count("Aga Copper On")==1
    return source.encode("ascii")


def preflight(source):
    with TemporaryDirectory(prefix="g6_campaign_") as folder:
        path=Path(folder)/"G6_TRANSVERSAL.asc"
        path.write_bytes(source)
        findings=analyze_source(path,strict_target=True)
        assert not findings,findings
        verify(source.decode("ascii"))
        assert not scan(path),scan(path)
        verify_modes(path)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--candidate-sha256",help="exact qualified G6 candidate SHA")
    args=p.parse_args()
    source=campaign(args.candidate_sha256)
    preflight(source)
    print("G6_TRANSVERSAL_PREFLIGHT_PASS",len(source),sha256(source).hexdigest(),
          "B/C NOT RUN; NO ACTIVATION",flush=True)
    if args.candidate_sha256:
        for i in range(0,len(source),1536):
            print("G6_ASC_PAYLOAD",i//1536,base64.b64encode(source[i:i+1536]).decode("ascii"))
