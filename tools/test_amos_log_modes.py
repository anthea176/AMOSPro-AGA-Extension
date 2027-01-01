#!/usr/bin/env python3
"""Guard against reusing a single RAM log across AMOS Runtime and Compiler.

This is a static source-contract check only; it neither executes nor
compiles AMOS and cannot validate WinUAE display or file I/O behavior.
"""
from pathlib import Path
from hashlib import sha256
import re

ROOT = Path(__file__).resolve().parents[1]
CURRENT = ROOT / "tests/current"
FLIP = ROOT / "examples/aga_bob_flip/FLIP_VISUAL.asc"
PROMOTED = ROOT / "examples/bob_p2_all_in_one/BOB_ALL_IN_ONE.asc"
FROZEN = ROOT / "tests/passed/M19_P2_ALL_IN_ONE.asc"
MODES = ((0, "INTERPRETED"), (1, "RUNTIME"), (-1, "COMPILED"))
L2_FROZEN = "720348897fd0f939dc413687ccc69ed524fd7edff863dcc89f320a1f68e0f974"
PLAYFIELD_FROZEN = "8d2d03c08a9aa729a76cf795d513f5f58cac156fc782ff287449d6db0949f9ee"
S2I_FROZEN = "fcd7ed338c1c53dc3e473784a2b02f123ae9b7b52b99f957ed528a4808d0c0c2"


