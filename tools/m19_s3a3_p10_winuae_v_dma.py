#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""P10: read WinUAE 'v' TEXT DMA matrix, recover independent SPR1 bus reads.

Strict reference format from tonioni/WinUAE debug.cpp: decode_dma_record()
prints a 'Line: ...' header followed by blocks of eight rows. Each row
holds 17-character columns (15-character payload + two spaces). The
fourth/fifth/sixth rows in a block are source, value and DMA address.
The SPR1 source has 'SPR1   xxx' from get_record_dma_info().
This is a *format parser*, NOT a live WinUAE result or a DMA retirement
certificate. Debugger 'v' is only cycle-accurate in cycle-exact mode.
"""
import argparse
import hashlib
import json
import re
from pathlib import Path
from test_m19_s3a3_handoff_p3c_trace import validate as validate_p3c

LINE = re.compile(r"^Line: ([0-9A-Fa-f]{3})/([0-9A-Fa-f]{3}) \([ \d]+/[ \d]+\) HPOS [0-9A-Fa-f]{2} \([ \d]+\):")
SPR1 = re.compile(r"^SPR1\s+[0-9a-fA-F]{3}$")
HEXD = re.compile(r"^[0-9a-fA-F]{8}$")
VALUE = re.compile(r"^[0-9a-fA-F]{4}$")
MAX_RAW = 2_000_000
MAX_ROWS = 100_000
WIDTH = 17
CHIP_SPAN = 4096
PHASES=("A","B","C")

class DmaParseError(ValueError):
    pass

def need(ok,message):
    if not ok:
        raise DmaParseError(message)

def sha(b):
    return hashlib.sha256(b).hexdigest()

def columns(row):
    # WinUAE writes each cell as %15s followed by two spaces.
    # Preserve exact alignment; do NOT split on runs of spaces.
    need(len(row)%WIDTH==0 and len(row)>0,
         "WinUAE DMA row is not a sequence of 17-character columns")
    return [row[i:i+WIDTH].strip() for i in range(0,len(row),WIDTH)]

def matrix_v(raw):
    """Return all sampled SPR1 DMA transfers, including their raw offsets."""
    need(type(raw) is bytes and 0<len(raw)<=MAX_RAW,"raw v dump empty or oversized")
    try:
        text=raw.decode("ascii")
    except UnicodeDecodeError as exc:
        raise DmaParseError("non-ASCII raw v dump") from exc
    # Preserve trailing spaces from WinUAE's console output.
    lines=text.splitlines()
    need(len(lines)<=MAX_ROWS,"too many debugger rows")
    result=[]
    found=False
    pos=0
    while pos<len(lines):
        line=lines[pos]
        h=LINE.match(line)
        if not h:
            pos+=1
            continue
        found=True
        vpos=int(h.group(1),16)
        pos+=1
        groups=0
        while pos<len(lines):
            if LINE.match(lines[pos]):
                break
            if lines[pos]=='':
                pos+=1
                continue
            if lines[pos].lstrip().startswith(">"):
                break
            need(pos+8<=len(lines),"truncated 8-row WinUAE DMA block")
            group=lines[pos:pos+8]
            cells=[columns(r) for r in group]
            widths={len(x) for x in cells}
            need(len(widths)==1,"inconsistent WinUAE DMA column count")
            count=widths.pop()
            need(1<=count<=64,"unreasonable WinUAE DMA column count")
            for ci in range(count):
                label=cells[3][ci]
                if not label:
                    continue
                if label.startswith("SPR1"):
                    need(SPR1.fullmatch(label) is not None,
                         "ambiguous SPR1 DMA source field")
                    data=cells[4][ci]
                    address=cells[5][ci]
                    need(VALUE.fullmatch(data) is not None,
                         "SPR1 DMA datum missing or malformed")
                    need(HEXD.fullmatch(address) is not None,
                         "SPR1 DMA address missing or malformed")
                    addr=int(address,16)
                    need(addr!=0 and addr%2==0,"invalid SPR1 DMA address")
                    result.append(dict(
                        vpos=vpos,source_reg=int(label.rsplit(None,1)[-1],16),
                        address=addr,word=int(data,16),
                        raw_row=pos+4,raw_column=ci,
                    ))
            groups+=1
            pos+=8
        need(groups>0,"WinUAE DMA line without data blocks")
    need(found,"WinUAE DMA 'Line:' header not found")
    return result

def analyze(receipt,raws):
    cpu=validate_p3c(receipt)
    need(type(raws) is dict and set(raws)==set(PHASES),
         "exact A/B/C raw dumps required")
    result=[]
    for phase in PHASES:
        raw=raws[phase]
        records=matrix_v(raw)
        expected=int(cpu["sprite_"+phase.lower()+"_"+(
            "red_chip" if phase=="A" else "yellow_chip" if phase=="B" else "blank_chip")],16)
        old={int(cpu["sprite_"+n.lower()+"_"+(
            "red_chip" if n=="A" else "yellow_chip" if n=="B" else "blank_chip")],16)
             for n in PHASES if n!=phase}
        # Only the actual SPR1 DMA reads are checked. Register/latch
        # state, PC and timing are NOT inferred from the l2/l3/l4 grid.
        own=[]
        foreign=[]
        for r in records:
            ptr=r["address"]
            if expected<=ptr<expected+CHIP_SPAN:
                own.append(r)
            else:
                foreign.append(r)
        need(not foreign,
             f"{phase}: SPR1 DMA fetch outside expected retained Chip block: "
             +", ".join(f"0x{x['address']:08x}" for x in foreign[:4]))
        if phase in ("A","B"):
            need(own,f"{phase}: no SPR1 DMA fetch recorded")
        result.append(dict(
            phase=phase,expected_stream=f"0x{expected:08x}",
            raw_v_sha256=sha(raw),sampled_sprite1_dma_reads=len(own),
            vpos_sample_min=min((x["vpos"] for x in own),default=None),
            vpos_sample_max=max((x["vpos"] for x in own),default=None),
            no_earlier_or_later_fetches_implied=False,
            raw_events=own,
        ))
    return dict(
        classification="P10_RAW_WINUAE_V_MATRIX_COHERENT_NOT_RETIREMENT",
        p3c_receipt_sha256=sha(receipt),phases=result,
        debugger_dump_source_authenticated=False,
        cycle_exact_configuration_verified=False,
        cross_phase_same_session_verified=False,
        copper_execution_verified_by_hardware=False,
        sprite_dma_fetch_reproduced_on_real_winuae=False,
        old_stream_dma_retirement_proven=False,
        safe_to_free_any_stream=False,p2_retire_remains_blocked=True,
    )

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--receipt",type=Path,required=True)
    for p in PHASES:
        parser.add_argument("--phase-"+p.lower(),dest=p,required=True,type=Path,
                            help="raw WinUAE debugger 'v' text for phase "+p)
    a=parser.parse_args()
    try:
        out=analyze(a.receipt.read_bytes(),{p:getattr(a,p).read_bytes() for p in PHASES})
    except (OSError,DmaParseError,ValueError,TypeError) as err:
        parser.exit(2,"M19_P10_RAW_V_REJECT "+str(err)+"\n")
    print(json.dumps(out,indent=2,sort_keys=True))
    print("M19_P10_RAW_V_MATRIX_CONSISTENT_NOT_DMA_RETIREMENT")

if __name__=="__main__":
    main()
