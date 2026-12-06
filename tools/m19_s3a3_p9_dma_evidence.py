#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""P9: conservative cross-check of P3c receipt vs normalized WinUAE DMA events.

Source-only analysis, NOT an Amiga runtime probe and NOT a DMA retirement
certificate. WinUAE debugger command 'v' needs cycle-exact chipset mode.
Raw debugger output is not standardized here: events MUST be separately
normalized and human-audited; matching its SHA does not authenticate the
extracted events. No assembler, AP20 or Lib is modified by this program.
"""
import argparse
import hashlib
import json
import re
from pathlib import Path
from test_m19_s3a3_handoff_p3c_trace import validate as validate_p3c

FORMAT="M19_S3A3_P9_DMA_EVIDENCE_V1"
PHASES=("A","B","C")
REGS=("SPR1PTH","SPR1PTL")
HEX=re.compile(r"^0x[0-9a-fA-F]{1,8}$")
SHA=re.compile(r"^[0-9a-f]{64}$")
MAX_EVENTS=2048
STREAM_SPAN=4096

class EvidenceError(ValueError):
    pass

def need(ok,message):
    if not ok: raise EvidenceError(message)

def fields(obj,exact,name):
    need(type(obj) is dict and set(obj)==set(exact),
         f"{name}: required keys {sorted(exact)}, got {sorted(obj) if type(obj) is dict else type(obj).__name__}")
    return obj

def integer(x,name,lower=0,upper=0xffffffff):
    need(type(x) is int and lower<=x<=upper,f"{name}: integer range [{lower},{upper}]")
    return x

def address(x,name):
    need(type(x) is str and HEX.fullmatch(x),f"{name}: canonical 0x hexadecimal pointer required")
    n=int(x,16)
    need(n and not (n&1),f"{name}: null or unaligned pointer")
    return n

def digest(raw):
    return hashlib.sha256(raw).hexdigest()

def validate(receipt,model,raw_log):
    """Return bounded observational diagnostics; NEVER an instruction to free."""
    cpu=validate_p3c(receipt)
    fields(model,("format","provenance","identity","phases"),"p9")
    need(model["format"]==FORMAT,"p9 format")
    p=fields(model["provenance"],
        ("producer","session_id","chipset","cycle_exact","jit","raw_log_sha256"),"provenance")
    need(p["producer"] in ("synthetic-fixture","normalized-winuae-debugger"),
         "unknown producer")
    need(type(p["session_id"]) is str and 4<=len(p["session_id"])<=80
         and re.fullmatch(r"[a-zA-Z0-9_.-]+",p["session_id"]),
         "invalid session id")
    need(p["chipset"]=="AGA","requires AGA chipset")
    need(p["cycle_exact"] is True and p["jit"] is False,
         "cycle-exact chipset and JIT OFF required for debugger v observations")
    need(type(p["raw_log_sha256"]) is str and SHA.fullmatch(p["raw_log_sha256"]),
         "raw log SHA256 syntax")
    need(type(raw_log) is bytes and len(raw_log)>0,"raw debugger log missing")
    need(digest(raw_log)==p["raw_log_sha256"],"raw debugger log identity mismatch")
    ids=fields(model["identity"],("session_id","receipt_sha256"),"identity")
    need(ids["session_id"]==p["session_id"],"mixed sessions")
    need(ids["receipt_sha256"]==digest(receipt),"P3c receipt SHA mismatch")
    phases=model["phases"]
    need(type(phases) is list and len(phases)==3,"exact A/B/C phases required")
    out=[]
    prev_cycle=-1\n    prev_frame=-1
    for i,phase in enumerate(phases):
        label=PHASES[i]
        fields(phase,("phase","ucl","cpu_lof","cop1lc","events"),f"phase {label}")
        need(phase["phase"]==label,"phase order A/B/C required")
        ucl=address(phase["ucl"],f"{label}.ucl")
        lof=address(phase["cpu_lof"],f"{label}.cpu_lof")
        cop1lc=address(phase["cop1lc"],f"{label}.cop1lc")
        need(ucl==int(cpu[f"ucl_{label.lower()}"],16),f"{label}: foreign UCL")
        need(lof==int(cpu[f"cpu_lof_{label.lower()}"],16),f"{label}: foreign CPU LOF")
        need(cop1lc==lof,
             f"{label}: COP1LC/CPU LOF mismatch; cannot correlate this simple trace")
        events=phase["events"]
        need(type(events) is list and 2<=len(events)<=MAX_EVENTS,
             f"{label}: bounded event list required")
        expected=int(cpu[f"sprite_{label.lower()}_"+(
            "red_chip" if label=="A" else "yellow_chip" if label=="B" else "blank_chip")],16)
        high=low=None
        moves=0
        fetches=0
        first_frame=None\n        last_previous_phase_frame=prev_frame\n        for j,event in enumerate(events):
            fields(event,("cycle","frame","source","kind","reg","value","pc","address","channel"),
                   f"{label}.event[{j}]")
            cycle=integer(event["cycle"],f"{label}.cycle")
            frame=integer(event["frame"],f"{label}.frame",1,1000000000)
            need(cycle>prev_cycle,f"{label}: events out of order or duplicated cycles")
            need(frame>=prev_frame,f"{label}: nonmonotone frames")
            prev_cycle,prev_frame=cycle,frame
            if first_frame is None:\n                need(frame>last_previous_phase_frame,\n                     f"{label}: phases overlap in the same video frame")\n                first_frame=frame
            need(event["source"]=="v","only WinUAE DMA debugger 'v' event is accepted")
            if event["kind"]=="copper_move":
                need(event["reg"] in REGS,"only sprite1 pointer moves expected")
                val=integer(event["value"],f"{label}.value",0,65535)
                need(event["address"] is None and event["channel"] is None,\n                     "Copper MOVE must not encode a DMA address/channel")
                pc=address(event["pc"],f"{label}.pc")
                need(cop1lc<=pc<cop1lc+8192,"Copper PC outside sampled LOF range")
                if event["reg"]=="SPR1PTH": high=val
                else: low=val
                moves+=1
                need(moves<=256,"excessive Copper MOVE events")
            elif event["kind"]=="sprite_fetch":
                need(event["channel"]==1 and event["reg"] is None\n                     and event["value"] is None and event["pc"] is None,
                     "sprite DMA fetch field collision")
                addr=address(event["address"],f"{label}.dma_address")
                need(high is not None and low is not None,
                     f"{label}: sprite fetch before both Copper pointer writes")
                current=(high<<16)|low
                need(current==expected,f"{label}: Copper pointer not selected at sprite fetch")
                need(expected<=addr<expected+STREAM_SPAN,
                     f"{label}: sprite DMA read outside expected Chip stream")
                fetches+=1
            else:
                raise EvidenceError(f"{label}: unsupported event kind")
        need(high is not None and low is not None and ((high<<16)|low)==expected,
             f"{label}: final Copper pointer is not the expected CHIP stream")
        if label!="C":
            need(fetches>0,f"{label}: no independently recorded DMA sprite fetch")
        out.append({
            "phase":label,
            "reported_copper_moves":moves,
            "reported_sprite_dma_fetches":fetches,
            "expected_stream":f"0x{expected:08x}",
            "first_frame":first_frame,
            "last_frame":prev_frame,
            "only_normalized_events_checked":True,
        })
    # Copying a transcript and verifying its SHA does not verify the human
    # extraction, nor the last in-flight DMA fetch, nor future references.
    return {
        "classification":"NORMALIZED_TRACE_COHERENT_NOT_DMA_RETIREMENT",
        "source":p["producer"],
        "raw_log_sha256":p["raw_log_sha256"],
        "p3c_receipt_sha256":digest(receipt),
        "phases":out,
        "raw_log_bound_by_sha256":True,
        "normalized_events_authenticated_against_raw_log":False,
        "hardware_copper_pc_proven":False,
        "old_stream_dma_retirement_proven":False,
        "safe_to_free_any_stream":False,
        "p2_retire_remains_blocked":True,
    }

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--receipt",type=Path,required=True,help="exact 320-byte P3c receipt")
    parser.add_argument("--trace",type=Path,required=True,help="P9 normalized JSON")
    parser.add_argument("--raw-log",type=Path,required=True,help="unchanged raw debugger transcript")
    a=parser.parse_args()
    try:
        info=validate(a.receipt.read_bytes(),json.loads(a.trace.read_text(encoding="utf-8")),
                      a.raw_log.read_bytes())
    except (EvidenceError,ValueError,OSError,KeyError,TypeError) as err:
        parser.exit(2,f"M19_P9_EVIDENCE_REJECT {err}\n")
    print(json.dumps(info,indent=2,sort_keys=True))
    print("M19_P9_NORMALIZED_EVIDENCE_PASS_NOT_DMA_RELEASE")

if __name__=="__main__":
    main()
