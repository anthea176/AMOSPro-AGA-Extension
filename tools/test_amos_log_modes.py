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
    # Source- and blob-pinned alpha.26, with four distinct persistent log names.
    if path.name == "G5_G6_ALPHA26.asc":
        from verify_g5_g6_alpha26_delivery import verify_asc
        assert "SOURCE_TAG G5G6_ALPHA26_BC_V1" in source, "alpha.26 source tag"
        verify_asc(raw, (ROOT/"tests/current/AGSP_HOTSPOT_TEST.ABK").read_bytes())
        assert "_PRG=Prg State" in source and 'Trap Open Out 1,_LOG    # Pin its full source identity, keep the historical naming rules unchanged.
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
 in source
        assert 'Print #1,"PRG_STATE ";_PRG;" RUN_MODE ";_MODE    # Pin its full source identity, keep the historical naming rules unchanged.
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
 in source
        assert '_LOGROOT$="SYS:"' in source and 'Print "DISK LOG ";_LOG    # Pin its full source identity, keep the historical naming rules unchanged.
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
 in source
        assert 'Trap Append 1,_LOG    # Pin its full source identity, keep the historical naming rules unchanged.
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
 in source and source.count("Trap Close 1") == 2
        names = ["G5G6_A26_UNKNOWN.TXT"]
        assert '_MODE$="UNKNOWN" : _LOG$=_LOGROOT$+"G5G6_A26_UNKNOWN.TXT"' in source
        for state, mode in MODES:
            expected = (f'If _PRG={state}\n'
                        f'   _MODE$="{mode}" : _LOG$=_LOGROOT$+"G5G6_A26_{mode}.TXT"\n'
                        'End If')
            assert expected in source, f"alpha.26 distinct {mode} log"
            names.append(f"G5G6_A26_{mode}.TXT")
        assert len(names) == len(set(names)) and all(len(n) <= 30 for n in names)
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
