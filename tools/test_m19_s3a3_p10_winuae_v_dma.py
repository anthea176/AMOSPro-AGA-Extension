#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""P10 source-backed WinUAE v matrix reader — synthetic formatting only.

No actual debugger recording exists in this test. No DMA retirement claim.
The eight-row/17-column encoding comes from WinUAE debug.cpp
get_record_dma_info/decode_dma_record source, not a fictional JSON event log.
"""
from copy import deepcopy
from test_m19_s3a3_handoff_p3c_trace import fixture, validate as p3c_validate
from m19_s3a3_p10_winuae_v_dma import matrix_v,analyze,DmaParseError,PHASES

RECEIPT=fixture()
CPU=p3c_validate(RECEIPT)

def mkrow(columns):
    return "".join(f"{x:>15}  " for x in columns)

def matrix(records,extra_columns=2,header=True):
    """Build bytes shaped like WinUAE's 'v' eight-row screen matrix."""
    rows=[[""]*extra_columns for _ in range(8)]
    for column,reg,addr,datum in records:
        rows[3][column]=reg
        rows[4][column]=datum
        rows[5][column]=f"{addr:08X}"
    s="WinUAE raw DMA excerpt: SYNTHETIC TEST ONLY\n"
    if header:
        s+="Line: 08C/08C (140/140) HPOS 20 ( 32): ************************************************\n"
    s+="\n".join(mkrow(row) for row in rows)+"\n\n"
    return s.encode("ascii")

def stream(phase):
    return int(CPU["sprite_"+phase.lower()+"_"+(
        "red_chip" if phase=="A" else "yellow_chip" if phase=="B" else "blank_chip")],16)

def data(phase,reg="SPR1   144",addr=None,datum="AAFF"):
    if addr is None:addr=stream(phase)+8
    return matrix([(1,reg,addr,datum)])

def rejects(raws):
    try:
        analyze(RECEIPT,raws)
    except (ValueError,DmaParseError,TypeError):
        return True
    return False

def run():
    base={p:data(p) for p in PHASES}
    info=analyze(RECEIPT,base)
    assert info["classification"]=="P10_RAW_WINUAE_V_MATRIX_COHERENT_NOT_RETIREMENT"
    assert [x["sampled_sprite1_dma_reads"] for x in info["phases"]]==[1,1,1]
    assert info["safe_to_free_any_stream"] is False
    assert info["sprite_dma_fetch_reproduced_on_real_winuae"] is False
    assert info["cross_phase_same_session_verified"] is False
    n=1
    # Positive C: no DMA sample is not a retirement fence.
    without_c=deepcopy(base)
    without_c["C"]=matrix([])
    result=analyze(RECEIPT,without_c)
    assert result["phases"][2]["sampled_sprite1_dma_reads"]==0
    assert result["safe_to_free_any_stream"] is False
    n+=1
    # Positive: other DMA channels/CPU records do not become SPR1 events.
    b=deepcopy(base)
    b["A"]=matrix([(0,"SPR2   148",0x12000,"BB00"),
                   (1,"SPR1   144",stream("A")+16,"CCDD")])
    result=analyze(RECEIPT,b)
    assert result["phases"][0]["sampled_sprite1_dma_reads"]==1
    n+=1
    # Negative: strict boundaries and type/ownership refuse foreign data.
    probes=[
        ("foreign B", "B",data("B",addr=stream("A")+16)),
        ("foreign C", "C",data("C",addr=stream("B")+16)),
        ("foreign A", "A",data("A",addr=stream("B")+16)),
        ("unaligned", "B",data("B",addr=stream("B")+1)),
        ("null DMA", "B",data("B",addr=0)),
        ("first byte beyond block", "B",data("B",addr=stream("B")+4096)),
        ("no A DMA", "A",matrix([])),
        ("no B DMA", "B",matrix([])),
        ("wrong reg label", "A",data("A",reg="SPR1 UNKNOWN")),
        ("missing value", "A",data("A",datum="")),
        ("value too long", "A",data("A",datum="12345678")),
        ("value nonhex", "A",data("A",datum="XXXX")),
        ("header missing", "A",matrix([(1,"SPR1   144",stream("A"),"1122")],header=False)),
        ("one row cut", "A",b"Line: 08C/08C (140/140) HPOS 20 ( 32): ****\n"+mkrow(["",""]).encode("ascii")),
        ("missing block", "A",b"Line: 08C/08C (140/140) HPOS 20 ( 32): ****\n\n"),
        ("nonascii", "A",base["A"]+b"\xff"),
        ("empty", "A",b""),
        ("wrong header", "A",base["A"].replace(b"Line: 08C",b"Line: X8C")),
        ("shorter row", "A",base["A"].replace(b"               ",b"    ",1)),
    ]
    for name,p,raw in probes:
        trial=deepcopy(base)
        trial[p]=raw
        assert rejects(trial),name
        n+=1
    # Misclassified sprite channel is ignored, never used to satisfy A/B.
    for p in "AB":
        trial=deepcopy(base)
        trial[p]=data(p,reg="SPR0   140")
        assert rejects(trial),f"foreign {p} masquerade"
        n+=1
    # Structural and intentionally adversarial envelope tests.
    for trial in ({}, {"A":base["A"],"B":base["B"]},
                  {"A":base["A"],"B":base["B"],"C":base["C"],"D":base["A"]},
                  {"A":base["A"],"B":base["B"],"C":"a string"}):
        assert rejects(trial)
        n+=1
    # Collision: 2 different SPR1 DMA transfers in same capture,
    # including a foreign address, MUST fail (not silently ignore).
    trial=deepcopy(base)
    trial["B"]=matrix([(0,"SPR1   144",stream("B"),"1122"),
                       (1,"SPR1   146",stream("A"),"3344")])
    assert rejects(trial)
    n+=1
    # Source-accurate console may append extra 'Line:' blocks.
    second=data("A")
    start=second.index(b"Line:")
    dual=data("A") + second[start:]
    result=matrix_v(dual)
    assert len(result)==2
    n+=1
    # No claim of source authenticity is ever derived from fixtures.
    assert "real_winuae" not in info["classification"].lower()
    print("M19_P10_RAW_V_SYNTHETIC_SELF_TEST_PASS",n,flush=True)
    return n

if __name__=="__main__":
    run()
