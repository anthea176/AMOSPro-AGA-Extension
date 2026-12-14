#!/usr/bin/env python3
"""Prepare one focused alpha.28 B/C ASC and AGPC fixture in memory.
Only temporary files for static preflight. Never install a Lib, replace
tests/current or publish any candidate artifact from this script.
"""
from hashlib import sha1,sha256
from pathlib import Path
from struct import unpack
from tempfile import TemporaryDirectory
from amos_preflight import analyze_source
from m16_agapic import pack_image
from m19_p28_agapic_planar_cache import make_cache_abk,parse_cache_abk
from m18_ficon16_model import build_bank

ROOT=Path(__file__).resolve().parents[1]
CURRENT=ROOT/"tests/current"
LIB_SHA="393aed699fdb802e1994b68b6e2b929a9b50619cc3f4d4965393813c75cd3fb9"
PARENT_SHA="ffaa3172b4f3c4c4afa86f1de687ecb1a7c041f717d9f58342c7729b0573af82"
ASC="G015_ALPHA28_RESIDUAL.asc"
LOW="G015_A28_AGPC_LOW_BANK10.ABK"
V1="AGPC_P28_V1_BANK11.abk"
V2="AGPC_P28_V2_BANK13.abk"
SPR="AGSP_HOTSPOT_TEST.ABK"
PINS={V1:"204f8882bb922068bf2e5b061f4c7fa80911ff67",
      V2:"96181fbeb786bc52ab28c0b0caa26201354ea166",
      SPR:"5ad12021ff9dda32dd23b1ffe15695dc1abd43b6"}
# Nine cache screens, all depths plus 8-plane high resolution.
# Two interlace screens qualify Playfield without assuming DB support.
MODES=((640,256,1,0x29000),(320,200,2,0x21000),
       (352,288,3,0x21000),(320,256,4,0x21000),
       (640,256,5,0x29000),(320,256,6,0x21000),
       (352,288,7,0x21000),(320,256,8,0x21000),
       (640,256,8,0x29000),(320,512,4,0x21004),
       (640,512,4,0x29004))
PIX=bytes(x&1 for y in range(16) for x in range(16))
ALPHA=bytes(int(x%4<2) for y in range(16) for x in range(16))

def blob(data):
    return sha1(f"blob {len(data)}".encode()+b"\0"+data).hexdigest()

def fixture():
    source=pack_image(16,16,8,PIX,ALPHA)
    raw=make_cache_abk(source,10)
    bank,flags,snap=parse_cache_abk(raw,expected_source=source)
    assert (bank,flags,len(raw),snap.depth,snap.mode_id)==(10,3,380,8,0xffffffff)
    assert bytes(snap.colour(x,y) for y in range(16) for x in range(16))==PIX
    assert bytes(snap.visible(x,y) for y in range(16) for x in range(16))==ALPHA
    return raw,snap

def pixels_at(snap,x,y,cx,cy,mode,bg,w,h,draw=True):
    # Independent screen-pixel oracle for a fully in-bounds capture.
    out=[]
    assert 0<=cx<=w-16 and 0<=cy<=h-16
    for dy in range(cy,cy+16):
        for dx in range(cx,cx+16):
            sx,sy=dx-x,dy-y
            if draw and 0<=sx<16 and 0<=sy<16 and (mode==0 or snap.visible(sx,sy)):
                out.append(snap.colour(sx,sy))
            else:
                out.append(bg)
    return bytes(out)

def words(pixels):
    # FICON capture: inverted zero mask then eight plane words per row.
    out=[]
    for y in range(16):
        row=pixels[y*16:y*16+16]
        out.append(sum((0x8000>>x) for x,c in enumerate(row) if c==0))
        for p in range(8):
            out.append(sum((0x8000>>x) for x,c in enumerate(row) if c&(1<<p)))
    canonical=build_bank((pixels,)*4)
    assert tuple(out)==unpack(">144H",canonical[12:300])
    return out

