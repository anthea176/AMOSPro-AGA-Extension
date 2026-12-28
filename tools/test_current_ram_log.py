#!/usr/bin/env python3
"""Static minimum RAM: logging contract for a single current AMOS test."""
from pathlib import Path
import re


def has_normal_program_end(executable):
    """Accept END as final command or as terminator before GOSUB routines.

    An AMOS source with GOSUB subroutines after END is valid: the program
    reaches END normally, while routine bodies end with RETURN.
    """
    if not executable:
        return False
    if executable[-1].lower() == "end":
        return True
    end_positions = [
        i for i, line in enumerate(executable) if line.lower() == "end"
    ]
    if not end_positions:
        return False
    tail = executable[end_positions[-1] + 1:]
    if not tail or tail[-1].lower() != "return":
        return False
    label_positions = [
        i for i, line in enumerate(tail)
        if re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*:", line)
    ]
    return bool(label_positions) and label_positions[0] == 0 and all(
        i == 0 or tail[i - 1].lower() == "return"
        for i in label_positions
    )


def verify(source):
    if "SOURCE_TAG M21_G2B_V1" in source:
        from hashlib import sha256
        from verify_m21_g2b_delivery import ASC_SHA
        assert sha256(source.encode("ascii")).hexdigest()==ASC_SHA
        for marker in ('_LOG$="RAM:M21_G2_"+_MODE$+".TXT"',
                       'Trap Open Out 1,_LOG$', 'Trap Close 1',
                       'Print #1,"CLOSED ";_CLOSED;" VERDICT ";_VERDICT$',
                       'If _RESULT=1 and _ERR=0 and _CLOSED=3',
                       'Print #1,"RESULT ";_RESULT;" ERR ";_ERR;" STAGE ";_STAGE'):
            assert marker in source
        assert source.count('Aga Screen Close')==3
        assert source.count('Inc _CLOSED')==3
        assert has_normal_program_end([l.strip() for l in source.splitlines()
                                       if l.strip() and not l.lstrip().startswith("'")])
        return
    if "SOURCE_TAG G015_ALPHA28_RESIDUAL_V2" in source:
        # Exact preflighted explicit-close campaign uses SYS: and DATA
        # tables after End. All identity, log and closure guards remain.
        from verify_g015_alpha28_delivery import verify_asc
        verify_asc(source.encode("ascii"))
        return
    required={
        "run mode":r"\bPrg\s+State\b",
        "RAM filename":r"RAM:",
        "trapped open":r"\bTrap\s+Open\s+Out\b",
        "file print":r"\bPrint\s*#\s*\d+",
        "trapped close":r"\bTrap\s+Close\b",
        "I/O result":r"\bErrtrap\b",
        "mode field (RUN_MODE or PRG_STATE)":r"\b(?:RUN_MODE|PRG_STATE)\b",
        "result field":r"\bRESULT\b",
    }
    memory_v2 = any(tag in source for tag in (
        "SOURCE_TAG G6_ALPHA25_RGB24_V2", "SOURCE_TAG G5G6_ALPHA26_BC_V1"
    ))
    end_v1 = "SOURCE_TAG G015_ALPHA27_TRANSVERSAL_V1" in source
    if "SOURCE_TAG LQ_ALPHA30_V1" in source:
        del required["RAM filename"]
        for mode in ("RUNTIME", "COMPILED", "INTERPRETED"):
            assert f'_LOG$="SYS:LQ_A30_{mode}.TXT"' in source
    if memory_v2 or end_v1:
        del required["RAM filename"]
        required["persistent SYS log"] = r'(?m)^\s*_LOGROOT\$\s*=\s*"SYS:"'
    for label,pattern in required.items():
        assert re.search(pattern,source,re.I),("missing AMOS RAM log",label)
    if memory_v2:
        # Distinguish the four measurement points and enforce their order.
        markers = (
            "_CHIP0=Chip Free : _FAST0=Fast Free",
            "Trap Open Out 1,_LOG$",
            "_CHIP1=Chip Free : _FAST1=Fast Free : _MEM_OK=1",
            "_OPEN=Aga Screen Open(_W,_H,256,$21000)",
            "_CHIP2=Chip Free : _FAST2=Fast Free",
            "Trap Close 1",
            "_CHIP3=Chip Free : _FAST3=Fast Free",
            "Trap Append 1,_LOG$",
        )
        offsets = []
        for marker in markers:
            assert marker in source, ("missing G6 memory witness", marker)
            offsets.append(source.index(marker))
        assert offsets == sorted(offsets), "G6 memory sample and disk journal order"
        assert source.count("Trap Close 1") == 2, "G6 first close and append close required"
        assert "MEM POST_LOG_CLOSE CHIP " in source, "missing post-close memory log"
        assert "MEM AGA_WINDOW_VALID " in source, "missing valid-window flag"
        assert 'Print #1,"MEM POST_LOG_CLOSE CHIP "' in source, "post-close witness not persisted"
    if end_v1:
        # The sixth screen intentionally survives until the actual AMOS End.
        # Preserve evidence of all five explicit closes, and never pretend
        # that a journal closed before End can certify the final callback.
        markers = (
            "_CHIP0=Chip Free : _FAST0=Fast Free",
            "Trap Open Out 1,_LOG$",
            "_CHIP1=Chip Free : _FAST1=Fast Free : _MEM_OK=1",
            '_OPENED=5 and _CLOSED=5',
            'Print #1,"EXPLICIT_PASS ";_EXPLICIT_PASS;" OPENED ";_OPENED;" CLOSED ";_CLOSED',
            "_CHIP2=Chip Free : _FAST2=Fast Free",
            'If _EXPLICIT_PASS=0 or _ERR<>0 or _CLEAN_ERR<>0',
            '_STAGE=600',
            '_RC=Aga Bank Font Select(25)',
            '_END_READY=1',
            'Print #1,"END_READY ";_END_READY;" OPENED ";_OPENED;" CLOSED ";_CLOSED',
            'Print #1,"RESULT 0 ERR ";_ERR;" CLEAN_ERR ";_CLEAN_ERR\n',
            'Print #1,"VERDICT READY_FOR_END"',
        )
        offsets = []
        for marker in markers:
            assert marker in source, ("missing alpha27 pre-End witness", marker)
            offsets.append(source.index(marker))
        assert offsets == sorted(offsets), "alpha27 witness order"
        assert len(re.findall(r"(?im)^\s*_OPEN=0\s*:\s*_CLOSED=_CLOSED\+1\s*$", source)) == 6
        assert source.count("Trap Close 1") == 2
        tail = source[offsets[-1]:]
        expected = (
            'Print #1,"VERDICT READY_FOR_END"\n'
            'Trap Close 1\n'
            '_IO=Errtrap\n'
            'If _IO<>0\n'
            '   Aga Screen Close\n'
            '   Amos To Front\n'
            '   Print "FINAL LOG CLOSE FAILED ";_IO\n'
            '   End\n'
            'End If\n'
        )
        assert tail.startswith(expected), "alpha27 close journal before End"
        executable = [
            line.strip() for line in tail[len(expected):].splitlines()
            if line.strip() and not line.lstrip().startswith("'")
        ]
        assert executable == ["End"], "alpha27 must reach End with live resources"
        return
    # Older benches use CLOSE_RETURNED; P0c records three Close results.
    # P0d logs its actual _CLOSED status as the explicit "CLOSE " field.
    close_markers=("CLOSE_FIRST","CLOSE_WITH_DB","CLOSE_REOPEN")
    p0d_close = re.search(
        r'(?im)^\s*Print\s*#\s*\d+\s*,\s*"CLOSE\s*"\s*;\s*_CLOSED\b',
        source,
    )
    # P2m counts actual Open/Close results, not a one-shot boolean.
    lifecycle_close = re.search(
        r'(?im)^\s*Print\s*#\s*\d+\s*,\s*"OPENED\s*"\s*;\s*_OPENED\s*;\s*"\s*CLOSED\s*"\s*;\s*_CLOSED\b',
        source,
    )
    lifecycle_witness = lifecycle_close and re.search(
        r'(?im)^\s*Aga\s+Screen\s+Close\s*$', source
    ) and re.search(
        r'(?im)^\s*_CLOSED\s*=\s*_CLOSED\s*\+\s*1\s*$', source
    )
    assert ("CLOSE_RETURNED" in source.upper() or all(
        marker in source.upper() for marker in close_markers) or p0d_close or lifecycle_witness), (
        "missing AMOS RAM log","close field")
    executable=[line.strip() for line in source.splitlines()
                if line.strip() and not line.lstrip().startswith("'")]
    assert has_normal_program_end(executable), (
        "ASC must END normally; GOSUB routines after END must end in RETURN")
    end_marker=max(
        [source.upper().rfind(m) for m in ("CLOSE_RETURNED",)+close_markers]
        + ([p0d_close.start()] if p0d_close else [])
        + ([lifecycle_close.start()] if lifecycle_witness else [])
    )
    after_status=source[end_marker:]
    assert not re.search(r"(?im)^\s*Do\s*\r?\n\s*(?:Aga\s+)?Wait\s+Vbl\s*\r?\n\s*Loop\s*$",after_status), (
        "terminal result holding VBL loop forbidden")

