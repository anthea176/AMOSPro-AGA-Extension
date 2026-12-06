#!/usr/bin/env python3
"""Read-only active AGA Sprite policy: classic seven, never exclusive eight.

The 0.15.0-alpha.14 restoration must reproduce its source-built historical
Git object. Future explicitly authorized classic-only releases may use another
hash, but can never publish the retired exclusive token or engine sources.
"""
from hashlib import sha256
from pathlib import Path
from subprocess import check_output

from audit_ap20 import inspect, parse, token_role_issues

ROOT = Path(__file__).resolve().parents[1]
QUALIFIED_REF = "1a538c20f85e303776ebdd98a896f054a404ea9c"
QUALIFIED_SHA = "e968c76abc32a5aca4822e4c448948d4c6bdae070e3b046b0815e9eac944b3a7"
QUALIFIED_ASC_SHA = "39945dbbd6d3cb04fca693d6736f0ac6820fbee2e2345a836fb67b4b7cdb8c36"


def main() -> None:
    data = (ROOT / "dist/AMOSPro_AGA.Lib").read_bytes()
    digest = sha256(data).hexdigest()
    audit = inspect(parse(data))
    assert not audit["issues"], audit["issues"]
    assert not token_role_issues(audit["tokens"])
    names = {row["name"] for row in audit["tokens"]}
    assert "aga sprite exclusive" not in names, "retired 8-sprite public token"
    assert "aga sprite" in names and "aga sprite playfield" in names
    assert not list((ROOT / "src/native/m19_s3").glob("M19_S3A3_*.s")), "exclusive native engine returned"
    assert not list((ROOT / "tools").glob("*m19_s3a3_*.py")), "exclusive source builder returned"
    assert not list((ROOT / ".github/workflows").glob("m19-s3a3-*.yml")), "exclusive CI returned"
    if digest == QUALIFIED_SHA:
        assert len(data) == 180636
        assert data == check_output(["git", "show", f"{QUALIFIED_REF}:dist/AMOSPro_AGA.Lib"], cwd=ROOT)
        asc = (ROOT / "tests/current/SPRITE_PUBLIC.asc").read_bytes()
        assert sha256(asc).hexdigest() == QUALIFIED_ASC_SHA
        assert asc == check_output(["git", "show", f"{QUALIFIED_REF}:tests/current/SPRITE_PUBLIC.asc"], cwd=ROOT)
        public = [row for row in audit["tokens"] if row["signature"]]
        assert len(public) == 119 and len({row["name"] for row in public}) == 118
        print("M19 CLASSIC-ONLY historical alpha.14 exact Git bytes and API PASS")
    else:
        print("M19 CLASSIC-ONLY source/API guard PASS; active SHA256", digest)


if __name__ == "__main__":
    main()