def verify(path: Path) -> list[str]:
    raw = path.read_bytes()
    assert raw.isascii(), f"{path}: ASCII source expected"
    source = raw.decode("ascii")
    if path.name in ("M21_G5C1A_AGSP_BANK.asc","M21_G5C1B_CAPTURE.asc"):
        if path.name == "M21_G5C1B_CAPTURE.asc":
            from verify_m21_g5c1b_delivery import ASC_SHA
            prefix="M21_G5C1B"
        else:
            from verify_m21_g5c1a_delivery import ASC_SHA
            prefix="M21_G5C1A"
        assert sha256(raw).hexdigest()==ASC_SHA
        assert '_PSTATE=Prg State : _MODE$="UNKNOWN"' in source
        assert f'_LOG$="RAM:{prefix}_"+_MODE$+".TXT"' in source
        assert 'Print #1,"RUN_MODE ";_MODE$;" PRG_STATE ";_PSTATE' in source
        assert "Trap Open Out 1,_LOG$" in source and "Trap Close 1" in source
        for state,mode in MODES:
            assert f'If _PSTATE={state}\n   _MODE$="{mode}"\nEnd If' in source
        names=[f"{prefix}_{mode}.TXT" for mode in ("UNKNOWN",*(m for _,m in MODES))]
        assert len(set(names))==4 and all(len(n)<=30 for n in names)
        return names
    if path.name == "M21_G5B4_BANK_EDIT.asc":
        from verify_m21_g5b4_delivery import ASC_SHA
        assert sha256(raw).hexdigest()==ASC_SHA
        assert '_PSTATE=Prg State : _MODE$="UNKNOWN"' in source
        assert '_LOG$="RAM:M21_G5B4_"+_MODE$+".TXT"' in source
        assert 'Print #1,"RUN_MODE ";_MODE$;" PRG_STATE ";_PSTATE' in source
        assert "Trap Open Out 1,_LOG$" in source and "Trap Close 1" in source
        for state,mode in MODES:
            assert f'If _PSTATE={state}\n   _MODE$="{mode}"\nEnd If' in source
        names=[f"M21_G5B4_{mode}.TXT" for mode in ("UNKNOWN",*(m for _,m in MODES))]
        assert len(set(names))==4 and all(len(n)<=30 for n in names)
        return names
    if path.name == "M21_G5B3C2_AUTO_UPDATE.asc":
        from verify_m21_g5b3c2_delivery import ASC_SHA
        assert sha256(raw).hexdigest()==ASC_SHA
        assert '_PSTATE=Prg State : _MODE$="UNKNOWN"' in source
        assert '_LOG$="RAM:M21_G5B3C2_"+_MODE$+".TXT"' in source
        assert 'Print #1,"RUN_MODE ";_MODE$;" PRG_STATE ";_PSTATE' in source
        assert "Trap Open Out 1,_LOG$" in source and "Trap Close 1" in source
        for state,mode in MODES:
            assert f'If _PSTATE={state}\n   _MODE$="{mode}"\nEnd If' in source
        names=[f"M21_G5B3C2_{mode}.TXT" for mode in ("UNKNOWN",*(m for _,m in MODES))]
        assert len(set(names))==4 and all(len(n)<=30 for n in names)
        return names
    if path.name == "M21_G5B3C1_COLLISION.asc":
        from verify_m21_g5b3c1_delivery import ASC_SHA
        assert sha256(raw).hexdigest()==ASC_SHA
        assert '_PSTATE=Prg State : _MODE$="UNKNOWN"' in source
        assert '_LOG$="RAM:M21_G5B3C1_"+_MODE$+".TXT"' in source
        assert 'Print #1,"RUN_MODE ";_MODE$;" PRG_STATE ";_PSTATE' in source
        assert "Trap Open Out 1,_LOG$" in source and "Trap Close 1" in source
        for state,mode in MODES:
            assert f'If _PSTATE={state}\n   _MODE$="{mode}"\nEnd If' in source
        names=[f"M21_G5B3C1_{mode}.TXT" for mode in ("UNKNOWN",*(m for _,m in MODES))]
        assert len(set(names))==4 and all(len(n)<=30 for n in names)
        return names
    if path.name == "M21_G5B3B2_FLIP.asc":
        from verify_m21_g5b3b2_delivery import ASC_SHA
        assert sha256(raw).hexdigest()==ASC_SHA
        assert '_PSTATE=Prg State : _MODE$="UNKNOWN"' in source
        assert '_LOG$="RAM:M21_G5B3B2_"+_MODE$+".TXT"' in source
        assert 'Print #1,"RUN_MODE ";_MODE$;" PRG_STATE ";_PSTATE' in source
        assert "Trap Open Out 1,_LOG$" in source and "Trap Close 1" in source
        for state,mode in MODES:
            assert f'If _PSTATE={state}\n   _MODE$="{mode}"\nEnd If' in source
        names=[f"M21_G5B3B2_{mode}.TXT" for mode in ("UNKNOWN",*(m for _,m in MODES))]
        assert len(set(names))==4 and all(len(n)<=30 for n in names)
        return names
    if path.name == "M21_G5B3B1_PLANES.asc":
        from verify_m21_g5b3b1_delivery import ASC_SHA
        assert sha256(raw).hexdigest()==ASC_SHA
        assert '_PSTATE=Prg State : _MODE$="UNKNOWN"' in source
        assert '_LOG$="RAM:M21_G5B3B1_"+_MODE$+".TXT"' in source
        assert 'Print #1,"RUN_MODE ";_MODE$;" PRG_STATE ";_PSTATE' in source
        assert "Trap Open Out 1,_LOG$" in source and "Trap Close 1" in source
        for state,mode in MODES:
            assert f'If _PSTATE={state}\n   _MODE$="{mode}"\nEnd If' in source
        names=[f"M21_G5B3B1_{mode}.TXT" for mode in ("UNKNOWN",*(m for _,m in MODES))]
        assert len(set(names))==4 and all(len(n)<=30 for n in names)
        return names
    if path.name == "M21_G5B3A_ORDER_CLIP.asc":
        from verify_m21_g5b3a_delivery import ASC_SHA
        assert sha256(raw).hexdigest()==ASC_SHA
        assert '_PSTATE=Prg State : _MODE$="UNKNOWN"' in source
        assert '_LOG$="RAM:M21_G5B3A_"+_MODE$+".TXT"' in source
        assert 'Print #1,"RUN_MODE ";_MODE$;" PRG_STATE ";_PSTATE' in source
        assert "Trap Open Out 1,_LOG$" in source and "Trap Close 1" in source
        for state,mode in MODES:
            assert f'If _PSTATE={state}\n   _MODE$="{mode}"\nEnd If' in source
        names=[f"M21_G5B3A_{mode}.TXT" for mode in ("UNKNOWN",*(m for _,m in MODES))]
        assert len(set(names))==4 and all(len(n)<=30 for n in names)
        return names
    if path.name == "M21_G5B2_RENDER.asc":
        from verify_m21_g5b2_delivery import ASC_SHA
        assert sha256(raw).hexdigest()==ASC_SHA
        assert '_PSTATE=Prg State : _MODE$="UNKNOWN"' in source
        assert '_LOG$="RAM:M21_G5B2_"+_MODE$+".TXT"' in source
        assert 'Print #1,"RUN_MODE ";_MODE$;" PRG_STATE ";_PSTATE' in source
        assert "Trap Open Out 1,_LOG$" in source and "Trap Close 1" in source
        for state,mode in MODES:
            assert f'If _PSTATE={state}\n   _MODE$="{mode}"\nEnd If' in source
        names=[f"M21_G5B2_{mode}.TXT" for mode in ("UNKNOWN",*(m for _,m in MODES))]
        assert len(set(names))==4 and all(len(n)<=30 for n in names)
        return names
    if path.name == "M21_G5B1_OBJECTS.asc":
        from verify_m21_g5b1_delivery import ASC_SHA
        assert sha256(raw).hexdigest()==ASC_SHA
        assert '_PSTATE=Prg State : _MODE$="UNKNOWN"' in source
        assert '_LOG$="RAM:M21_G5B1_"+_MODE$+".TXT"' in source
        assert 'Print #1,"RUN_MODE ";_MODE$;" PRG_STATE ";_PSTATE' in source
        assert "Trap Open Out 1,_LOG$" in source and "Trap Close 1" in source
        for state,mode in MODES:
            assert f'If _PSTATE={state}\n   _MODE$="{mode}"\nEnd If' in source
        names=[f"M21_G5B1_{mode}.TXT" for mode in ("UNKNOWN",*(m for _,m in MODES))]
        assert len(set(names))==4 and all(len(n)<=30 for n in names)
        return names
    if path.name == "M21_G5A2_BOB_BANK_FREE.asc":
        from verify_m21_g5a2_delivery import ASC_SHA
        assert sha256(raw).hexdigest()==ASC_SHA
        assert '_PSTATE=Prg State : _MODE$="UNKNOWN"' in source
        assert '_LOG$="RAM:M21_G5A2_"+_MODE$+".TXT"' in source
        assert 'Print #1,"RUN_MODE ";_MODE$;" PRG_STATE ";_PSTATE' in source
        assert "Trap Open Out 1,_LOG$" in source and "Trap Close 1" in source
        for state,mode in MODES:
            assert f'If _PSTATE={state}\n   _MODE$="{mode}"\nEnd If' in source
        names=[f"M21_G5A2_{mode}.TXT" for mode in ("UNKNOWN",*(m for _,m in MODES))]
        assert len(set(names))==4 and all(len(n)<=30 for n in names)
        return names
    if path.name == "M21_G5A1_BOB_MASK.asc":
        from verify_m21_g5a1_delivery import ASC_SHA
        assert sha256(raw).hexdigest()==ASC_SHA
        assert '_PSTATE=Prg State : _MODE$="UNKNOWN"' in source
        assert '_LOG$="RAM:M21_G5A1_"+_MODE$+".TXT"' in source
        assert 'Print #1,"RUN_MODE ";_MODE$;" PRG_STATE ";_PSTATE' in source
        assert "Trap Open Out 1,_LOG$" in source and "Trap Close 1" in source
        for state,mode in MODES:
            assert f'If _PSTATE={state}\n   _MODE$="{mode}"\nEnd If' in source
        names=[f"M21_G5A1_{mode}.TXT" for mode in ("UNKNOWN",*(m for _,m in MODES))]
        assert len(set(names))==4 and all(len(n)<=30 for n in names)
        return names
    if path.name == "M21_G4B2_BANKFONT.asc":
        from verify_m21_g4b2_delivery import ASC_SHA
        assert sha256(raw).hexdigest()==ASC_SHA
        assert '_PSTATE=Prg State : _MODE$="UNKNOWN"' in source
        assert '_LOG$="RAM:M21_G4B2_"+_MODE$+".TXT"' in source
        assert 'Print #1,"RUN_MODE ";_MODE$;" PRG_STATE ";_PSTATE' in source
        assert "Trap Open Out 1,_LOG$" in source and "Trap Close 1" in source
        for state,mode in MODES:
            assert f'If _PSTATE={state}\n   _MODE$="{mode}"\nEnd If' in source
        names=[f"M21_G4B2_{mode}.TXT" for mode in ("UNKNOWN",*(m for _,m in MODES))]
        assert len(set(names))==4 and all(len(n)<=30 for n in names)
        return names
    if path.name == "M21_G4B1_FONT.asc":
        from verify_m21_g4b1_delivery import ASC_SHA
        assert sha256(raw).hexdigest()==ASC_SHA
        assert '_PSTATE=Prg State : _MODE$="UNKNOWN"' in source
        assert '_LOG$="RAM:M21_G4B1_"+_MODE$+".TXT"' in source
        assert 'Print #1,"RUN_MODE ";_MODE$;" PRG_STATE ";_PSTATE' in source
        assert "Trap Open Out 1,_LOG$" in source and "Trap Close 1" in source
        for state,mode in MODES:
            assert f'If _PSTATE={state}\n   _MODE$="{mode}"\nEnd If' in source
        names=[f"M21_G4B1_{mode}.TXT" for mode in ("UNKNOWN",*(m for _,m in MODES))]
        assert len(set(names))==4 and all(len(n)<=30 for n in names)
        return names
    if path.name == "M21_G4A_TEXT.asc":
        from verify_m21_g4a_delivery import ASC_SHA
        assert sha256(raw).hexdigest()==ASC_SHA
        assert '_PSTATE=Prg State : _MODE$="UNKNOWN"' in source
        assert '_LOG$="RAM:M21_G4A_"+_MODE$+".TXT"' in source
        assert 'Print #1,"RUN_MODE ";_MODE$;" PRG_STATE ";_PSTATE' in source
        assert "Trap Open Out 1,_LOG$" in source and "Trap Close 1" in source
        for state,mode in MODES:
            assert f'If _PSTATE={state}\n   _MODE$="{mode}"\nEnd If' in source
        names=[f"M21_G4A_{mode}.TXT" for mode in ("UNKNOWN",*(m for _,m in MODES))]
        assert len(set(names))==4 and all(len(n)<=30 for n in names)
        return names
    if path.name == "M21_G3D_BATCH.asc":
        from verify_m21_g3d_delivery import ASC_SHA
        assert sha256(raw).hexdigest()==ASC_SHA
        assert '_PSTATE=Prg State : _MODE$="UNKNOWN"' in source
        assert '_LOG$="RAM:M21_G3D_"+_MODE$+".TXT"' in source
        assert 'Print #1,"RUN_MODE ";_MODE$;" PRG_STATE ";_PSTATE' in source
        assert "Trap Open Out 1,_LOG$" in source and "Trap Close 1" in source
        for state,mode in MODES:
            assert f'If _PSTATE={state}\n   _MODE$="{mode}"\nEnd If' in source
        names=[f"M21_G3D_{mode}.TXT" for mode in ("UNKNOWN",*(m for _,m in MODES))]
        assert len(set(names))==4 and all(len(n)<=30 for n in names)
        return names
    if path.name == "M21_G3C2_CACHE.asc":
        from verify_m21_g3c2_delivery import ASC_SHA
        assert sha256(raw).hexdigest()==ASC_SHA
        assert '_PSTATE=Prg State : _MODE$="UNKNOWN"' in source
        assert '_LOG$="RAM:M21_G3C2_"+_MODE$+".TXT"' in source
        assert 'Print #1,"RUN_MODE ";_MODE$;" PRG_STATE ";_PSTATE' in source
        assert "Trap Open Out 1,_LOG$" in source and "Trap Close 1" in source
        for state,mode in MODES:
            assert f'If _PSTATE={state}\n   _MODE$="{mode}"\nEnd If' in source
        names=[f"M21_G3C2_{mode}.TXT" for mode in ("UNKNOWN",*(m for _,m in MODES))]
        assert len(set(names))==4 and all(len(n)<=30 for n in names)
        return names
    if path.name == "M21_G3C1_CBLOCK.asc":
        from verify_m21_g3c1_delivery import ASC_SHA
        assert sha256(raw).hexdigest()==ASC_SHA
        assert '_PSTATE=Prg State : _MODE$="UNKNOWN"' in source
        assert '_LOG$="RAM:M21_G3C1_"+_MODE$+".TXT"' in source
        assert 'Print #1,"RUN_MODE ";_MODE$;" PRG_STATE ";_PSTATE' in source
        assert "Trap Open Out 1,_LOG$" in source and "Trap Close 1" in source
        for state,mode in MODES:
            assert f'If _PSTATE={state}\n   _MODE$="{mode}"\nEnd If' in source
        names=[f"M21_G3C1_{mode}.TXT" for mode in ("UNKNOWN",*(m for _,m in MODES))]
        assert len(set(names))==4 and all(len(n)<=30 for n in names)
        return names
    if path.name == "M21_G3B_RECT_IFF.asc":
        from verify_m21_g3b2_delivery import ASC_SHA
        assert sha256(raw).hexdigest()==ASC_SHA
        assert '_PSTATE=Prg State : _MODE$="UNKNOWN"' in source
        assert '_LOG$="RAM:M21_G3B_"+_MODE$+".TXT"' in source
        assert 'Print #1,"RUN_MODE ";_MODE$;" PRG_STATE ";_PSTATE' in source
        assert "Trap Open Out 1,_LOG$" in source and "Trap Close 1" in source
        for state,mode in MODES:
            assert f'If _PSTATE={state}\n   _MODE$="{mode}"\nEnd If' in source
        names=[f"M21_G3B_{mode}.TXT" for mode in ("UNKNOWN",*(m for _,m in MODES))]
        assert len(set(names))==4 and all(len(n)<=30 for n in names)
        return names
    if path.name == "M21_G3A_AGAPIC.asc":
        from verify_m21_g3a2_delivery import ASC_SHA
        assert sha256(raw).hexdigest()==ASC_SHA
        assert '_PSTATE=Prg State : _MODE$="UNKNOWN"' in source
        assert '_LOG$="RAM:M21_G3_"+_MODE$+".TXT"' in source
        assert 'Print #1,"RUN_MODE ";_MODE$;" PRG_STATE ";_PSTATE' in source
        assert "Trap Open Out 1,_LOG$" in source and "Trap Close 1" in source
        for state,mode in MODES:
            assert f'If _PSTATE={state}\n   _MODE$="{mode}"\nEnd If' in source
        names=[f"M21_G3_{mode}.TXT" for mode in ("UNKNOWN",*(m for _,m in MODES))]
        assert len(set(names))==4 and all(len(n)<=30 for n in names)
        return names
    if path.name == "M21_G2_PALETTE.asc":
        from verify_m21_g2b_delivery import ASC_SHA
        assert sha256(raw).hexdigest()==ASC_SHA
        assert '_PSTATE=Prg State : _MODE$="UNKNOWN"' in source
        assert '_LOG$="RAM:M21_G2_"+_MODE$+".TXT"' in source
        assert 'Print #1,"RUN_MODE ";_MODE$;" PRG_STATE ";_PSTATE' in source
        assert 'Trap Open Out 1,_LOG$' in source and 'Trap Close 1' in source
        for state,mode in MODES:
            assert f'If _PSTATE={state}\n   _MODE$="{mode}"\nEnd If' in source
        names=[f"M21_G2_{mode}.TXT" for mode in ("UNKNOWN",*(m for _,m in MODES))]
        assert len(set(names))==4 and all(len(n)<=30 for n in names)
        return names
    if path.name == "MIXED_DEPTH_ALPHA34.asc":
        from build_mixed_depth_release import ASC_SHA
        assert sha256(raw).hexdigest() == ASC_SHA
        # AMOS export adds trailing blanks; pin raw bytes before normalizing for syntax checks.
        source = "\n".join(line.rstrip() for line in source.splitlines())
        assert '_MODE$="UNKNOWN" : _PSTATE=Prg State' in source
        assert '_LOG$="RAM:MIXED_A34_"+_MODE$+".TXT"' in source
        assert 'Trap Close 1' in source
        for state, mode in MODES:
            assert f'If _PSTATE={state}\n   _MODE$="{mode}"\nEnd If' in source
        names = [f"MIXED_A34_{mode}.TXT" for mode in ("UNKNOWN", *(m for _, m in MODES))]
        assert len(set(names)) == 4 and all(len(n)<=30 for n in names)
        return names
    if path.name == "LQ_ALPHA30.asc":
        from build_primitives_in_memory import ASC_SHA
        assert sha256(raw).hexdigest() == ASC_SHA
        assert 'Print _LOG$;' in source and 'Trap Close 1' in source
        assert '_LOG$="SYS:LQ_A30_UNKNOWN.TXT"' in source
        names = ["LQ_A30_UNKNOWN.TXT"]
        for state, mode in MODES:
            name = f"LQ_A30_{mode}.TXT"
            assert (f'If _PRG={state}\n   _MODE$="{mode}" : _LOG$="SYS:{name}"\nEnd If') in source
            names.append(name)
        return names
    # Exact alpha28 independent persistent logs; no runtime claim.
    if path.name == "G015_ALPHA28_RESIDUAL.asc":
        from verify_g015_alpha28_delivery import verify_asc
        return verify_asc(raw)
    # Alpha.27 keeps its journal on SYS: and closes it before real End.
    if path.name == "G015_ALPHA27_TRANSVERSAL.asc":
        from verify_g015_alpha27_delivery import verify_asc
        verify_asc(raw, (CURRENT / "AGSP_HOTSPOT_TEST.ABK").read_bytes(),
                   (CURRENT / "Hwarf1252S.abk").read_bytes())
        assert "_PRG=Prg State" in source and '_LOGROOT$="SYS:"' in source
        assert 'Print #1,"PRG_STATE ";_PRG;" RUN_MODE ";_MODE$' in source
        assert 'Print #1,"VERDICT READY_FOR_END"' in source
        names = ["G015_A27_UNKNOWN.TXT"]
        assert '_MODE$="UNKNOWN" : _LOG$=_LOGROOT$+"G015_A27_UNKNOWN.TXT"' in source
        for state, mode in MODES:
            expected = (f'If _PRG={state}\n'
                        f'   _MODE$="{mode}" : _LOG$=_LOGROOT$+"G015_A27_{mode}.TXT"\n'
                        'End If')
            assert expected in source, f"{path}: independent alpha27 {mode} log"
            names.append(f"G015_A27_{mode}.TXT")
        assert len(names) == len(set(names)) and all(len(n) <= 30 for n in names)
        return names
    # Exact alpha.26 Runtime/Compiler disk-log contract; never claim it ran.
    if path.name == "G5_G6_ALPHA26.asc":
        from verify_g5_g6_alpha26_delivery import verify_asc
        bank = ROOT / "tests/current/AGSP_HOTSPOT_TEST.ABK"
        verify_asc(raw, bank.read_bytes())
        assert "SOURCE_TAG G5G6_ALPHA26_BC_V1" in source
        assert "_PRG=Prg State" in source
        assert 'Print #1,"PRG_STATE ";_PRG;" RUN_MODE ";_MODE$' in source
        assert '_LOGROOT$="SYS:"' in source
        assert 'Print "DISK LOG ";_LOG$' in source
        assert "Trap Append 1,_LOG$" in source
        assert source.count("Trap Close 1") == 2
        names = ["G5G6_A26_UNKNOWN.TXT"]
        assert names[0] in source
        for state, mode in MODES:
            filename = f"G5G6_A26_{mode}.TXT"
            assert filename in source
            assert f"If _PRG={state}" in source
            assert f'_MODE$="{mode}"' in source
            names.append(filename)
        assert len(names) == len(set(names))
        assert all(len(n) <= 30 for n in names)
        return names
    # Exact G6 alpha.25 V2 memory-witness exception: persistent disk, not RAM:.
    # Pin its full source identity, keep the historical naming rules unchanged.
    if path.name == "G6_TRANSVERSAL.asc" and "SOURCE_TAG G6_ALPHA25_RGB24_V2" in source:
        assert sha256(raw).hexdigest() == "bad72da5dc8ac53c69c13e6b594bf41df4505d9e73554816ae77d867d89b2f7f", (
            f"{path}: unexpected G6 V2 source identity")
        assert "_PRG=Prg State" in source and "Trap Open Out 1,_LOG$" in source
        assert 'Print #1,"PRG_STATE ";_PRG;" RUN_MODE ";_MODE$' in source
        assert '_LOGROOT$="SYS:"' in source and 'Print "DISK LOG ";_LOG$' in source
        assert "Trap Append 1,_LOG$" in source and source.count("Trap Close 1") == 2
        names = ["G6_A25M_UNKNOWN.TXT"]
        assert '_MODE$="UNKNOWN" : _LOG$=_LOGROOT$+"G6_A25M_UNKNOWN.TXT"' in source
        for state, mode in MODES:
            expected = (f'If _PRG={state}\n'
                        f'   _MODE$="{mode}" : _LOG$=_LOGROOT$+"G6_A25M_{mode}.TXT"\n'
                        'End If')
            assert expected in source, f"{path}: G6 V2 independent {mode} log"
            names.append(f"G6_A25M_{mode}.TXT")
        assert len(names) == len(set(names)) and all(len(n) <= 30 for n in names)
        return names
    assert "_PRG=Prg State" in source, f"{path}: missing Prg State"
    assert '_MODE$="UNKNOWN"' in source, f"{path}: missing fallback mode"
    assert "Trap Open Out 1,_LOG$" in source, f"{path}: missing log open"
    assert 'Print #1,"PRG_STATE ";_PRG' in source, f"{path}: missing state in log"
    assert ('Print #1,"RUN_MODE ";_MODE$' in source or
            'Print #1,"PRG_STATE ";_PRG;" RUN_MODE ";_MODE$' in source), f"{path}: missing mode in log"
    assert ('Print "RAM LOG ";_LOG$' in source or
            re.search(r'(?m)^\s*Print _LOG\$\s*$', source)), f"{path}: missing filename on exit"

    fallback = re.search(r'_LOG\$="RAM:([A-Za-z0-9_]+)_UNKNOWN\.TXT"', source)
    assert fallback, f"{path}: no safe log prefix / UNKNOWN file"
    prefix = fallback.group(1)
    names = [prefix + "_UNKNOWN.TXT"]
    frozen_s2i = sha256(raw).hexdigest() == S2I_FROZEN
    for state, mode in MODES:
        if frozen_s2i:
            # Exact already-executed alpha.7 B/C campaign. Its separate
            # Save path shares the mode line and mode 0 uses INT.TXT.
            suffix, save = {0: ("INT", "IN"), 1: ("RUNTIME", "RT"),
                            -1: ("COMPILED", "CP")}[state]
            name = prefix + "_" + suffix + ".TXT"
            expected_s2i = (f'If _PRG={state}\n'
                            f'   _MODE$="{mode}" : _LOG$="RAM:{name}" : _SAVE$="RAM:{prefix}_{save}.ABK"\n'
                            'End If')
            assert expected_s2i in source, f"{path}: exact S2i mode contract"
            assert 'If _PRG<>1 and _PRG<>-1\n   _ERR=1 : Goto _CLEANUP\nEnd If' in source
            names.append(name)
            continue
        expected = (
            f'If _PRG={state}\n'
            f'   _MODE$="{mode}"\n'
            f'   _LOG$="RAM:{prefix}_{mode}.TXT"\n'
            'End If'
        )
        compact = (
            f'If _PRG={state}\n'
            f'   _MODE$="{mode}" : _LOG$="RAM:{prefix}_{mode}.TXT"\n'
            'End If'
        )
        assert expected in source or compact in source, f"{path}: missing independent {mode} filename"
        names.append(prefix + "_" + mode + ".TXT")
    assert len(names) == len(set(names)), f"{path}: filename collision"
    checked = names
    if frozen_s2i:
        print("MODE_LOG_NAMING: exact alpha.7 B/C source; unsupported PRG_STATE=0 uses distinct INT.TXT")
    if sha256(raw).hexdigest() == PLAYFIELD_FROZEN:
        # Preserve exact B/C evidence. PRG_STATE=0 is explicitly rejected by
        # this source; its 32-character INTERPRETED filename is a known
        # unsupported-mode limitation, not a qualified executable path.
        assert 'If _PRG<>1 and _PRG<>-1\n   _ERR=1 : Goto _CLEANUP\nEnd If' in source
        assert len(names[1]) == 32 and names[1].endswith("_INTERPRETED.TXT")
        checked = [names[0], *names[2:]]
        print("MODE_LOG_NAMING: exact alpha.5 B/C source; unsupported PRG_STATE=0 filename exceeds 30")
    assert all(len(name) <= 30 for name in checked), (
        f"{path}: AmigaDOS filename longer than 30 characters: {checked}"
    )
    return names


