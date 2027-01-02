#!/usr/bin/env python3
"""Verify English/French public README coverage against the active AP20 library.

Run: python -B tools/test_readme_api_coverage.py
No third-party dependency. Both languages must document every named token,
the exact call signatures and the active binary version.
"""
from __future__ import annotations

from collections import Counter
from hashlib import sha256
from pathlib import Path
import re

from audit_ap20 import inspect, parse

ROOT = Path(__file__).resolve().parents[1]
LIB = ROOT / "dist/AMOSPro_AGA.Lib"  # Active candidate, with explicit Gate limits.
READMES = (
    (
        "English",
        ROOT / "README.md",
        "## Libraries and tests",
        "## Main AMOS commands",
        "### AGA mouse details",
        "| Command | Exact syntax | Parameters and behaviour |",
        "Current library API",
    ),
    (
        "Français",
        ROOT / "README.fr.md",
        "## Bibliothèques et tests",
        "## Commandes AMOS principales",
        "### Détail : Souris AGA",
        "| Commande | Syntaxe exacte | Paramètres et comportement |",
        "API de la bibliothèque courante",
    ),
)


def check_readme(
    language: str,
    path: Path,
    library_heading: str,
    api_heading: str,
    api_end: str,
    table_header: str,
    version_heading: str,
    exported: dict,
    release: str,
) -> dict[str, str]:
    readme = path.read_text(encoding="utf-8")
    assert readme.startswith("# AMOSPro AGA Extension\n\n"), (
        f"{language}: missing main heading"
    )
    assert readme.count(library_heading) == 1, (
        f"{language}: missing/duplicated library heading"
    )
    intro = readme.split(library_heading, 1)[0]
    assert len(intro) <= 1400 and intro.endswith("\n\n"), (
        f"{language}: keep the introduction short"
    )
    assert not re.search(r"(?m)^#{2,6}\s", intro), (
        f"{language}: no extra sections before library documentation"
    )
    assert not re.search(r"(?im)^\s*(?:[-*]\s|\d+\.\s)", intro), (
        f"{language}: no lists or release history before library documentation"
    )
    assert not re.search(
        r"(?i)\b(?:R\d{1,3}\s+\d+\.\d+\.\d+|checkpoint|gate [a-d])\b",
        intro,
    ), f"{language}: move historical checkpoints to docs/"

    assert readme.count(api_heading) == 1, (
        f"{language}: missing/duplicated API heading"
    )
    assert readme.count(api_end) == 1, (
        f"{language}: missing/duplicated mouse API detail heading"
    )
    table = readme.split(api_heading, 1)[1].split(api_end, 1)[0]
    assert table_header in table, f"{language}: malformed API table header"
    marker = f"**{version_heading} {release}**"
    assert marker in table, (
        f"{language}: wrong README API version, expected {marker!r}"
    )
    # A link to the active .Lib is not proof that the README describes it:
    # validate the first version summary against the *current binary bytes*.
    summary = readme.split(library_heading, 1)[1].strip().splitlines()[0]
    digest = sha256(LIB.read_bytes()).hexdigest()
    assert digest in summary, (
        f"{language}: active library SHA256 absent/stale in README summary"
    )
    count_label = "commandes" if language == "Français" else "commands"
    assert re.search(rf"\b{len(exported)}\s+{count_label}\b", summary), (
        f"{language}: README summary does not report {len(exported)} public commands"
    )
    assert release.split()[0] in summary, (
        f"{language}: active release {release!r} missing from library summary"
    )
    # Keep the README as a quick-start: historical benchmarks and checkpoints
    # belong in docs/ rather than being accumulated before the API table.
    overview = readme.split(library_heading, 1)[1].split(api_heading, 1)[0].strip()
    paragraphs = [p for p in overview.split("\n\n") if p.strip()]
    assert len(overview) <= 1800 and 1 <= len(paragraphs) <= 3, (
        f"{language}: Libraries and tests grew too long "
        f"({len(overview)} characters, {len(paragraphs)} paragraphs); "
        f"move historical detail to docs/"
    )
    active_tests = sorted((ROOT / "tests/current").glob("*.asc"))
    assert len(active_tests) == 1 and active_tests[0].name in overview, (
        f"{language}: library overview must link to the unique active ASC"
    )
    assert "LIBRARY_TEST_HISTORY" in overview and "LAST_GOOD" in overview, (
        f"{language}: historical versions and protected LAST_GOOD need links"
    )

    documented: dict[str, str] = {}
    names: list[str] = []
    for line in table.splitlines():
        if not line.startswith("|"):
            continue
        cells = line.split("|")
        if len(cells) < 5:
            raise AssertionError(f"{language}: malformed API row: {line}")
        first, syntax, description = (x.strip() for x in cells[1:4])
        match = re.search(r"`((?:Aga|Get AGA|Make AGA|No AGA) [^`]+)`", first)
        if not match:
            continue
        name = match.group(1).casefold()
        names.append(name)
        if not syntax or "`" not in syntax or len(description) < 20:
            raise AssertionError(f"{language}: incomplete API description: {name}")
        documented[name] = syntax

    duplicates = sorted(
        name for name, count in Counter(names).items() if count > 1
    )
    missing = sorted(set(exported) - set(documented))
    stale = sorted(set(documented) - set(exported))
    assert not duplicates and not missing and not stale, (
        f"{language}: README/AP20 mismatch: "
        f"missing={missing}, stale={stale}, duplicates={duplicates}"
    )
    for name, token in exported.items():
        example = documented[name]
        if token["function"] > 1 and token["instruction"] == 1:
            assert "=" in example, (
                f"{language}: missing result assignment for function {name}"
            )
        elif token["instruction"] > 1 and token["function"] == 1:
            assert "=" not in example, (
                f"{language}: instruction shown as function: {name}"
            )
    return documented


