#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""P9 deterministic synthetic tests of source-only, fail-closed trace parser.

All fixtures below are INVENTED. No WinUAE debugger run is claimed.
"""
import copy
import hashlib
import json
from m19_s3a3_p9_dma_evidence import FORMAT,EvidenceError,validate
from test_m19_s3a3_handoff_p3c_trace import fixture,validate as p3c_validate

RECEIPT=fixture()
CPU=p3c_validate(RECEIPT)
RAW=b"P9 SYNTHETIC TEST ONLY: these are NOT WinUAE DMA debugger observations.\n"

def hx(value):
    return f"0x{value:08x}"

def event(kind,cycle,frame,reg=None,value=None,pc=None,address=None,channel=None):
    return dict(cycle=cycle,frame=frame,source="v",kind=kind,reg=reg,
                value=value,pc=pc,address=address,channel=channel)

def model():
    phases=[]
    for i,phase in enumerate("ABC"):
        cpu_stream=int(CPU["sprite_"+phase.lower()+"_"+(
            "red_chip" if phase=="A" else "yellow_chip" if phase=="B" else "blank_chip")],16)
        lof=int(CPU[f"cpu_lof_{phase.lower()}"],16)
        start=10+i*20
        frame=5+i*10
        seq=[
          event("copper_move",start,frame,"SPR1PTH",cpu_stream>>16,hx(lof+4)),
          event("copper_move",start+1,frame,"SPR1PTL",cpu_stream&65535,hx(lof+8)),
          event("sprite_fetch",start+2,frame,address=hx(cpu_stream+8),channel=1),
        ]
        phases.append(dict(phase=phase,ucl=CPU[f"ucl_{phase.lower()}"],
                           cpu_lof=hx(lof),cop1lc=hx(lof),events=seq))
    return dict(format=FORMAT,
      provenance=dict(producer="synthetic-fixture",session_id="P9.synthetic.001",
                      chipset="AGA",cycle_exact=True,jit=False,
                      raw_log_sha256=hashlib.sha256(RAW).hexdigest()),
      identity=dict(session_id="P9.synthetic.001",
                    receipt_sha256=hashlib.sha256(RECEIPT).hexdigest()),
      phases=phases)

def rejects(m,raw=RAW,receipt=RECEIPT):
    try:
        validate(receipt,m,raw)
    except (EvidenceError,ValueError):
        return True
    return False

def run():
    base=model()
    ok=validate(RECEIPT,base,RAW)
    assert ok["classification"]=="NORMALIZED_TRACE_COHERENT_NOT_DMA_RETIREMENT"
    assert ok["safe_to_free_any_stream"] is False
    assert ok["old_stream_dma_retirement_proven"] is False
    assert ok["normalized_events_authenticated_against_raw_log"] is False
    assert ok["hardware_copper_pc_proven"] is False
    assert [x["reported_sprite_dma_fetches"] for x in ok["phases"]]==[1,1,1]
    count=1
    # Positive C: absence of neutral fetch means no retirement conclusion.
    m=model()
    m["phases"][2]["events"].pop()
    z=validate(RECEIPT,m,RAW)
    assert z["phases"][2]["reported_sprite_dma_fetches"]==0 and not z["safe_to_free_any_stream"]
    count+=1
    # Negative: one factor at a time; a malformed trace must fail closed.
    mutations=[
        ("wrong format",lambda a:a.update(format="P8")),
        ("missing provenance",lambda a:a.pop("provenance")),
        ("extra top key",lambda a:a.update(release=True)),
        ("foreign producer",lambda a:a["provenance"].update(producer="real-hardware")),
        ("missing session",lambda a:a["provenance"].update(session_id="")),
        ("weird session",lambda a:a["provenance"].update(session_id="../x")),
        ("wrong chipset",lambda a:a["provenance"].update(chipset="ECS")),
        ("not cycle exact",lambda a:a["provenance"].update(cycle_exact=False)),
        ("cycle exact string",lambda a:a["provenance"].update(cycle_exact="yes")),
        ("jit on",lambda a:a["provenance"].update(jit=True)),
        ("sha typo",lambda a:a["provenance"].update(raw_log_sha256="bad")),
        ("sha mismatch",lambda a:a["provenance"].update(raw_log_sha256="f"*64)),
        ("mixed session",lambda a:a["identity"].update(session_id="P9.synthetic.002")),
        ("foreign P3c",lambda a:a["identity"].update(receipt_sha256="f"*64)),
        ("wrong number phases",lambda a:a["phases"].pop()),
        ("reversed phases",lambda a:a["phases"].reverse()),
        ("foreign UCL A",lambda a:a["phases"][0].update(ucl="0x00020200")),
        ("null UCL",lambda a:a["phases"][1].update(ucl="0x00000000")),
        ("unaligned UCL",lambda a:a["phases"][1].update(ucl="0x00020001")),
        ("wrong CPU LOF",lambda a:a["phases"][0].update(cpu_lof="0x000e2200")),
        ("wrong COP1LC",lambda a:a["phases"][0].update(cop1lc="0x000e2200")),
        ("missing phase event",lambda a:a["phases"][0]["events"].pop()),
        ("duplicate cycle",lambda a:a["phases"][0]["events"][1].update(cycle=10)),
        ("backwards cycle",lambda a:a["phases"][1]["events"][0].update(cycle=2)),
        ("bad frame",lambda a:a["phases"][0]["events"][0].update(frame=0)),
        ("cross phase frame",lambda a:a["phases"][1]["events"][0].update(frame=5)),
        ("frame rollback",lambda a:a["phases"][0]["events"][1].update(frame=4)),
        ("wrong source",lambda a:a["phases"][0]["events"][0].update(source="CPU")),
        ("noninteger cycle",lambda a:a["phases"][1]["events"][1].update(cycle="31")),
        ("wrong register",lambda a:a["phases"][0]["events"][0].update(reg="SPR0PTH")),
        ("high pointer mismatch",lambda a:a["phases"][1]["events"][0].update(value=77)),
        ("low pointer mismatch",lambda a:a["phases"][1]["events"][1].update(value=77)),
        ("wrong channel",lambda a:a["phases"][1]["events"][2].update(channel=0)),
        ("missing channel",lambda a:a["phases"][1]["events"][2].pop("channel")),
        ("foreign DMA stream",lambda a:a["phases"][1]["events"][2].update(address="0x00020000")),
        ("unaligned DMA",lambda a:a["phases"][1]["events"][2].update(address="0x00064479")),
        ("bad copper PC",lambda a:a["phases"][0]["events"][0].update(pc="0x00001000")),
        ("copper pc missing",lambda a:a["phases"][0]["events"][1].update(pc=None)),
        ("copper DMA confusion",lambda a:a["phases"][0]["events"][0].update(channel=1)),
        ("fetch reg confusion",lambda a:a["phases"][0]["events"][2].update(reg="SPR1PTL")),
        ("fetch before writes",lambda a:a["phases"][0]["events"].insert(0,a["phases"][0]["events"].pop())),
        ("foreign event kind",lambda a:a["phases"][0]["events"][1].update(kind="register_read")),
        ("extra event field",lambda a:a["phases"][0]["events"][1].update(unverified=True)),
        ("missing A fetch",lambda a:a["phases"][0]["events"].pop()),
        ("missing B fetch",lambda a:a["phases"][1]["events"].pop()),
        ("wrong phase id",lambda a:a["phases"][1].update(phase="C")),
        ("invalid count",lambda a:a["phases"][0].update(events=a["phases"][0]["events"]*900)),
        ("address not hex",lambda a:a["phases"][2].update(cop1lc="30000")),
        ("phase A no events",lambda a:a["phases"][0].update(events=[])),
        ("pointer zero",lambda a:a["phases"][0]["events"][2].update(address="0x00000000")),
        ("value range",lambda a:a["phases"][0]["events"][0].update(value=65536)),
        ("cycle bool",lambda a:a["phases"][0]["events"][0].update(cycle=True)),
        ("phase C wrong pointer",lambda a:a["phases"][2]["events"][2].update(address="0x00064478")),
    ]
    for name,mutation in mutations:
        a=copy.deepcopy(base)
        mutation(a)
        assert rejects(a),f"P9 unexpectedly accepted {name}"
        count+=1
    # Independent negative input envelope: raw debugger log mismatch/absent
    for raw in (RAW+b"corrupt",b"",b"another session"):
        assert rejects(base,raw=raw)
        count+=1
    assert rejects(base,receipt=RECEIPT[:-1])
    count+=1
    # Even a normalized debugger producer cannot authorize retire.
    a=copy.deepcopy(base)
    a["provenance"]["producer"]="normalized-winuae-debugger"
    x=validate(RECEIPT,a,RAW)
    assert x["source"]=="normalized-winuae-debugger"
    assert x["safe_to_free_any_stream"] is False
    assert x["hardware_copper_pc_proven"] is False
    count+=1
    print("M19_P9_SYNTHETIC_TRACE_SELF_TEST_PASS",count,flush=True)
    return count

if __name__=="__main__":
    run()
