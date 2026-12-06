#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""Validate the exact P3c 320-byte CPU OS witness; no DMA-retirement proof.

Both P2 private contexts must retain all their streams. Neither a neutral
sprite nor two accepted Intuition requests authorizes FreeMem/FreeSprite.
"""
import argparse
import json
from pathlib import Path
from struct import pack,unpack

SIZE=320
LONGS=80
MAGIC=0x50334331
P2_MAGIC=0x50324832
STREAM_SIZE=4096
HANDOFF_Y=32
SPRITE_Y=96

def validate(data: bytes):
    if len(data)!=SIZE:
        raise ValueError(f"expected exactly {SIZE} bytes, got {len(data)}")
    a=unpack(">80I",data)
    if a[30]!=MAGIC or a[31]!=SIZE:
        raise ValueError("P3c witness magic/size mismatched")
    if (a[9],a[10],a[11])!=(19,64,3):
        raise ValueError(f"P3c not complete: stage={a[9]}, rc={a[10]}, attached={a[11]}")
    gfx,intui,screen,vp,ucla,uclb,chip=a[:7]
    lof_a,lof_b,view=a[12:15]
    window,blank,desc,owned,osdata,posctl,reset_field,wait,sa,sb,width,hw=a[32:44]
    p2a=a[15:30]
    p2b=a[48:63]
    uclc,sc,lof_c,phase,release,fetch=a[63:69]
    if not all((gfx,intui,screen,vp,ucla,uclb,uclc,chip,view,
                lof_a,lof_b,lof_c,window,blank,desc,osdata,sa,sb,sc)):
        raise ValueError("missing OS/display/sprite pointer")
    if any(v&1 for v in (gfx,intui,screen,vp,ucla,uclb,uclc,chip,view,
                         lof_a,lof_b,lof_c,window,blank,desc,osdata,sa,sb,sc)):
        raise ValueError("unaligned pointer")
    if vp!=screen+44 or len({ucla,uclb,uclc})!=3:
        raise ValueError("screen ViewPort ownership or UCL identity invalid")
    if owned!=1 or width!=16 or hw!=0:
        raise ValueError("not exclusively owned 16px sprite1, or unknown hardware status")
    if (sa,sb,sc)!=(chip+STREAM_SIZE,chip+3*STREAM_SIZE,chip+5*STREAM_SIZE):
        raise ValueError("sprite A/B/neutral C blocks not disjoint CHIP regions")
    if (p2a!=(
            P2_MAGIC,3,screen,vp,ucla,uclb,chip,sa,
            chip+2*STREAM_SIZE,sb,1,view,lof_a,0,1)):
        raise ValueError("P2 handoff A->B context not retained/consistent")
    if (p2b!=(
            P2_MAGIC,3,screen,vp,uclb,uclc,chip+2*STREAM_SIZE,sb,
            chip+4*STREAM_SIZE,sc,1,view,lof_b,0,2)):
        raise ValueError("P2 handoff B->C context not retained/consistent")
    pos=(posctl>>16)&65535
    ctl=posctl&65535
    y0=(pos>>8)&255
    y1=(ctl>>8)&255
    if not SPRITE_Y<=y0<=239 or y1!=(y0+16)&255:
        raise ValueError("OS sprite header vstart/vstop mismatch")
    if ctl&0xe6 or pos&0x80:
        raise ValueError("attached, extended-Y or double scan sprite rejected")
    if reset_field&65535:
        raise ValueError("unexpected low halfword in RESET1 slot")
    reset=reset_field>>16
    if reset!=(((y0-(SPRITE_Y-HANDOFF_Y-1))<<8)&65535):
        raise ValueError("invalid reset POS/CTL word")
    if wait!=0x2041fffe:
        raise ValueError("invalid UCL CWAIT witness")
    if phase!=3 or release!=0 or fetch!=0:
        raise ValueError("C not reached or unauthorized release/DMA proof claimed")
    if any(a[44:48]) or any(a[69:80]):
        raise ValueError("reserved witness words are nonzero")
    return {
        "test":"P3c two OS handoffs, real sprite1 A->B->blank C, MC68020",
        "cpu_os_handoffs_accepted":2,
        "dos_rc":64,
        "phase":phase,
        "owned_sprite_channel":1,
        "sprite_width":width,
        "start_y_from_os_header":y0,
        "stop_y_from_os_header":y1,
        "screen":f"0x{screen:08x}",
        "owned_viewport":f"0x{vp:08x}",
        "ucl_a":f"0x{ucla:08x}",
        "ucl_b":f"0x{uclb:08x}",
        "ucl_c":f"0x{uclc:08x}",
        "sprite_a_red_chip":f"0x{sa:08x}",
        "sprite_b_yellow_chip":f"0x{sb:08x}",
        "sprite_c_blank_chip":f"0x{sc:08x}",
        "cpu_lof_a":f"0x{lof_a:08x}",
        "cpu_lof_b":f"0x{lof_b:08x}",
        "cpu_lof_c":f"0x{lof_c:08x}",
        "cpu_lof_a_to_b_changed":lof_a!=lof_b,
        "cpu_lof_b_to_c_changed":lof_b!=lof_c,
        "p2_a_held":True,
        "p2_b_held":True,
        "sprite1_fetch_verified_by_hardware":False,
        "copper_execution_verified_by_hardware":False,
        "old_stream_dma_retirement_proven":False,
        "safe_to_free_any_stream":False,
        "note":"CPU-side evidence only; visual and WinUAE cycle-exact DMA logs required."
    }

def fixture():
    # Entirely synthetic fixture, never a WinUAE / DMA observation.
    chip=0x60000
    screen,vp=0x50000,0x5002c
    ucla,uclb,uclc=0xa0000,0xa1000,0xa2000
    lof_a,lof_b,lof_c,view=0xd1000,0xd2000,0xd3000,0xd0000
    a=[0]*LONGS
    a[:7]=(0x40000,0x43000,screen,vp,ucla,uclb,chip)
    a[9:15]=(19,64,3,lof_a,lof_b,view)
    a[15:30]=(P2_MAGIC,3,screen,vp,ucla,uclb,chip,chip+4096,
              chip+8192,chip+12288,1,view,lof_a,0,1)
    a[30:]=(MAGIC,320,0x56000,0x59000,0x57000,1,0x58000,
            0x60007000,0x21000000,0x2041fffe,chip+4096,chip+12288,16,0,
            0,0,0,0,
            P2_MAGIC,3,screen,vp,uclb,uclc,chip+8192,chip+12288,
            chip+16384,chip+20480,1,view,lof_b,0,2,
            uclc,chip+20480,lof_c,3,0,0,
            *([0]*11))
    return pack(">80I",*a)

def self_test():
    result=validate(fixture())
    assert result["dos_rc"]==64 and not result["safe_to_free_any_stream"]
    count=0
    tests=((9,17),(10,62),(11,2),(15,0),(16,7),(20,0),(21,0),
           (22,0),(23,0),(24,0),(25,0),(26,0),(27,0),(28,1),
           (29,0),(30,0),(31,192),(34,0),(35,0),(36,0),
           (37,0x60700000),(38,0),(39,0),(40,0),(41,0),
           (42,32),(43,1),(48,0),(49,7),(50,0),(51,0),
           (52,0),(53,0),(54,0),(55,0),(56,0),
           (57,0),(58,0),(59,0),(60,0),(61,1),(62,0),
           (63,0),(64,0),(65,0),(66,2),(67,1),(68,1),(69,1))
    for idx,value in tests:
        a=list(unpack(">80I",fixture()))
        a[idx]=value
        try:
            validate(pack(">80I",*a))
        except ValueError:
            count+=1
        else:
            raise AssertionError(f"mutated field {idx} unexpectedly accepted")
    for damaged in (fixture()[:-1],fixture()+b"\0"):
        try:
            validate(damaged)
        except ValueError:
            count+=1
        else:
            raise AssertionError("incorrect trace length accepted")
    print("M19_P3C_TRACE_SELF_TEST_PASS",count+1,flush=True)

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
