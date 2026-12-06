#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""P3b exact 192-byte CPU witness parser, never a sprite DMA hardware fence."""
import argparse
import json
from pathlib import Path
from struct import pack,unpack

SIZE=192
MAGIC=0x50334231
P2_MAGIC=0x50324832
STREAM_SIZE=4096
HANDOFF_Y=32
SPRITE_Y=96

def validate(data: bytes):
    if len(data)!=SIZE:
        raise ValueError(f"expected exactly {SIZE} bytes, got {len(data)}")
    a=unpack(">48I",data)
    if a[30]!=MAGIC or a[31]!=SIZE:
        raise ValueError("P3b witness magic/size mismatched")
    if a[9]!=17 or a[10]!=62 or a[11]!=2:
        raise ValueError("P3b transaction incomplete or wrong RC")
    gfx,intui,screen,vp,ucla,uclb,chip=a[:7]
    view,lof_a,lof_b=a[14],a[12],a[13]
    window,blank,desc,owned,osdata,posctl,reset_field,wait,sa,sb,width,hw=a[32:44]
    # RESET1 is a WORD at the start of its 4-byte state slot (68k big-endian).
    reset=(reset_field>>16)&65535
    if reset_field&65535:
        raise ValueError("unexpected low-halfword in RESET1 slot")
    if not all((gfx,intui,screen,vp,ucla,uclb,chip,view,lof_a,lof_b,
                window,blank,desc,osdata,sa,sb)):
        raise ValueError("missing OS/display/sprite pointer")
    if any(x&1 for x in (gfx,intui,screen,vp,ucla,uclb,chip,view,
                         lof_a,lof_b,window,blank,desc,osdata,sa,sb)):
        raise ValueError("unaligned pointer")
    if vp!=screen+44 or ucla==uclb:
        raise ValueError("VP not owned by Screen or UCL not replaced")
    if owned!=1 or width!=16 or hw!=0:
        raise ValueError("sprite1 ownership/width/hardware status invalid")
    if (sa,sb)!=(chip+STREAM_SIZE,chip+3*STREAM_SIZE):
        raise ValueError("P2 sprite streams not the expected CHIP generations")
    pos=(posctl>>16)&65535
    ctl=posctl&65535
    vstart=(pos>>8)&255
    vstop=(ctl>>8)&255
    if not SPRITE_Y<=vstart<=239 or vstop!=(vstart+16)&255:
        raise ValueError("OS sprite POS/CTL start and stop inconsistent")
    if ctl&0xe6 or pos&0x80:
        raise ValueError("attached, extended-Y or double scan sprite rejected")
    if reset!=(((vstart-(SPRITE_Y-HANDOFF_Y-1))<<8)&65535):
        raise ValueError("reset control word not from OS sprite header")
    if wait!=0x2041fffe:
        raise ValueError("wrong first handoff WAIT")
    if any(a[44:48]):
        raise ValueError("reserved witness fields must be zero")
    p2=a[15:30]
    if tuple(p2)!=(P2_MAGIC,3,screen,vp,ucla,uclb,chip,sa,
                   chip+2*STREAM_SIZE,sb,1,view,lof_a,0,1):
        raise ValueError("P2 held generation identity inconsistent")
    return {
        "test":"P3b real sprite1 private CHIP generation A/B",
        "cpu_software_handoff":"ACCEPTED",
        "dos_rc":62,
        "sprite_channel_acquired":1,
        "mode_px":16,
        "sprite_start_y_control":vstart,
        "sprite_stop_y_control":vstop,
        "old_ucl":f"0x{ucla:08x}",
        "new_ucl":f"0x{uclb:08x}",
        "old_sprite1_chip_stream":f"0x{sa:08x}",
        "new_sprite1_chip_stream":f"0x{sb:08x}",
        "old_lof_cpu":f"0x{lof_a:08x}",
        "new_lof_cpu":f"0x{lof_b:08x}",
        "cpu_lof_address_changed":lof_a!=lof_b,
        "retained":True,
        "ucopper_hardware_active_verified":False,
        "sprite_dma_fetch_verified":False,
        "old_stream_dma_retirement_proven":False,
        "safe_to_free_old_stream":False,
        "limitation":"CPU-side OS witness; WinUAE visual and debugger evidence required"
    }

def fixture():
    # A P3b self-consistent synthetic CPU trace, not a live WinUAE result.
    a=[0]*48
    a[:7]=(0x31000,0x32000,0x33000,0x3302c,0x34000,0x35000,0x40000)
    a[9:15]=(17,62,2,0x51000,0x52000,0x50000)
    a[15:30]=(P2_MAGIC,3,0x33000,0x3302c,0x34000,0x35000,
              0x40000,0x41000,0x42000,0x43000,1,0x50000,0x51000,0,1)
    a[30:]=(MAGIC,192,0x53000,0x54000,0x55000,1,0x56000,0x60007000,
            0x21000000,0x2041fffe,0x41000,0x43000,16,0,0,0,0,0)
    return pack(">48I",*a)

def self_test():
    assert not validate(fixture())["sprite_dma_fetch_verified"]
    assert validate(fixture())["new_sprite1_chip_stream"]=="0x00043000"
    mutations=((9,16),(10,60),(11,1),(15,0),(16,7),(20,0),
               (21,0),(22,0),(23,0),(24,0),(25,0),(26,0),(27,0),
               (28,1),(29,0),(30,0),(31,128),(34,0),(35,0),
               (36,0),(37,0x60700000),(38,0),(39,0),
               (40,0),(41,0),(42,32),(43,1),(44,1))
    count=0
    for i,value in mutations:
        a=list(unpack(">48I",fixture()))
        a[i]=value
        try:
            validate(pack(">48I",*a))
        except ValueError:
            count+=1
        else:
            raise AssertionError(f"mutated field {i} wrongly passed")
    try:
        validate(fixture()[:-1])
    except ValueError:
        count+=1
    else:
        raise AssertionError("truncation passed")
    print("M19_P3B_TRACE_SELF_TEST_PASS",count+2,flush=True)

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--self-test",action="store_true")
    p.add_argument("--receipt",type=Path)
    opt=p.parse_args()
    if opt.self_test:
        self_test()
    elif opt.receipt:
        print(json.dumps(validate(opt.receipt.read_bytes()),indent=2))
    else:
        p.error("specify --self-test or --receipt FILE")