def main():
    # Regression: last line RETURN is legitimate if END protects main.
    assert has_normal_program_end(["Print 1", "End"])
    assert has_normal_program_end(["Print 1", "End", "_SORT_OBJECTS:", "Return"])
    assert has_normal_program_end([
        "Print 1", "End", "_CREATE_OBJ:", "Return",
        "_SORT_OBJECTS:", "Return"
    ])
    assert not has_normal_program_end(["Do", "Wait Vbl", "Loop"])
    assert not has_normal_program_end(["End", "_SORT_OBJECTS:", "Do", "Loop"])
    assert not has_normal_program_end(["End", "_SORT_OBJECTS:", "Return", "Print 1"])
    scripts=sorted(Path("tests/current").glob("*.asc"))
    assert len(scripts)<=1,"Only one ASC is allowed in tests/current"
    if not scripts:
        print("CURRENT RAM LOG PASS (no active ASC)")
        return
    if scripts[0].name == "M19_B8_BOB_CLEAR_UPDATE_BC_01.asc":
        from test_m19_b8_clear_update_asc_static import verify as verify_b8
        verify_b8(scripts[0])
        verify(scripts[0].read_bytes().decode("ascii"))
        print("M19 B8 CURRENT CLEAR/UPDATE ASC STATIC PASS:",scripts[0],
              "Runtime B and AMOS Compiler C pending")
        return
    if scripts[0].name == "M19_B7M1_BOB_LIFECYCLE_RUNTIME_01.asc":
        from test_m19_b7m1_lifecycle_asc_static import verify as verify_lifecycle
        verify_lifecycle(scripts[0])
        verify(scripts[0].read_bytes().decode("ascii"))
        print("M19 B7-m2 CURRENT BOB LIFECYCLE STATIC PASS:", scripts[0],
              "Gate B functional WinUAE PENDING; no Compiler or benchmark")
        return
    if scripts[0].name == "M19_P0J_B7_ANIM_RUNTIME_03.asc":
        from test_m19_p0j_b7_anim_asc_static import verify as verify_anim
        verify_anim(scripts[0])
        print("CURRENT RAM LOG A/B/C BENCH STATIC PASS:",scripts[0],
              "New benchmark Runtime timing and pixels pending")
        return
    if scripts[0].name == "M19_P0J_B7_END_NO_CLOSE_BC_02.asc":
        # A successful End terminates the program: its journal can only
        # demonstrate entry into End, never post-End cleanup. Do NOT
        # fabricate RESULT/PASS/CLOSE_RETURNED for this special case.
        from test_m19_p0j_b7_end_asc_static import verify as verify_end
        verify_end(scripts[0])
        print("CURRENT RAM LOG PRE-END CONTRACT PASS:",scripts[0],
              "post-End success requires WinUAE observation")
        return
    source=scripts[0].read_bytes().decode("latin-1")
    verify(source)
    if "SOURCE_TAG M19_S1P2M_FUNCTIONAL_V1" in source:
        # Mutating any actual closure witness must fail the static check.
        for old,new in (
            ('" CLOSED ";_CLOSED','" UNUSED ";_CLOSED'),
            ('" CLOSED ";_CLOSED','" CLOSED ";_OPENED'),
            ('_CLOSED=_CLOSED+1','_CLOSED=_CLOSED+0'),
        ):
            assert source.count(old)==1
            try:
                verify(source.replace(old,new))
            except AssertionError as exc:
                assert exc.args[0]==("missing AMOS RAM log","close field")
            else:
                raise AssertionError("P2m invalid closure witness accepted")
    if ("SOURCE_TAG G6_ALPHA25_RGB24_V2" in source or
            "SOURCE_TAG G5G6_ALPHA26_BC_V1" in source):
        for old, new in (
            ('_LOGROOT$="SYS:"', '_LOGROOT$="RAM:"'),
            ("_CHIP3=Chip Free : _FAST3=Fast Free", "_CHIP3=0 : _FAST3=0"),
            ("Trap Append 1,_LOG$", "Print 1"),
        ):
            assert old in source
            try:
                verify(source.replace(old, new, 1))
            except AssertionError:
                pass
            else:
                raise AssertionError("G6 memory mutation was not rejected: " + old)
    if "SOURCE_TAG G015_ALPHA27_TRANSVERSAL_V1" in source:
        for old, new in (
            ('_LOGROOT$="SYS:"', '_LOGROOT$="RAM:"'),
            ('_OPENED=5 and _CLOSED=5', '_OPENED=5 and _CLOSED=4'),
            ('_END_READY=1', '_END_READY=0'),
            ('Print #1,"VERDICT READY_FOR_END"', 'Print #1,"VERDICT PASS"'),
        ):
            assert old in source
            try:
                verify(source.replace(old, new, 1))
            except AssertionError:
                pass
            else:
                raise AssertionError("alpha27 pre-End mutation not rejected: " + old)
    print("CURRENT RAM LOG STATIC PASS:",scripts[0])

if __name__=="__main__":
    main()