def verify_l2_frozen(path: Path) -> list[str]:
    """Exact already-tested L2 probe predates UNKNOWN and RUN_MODE fields.

    Do not change its evidence-bearing bytes just to satisfy a newer format.
    Any edited/new ASC must pass the full verify() contract instead.
    """
    raw = path.read_bytes()
    assert sha256(raw).hexdigest() == L2_FROZEN, "L2 probe changed"
    source = raw.decode("ascii")
    for marker in ("_PRG=Prg State", 'Print #1,"PRG_STATE ";_PRG',
                   "Trap Open Out 1,_LOG$", 'Print "RAM LOG ";_LOG$'):
        assert marker in source, f"{path}: missing {marker}"
    names = [f"P2D_L2_{mode}.TXT" for _, mode in MODES]
    assert f'_LOG$="RAM:{names[0]}"' in source
    for (state, _), name in zip(MODES[1:], names[1:]):
        assert f'If _PRG={state}\n   _LOG$="RAM:{name}"\nEnd If' in source
    assert len(names) == len(set(names)) and all(len(n) <= 30 for n in names)
    print("MODE_LOG_NAMING: exact historical L2 exception (no UNKNOWN/RUN_MODE)")
    return names


def main() -> None:
    active = sorted(CURRENT.glob("*.asc"))
    assert len(active) == 1, f"Expected exactly one active ASC, found {active}"
    assert PROMOTED.is_file() and FROZEN.read_bytes() == PROMOTED.read_bytes(), (
        "The B/C-validated example and its frozen regression must match"
    )
    paths = [PROMOTED, FLIP, *active]
    for path in paths:
        if path == active[0] and sha256(path.read_bytes()).hexdigest() == L2_FROZEN:
            filenames = verify_l2_frozen(path)
        else:
            filenames = verify(path)
        print(f"MODE_LOG_NAMING PASS: {path.relative_to(ROOT)} : {', '.join(filenames)}")
    print("MODE_LOG_NAMING PASS (static source only; AMOS Runtime/Compiler not tested)")


if __name__ == "__main__":
    main()