def generate():
    data={name:(CURRENT/name).read_bytes() for name in PINS}
    assert all(blob(data[name])==pin for name,pin in PINS.items())
    low,small=fixture()
    n1,f1,big=parse_cache_abk(data[V1])
    n2,f2,mode_cache=parse_cache_abk(data[V2])
    assert (n1,f1,n2,f2)==(11,3,13,3)
    assert big.mode_id==0xffffffff and mode_cache.mode_id==0x21000
    assert max(big.colour(x,y) for y in range(16) for x in range(16))==254
    assert len(data[SPR])==8308
    lines=[]; tables=[]; captures=draws=rejects=pf_calls=0
    def add(*s):
        lines.extend(s)
    def require(bad):
        add("If "+bad,"   _ERR=_STAGE : Goto _CLEANUP","End If")
    def rc(command,expected=1):
        add("_RC="+command)
        require(f"_RC<>{expected}")
    def stage(num,label):
        add(f'_STAGE={num} : Print #1,"STAGE ";_STAGE;" {label}"')
    def cap(snap,x,y,cx,cy,mode,bg,w,h,draw=True):
        nonlocal captures
        label=f"_PIX{captures+1}"
        expected=words(pixels_at(snap,x,y,cx,cy,mode,bg,w,h,draw))
        tables.append(label+":")
        for i in range(0,len(expected),12):
            tables.append("Data "+",".join(str(v) for v in expected[i:i+12]))
        rc(f"Aga F Icon Capture(12,1,{cx},{cy})")
        add(f"Restore {label}",
            "For _ROW=0 To 15",
            "   For _WORD=0 To 8",
            "      Read _EXP",
            "      _ACT=Deek(Start(12)+12+18*_ROW+2*_WORD) and $FFFF",
            "      If _ACT<>_EXP",
            '         Print #1,"PIXEL_BAD ROW ";_ROW;" WORD ";_WORD;" ACT ";_ACT;" EXP ";_EXP',
            "         _ERR=_STAGE : Goto _CLEANUP",
            "      End If","   Next _WORD","Next _ROW",
            "_PIXEL_OK=_PIXEL_OK+1")
        captures+=1
    def paint(bank,snap,x,y,cx,cy,mode,bg,w,h,expected=1):
        nonlocal draws,rejects
        rc(f"Aga Cache Blit({bank},{x},{y},{mode})",expected)
        if expected: draws+=1
        else: rejects+=1
        cap(snap,x,y,cx,cy,mode,bg,w,h,bool(expected))
    def swap():
        add("_SW=0","For _TRY=1 To 40","   If _SW=0",
            "      _SW=Aga Swap","      If _SW=0","         Aga Wait Vbl",
            "      End If","   End If","Next _TRY")
        require("_SW<>1")
        add("_SWAPS=_SWAPS+1","Aga Wait Vbl","Aga Wait Vbl")
    add("' Alpha.28 focused residual campaign; explicit Close only.",
        "' Generated by tools/prepare_g015_alpha28_bc.py. B/C not yet executed.",
        "' Four ABK files beside program; banks 10,11,12,13,29 free.",
        "Set Buffer 200","Cls",
        '_PRG=Prg State : _MODE$="UNKNOWN" : _LOG$="SYS:G015_A28_UNKNOWN.TXT"',
        "If _PRG=0",'   _MODE$="INTERPRETED" : _LOG$="SYS:G015_A28_INTERPRETED.TXT"',"End If",
        "If _PRG=1",'   _MODE$="RUNTIME" : _LOG$="SYS:G015_A28_RUNTIME.TXT"',"End If",
        "If _PRG=-1",'   _MODE$="COMPILED" : _LOG$="SYS:G015_A28_COMPILED.TXT"',"End If",
        "_ERR=0 : _CLEAN_ERR=0 : _OPEN=0 : _OWN=0 : _STAGE=1",
        "_OPENED=0 : _CLOSED=0 : _PF_OK=0 : _PIXEL_OK=0 : _SWAPS=0",
        "_SPR=0 : _HIDDEN=0 : _VIS_OK=0 : _MEM_OK=0",
        "_DIR$=Dir$","If Len(_DIR$)>0","   _LAST$=Right$(_DIR$,1)",
        '   If _LAST$<>":" and _LAST$<>"/"','      _DIR$=_DIR$+"/"',"   End If","End If",
        "Trap Open Out 1,_LOG$","_IO=Errtrap","If _IO<>0",
        '   Print "LOG OPEN FAILED ";_IO',"   End","End If",
        'Print #1,"SOURCE_TAG G015_ALPHA28_RESIDUAL_V1"',
        'Print #1,"PRG_STATE ";_PRG;" RUN_MODE ";_MODE$',
        'Print #1,"EXPECTED LIBRARY 0.15.0-alpha.28"',
        f'Print #1,"EXPECTED LIB SHA256 {LIB_SHA}"')
    require("_PRG<>0 and _PRG<>1 and _PRG<>-1")
    require("Aga Detect=0")
    for bank in (10,11,12,13,29):
        require(f"Length({bank})<>0")
    add("_OWN=1","_CHIP1=Chip Free : _FAST1=Fast Free : _MEM_OK=1",
        'Print #1,"MEM PRE_AGA LOG_OPEN CHIP ";_CHIP1;" FAST ";_FAST1')
    for bank,name in ((10,LOW),(11,V1),(13,V2)):
        add(f'_FILE$=_DIR$+"{name}"',f"Trap Load _FILE$,{bank}","_IO=Errtrap")
        require(f"_IO<>0 or Length({bank})<>360")
    for ix,(w,h,depth,mid) in enumerate(MODES,1):
        bg=(1<<depth)-1; base=100*ix
        stage(base,f"OPEN {w}X{h} DEPTH {depth} MODEID {mid}")
        add(f"_OPEN=Aga Screen Open({w},{h},{bg+1},{mid})")
        require("_OPEN<>1")
        add("_OPENED=_OPENED+1","Amos To Back","Aga Wait Vbl","Aga Wait Vbl")
        stage(base+1,"PLAYFIELD PRE DB")
        rc("Aga Sprite Playfield(-1)",0)
        rc("Aga Sprite Playfield(4)",0)
        for v in (0,1,2,3,0 if ix==8 else 3):
            add(f"_RC=Aga Sprite Playfield({v})",
                f'Print #1,"PF MODE {v} RC ";_RC')
            require("_RC<>1")
            add("_PF_OK=_PF_OK+1")
            pf_calls+=1
        if ix<=9:
            stage(base+2,"DB AND CACHE")
            rc("Aga Double Buffer")
            rc("Aga Sprite Playfield(3)",0)
            rc("Aga F Icon Bank Create(12,1)")
            require("Length(12)<>300")
            add("For _PAGE=1 To 2",'Print #1,"PAGE ";_PAGE')
            rc(f"Aga Blit Fill(0,0,{w},{h},{bg})")
            paint(10,small,17,17,17,17,0,bg,w,h)
            paint(10,small,49,17,49,17,1,bg,w,h)
            paint(10,small,-1,-1,0,0,0,bg,w,h)
            rc(f"Aga Cache Blit(10,{w},1,1)")
            draws+=1
            paint(11,big,81,17,81,17,1,bg,w,h,int(depth==8))
            if depth==8:
                paint(13,mode_cache,113,17,113,17,1,bg,w,h,int(mid==0x21000))
            swap()
            add("Next _PAGE","Erase 12")
        if ix in (8,9):
            stage(base+3,f"VISUAL SPRITE WALL PF {0 if ix==8 else 3}")
            for pen,r,g,b in ((0,12,20,30),(1,64,96,128),
                              (21,255,32,32),(22,255,144,32),(23,255,255,0)):
                rc(f"Aga Palette Set({pen},{r},{g},{b})")
            rc(f"Aga Blit Fill(0,0,{w},{h},0)")
            rc(f"Aga Blit Fill(0,100,{w},52,1)")
            rc(f'Aga Text(12,24,1,"PF {0 if ix==8 else 3} - SPRITE CROSSING WALL")')
            swap()
            add(f'_FILE$=_DIR$+"{SPR}"',"Trap Load _FILE$,29","_IO=Errtrap")
            require("_IO<>0 or Length(29)<>8288")
            rc("Aga Mouse Cursor(0)")
            add("_HIDDEN=1","Aga Wait Vbl","Aga Sprite Bank 29")
            rc("Aga Sprite(17,96,64,1,1)")
            add("_SPR=1","For _Y=64 To 168 Step 4")
            rc("Aga Sprite(17,96,_Y,1,1)")
            add("Aga Wait Vbl","If _Y=116",
                "   For _HOLD=1 To 100","      Aga Wait Vbl","   Next _HOLD",
                "End If","Next _Y")
            rc("Aga Sprite Off(17)")
            add("_SPR=0")
            rc("Aga Mouse Cursor(1)")
            add("_HIDDEN=0","_VIS_OK=_VIS_OK+1")
        stage(base+9,"EXPLICIT CLOSE")
        add("Aga Screen Close","Amos To Front","_OPEN=0 : _CLOSED=_CLOSED+1",
            "Wait Vbl","Wait Vbl")
        require("Aga Mouse X<>-1")
        if ix in (8,9):
            add("If Length(29)<>0","   Erase 29","End If")
    add("_CLEANUP:",
        "If _OPEN=1",
        "   If _SPR=1","      _RC=Aga Sprite Off(17)","      If _RC<>1",
        "         _CLEAN_ERR=_CLEAN_ERR+1","      End If","   End If",
        "   If _HIDDEN=1","      _RC=Aga Mouse Cursor(1)","      If _RC<>1",
        "         _CLEAN_ERR=_CLEAN_ERR+1","      End If","   End If",
        "   Aga Screen Close","   Amos To Front","   _OPEN=0 : _CLOSED=_CLOSED+1",
        "End If","If _OWN=1")
    for bank in (10,11,12,13,29):
        add(f"   If Length({bank})<>0",f"      Erase {bank}","   End If")
    add("End If","_RESULT=0",
        f"If _ERR=0 and _CLEAN_ERR=0 and _OPENED={len(MODES)} and _CLOSED={len(MODES)}",
        f"   If _PF_OK={pf_calls} and _PIXEL_OK={2*captures} and _VIS_OK=2 and _SWAPS=20",
        "      _RESULT=1","   End If","End If",
        'Print #1,"PF_OK ";_PF_OK;" PIXEL_OK ";_PIXEL_OK;" SWAPS ";_SWAPS',
        'Print #1,"VIS_SEQUENCE ";_VIS_OK;" OPENED ";_OPENED;" CLOSED ";_CLOSED',
        "If _MEM_OK=1",'   Print #1,"MEM EXPLICIT_DELTA CHIP ";Chip Free-_CHIP1;" FAST ";Fast Free-_FAST1',
        "End If",
        'Print #1,"RESULT ";_RESULT;" ERR ";_ERR;" CLEAN_ERR ";_CLEAN_ERR;" STAGE ";_STAGE',
        "If _RESULT=1",'   Print #1,"VERDICT PASS"',"Else",'   Print #1,"VERDICT FAIL"',"End If",
        "Trap Close 1","_IO=Errtrap",
        'Print "G015 A28 RESULT ";_RESULT;" ERR ";_ERR;" CLEAN ";_CLEAN_ERR',
        'Print "DISK LOG ";_LOG$;" IO ";_IO',"End")
    source=("\n".join(lines+[""]+tables)+"\n").encode("ascii")
    assert source.count(b"Aga Screen Open(")==len(MODES)
    assert captures==38 and pf_calls==55 and rejects==8 and draws==39
    return source,low,dict(pf=pf_calls,pixels=2*captures,cache_ok=2*draws,
                           cache_refused=2*rejects,open_close=len(MODES),swaps=20)

def main():
    raw=(ROOT/"dist/AMOSPro_AGA.Lib").read_bytes()
    good=(ROOT/"dist/AMOSPro_AGA_LAST_GOOD.Lib").read_bytes()
    assert len(raw)==201184 and sha256(raw).hexdigest()==PARENT_SHA and raw==good
    source,low,expected=generate()
    assert generate()==(source,low,expected)
    with TemporaryDirectory(prefix="g015_a28_bc_") as tmp:
        path=Path(tmp)/ASC
        path.write_bytes(source)
        findings=analyze_source(path,strict_target=True)
        for f in findings:print(f,flush=True)
        assert not findings,"strict static preflight failed"
    for name,payload in ((ASC,source),(LOW,low)):
        print("G015_A28_PREPARED",name,len(payload),sha256(payload).hexdigest(),blob(payload),flush=True)
    print("G015_A28_PREFLIGHT_PASS",expected,
          "B/C/D not executed; no installed files written",flush=True)

if __name__=="__main__":
    main()