def main() -> None:
    library = parse(LIB.read_bytes())
    audit = inspect(library)
    assert not audit["issues"], f"AP20 invalid: {audit['issues']}"
    exported = {
        token["name"].casefold(): token
        for token in audit["tokens"]
        if token["name"].lower().startswith(("aga ", "get aga ", "make aga ", "no aga "))
    }
    assert exported, "No named AP20 commands found in current library"
    title = library.title.decode("latin-1")
    # M19 P0a/P0b/P0c titles have different $VER suffixes. Read the
    # actual M19 milestone, never infer the active version from an R88 base.
    m19 = re.search(
        r"\$VER:\s*AMOSPro_AGA\s+(M\d+\s+P\d+[a-z]?)\b",
        title, re.IGNORECASE,
    )
    islands = re.search(r"\$VER:\s*AGA\s+M19\s+AP20\s+islands\b", title, re.IGNORECASE)
    b7 = re.search(r"\$VER:\s*AGA\s+(M19\s+P0j-b7)\b", title, re.IGNORECASE)
    b7m1 = re.search(r"\$VER:\s*AGA\s+(M19\s+P0j-b7-m1)\b", title, re.IGNORECASE)
    b7m2 = re.search(r"\$VER:\s*AGA\s+(M19\s+B7-m2)\b", title, re.IGNORECASE)
    b8 = re.search(r"\$VER:\s*AMOSPro_AGA\s+(M19\s+B8)\b", title, re.IGNORECASE)
    agsp = re.search(r"\$VER:\s*AGSP\s+(S1-P1e)\b", title, re.IGNORECASE)
    if any(b"$VER: AMOSPro_AGA "+v in library.title
           for v in (b"0.15.0-alpha.19",b"0.15.0-alpha.20",b"0.15.0-alpha.21",b"0.15.0-alpha.22",b"0.15.0-alpha.23",b"0.15.0-alpha.24",b"0.15.0-alpha.25",b"0.15.0-alpha.26",b"0.15.0-alpha.27",b"0.15.0-alpha.28",b"0.15.0-alpha.29",b"0.15.0-alpha.30",b"0.15.0-alpha.34",b"0.15.0-alpha.35",b"0.15.0-alpha.36R3",b"0.15.0-alpha.37DPF2G",b"0.15.0-alpha.38SCROLL50R2",b"0.15.0-alpha.40G2B",b"0.15.0-alpha.42G3A2",b"0.15.0-alpha.44G3B2",b"0.15.0-alpha.45G3C1",b"0.15.0-alpha.46G3C2",b"0.15.0-alpha.47G3D",b"0.15.0-alpha.48G4A",b"0.15.0-alpha.49G4B1",b"0.15.0-alpha.50G4B2",b"0.15.0-alpha.51G5A1",b"0.15.0-alpha.52G5A2",b"0.15.0-alpha.53G5B1",b"0.15.0-alpha.54G5B2",b"0.15.0-alpha.55G5B3A",b"0.15.0-alpha.56G5B3B1",b"0.15.0-alpha.57G5B3B2",b"0.15.0-alpha.58G5B3C1",b"0.15.0-alpha.59G5B3C2",b"0.15.0-alpha.60G5B4",b"0.15.0-alpha.61G5C1A",b"0.15.0-alpha.62G5C1B",b"0.15.0-alpha.64G5C2PR2")):
        from verify_g6_test_delivery import G6_ALPHA19_SHA,G6_ALPHA20_SHA,G6_ALPHA21_SHA,G6_ALPHA22_SHA,G6_ALPHA23_SHA,G6_ALPHA24_SHA,G6_ALPHA25_SHA
        from audit_ap20 import token_role_issues
        from verify_g5_g6_alpha26_delivery import ALPHA26_SHA
        from verify_g015_alpha27_delivery import ALPHA27_SHA
        from verify_g015_alpha28_delivery import ALPHA28_SHA
        from build_primitives_in_memory import ALPHA29_SHA, ALPHA30_SHA
        from build_mixed_depth_release import ALPHA34_SHA
        from build_quad_compiler_alpha35 import ALPHA35_SHA
        from build_m21_alpha36_public_in_memory import ALPHA36_R3_SHA
        from verify_hwarf_dpf2g_delivery import DPF2G_SHA
        from verify_hwarf_scroll50_delivery import SCROLL50R2_SHA
        from verify_m21_g2b_delivery import G2B_SHA
        from verify_m21_g3a2_delivery import G3A2_SHA
        from verify_m21_g3b2_delivery import G3B2_SHA
        from verify_m21_g3c1_delivery import G3C1_SHA
        from verify_m21_g3c2_delivery import G3C2_SHA
        from verify_m21_g3d_delivery import G3D_SHA
        from verify_m21_g4a_delivery import G4A_SHA
        from verify_m21_g4b1_delivery import G4B1_SHA
        from verify_m21_g4b2_delivery import G4B2_SHA
        from verify_m21_g5a1_delivery import G5A1_SHA
        from verify_m21_g5a2_delivery import G5A2_SHA
        from verify_m21_g5b1_delivery import G5B1_SHA
        from verify_m21_g5b2_delivery import G5B2_SHA
        from verify_m21_g5b3a_delivery import G5B3A_SHA
        from verify_m21_g5b3b1_delivery import G5B3B1_SHA
        from verify_m21_g5b3b2_delivery import G5B3B2_SHA
        from verify_m21_g5c1b_delivery import G5C1B_SHA
        from verify_m21_g5c2p_delivery import IMAGE_SHA as G5C2P_SHA
        from verify_m21_g5c1a_delivery import G5C1A_SHA
        from verify_m21_g5b4_delivery import G5B4_SHA
        from verify_m21_g5b3c2_delivery import G5B3C2_SHA
        from verify_m21_g5b3c1_delivery import G5B3C1_SHA
        versions={"0.15.0-alpha.64G5C2PR2":G5C2P_SHA,"0.15.0-alpha.62G5C1B":G5C1B_SHA,"0.15.0-alpha.61G5C1A":G5C1A_SHA,"0.15.0-alpha.60G5B4":G5B4_SHA,"0.15.0-alpha.59G5B3C2":G5B3C2_SHA,"0.15.0-alpha.58G5B3C1":G5B3C1_SHA,"0.15.0-alpha.57G5B3B2":G5B3B2_SHA,"0.15.0-alpha.56G5B3B1":G5B3B1_SHA,"0.15.0-alpha.55G5B3A":G5B3A_SHA,"0.15.0-alpha.54G5B2":G5B2_SHA,"0.15.0-alpha.53G5B1":G5B1_SHA,"0.15.0-alpha.52G5A2":G5A2_SHA,"0.15.0-alpha.51G5A1":G5A1_SHA,"0.15.0-alpha.50G4B2":G4B2_SHA,"0.15.0-alpha.49G4B1":G4B1_SHA,"0.15.0-alpha.48G4A":G4A_SHA,"0.15.0-alpha.47G3D":G3D_SHA,"0.15.0-alpha.46G3C2":G3C2_SHA,"0.15.0-alpha.45G3C1":G3C1_SHA,"0.15.0-alpha.44G3B2":G3B2_SHA,"0.15.0-alpha.42G3A2":G3A2_SHA,"0.15.0-alpha.40G2B":G2B_SHA,"0.15.0-alpha.38SCROLL50R2":SCROLL50R2_SHA,"0.15.0-alpha.37DPF2G":DPF2G_SHA,"0.15.0-alpha.36R3":ALPHA36_R3_SHA,"0.15.0-alpha.35":ALPHA35_SHA,"0.15.0-alpha.34":ALPHA34_SHA,"0.15.0-alpha.30":ALPHA30_SHA,"0.15.0-alpha.29":ALPHA29_SHA,"0.15.0-alpha.19":G6_ALPHA19_SHA,"0.15.0-alpha.20":G6_ALPHA20_SHA,"0.15.0-alpha.21":G6_ALPHA21_SHA,"0.15.0-alpha.22":G6_ALPHA22_SHA,"0.15.0-alpha.23":G6_ALPHA23_SHA,"0.15.0-alpha.24":G6_ALPHA24_SHA,"0.15.0-alpha.25":G6_ALPHA25_SHA,"0.15.0-alpha.26":ALPHA26_SHA,"0.15.0-alpha.27":ALPHA27_SHA,"0.15.0-alpha.28":ALPHA28_SHA}
        release=next(v for v in versions if b"$VER: AMOSPro_AGA "+v.encode("ascii") in library.title)
        assert sha256(LIB.read_bytes()).hexdigest()==versions[release]
        assert not token_role_issues(audit["tokens"])
        rgb=release in ("0.15.0-alpha.23","0.15.0-alpha.24","0.15.0-alpha.25","0.15.0-alpha.26","0.15.0-alpha.27","0.15.0-alpha.28","0.15.0-alpha.29","0.15.0-alpha.30","0.15.0-alpha.34","0.15.0-alpha.35","0.15.0-alpha.36R3","0.15.0-alpha.37DPF2G","0.15.0-alpha.38SCROLL50R2","0.15.0-alpha.40G2B","0.15.0-alpha.42G3A2","0.15.0-alpha.44G3B2","0.15.0-alpha.45G3C1","0.15.0-alpha.46G3C2","0.15.0-alpha.47G3D","0.15.0-alpha.48G4A","0.15.0-alpha.49G4B1","0.15.0-alpha.50G4B2","0.15.0-alpha.51G5A1","0.15.0-alpha.52G5A2","0.15.0-alpha.53G5B1","0.15.0-alpha.54G5B2","0.15.0-alpha.55G5B3A","0.15.0-alpha.56G5B3B1","0.15.0-alpha.57G5B3B2","0.15.0-alpha.58G5B3C1","0.15.0-alpha.59G5B3C2","0.15.0-alpha.60G5B4","0.15.0-alpha.61G5C1A","0.15.0-alpha.62G5C1B","0.15.0-alpha.64G5C2PR2")
        assert len(exported)==(126 if release in ("0.15.0-alpha.38SCROLL50R2","0.15.0-alpha.40G2B","0.15.0-alpha.42G3A2","0.15.0-alpha.44G3B2","0.15.0-alpha.45G3C1","0.15.0-alpha.46G3C2","0.15.0-alpha.47G3D","0.15.0-alpha.48G4A","0.15.0-alpha.49G4B1","0.15.0-alpha.50G4B2","0.15.0-alpha.51G5A1","0.15.0-alpha.52G5A2","0.15.0-alpha.53G5B1","0.15.0-alpha.54G5B2","0.15.0-alpha.55G5B3A","0.15.0-alpha.56G5B3B1","0.15.0-alpha.57G5B3B2","0.15.0-alpha.58G5B3C1","0.15.0-alpha.59G5B3C2","0.15.0-alpha.60G5B4","0.15.0-alpha.61G5C1A","0.15.0-alpha.62G5C1B","0.15.0-alpha.64G5C2PR2") else 123 if release in ("0.15.0-alpha.36R3","0.15.0-alpha.37DPF2G") else 121 if release in ("0.15.0-alpha.29","0.15.0-alpha.30","0.15.0-alpha.34","0.15.0-alpha.35") else 119 if rgb else 118)
        assert [r["signature"] for r in audit["tokens"] if r["name"]=="aga copper rgb"]==(["00,0"] if rgb else [])
        assert [r["signature"] for r in audit["tokens"] if r["name"]=="aga sprite"]==["00,0,0,0","00,0,0,0,0"]
        assert "aga sprite exclusive" not in exported
    elif any(b"$VER: AGSP "+v+b"  L2b non-distributed" in library.title
           for v in (b"0.15.0-alpha.11",b"0.15.0-alpha.13",b"0.15.0-alpha.14",b"0.15.0-alpha.15",b"0.15.0-alpha.16",b"0.15.0-alpha.17",b"0.15.0-alpha.18")):
        from active_library import S3A2_SHA,S3A2_CORRECTED_SHA,S3A2_CHAIN_SHA,S3A3_SHA,S3A3_ALPHA16_SHA,S3A3_ALPHA17_SHA,S3A3_P25_ALPHA18_SHA
        from verify_m21_g5b3b1_delivery import G5B3B1_SHA
        from verify_m21_g5b3b2_delivery import G5B3B2_SHA
        from verify_m21_g5c1b_delivery import G5C1B_SHA
        from verify_m21_g5c2p_delivery import IMAGE_SHA as G5C2P_SHA
        from verify_m21_g5c1a_delivery import G5C1A_SHA
        from verify_m21_g5b4_delivery import G5B4_SHA
        from verify_m21_g5b3c2_delivery import G5B3C2_SHA
        from verify_m21_g5b3c1_delivery import G5B3C1_SHA
        versions={"0.15.0-alpha.64G5C2PR2":G5C2P_SHA,"0.15.0-alpha.62G5C1B":G5C1B_SHA,"0.15.0-alpha.61G5C1A":G5C1A_SHA,"0.15.0-alpha.60G5B4":G5B4_SHA,"0.15.0-alpha.59G5B3C2":G5B3C2_SHA,"0.15.0-alpha.58G5B3C1":G5B3C1_SHA,"0.15.0-alpha.57G5B3B2":G5B3B2_SHA,"0.15.0-alpha.56G5B3B1":G5B3B1_SHA,"0.15.0-alpha.11":S3A2_SHA,"0.15.0-alpha.13":S3A2_CORRECTED_SHA,
                  "0.15.0-alpha.14":S3A2_CHAIN_SHA,"0.15.0-alpha.15":S3A3_SHA,"0.15.0-alpha.16":S3A3_ALPHA16_SHA,"0.15.0-alpha.17":S3A3_ALPHA17_SHA,"0.15.0-alpha.18":S3A3_P25_ALPHA18_SHA}
        release=next(v for v in versions if b"$VER: AGSP "+v.encode("ascii")+b"  L2b non-distributed" in library.title)
        from audit_ap20 import token_role_issues
        from verify_m19_s2h_delivery import APIS as H_APIS
        from verify_m19_s2i_delivery import APIS as I_APIS
        from verify_m19_s2j_delivery import APIS as J_APIS
        from verify_m19_s2k_delivery import APIS
        assert sha256(LIB.read_bytes()).hexdigest()==versions[release]
        assert not token_role_issues(audit["tokens"])
        assert [r["signature"] for r in audit["tokens"] if r["name"]=="aga sprite"]==["00,0,0,0","00,0,0,0,0"]
        assert [r["signature"] for r in audit["tokens"] if r["name"]=="aga sprite playfield"]==["00"]
        if release in ("0.15.0-alpha.15","0.15.0-alpha.16","0.15.0-alpha.17","0.15.0-alpha.18"):
            assert [r["signature"] for r in audit["tokens"] if r["name"]=="aga sprite exclusive"]==["00"]
        for name,sig in H_APIS+I_APIS+J_APIS+APIS:
            assert [r["signature"] for r in audit["tokens"] if r["name"]==name]==[sig]
    elif b"$VER: AGSP 0.15.0-alpha.10  L2b non-distributed" in library.title:
        from active_library import S3A1_SHA
        from audit_ap20 import token_role_issues
        from verify_m19_s2h_delivery import APIS as H_APIS
        from verify_m19_s2i_delivery import APIS as I_APIS
        from verify_m19_s2j_delivery import APIS as J_APIS
        from verify_m19_s2k_delivery import APIS
        assert sha256(LIB.read_bytes()).hexdigest()==S3A1_SHA
        assert not token_role_issues(audit["tokens"])
        assert [r["signature"] for r in audit["tokens"] if r["name"]=="aga sprite"]==["00,0,0,0","00,0,0,0,0"]
        assert [r["signature"] for r in audit["tokens"] if r["name"]=="aga sprite playfield"]==["00"]
        for name,sig in H_APIS+I_APIS+J_APIS+APIS:
            assert [r["signature"] for r in audit["tokens"] if r["name"]==name]==[sig]
        release = "0.15.0-alpha.10"
    elif b"$VER: AGSP 0.15.0-alpha.9 L2b non-distributed" in library.title:
        from active_library import S2K_SHA
        from audit_ap20 import token_role_issues
        from verify_m19_s2h_delivery import APIS as H_APIS
        from verify_m19_s2i_delivery import APIS as I_APIS
        from verify_m19_s2j_delivery import APIS as J_APIS
        from verify_m19_s2k_delivery import APIS
        assert sha256(LIB.read_bytes()).hexdigest()==S2K_SHA
        assert not token_role_issues(audit["tokens"])
        assert [r["signature"] for r in audit["tokens"] if r["name"]=="aga sprite"]==["00,0,0,0","00,0,0,0,0"]
        assert [r["signature"] for r in audit["tokens"] if r["name"]=="aga sprite playfield"]==["00"]
        for name,sig in H_APIS+I_APIS+J_APIS+APIS:
            assert [r["signature"] for r in audit["tokens"] if r["name"]==name]==[sig]
        release = "0.15.0-alpha.9"
    elif b"$VER: AGSP 0.15.0-alpha.8 L2b non-distributed" in library.title:
        from active_library import S2J_SHA
        from audit_ap20 import token_role_issues
        from verify_m19_s2h_delivery import APIS as H_APIS
        from verify_m19_s2i_delivery import APIS as I_APIS
        from verify_m19_s2j_delivery import APIS
        assert sha256(LIB.read_bytes()).hexdigest()==S2J_SHA
        assert not token_role_issues(audit["tokens"])
        assert [r["signature"] for r in audit["tokens"] if r["name"]=="aga sprite"]==["00,0,0,0","00,0,0,0,0"]
        assert [r["signature"] for r in audit["tokens"] if r["name"]=="aga sprite playfield"]==["00"]
        for name,sig in H_APIS+I_APIS+APIS:
            assert [r["signature"] for r in audit["tokens"] if r["name"]==name]==[sig]
        release = "0.15.0-alpha.8"
    elif b"$VER: AGSP 0.15.0-alpha.7 L2b non-distributed" in library.title:
        from active_library import S2I_SHA
        from audit_ap20 import token_role_issues
        from verify_m19_s2h_delivery import APIS as H_APIS
        from verify_m19_s2i_delivery import APIS
        assert sha256(LIB.read_bytes()).hexdigest()==S2I_SHA
        assert not token_role_issues(audit["tokens"])
        assert [r["signature"] for r in audit["tokens"] if r["name"]=="aga sprite"]==["00,0,0,0","00,0,0,0,0"]
        assert [r["signature"] for r in audit["tokens"] if r["name"]=="aga sprite playfield"]==["00"]
        for name,sig in H_APIS+APIS:
            assert [r["signature"] for r in audit["tokens"] if r["name"]==name]==[sig]
        release = "0.15.0-alpha.7"
    elif b"$VER: AGSP 0.15.0-alpha.6 L2b non-distributed" in library.title:
        from active_library import S2H_SHA
        from audit_ap20 import token_role_issues
        from verify_m19_s2h_delivery import APIS
        assert sha256(LIB.read_bytes()).hexdigest()==S2H_SHA
        assert not token_role_issues(audit["tokens"])
        assert [r["signature"] for r in audit["tokens"] if r["name"]=="aga sprite"]==["00,0,0,0","00,0,0,0,0"]
        assert [r["signature"] for r in audit["tokens"] if r["name"]=="aga sprite playfield"]==["00"]
        for name,sig in APIS:
            assert [r["signature"] for r in audit["tokens"] if r["name"]==name]==[sig]
        release = "0.15.0-alpha.6"
    elif b"$VER: AGSP 0.15.0-alpha.5 L2b non-distributed" in library.title:
        from active_library import S2GPF_SHA
        from audit_ap20 import token_role_issues
        assert sha256(LIB.read_bytes()).hexdigest()==S2GPF_SHA
        assert not token_role_issues(audit["tokens"])
        assert [r["signature"] for r in audit["tokens"] if r["name"]=="aga sprite"]==["00,0,0,0","00,0,0,0,0"]
        assert [r["signature"] for r in audit["tokens"] if r["name"]=="aga sprite playfield"]==["00"]
        release = "0.15.0-alpha.5"
    elif b"$VER: AGSP 0.15.0-alpha.4 L2b non-distributed" in library.title:
        from active_library import S2G_SHA
        from audit_ap20 import token_role_issues
        assert sha256(LIB.read_bytes()).hexdigest() == S2G_SHA
        assert not token_role_issues(audit["tokens"])
        signatures=[r["signature"] for r in audit["tokens"] if r["name"]=="aga sprite"]
        assert signatures==["00,0,0,0","00,0,0,0,0"]
        release = "0.15.0-alpha.4"
    elif b"$VER: AGSP 0.15.0-alpha.3 L2b non-distributed" in library.title:
        from active_library import S2F_SHA
        from audit_ap20 import token_role_issues
        assert sha256(LIB.read_bytes()).hexdigest() == S2F_SHA
        assert not token_role_issues(audit["tokens"])
        release = "0.15.0-alpha.3"
    elif b"$VER: AGSP 0.15.0-alpha.2 L2b non-distributed" in library.title:
        from active_library import S2E_SHA
        from audit_ap20 import token_role_issues
        assert sha256(LIB.read_bytes()).hexdigest() == S2E_SHA
        assert not token_role_issues(audit["tokens"])
        release = "0.15.0-alpha.2"
    elif b"$VER: AGSP 0.15.0-alpha.1 L2b non-distributed" in library.title:
        from active_library import S2D_SHA
        from audit_ap20 import token_role_issues
        assert sha256(LIB.read_bytes()).hexdigest() == S2D_SHA
        assert not token_role_issues(audit["tokens"])
        release = "0.15.0-alpha.1"
    elif b"$VER: AGSP S2c-E1 L2b non-distributed" in library.title:
        from active_library import S2CE_SHA
        from audit_ap20 import token_role_issues
        assert sha256(LIB.read_bytes()).hexdigest() == S2CE_SHA
        assert not token_role_issues(audit["tokens"])
        release = "M19 S2c-P1e"
    elif b"$VER: AGSP S2c-D1 L2b non-distributed" in library.title:
        from active_library import S2CD_SHA
        from audit_ap20 import token_role_issues
        assert sha256(LIB.read_bytes()).hexdigest() == S2CD_SHA
        assert not token_role_issues(audit["tokens"])
        release = "M19 S2c-P1d"
    elif b"$VER: AGSP S2c-P2 L2b non-distributed" in library.title:
        from active_library import S2C_SHA
        from audit_ap20 import token_role_issues
        assert sha256(LIB.read_bytes()).hexdigest() == S2C_SHA
        assert not token_role_issues(audit["tokens"])
        release = "M19 S2c-P1c"
    elif b"$VER: AGSP S2r-P1 L2b non-distributed" in library.title:
        from active_library import S2R_SHA
        from audit_ap20 import token_role_issues
        assert sha256(LIB.read_bytes()).hexdigest() == S2R_SHA
        assert not token_role_issues(audit["tokens"])
        release = "M19 S2r-P1"
    elif b"$VER: AGSP S2b-P1 L2b non-distributed" in library.title:
        from active_library import S2B_SHA
        from audit_ap20 import token_role_issues
        assert sha256(LIB.read_bytes()).hexdigest() == S2B_SHA
        assert not token_role_issues(audit["tokens"])
        release = "M19 S2b-P1"
    elif b"$VER: AGSP S2a-P1 L2b non-distributed" in library.title:
        from active_library import S2A_SHA
        from audit_ap20 import token_role_issues
        assert sha256(LIB.read_bytes()).hexdigest() == S2A_SHA
        assert not token_role_issues(audit["tokens"])
        release = "M19 S2a-P1"
    elif b"$VER: AGSP S1-P2m L2b non-distributed" in library.title:
        from active_library import S1P2M_SHA
        from audit_ap20 import token_role_issues
        assert sha256(LIB.read_bytes()).hexdigest() == S1P2M_SHA
        assert not token_role_issues(audit["tokens"])
        release = "M19 S1-P2m"
    elif b"$VER: AGSP S1-P2l-c L2b non-distributed" in library.title:
        from active_library import S1P2LC_SHA
        from audit_ap20 import token_role_issues
        assert sha256(LIB.read_bytes()).hexdigest() == S1P2LC_SHA
        assert not token_role_issues(audit["tokens"])
        release = "M19 S1-P2l-c"
    elif b"$VER: AGSP S1-P2l-b L2b non-distributed" in library.title:
        from active_library import S1P2LB_SHA
        from audit_ap20 import token_role_issues
        assert sha256(LIB.read_bytes()).hexdigest() == S1P2LB_SHA
        assert not token_role_issues(audit["tokens"])
        release = "M19 S1-P2l-b"
    elif b"$VER: AGSP S1-P2k L2b non-distributed" in library.title:
        from active_library import S1P2K_SHA
        from audit_ap20 import token_role_issues
        assert sha256(LIB.read_bytes()).hexdigest() == S1P2K_SHA
        assert not token_role_issues(audit["tokens"])
        release = "M19 S1-P2k"
    elif b"$VER: AGSP S1-P2j L2b non-distributed" in library.title:
        from active_library import S1P2J_SHA
        from audit_ap20 import token_role_issues
        assert sha256(LIB.read_bytes()).hexdigest() == S1P2J_SHA
        assert not token_role_issues(audit["tokens"])
        release = "M19 S1-P2j"
    elif b"$VER: AGSP S1-P2i L2b non-distributed" in library.title:
        from active_library import S1P2I_SHA
        from audit_ap20 import token_role_issues
        assert sha256(LIB.read_bytes()).hexdigest() == S1P2I_SHA
        assert not token_role_issues(audit["tokens"])
        release = "M19 S1-P2i"
    elif b"$VER: AGSP S1-P1i L2b non-distributed" in library.title:
        from active_library import S1P1I_SHA
        from audit_ap20 import token_role_issues
        assert sha256(LIB.read_bytes()).hexdigest() == S1P1I_SHA
        assert not token_role_issues(audit["tokens"])
        release = "M19 S1-P1i"
    elif b"$VER: AGSP S1-P1h L2b non-distributed" in library.title:
        from active_library import S1P1H_SHA
        from audit_ap20 import token_role_issues
        assert sha256(LIB.read_bytes()).hexdigest() == S1P1H_SHA
        assert not token_role_issues(audit["tokens"])
        release = "M19 S1-P1h"
    elif b"$VER: AGSP S1-P1g L2b non-distributed" in library.title:
        from active_library import S1P1G_SHA
        from audit_ap20 import token_role_issues
        assert sha256(LIB.read_bytes()).hexdigest() == S1P1G_SHA
        assert not token_role_issues(audit["tokens"])
        release = "M19 S1-P1g"
    elif b"$VER: AGSP S1-P1f L2b non-distributed" in library.title:
        from active_library import S1P1F_SHA
        assert sha256(LIB.read_bytes()).hexdigest() == S1P1F_SHA
        release = "M19 S1-P1f"
    elif b"$VER: AMOSPro_AGA M19 P2d-L2b" in library.title:
        from active_library import P2DL2B_SHA
        assert sha256(LIB.read_bytes()).hexdigest() == P2DL2B_SHA
        release = "M19 P2d-L2b"
    elif b"$VER: AMOSPro_AGA M19 P2d-L2" in library.title:
        from active_library import P2DL2_SHA
        assert sha256(LIB.read_bytes()).hexdigest() == P2DL2_SHA
        release = "M19 P2d-L2"
    elif agsp:
        from active_library import S1P1E_SHA
        assert sha256(LIB.read_bytes()).hexdigest()==S1P1E_SHA
        release="S1-P1e"
    elif b8:
        from active_library import B8_SHA,B8S1_SHA
        if "M19 B8 S1" in title:
            assert sha256(LIB.read_bytes()).hexdigest()==B8S1_SHA, "B8 S1 must match the source-built release"
            release="M19 B8 S1"
        else:
            assert sha256(LIB.read_bytes()).hexdigest()==B8_SHA, "Frozen B8 must match the original source"
            release="M19 B8"
    elif b7m2:
        assert sha256(LIB.read_bytes()).hexdigest() == "242e5ed7e8f732bf4e613a462b8dd266269f8d6977911bac867f5db26f8c39c6", "B7-m2 release must match exact source"
        release = "M19 B7-m2"
    elif b7m1:
        assert sha256(LIB.read_bytes()).hexdigest() == "838245ce1ad2a4120bb2512df8b2147ae89dc6b3eebe2ba2a9f633f2e9a56403", "B7-m1 release must be exact native-source candidate"
        release = "M19 P0j-b7-m1"
    elif b7:
        assert sha256(LIB.read_bytes()).hexdigest() == "f69e048b9478145e9dae2c5ebbdec39736ad7df5dfa0034a201feb863078ab0b", "B7 release must be exact source-built canonical"
        release = "M19 P0j-b7"
    elif islands:
        assert "M19 AP20 V2 ISLAND DISPATCH" in title, "Unexpected AP20 island title"
        release = "M19 AP20 ISLANDS"
    elif m19:
        release = m19.group(1)
    else:
        # Older Rxx candidates keep their historical $VER syntax.
        revision = re.search(r"\bR(\d+)\b", title)
        version = re.search(r"\$VER:\s*AMOSPro_AGA\s+(\d+\.\d+\.\d+)", title)
        assert revision and version, "Cannot read active AP20 release from $VER"
        release = f"R{revision.group(1)} {version.group(1)}"

    english = check_readme(*READMES[0], exported, release)
    french = check_readme(*READMES[1], exported, release)
    assert english == french, (
        "English/French README command signatures differ: "
        + repr({
            name: (english.get(name), french.get(name))
            for name in exported if english.get(name) != french.get(name)
        })
    )
    print(
        f"Bilingual README API PASS: {len(exported)} named AP20 commands "
        f"documented in English and French with identical exact syntax; "
        f"active library {release} matched."
    )


if __name__ == "__main__":
    main()
