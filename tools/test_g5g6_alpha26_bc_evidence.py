#!/usr/bin/env python3
"""Read-only validation of author-supplied WinUAE alpha.26 B/C logs.

This parses uploaded evidence, NEVER runs WinUAE or AMOS Compiler.
The expected Lib SHA printed by the program is an expectation, not a
hash of the installed binary in WinUAE.
"""
from __future__ import annotations

import argparse
from hashlib import sha1, sha256
from pathlib import Path
from subprocess import check_output
import re

ROOT = Path(__file__).resolve().parents[1]
DATE = "2026-12-14"
SOURCE = "G5G6_ALPHA26_BC_V1"
LIB_SHA = "3763de0cb67d5a998595eec945bf8c53c3f9a5e77f4dcb16e3e51dfcd8e858be"
ASC_BLOB = "04bc675c15ffbebb130bc625d65e0dba9918971f"
ABK_SHA = "b4332d2736724307a5779b92a0d585569c75b0fde3c0f3bcf655b1ded4af24a0"
EXPECTED = {
    "RUNTIME": (1, 5138, "928076e01485b5555a788ceca3938057c1547852bfa80f69d0ecfd2c8335ebe5", 1793424, 137854384),
    "COMPILED": (-1, 5139, "76004f069b4477bfefe61fa3b34cec8782e7365720c6cd7a4ce897255c0a930e", 1758976, 137546128),
}
COLORS = ((20,0xE72539),(80,0x36D872),(140,0x274BEB),(200,0xFF9A27),(230,0x9835D2),(255,0xFEFCEA))


def require(ok: bool, label: str) -> None:
    if not ok:
        raise AssertionError(label)


def exact_one(lines: list[str], prefix: str) -> str:
    matches = [line for line in lines if line.startswith(prefix)]
    require(len(matches) == 1, f"one '{prefix}' required, found {len(matches)}")
    return matches[0]


def witness(line: str, prefix: str) -> tuple[int,int]:
    m = re.fullmatch(re.escape(prefix)+r"\s+CHIP\s+(-?\d+)\s+FAST\s+(-?\d+)",line)
    require(m is not None, f"malformed memory witness {prefix}")
    return int(m[1]), int(m[2])


def verify_one(raw: bytes, mode: str) -> dict:
    state, size, digest, chip0, fast0 = EXPECTED[mode]
    require(len(raw) == size and sha256(raw).hexdigest() == digest,
            f"{mode}: exact raw file length/SHA256 changed")
    require(raw.count(b"\r\n") == 208 and raw.count(b"\n") == 208 and raw.endswith(b"\r\n"),
            f"{mode}: original CRLF lines not preserved")
    require(raw.isascii(), f"{mode}: non-ASCII log")
    lines=raw.decode("ascii").splitlines()
    require(len(lines) == 208, f"{mode}: line count")
    require(lines[0] == f"SOURCE_TAG {SOURCE}", f"{mode}: wrong program")
    m = re.fullmatch(r"PRG_STATE\s+(-?\d+)\s+RUN_MODE\s+(\w+)",lines[1])
    require(bool(m) and int(m[1]) == state and m[2] == mode, f"{mode}: real mode marker")
    require(lines[2].startswith("CPU 68030 CPU_ATTNFLAGS"), f"{mode}: WinUAE CPU marker")
    require(lines[3] == "EXPECTED LIBRARY 0.15.0-alpha.26", f"{mode}: Lib version expectation")
    require(lines[4] == "EXPECTED LIB SHA256 " + LIB_SHA, f"{mode}: Lib expected digest")
    for no,w,h in ((1,320,256),(2,352,288)):
        require(lines.count(f"MODE  {no} WIDTH  {w} HEIGHT  {h}") == 1,f"{mode}: mode {no}")
        require(lines.count(f"MODE PASS  {no}") == 1,f"{mode}: MODE PASS {no}")
    require(lines.count("STAGE  330 REGISTER 64 BOBS") == 2,f"{mode}: register 64")
    require(lines.count("BOBS REGISTERED  64") == 1 and lines.count("BOBS REGISTERED  128") == 1,
            f"{mode}: 64 Bobs per screen")
    require(lines.count("STAGE  355 _RC=Aga Bob Update") == 6,
            f"{mode}: six updates")
    require(lines.count("STAGE  361 AGA SWAP") == 6,f"{mode}: six swaps")
    require(sum(line == "RC  1" for line in lines) >= 55,f"{mode}: RC1 coverage")
    for frame in (1,2,3):
        require(lines.count(f"FRAME  {frame} SWAP  1") == 2, f"{mode}: six successful swaps")
    require(lines.count("OFF WHILE SPRITES ACTIVE  0") == 2,
            f"{mode}: expected Copper Off refusals")
    require(lines.count("STAGE  305 _RC=Aga Copper On") == 2 and
            lines.count("STAGE  394 _RC=Aga Copper Off") == 2,
            f"{mode}: Copper on/off lifecycle")
    for y,rgb in COLORS:
        require(lines.count(f"STAGE  {252+(COLORS.index((y,rgb)))*2} WAIT  {y}") == 2,
                f"{mode}: RGB24 WAIT at {y}")
        require(sum(line.endswith(f"RGB24 PEN 0 VALUE  {rgb}") for line in lines) == 2,
                f"{mode}: RGB24 value {rgb:06X}")
    require(lines.count("STAGE  264 WAIT  256") == 1 and
            lines.count(f"STAGE  265 RGB24 PEN 0 VALUE  {0x16CADE}") == 1,
            f"{mode}: 352x288 RGB24 y256")
    require(lines.count("STAGE  417 Aga Screen Close") == 2,
            f"{mode}: Screen Close twice")
    required = (
      "EXIT MODE  2 STAGE  417 RC  1 ERR  0",
      "OPENED  2 CLOSED  2 CLOSE_RETURNED  2",
      "SWAPS  6 OFF_REFUSED  2",
      "MODE_OK  2 BOBS_CREATED  128 BOB_MOVES  384 UPDATES  6",
      "MEM AGA_WINDOW_VALID  1",
      "RESULT  1 ERR  0 CLEAN_ERR  0",
      "VERDICT PASS",
      "MEM TOTAL_DELTA CHIP  0 FAST  0",
      "MEM AGA_WINDOW_DELTA CHIP  0 FAST  0",
    )
    for field in required:
        require(lines.count(field) == 1,f"{mode}: missing {field}")
    p0=witness(exact_one(lines,"MEM PRE_LOG_OPEN "),"MEM PRE_LOG_OPEN")
    p1=witness(exact_one(lines,"MEM PRE_AGA LOG_OPEN "),"MEM PRE_AGA LOG_OPEN")
    p2=witness(exact_one(lines,"MEM POST_AGA LOG_OPEN "),"MEM POST_AGA LOG_OPEN")
    p3=witness(exact_one(lines,"MEM POST_LOG_CLOSE "),"MEM POST_LOG_CLOSE")
    require(p0 == p3 == (chip0,fast0),f"{mode}: memory P0 != P3")
    require(p1 == p2,f"{mode}: memory P1 != P2")
    require(p0[0] == p1[0] and p0[1]-p1[1] == 184,
            f"{mode}: file-open memory window")
    require(lines.index("VERDICT PASS") < lines.index(exact_one(lines,"MEM POST_LOG_CLOSE ")),
            f"{mode}: logger witness order")
    return {"mode":mode,"size":size,"sha256":digest,"lines":len(lines),
            "pages":2,"bobs_created":128,"bob_moves":384,"updates":6,"swaps":6,
            "chip_delta":0,"fast_delta":0}


def verify_archive(evidence: Path, repo_root: Path | None = None) -> list[dict]:
    records=[]
    for mode in ("RUNTIME","COMPILED"):
        path=evidence/f"G5G6_A26_{mode}_{DATE}.TXT"
        records.append(verify_one(path.read_bytes(),mode))
    if repo_root is not None:
        active=(repo_root/"dist/AMOSPro_AGA.Lib").read_bytes()
        if sha256(active).hexdigest()==LIB_SHA:
            lib=active
            asc=(repo_root/"tests/current/G5_G6_ALPHA26.asc").read_bytes()
        else:
            # A later candidate does not change the evidence-bearing alpha26.
            # Verify the authorized successor, then pin the original Git bytes.
            from verify_g015_alpha27_delivery import verify_library, PARENT_REF
            from verify_g015_alpha28_delivery import ALPHA28_SHA, verify_library as verify_alpha28
            good=(repo_root/"dist/AMOSPro_AGA_LAST_GOOD.Lib").read_bytes()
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
            from verify_m21_g5c1a_delivery import G5C1A_SHA
            from verify_m21_g5b4_delivery import G5B4_SHA
            from verify_m21_g5b3c2_delivery import G5B3C2_SHA
            from verify_m21_g5b3c1_delivery import G5B3C1_SHA
            from verify_m21_g5c2p_delivery import IMAGE_SHA as G5C2PR2_SHA
            if sha256(active).hexdigest() in (G5C2PR2_SHA, G5C1B_SHA, G5C1A_SHA, G5B4_SHA, G5B3C2_SHA, G5B3C1_SHA, G5B3B2_SHA, G5B3B1_SHA, G5B3A_SHA, G5B2_SHA, G5B1_SHA, G5A2_SHA, G5A1_SHA, G4B2_SHA, G4B1_SHA, G4A_SHA, G3D_SHA, G3C2_SHA, G3C1_SHA, G3B2_SHA, G3A2_SHA, G2B_SHA, SCROLL50R2_SHA, ALPHA29_SHA, ALPHA30_SHA, ALPHA34_SHA, ALPHA35_SHA, ALPHA36_R3_SHA, DPF2G_SHA):
                from active_library import verify_active
                assert verify_active(repo_root)[0] == active
            elif sha256(active).hexdigest()==ALPHA28_SHA:
                verify_alpha28(active,good,repo_root)
            else:
                verify_library(active,good,repo_root)
            lib=check_output(["git","show",PARENT_REF+":dist/AMOSPro_AGA.Lib"],cwd=repo_root)
            asc=check_output(["git","show",PARENT_REF+":tests/current/G5_G6_ALPHA26.asc"],cwd=repo_root)
        require(len(lib)==201184 and sha256(lib).hexdigest()==LIB_SHA,
                "historical alpha26 GitHub Lib changed")
        require(sha1(f"blob {len(asc)}\0".encode()+asc).hexdigest()==ASC_BLOB,
                "current ASC binary changed")
        abk=(repo_root/"tests/current/AGSP_HOTSPOT_TEST.ABK").read_bytes()
        require(sha256(abk).hexdigest()==ABK_SHA,"sprite ABK changed")
    return records


def main() -> None:
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--evidence-dir",type=Path,default=ROOT/"docs/evidence")
    parser.add_argument("--check-repo",action="store_true",help="check canonical Lib/ASC/ABK in repository")
    args=parser.parse_args()
    records=verify_archive(args.evidence_dir,ROOT if args.check_repo else None)
    for row in records:
        print("G5G6_ALPHA26_BC_EVIDENCE_PASS", row)
    print("WINUAE_BC_AUTHOR_LOGS_STATIC_VERIFIED; no new emulator run")


if __name__ == "__main__":
    main()
