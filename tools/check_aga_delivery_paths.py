#!/usr/bin/env python3
"""Block accidental alternative AGA Libs, ZIP deliveries and misplaced ASC tests.

Run on the Git diff, so existing archives are preserved without retroactive edits.
A CI failure is a guardrail, not a substitute for protected-branch rules.
"""
from __future__ import annotations

import argparse
from pathlib import Path
import re
import subprocess
import sys
import unittest


ARCHIVES = ('dist/experimental/', 'tests/passed/', 'tests/historical/', 'tests/fixtures/')
CANONICAL_LIB = 'dist/AMOSPro_AGA.Lib'
PROTECTED_LIB = 'dist/AMOSPro_AGA_LAST_GOOD.Lib'
# Only exact, author-approved promotions are exempt (R84->P0, P0->P1e, P1e->P2d, P2d->L2b).
PROMOTION_R84_BLOB = '9c6c52a1d857c89089b2540b438b76efbf80c77b'
PROMOTION_P0_BLOB = '6e23a1dc783145adb41f1a9b02fc6fc8f3b80ff2'
PROMOTION_P1E_BLOB = '5bb0c476c2b286495a1d0cf7d4415dbbc4eec369'  # P1e native A PASS, Runtime B PASS x2; C/D untested
PROMOTION_P2D_BLOB = '8a849b89aae57c2cda0b4db8771034a0978d3e78'  # P2d 136020 bytes, B/C integrated PASS, exact existing active Lib
PROMOTION_P2DL2B_BLOB = '2809b4b409eea9e234df1b96bf2b08bd393d8c85'  # Exact L2b, explicit author promotion 24/11/2026
PROMOTION_ALPHA28_BLOB = '99d6dd029f828e66bc14088e746a89d5f2405015'  # Exact author-approved alpha28 internal baseline, 15/12/2026
PROMOTION_ALPHA27_BLOB = '5260bb38bc85bfdb89969fc65dbfa73d83fdb934'  # Exact alpha27, author-approved internal baseline 14/12/2026; Runtime End caveat
SPRITE_PROBE_DESIGN = 'tests/design/sprites_aga/SPRITE_PROBE.asc'  # one approved S0b work source
PROTOTYPE_ROOT = 'tests/proto/'  # never packaged with the library
LEGACY_PROTOTYPES_IN_EXAMPLES = ('examples/sprite_s0_viewport/',
                                 'examples/agsp_bank/', 'examples/agtm_prototype/')
PROTOTYPE_FOLDER_IN_EXAMPLES = re.compile(r'^examples/[^/]*(?:proto(?:type)?|probe)[^/]*/', re.I)
PUBLIC_VERSION = re.compile(r'(?:^|[/_-])(?:M\d+|R\d+)(?=[_/.]|$)', re.I)


def path_errors(path: str, *, deleted: bool = False, approved_promotion: bool = False) -> list[str]:
    """Check destinations and protect histories, including removals.

    Public version-free examples/*.asc are not the single active test. Removal
    of misplaced non-protected ASC files is allowed to clean up accidental
    deliveries; protected historical archives remain immutable.
    """
    path = path.replace('\\', '/')
    errors = []
    if (path == PROTECTED_LIB and not approved_promotion) or path.startswith(ARCHIVES):
        errors.append('protected historical asset: explicit separate authorization required')
    if (path.startswith('dist/') and path.lower().endswith('.lib') and
            path != CANONICAL_LIB and not (path == PROTECTED_LIB and approved_promotion)):
        if not errors:
            errors.append('AGA Lib may only be delivered as dist/AMOSPro_AGA.Lib')
    if path.startswith('dist/') and path.lower().endswith('.zip'):
        if not errors:
            errors.append('ZIP is not an AGA Lib delivery destination')
    # examples/ is the public Lib distribution, NEVER an experimental test folder.
    if (not deleted and path.startswith('examples/') and
            (path.startswith(LEGACY_PROTOTYPES_IN_EXAMPLES) or
             PROTOTYPE_FOLDER_IN_EXAMPLES.match(path))):
        errors.append('non-shipping prototype: use tests/proto/ instead of examples/')
    # Only the active ASC is in tests/current; non-active prototypes may use
    # tests/proto. Historical passed/fixtures archives remain protected.
    # Reject other new AMOS tests outside these authorized locations.
    # Allow CLEANUP of accidental, unprotected misplaced ASC files.
    # Protected historical paths remain rejected above, even on deletion.
    if (not deleted and path.lower().endswith('.asc')
            and not path.startswith(('tests/current/', PROTOTYPE_ROOT))):
        if path == SPRITE_PROBE_DESIGN:
            pass  # explicitly scoped, one reusable S0b ASC, never a general tests/design exception
        elif path.startswith('examples/'):
            if PUBLIC_VERSION.search(path[len('examples/'):]):
                errors.append('public AMOS example ASC needs a version-free filename')
        elif not errors:
            errors.append('active AMOS test must live in tests/current/')
    return errors


def workflow_errors(path: str, content: str) -> list[str]:
    if not path.startswith('.github/workflows/') or not path.endswith(('.yml', '.yaml')):
        return []
    # A workflow that touches the AGA release slot must never push itself.
    release_related = any(x in content for x in ('AMOSPro_AGA', 'dist/', 'dist\/'))
    errors = []
    if release_related and (re.search(r'\bgit\s+push\b', content) or
                            re.search(r'(?m)^\s*contents:\s*write\s*$', content)):
        errors.append('AGA release workflow must be read-only (no git push / contents: write)')
    # A Gate A may verify exact binaries in RAM, but must not distribute a
    # second installable Lib/ZIP via GitHub Actions artifacts.
    for step in re.split(r'(?m)^[ \t]*-[ \t]*name:[ \t]*', content)[1:]:
        if (re.search(r'(?m)^[ \t]*uses:[ \t]*actions/upload-artifact@', step)
                and re.search(r'(?i)\.(?:lib|zip)\b', step)):
            errors.append('AGA library/ZIP artifacts forbidden; use canonical dist/AMOSPro_AGA.Lib')
    return errors


def changed_files(base: str, head: str) -> list[str]:
    proc = subprocess.run(['git', 'diff', '--name-only', '--no-renames', base, head],
                          text=True, capture_output=True, check=False)
    if proc.returncode:
        raise RuntimeError('cannot compare Git commits: ' + proc.stderr.strip())
    return sorted(set(proc.stdout.splitlines()))


def exact_p0_promotion(base: str, head: str) -> bool:
    """Fail closed: only exact R84 -> P0 blobs with unchanged active P0."""
    pins=(
        (f'{base}:{PROTECTED_LIB}',PROMOTION_R84_BLOB),
        (f'{base}:{CANONICAL_LIB}',PROMOTION_P0_BLOB),
        (f'{head}:{PROTECTED_LIB}',PROMOTION_P0_BLOB),
        (f'{head}:{CANONICAL_LIB}',PROMOTION_P0_BLOB),
    )
    for obj,expected in pins:
        proc=subprocess.run(['git','rev-parse','--verify',obj],
                            capture_output=True,text=True,check=False)
        if proc.returncode or proc.stdout.strip()!=expected:
            return False
    return True


def exact_p1e_promotion(base: str, head: str) -> bool:
    """Fail closed: approve only exact P0 LAST_GOOD -> P1e active and protected."""
    pins=(
        (f'{base}:{PROTECTED_LIB}',PROMOTION_P0_BLOB),
        (f'{base}:{CANONICAL_LIB}',PROMOTION_P1E_BLOB),
        (f'{head}:{PROTECTED_LIB}',PROMOTION_P1E_BLOB),
        (f'{head}:{CANONICAL_LIB}',PROMOTION_P1E_BLOB),
    )
    for obj,expected in pins:
        proc=subprocess.run(['git','rev-parse','--verify',obj],
                            capture_output=True,text=True,check=False)
        if proc.returncode or proc.stdout.strip()!=expected:
            return False
    return True


def exact_p2d_promotion(base: str, head: str) -> bool:
    """Only P1e LAST_GOOD -> byte-identical active P2d with author approval.

    This does not authorize other candidates, rebuilding, or future promotions.
    """
    pins = (
        (f'{base}:{PROTECTED_LIB}', PROMOTION_P1E_BLOB),
        (f'{base}:{CANONICAL_LIB}', PROMOTION_P2D_BLOB),
        (f'{head}:{PROTECTED_LIB}', PROMOTION_P2D_BLOB),
        (f'{head}:{CANONICAL_LIB}', PROMOTION_P2D_BLOB),
    )
    for obj, expected in pins:
        proc = subprocess.run(['git', 'rev-parse', '--verify', obj],
                              capture_output=True, text=True, check=False)
        if proc.returncode or proc.stdout.strip() != expected:
            return False
    return True


def exact_p2dl2b_promotion(base: str, head: str) -> bool:
    """Only exact P2d LAST_GOOD -> unchanged active L2b, authorized 24/11/2026."""
    pins = (
        (f'{base}:{PROTECTED_LIB}', PROMOTION_P2D_BLOB),
        (f'{base}:{CANONICAL_LIB}', PROMOTION_P2DL2B_BLOB),
        (f'{head}:{PROTECTED_LIB}', PROMOTION_P2DL2B_BLOB),
        (f'{head}:{CANONICAL_LIB}', PROMOTION_P2DL2B_BLOB),
    )
    for obj, expected in pins:
        proc = subprocess.run(['git', 'rev-parse', '--verify', obj],
                              capture_output=True, text=True, check=False)
        if proc.returncode or proc.stdout.strip() != expected:
            return False
    return True


def exact_alpha27_promotion(base: str, head: str) -> bool:
    """Only L2b LAST_GOOD -> unchanged active alpha27; explicit approval.

    Runtime End exception accepted by author on 14/12/2026.
    No generic bypass, no other binary or future promotion authorized.
    """
    pins = (
        (f'{base}:{PROTECTED_LIB}', PROMOTION_P2DL2B_BLOB),
        (f'{base}:{CANONICAL_LIB}', PROMOTION_ALPHA27_BLOB),
        (f'{head}:{PROTECTED_LIB}', PROMOTION_ALPHA27_BLOB),
        (f'{head}:{CANONICAL_LIB}', PROMOTION_ALPHA27_BLOB),
    )
    for obj, expected in pins:
        proc = subprocess.run(['git', 'rev-parse', '--verify', obj],
                              capture_output=True, text=True, check=False)
        if proc.returncode or proc.stdout.strip() != expected:
            return False
    return True


def exact_alpha28_promotion(base: str, head: str) -> bool:
    """Exact alpha27 LAST_GOOD -> unchanged alpha28, explicit author approval.

    Author accepted promotion on 15/12/2026 after V2 B/C functional PASS.
    No other binary, future promotion or protected history is authorized.
    """
    pins = (
        (f'{base}:{PROTECTED_LIB}', PROMOTION_ALPHA27_BLOB),
        (f'{base}:{CANONICAL_LIB}', PROMOTION_ALPHA28_BLOB),
        (f'{head}:{PROTECTED_LIB}', PROMOTION_ALPHA28_BLOB),
        (f'{head}:{CANONICAL_LIB}', PROMOTION_ALPHA28_BLOB),
    )
    for obj, expected in pins:
        proc = subprocess.run(['git', 'rev-parse', '--verify', obj],
                              capture_output=True, text=True, check=False)
        if proc.returncode or proc.stdout.strip() != expected:
            return False
    return True


def exact_mixed_g2_campaign_move(base: str, head: str) -> bool:
    """Author-approved byte-identical archive/add and active campaign move."""
    moves=(
        ('tests/current/MIXED_DEPTH_ALPHA34.asc','tests/passed/MIXED_DEPTH_ALPHA34.asc',
         '889d895df8ae4c1da392f6e9d3ec702e123cc1d9'),
        ('tests/proto/m21_g2/M21_G2_PALETTE.asc','tests/current/M21_G2_PALETTE.asc',
         'b11eb580eeb988deb94fff120f701d4c5cecde40'),
    )
    def blob(ref,path):
        r=subprocess.run(['git','rev-parse','--verify',f'{ref}:{path}'],
                         capture_output=True,text=True,check=False)
        return r.stdout.strip() if r.returncode==0 else None
    return all(blob(base,src)==sha and blob(base,dst) is None
               and blob(head,src) is None and blob(head,dst)==sha
               for src,dst,sha in moves)


def exact_g2_g3_campaign_move(base,head):
    """Only the author-approved exact G2 archive and G3A2 activation."""
    def blob(ref,path):
        r=subprocess.run(['git','rev-parse','--verify',f'{ref}:{path}'],
                         capture_output=True,text=True,check=False)
        return r.stdout.strip() if r.returncode==0 else None
    src='tests/current/M21_G2_PALETTE.asc'
    dst='tests/passed/M21_G2_PALETTE.asc'
    new='tests/current/M21_G3A_AGAPIC.asc'
    oldsha='b11eb580eeb988deb94fff120f701d4c5cecde40'
    return (blob(base,src)==oldsha and blob(base,dst) is None
            and blob(head,src) is None and blob(head,dst)==oldsha
            and blob(base,new) is None and blob(head,new)=='ad63e29656accf4de96ee823b7b47d82f48eed0f'
            and blob(base,CANONICAL_LIB)=='3dc5a4e7da49be94952f774c37f6def732ca2e51'
            and blob(head,CANONICAL_LIB)=='eb9b41529f0bc4fdbc66c43c28853a5a425a16c0'
            and blob(base,PROTECTED_LIB)==blob(head,PROTECTED_LIB)==PROMOTION_ALPHA28_BLOB)


def exact_g3c1_g3c2_campaign_move(base,head):
    """Author-approved exact G3C1 archive and G3C2 activation."""
    def blob(ref,path):
        r=subprocess.run(['git','rev-parse','--verify',f'{ref}:{path}'],
                         capture_output=True,text=True,check=False)
        return r.stdout.strip() if r.returncode==0 else None
    src='tests/current/M21_G3C1_CBLOCK.asc'
    dst='tests/passed/M21_G3C1_CBLOCK.asc'
    new='tests/current/M21_G3C2_CACHE.asc'
    oldsha='654ba2221f1c5d27ae9fa6ba4c2ca495ffa11036'
    return (blob(base,src)==oldsha and blob(base,dst) is None
            and blob(head,src) is None and blob(head,dst)==oldsha
            and blob(base,new) is None and blob(head,new)=='0dad1660103aec143d82294fa89ba05bffc70e7a'
            and blob(base,CANONICAL_LIB)=='889854420a51a8c26ed95d3ad56297479b5c3724'
            and blob(head,CANONICAL_LIB)=='b42c833862e6adbd444e7f81e11cea6b2096a971'
            and blob(base,PROTECTED_LIB)==blob(head,PROTECTED_LIB)==PROMOTION_ALPHA28_BLOB)


def exact_g3c2_g3d_campaign_move(base,head):
    """Author-approved exact G3C2 archive and G3D activation."""
    def blob(ref,path):
        r=subprocess.run(['git','rev-parse','--verify',f'{ref}:{path}'],
                         capture_output=True,text=True,check=False)
        return r.stdout.strip() if r.returncode==0 else None
    src='tests/current/M21_G3C2_CACHE.asc'
    dst='tests/passed/M21_G3C2_CACHE.asc'
    new='tests/current/M21_G3D_BATCH.asc'
    oldsha='e0248e58ee537ddda079f22e2ce711fff5db6ca9'
    return (blob(base,src)==oldsha and blob(base,dst) is None
            and blob(head,src) is None and blob(head,dst)==oldsha
            and blob(base,new) is None and blob(head,new)=='0e6e2b4b8509c7d0232998aee1986238b1b94d79'
            and blob(base,CANONICAL_LIB)=='b42c833862e6adbd444e7f81e11cea6b2096a971'
            and blob(head,CANONICAL_LIB)=='05bf233aea06947b177ad9c6827fa2ed609412e7'
            and blob(base,PROTECTED_LIB)==blob(head,PROTECTED_LIB)==PROMOTION_ALPHA28_BLOB)


def exact_g3d_g4a_campaign_move(base,head):
    """Author-approved exact G3D archive and G4A activation."""
    def blob(ref,path):
        r=subprocess.run(['git','rev-parse','--verify',f'{ref}:{path}'],
                         capture_output=True,text=True,check=False)
        return r.stdout.strip() if r.returncode==0 else None
    src='tests/current/M21_G3D_BATCH.asc'
    dst='tests/passed/M21_G3D_BATCH.asc'
    new='tests/current/M21_G4A_TEXT.asc'
    oldsha='0e6e2b4b8509c7d0232998aee1986238b1b94d79'
    return (blob(base,src)==oldsha and blob(base,dst) is None
            and blob(head,src) is None and blob(head,dst)==oldsha
            and blob(base,new) is None and blob(head,new)=='8e6d3cbfb230dc3abe1f378db6f6c078fe19493f'
            and blob(base,CANONICAL_LIB)=='05bf233aea06947b177ad9c6827fa2ed609412e7'
            and blob(head,CANONICAL_LIB)=='ff58f1e141f91d3a53600ef0785546372a37c21b'
            and blob(base,PROTECTED_LIB)==blob(head,PROTECTED_LIB)==PROMOTION_ALPHA28_BLOB)


def exact_g4a_g4b1_campaign_move(base,head):
    """Author-approved exact G4A archive and G4B1 activation."""
    def blob(ref,path):
        r=subprocess.run(['git','rev-parse','--verify',f'{ref}:{path}'],
                         capture_output=True,text=True,check=False)
        return r.stdout.strip() if r.returncode==0 else None
    src='tests/current/M21_G4A_TEXT.asc'
    dst='tests/passed/M21_G4A_TEXT.asc'
    new='tests/current/M21_G4B1_FONT.asc'
    oldsha='8e6d3cbfb230dc3abe1f378db6f6c078fe19493f'
    return (blob(base,src)==oldsha and blob(base,dst) is None
            and blob(head,src) is None and blob(head,dst)==oldsha
            and blob(base,new) is None and blob(head,new)=='0cca671c9bca0c2395b1b82a15990e1acd770a77'
            and blob(base,CANONICAL_LIB)=='ff58f1e141f91d3a53600ef0785546372a37c21b'
            and blob(head,CANONICAL_LIB)=='5b051c55fa99f1b6d2e8a8b440c6d3dfaef35854'
            and blob(base,PROTECTED_LIB)==blob(head,PROTECTED_LIB)==PROMOTION_ALPHA28_BLOB)


def exact_g4b1_g4b2_campaign_move(base,head):
    """Author-approved exact G4B1 archive and G4B2 activation."""
    def blob(ref,path):
        r=subprocess.run(['git','rev-parse','--verify',f'{ref}:{path}'],
                         capture_output=True,text=True,check=False)
        return r.stdout.strip() if r.returncode==0 else None
    src='tests/current/M21_G4B1_FONT.asc'
    dst='tests/passed/M21_G4B1_FONT.asc'
    new='tests/current/M21_G4B2_BANKFONT.asc'
    oldsha='0cca671c9bca0c2395b1b82a15990e1acd770a77'
    return (blob(base,src)==oldsha and blob(base,dst) is None
            and blob(head,src) is None and blob(head,dst)==oldsha
            and blob(base,new) is None and blob(head,new)=='8c793f39bcf0104355a6aded90d45e747b5e69d7'
            and blob(base,CANONICAL_LIB)=='5b051c55fa99f1b6d2e8a8b440c6d3dfaef35854'
            and blob(head,CANONICAL_LIB)=='0aac376c473920db24ff4eb28eb11998e8f8068e'
            and blob(base,PROTECTED_LIB)==blob(head,PROTECTED_LIB)==PROMOTION_ALPHA28_BLOB)


def exact_g4b2_g5a1_campaign_move(base,head):
    """Author-approved exact G4B2 archive and G5A1 activation."""
    def blob(ref,path):
        r=subprocess.run(['git','rev-parse','--verify',f'{ref}:{path}'],
                         capture_output=True,text=True,check=False)
        return r.stdout.strip() if r.returncode==0 else None
    src='tests/current/M21_G4B2_BANKFONT.asc'
    dst='tests/passed/M21_G4B2_BANKFONT.asc'
    new='tests/current/M21_G5A1_BOB_MASK.asc'
    oldsha='8c793f39bcf0104355a6aded90d45e747b5e69d7'
    return (blob(base,src)==oldsha and blob(base,dst) is None
            and blob(head,src) is None and blob(head,dst)==oldsha
            and blob(base,new) is None and blob(head,new)=='3bdd62ddef2ee0a1977fa6ffcdd2d752a19e8fbc'
            and blob(base,CANONICAL_LIB)=='0aac376c473920db24ff4eb28eb11998e8f8068e'
            and blob(head,CANONICAL_LIB)=='9b28a3d20298f9794f802c142ab4f9e7253a7406'
            and blob(base,PROTECTED_LIB)==blob(head,PROTECTED_LIB)==PROMOTION_ALPHA28_BLOB)


def exact_g5a1_g5a2_campaign_move(base,head):
    """Author-approved exact G5A1 archive and G5A2 activation."""
    def blob(ref,path):
        r=subprocess.run(['git','rev-parse','--verify',f'{ref}:{path}'],
                         capture_output=True,text=True,check=False)
        return r.stdout.strip() if r.returncode==0 else None
    src='tests/current/M21_G5A1_BOB_MASK.asc'
    dst='tests/passed/M21_G5A1_BOB_MASK.asc'
    new='tests/current/M21_G5A2_BOB_BANK_FREE.asc'
    oldsha='3bdd62ddef2ee0a1977fa6ffcdd2d752a19e8fbc'
    return (blob(base,src)==oldsha and blob(base,dst) is None
            and blob(head,src) is None and blob(head,dst)==oldsha
            and blob(base,new) is None and blob(head,new)=='40af027e5d252915260bdcdfb11299974ae15eb9'
            and blob(base,CANONICAL_LIB)=='9b28a3d20298f9794f802c142ab4f9e7253a7406'
            and blob(head,CANONICAL_LIB)=='04cf9322fff38fc6826216bebe23eb3e574b7d1d'
            and blob(base,PROTECTED_LIB)==blob(head,PROTECTED_LIB)==PROMOTION_ALPHA28_BLOB)


def exact_g5a2_g5b1_campaign_move(base,head):
    """Author-approved exact G5A2 archive and G5B1 activation."""
    def blob(ref,path):
        r=subprocess.run(['git','rev-parse','--verify',f'{ref}:{path}'],
                         capture_output=True,text=True,check=False)
        return r.stdout.strip() if r.returncode==0 else None
    src='tests/current/M21_G5A2_BOB_BANK_FREE.asc'
    dst='tests/passed/M21_G5A2_BOB_BANK_FREE.asc'
    new='tests/current/M21_G5B1_OBJECTS.asc'
    oldsha='f4f0150b1ad538f57f3d9d2917f74d1c00928abf'
    return (blob(base,src)==oldsha and blob(base,dst) is None
            and blob(head,src) is None and blob(head,dst)==oldsha
            and blob(base,new) is None and blob(head,new)=='b070e28df69cf98677291590a018b2deb44428e6'
            and blob(base,CANONICAL_LIB)=='04cf9322fff38fc6826216bebe23eb3e574b7d1d'
            and blob(head,CANONICAL_LIB)=='094d27addd6a1bd541ded633e6718328ca5338f8'
            and blob(base,PROTECTED_LIB)==blob(head,PROTECTED_LIB)==PROMOTION_ALPHA28_BLOB)


def exact_g5b1_g5b2_campaign_move(base,head):
    """Author-approved exact G5B1 archive and G5B2 activation."""
    def blob(ref,path):
        r=subprocess.run(['git','rev-parse','--verify',f'{ref}:{path}'],
                         capture_output=True,text=True,check=False)
        return r.stdout.strip() if r.returncode==0 else None
    src='tests/current/M21_G5B1_OBJECTS.asc'
    dst='tests/passed/M21_G5B1_OBJECTS.asc'
    new='tests/current/M21_G5B2_RENDER.asc'
    oldsha='b070e28df69cf98677291590a018b2deb44428e6'
    return (blob(base,src)==oldsha and blob(base,dst) is None
            and blob(head,src) is None and blob(head,dst)==oldsha
            and blob(base,new) is None and blob(head,new)=='b0536c3395cfbed06a33eb4803dead97fadc3e0b'
            and blob(base,CANONICAL_LIB)=='094d27addd6a1bd541ded633e6718328ca5338f8'
            and blob(head,CANONICAL_LIB)=='7bfe8506be81fcf2fa38cd15247caea3f5008315'
            and blob(base,PROTECTED_LIB)==blob(head,PROTECTED_LIB)==PROMOTION_ALPHA28_BLOB)


def exact_g5b2_g5b3a_campaign_move(base,head):
    """Author-approved exact G5B2 archive and G5B3a activation."""
    def blob(ref,path):
        r=subprocess.run(['git','rev-parse','--verify',f'{ref}:{path}'],
                         capture_output=True,text=True,check=False)
        return r.stdout.strip() if r.returncode==0 else None
    src='tests/current/M21_G5B2_RENDER.asc'
    dst='tests/passed/M21_G5B2_RENDER.asc'
    new='tests/current/M21_G5B3A_ORDER_CLIP.asc'
    oldsha='b0536c3395cfbed06a33eb4803dead97fadc3e0b'
    return (blob(base,src)==oldsha and blob(base,dst) is None
            and blob(head,src) is None and blob(head,dst)==oldsha
            and blob(base,new) is None and blob(head,new)=='191ab249765fe917dcfa4e64870a4160b2a7dc6f'
            and blob(base,CANONICAL_LIB)=='7bfe8506be81fcf2fa38cd15247caea3f5008315'
            and blob(head,CANONICAL_LIB)=='3397ccfb4fecce149325d00b0b59d729726a304e'
            and blob(base,PROTECTED_LIB)==blob(head,PROTECTED_LIB)==PROMOTION_ALPHA28_BLOB)


def exact_g5b3a_g5b3b1_campaign_move(base,head):
    """Author-approved exact G5B3a archive and G5B3b1 activation."""
    def blob(ref,path):
        r=subprocess.run(['git','rev-parse','--verify',f'{ref}:{path}'],
                         capture_output=True,text=True,check=False)
        return r.stdout.strip() if r.returncode==0 else None
    src='tests/current/M21_G5B3A_ORDER_CLIP.asc'
    dst='tests/passed/M21_G5B3A_ORDER_CLIP.asc'
    new='tests/current/M21_G5B3B1_PLANES.asc'
    oldsha='191ab249765fe917dcfa4e64870a4160b2a7dc6f'
    return (blob(base,src)==oldsha and blob(base,dst) is None
            and blob(head,src) is None and blob(head,dst)==oldsha
            and blob(base,new) is None and blob(head,new)=='3e9d85dc032cc67970583953aa3b1b957b946334'
            and blob(base,CANONICAL_LIB)=='3397ccfb4fecce149325d00b0b59d729726a304e'
            and blob(head,CANONICAL_LIB)=='d1de3fb8f7fdbb7eb8d0729e6ce3a36a08a72f22'
            and blob(base,PROTECTED_LIB)==blob(head,PROTECTED_LIB)==PROMOTION_ALPHA28_BLOB)


def exact_g5b3b1_g5b3b2_campaign_move(base,head):
    """Author-approved exact G5B3b1 archive and G5B3b2 activation."""
    def blob(ref,path):
        r=subprocess.run(['git','rev-parse','--verify',f'{ref}:{path}'],
                         capture_output=True,text=True,check=False)
        return r.stdout.strip() if r.returncode==0 else None
    src='tests/current/M21_G5B3B1_PLANES.asc'
    dst='tests/passed/M21_G5B3B1_PLANES.asc'
    new='tests/current/M21_G5B3B2_FLIP.asc'
    oldsha='3e9d85dc032cc67970583953aa3b1b957b946334'
    return (blob(base,src)==oldsha and blob(base,dst) is None
            and blob(head,src) is None and blob(head,dst)==oldsha
            and blob(base,new) is None and blob(head,new)=='ab9327a583233cfaf65134f90895b060ffa861e9'
            and blob(base,CANONICAL_LIB)=='d1de3fb8f7fdbb7eb8d0729e6ce3a36a08a72f22'
            and blob(head,CANONICAL_LIB)=='ecdee9f8d3ed1116e9ef949cd1d0484c4a6bbd7f'
            and blob(base,PROTECTED_LIB)==blob(head,PROTECTED_LIB)==PROMOTION_ALPHA28_BLOB)


def exact_g5b3b2_g5b3c1_campaign_move(base,head):
    """Author-approved exact G5B3b2 archive and G5B3c1 activation."""
    def blob(ref,path):
        r=subprocess.run(['git','rev-parse','--verify',f'{ref}:{path}'],
                         capture_output=True,text=True,check=False)
        return r.stdout.strip() if r.returncode==0 else None
    src='tests/current/M21_G5B3B2_FLIP.asc'
    dst='tests/passed/M21_G5B3B2_FLIP.asc'
    new='tests/current/M21_G5B3C1_COLLISION.asc'
    oldsha='ab9327a583233cfaf65134f90895b060ffa861e9'
    return (blob(base,src)==oldsha and blob(base,dst) is None
            and blob(head,src) is None and blob(head,dst)==oldsha
            and blob(base,new) is None and blob(head,new)=='fc879637a76eca9f664653f8ce86603833d78d6b'
            and blob(base,CANONICAL_LIB)=='ecdee9f8d3ed1116e9ef949cd1d0484c4a6bbd7f'
            and blob(head,CANONICAL_LIB)=='40951ec0c718401734cfd3ff47c7635dc49a0033'
            and blob(base,PROTECTED_LIB)==blob(head,PROTECTED_LIB)==PROMOTION_ALPHA28_BLOB)


def exact_g5b3c1_g5b3c2_campaign_move(base,head):
    """Author-approved exact G5B3c1 archive and G5B3c2 activation."""
    def blob(ref,path):
        r=subprocess.run(['git','rev-parse','--verify',f'{ref}:{path}'],
                         capture_output=True,text=True,check=False)
        return r.stdout.strip() if r.returncode==0 else None
    src='tests/current/M21_G5B3C1_COLLISION.asc'
    dst='tests/passed/M21_G5B3C1_COLLISION.asc'
    new='tests/current/M21_G5B3C2_AUTO_UPDATE.asc'
    oldsha='fc879637a76eca9f664653f8ce86603833d78d6b'
    return (blob(base,src)==oldsha and blob(base,dst) is None
            and blob(head,src) is None and blob(head,dst)==oldsha
            and blob(base,new) is None and blob(head,new)=='bb896b6cff6884b42a81f01fc4cbd8925f9f7e85'
            and blob(base,CANONICAL_LIB)=='40951ec0c718401734cfd3ff47c7635dc49a0033'
            and blob(head,CANONICAL_LIB)=='c802c470c79d9ee226c0545357d4e8d641953388'
            and blob(base,PROTECTED_LIB)==blob(head,PROTECTED_LIB)==PROMOTION_ALPHA28_BLOB)


def exact_g5b3c2_g5b4_campaign_move(base,head):
    """Author-approved exact G5B3c2 archive and G5B4 activation."""
    def blob(ref,path):
        r=subprocess.run(['git','rev-parse','--verify',f'{ref}:{path}'],
                         capture_output=True,text=True,check=False)
        return r.stdout.strip() if r.returncode==0 else None
    src='tests/current/M21_G5B3C2_AUTO_UPDATE.asc'
    dst='tests/passed/M21_G5B3C2_AUTO_UPDATE.asc'
    new='tests/current/M21_G5B4_BANK_EDIT.asc'
    oldsha='bb896b6cff6884b42a81f01fc4cbd8925f9f7e85'
    return (blob(base,src)==oldsha and blob(base,dst) is None
            and blob(head,src) is None and blob(head,dst)==oldsha
            and blob(base,new) is None and blob(head,new)=='ba516e05d176cfe46de1466c8bbd55a41bcd4135'
            and blob(base,CANONICAL_LIB)=='c802c470c79d9ee226c0545357d4e8d641953388'
            and blob(head,CANONICAL_LIB)=='59cf17b4d85850df9ad40aee58565c9b4183d250'
            and blob(base,PROTECTED_LIB)==blob(head,PROTECTED_LIB)==PROMOTION_ALPHA28_BLOB)


def exact_g5b4_g5c1a_campaign_move(base,head):
    """Author-approved exact G5B4 archive and G5C1A activation."""
    def blob(ref,path):
        r=subprocess.run(['git','rev-parse','--verify',f'{ref}:{path}'],
                         capture_output=True,text=True,check=False)
        return r.stdout.strip() if r.returncode==0 else None
    src='tests/current/M21_G5B4_BANK_EDIT.asc'
    dst='tests/passed/M21_G5B4_BANK_EDIT.asc'
    new='tests/current/M21_G5C1A_AGSP_BANK.asc'
    oldsha='ba516e05d176cfe46de1466c8bbd55a41bcd4135'
    return (blob(base,src)==oldsha and blob(base,dst) is None
            and blob(head,src) is None and blob(head,dst)==oldsha
            and blob(base,new) is None and blob(head,new)=='e0efe21db6dfb8cddbe2b7d00a8f1cf03b728fd4'
            and blob(base,CANONICAL_LIB)=='59cf17b4d85850df9ad40aee58565c9b4183d250'
            and blob(head,CANONICAL_LIB)=='67f70eaeb10a5ea41eb4861108d62774d03d4be9'
            and blob(base,PROTECTED_LIB)==blob(head,PROTECTED_LIB)==PROMOTION_ALPHA28_BLOB)


def exact_g5c1a_g5c1b_campaign_move(base,head):
    """Author-approved exact G5C1A archive and G5C1B activation."""
    def blob(ref,path):
        r=subprocess.run(['git','rev-parse','--verify',f'{ref}:{path}'],
                         capture_output=True,text=True,check=False)
        return r.stdout.strip() if r.returncode==0 else None
    src='tests/current/M21_G5C1A_AGSP_BANK.asc'
    dst='tests/passed/M21_G5C1A_AGSP_BANK.asc'
    new='tests/current/M21_G5C1B_CAPTURE.asc'
    oldsha='e0efe21db6dfb8cddbe2b7d00a8f1cf03b728fd4'
    return (blob(base,src)==oldsha and blob(base,dst) is None
            and blob(head,src) is None and blob(head,dst)==oldsha
            and blob(base,new) is None and blob(head,new)=='0da42a601fa283caf9d5c6bb6bf9ccd5b63b0625'
            and blob(base,CANONICAL_LIB)=='67f70eaeb10a5ea41eb4861108d62774d03d4be9'
            and blob(head,CANONICAL_LIB)=='cb63c3281e3fb0e5b6004040f48a93a172c6209d'
            and blob(base,PROTECTED_LIB)==blob(head,PROTECTED_LIB)==PROMOTION_ALPHA28_BLOB)


def run_check(base: str, head: str) -> int:
    issues = []
    paths=changed_files(base, head)
    approved=PROTECTED_LIB in paths and (exact_p0_promotion(base, head) or exact_p1e_promotion(base, head) or exact_p2d_promotion(base, head) or exact_p2dl2b_promotion(base, head) or exact_alpha27_promotion(base, head) or exact_alpha28_promotion(base, head))
    archive_move=exact_mixed_g2_campaign_move(base,head)
    for path in paths:
        if path=='tests/passed/M21_G5C1A_AGSP_BANK.asc' and exact_g5c1a_g5c1b_campaign_move(base,head):
            continue
        if path=='tests/passed/M21_G5B4_BANK_EDIT.asc' and exact_g5b4_g5c1a_campaign_move(base,head):
            continue
        if path=='tests/passed/M21_G5B3C2_AUTO_UPDATE.asc' and exact_g5b3c2_g5b4_campaign_move(base,head):
            continue
        if path=='tests/passed/M21_G5B3C1_COLLISION.asc' and exact_g5b3c1_g5b3c2_campaign_move(base,head):
            continue
        if path=='tests/passed/M21_G5B3B2_FLIP.asc' and exact_g5b3b2_g5b3c1_campaign_move(base,head):
            continue
        if path=='tests/passed/M21_G5B3B1_PLANES.asc' and exact_g5b3b1_g5b3b2_campaign_move(base,head):
            continue
        if path=='tests/passed/M21_G5B3A_ORDER_CLIP.asc' and exact_g5b3a_g5b3b1_campaign_move(base,head):
            continue
        if path=='tests/passed/M21_G5B2_RENDER.asc' and exact_g5b2_g5b3a_campaign_move(base,head):
            continue
        if path=='tests/passed/M21_G5B1_OBJECTS.asc' and exact_g5b1_g5b2_campaign_move(base,head):
            continue
        if path=='tests/passed/M21_G5A2_BOB_BANK_FREE.asc' and exact_g5a2_g5b1_campaign_move(base,head):
            continue
        if path=='tests/passed/M21_G5A1_BOB_MASK.asc' and exact_g5a1_g5a2_campaign_move(base,head):
            continue
        if path=='tests/passed/M21_G4B2_BANKFONT.asc' and exact_g4b2_g5a1_campaign_move(base,head):
            continue
        if path=='tests/passed/M21_G4B1_FONT.asc' and exact_g4b1_g4b2_campaign_move(base,head):
            continue
        if path=='tests/passed/M21_G4A_TEXT.asc' and exact_g4a_g4b1_campaign_move(base,head):
            continue
        if path=='tests/passed/M21_G3D_BATCH.asc' and exact_g3d_g4a_campaign_move(base,head):
            continue
        if path=='tests/passed/M21_G3C2_CACHE.asc' and exact_g3c2_g3d_campaign_move(base,head):
            continue
        if path=='tests/passed/M21_G3C1_CBLOCK.asc' and exact_g3c1_g3c2_campaign_move(base,head):
            continue
        if path=='tests/passed/M21_G2_PALETTE.asc' and exact_g2_g3_campaign_move(base,head):
            continue
        if path=='tests/passed/MIXED_DEPTH_ALPHA34.asc' and archive_move:
            continue
        issues.extend((path, msg) for msg in path_errors(
            path, deleted=not Path(path).exists(),
            approved_promotion=(path==PROTECTED_LIB and approved)))
        if path.startswith('.github/workflows/'):
            p = Path(path)
            if p.is_file():
                issues.extend((path, msg) for msg in workflow_errors(path, p.read_text(encoding='utf-8')))
    # Ensure only a single real test ASC can be active at a time.
    current = sorted(p.name for p in Path('tests/current').glob('*.asc'))
    if len(current) != 1:
        issues.append(('tests/current/', f'exactly one active ASC required; found {current!r}'))
    for path, msg in issues:
        print(f'FAIL delivery policy: {path}: {msg}')
    if issues:
        print(f'FAIL: {len(issues)} AGA delivery violation(s)')
        return 1
    print('PASS delivery policy: canonical dist/ Lib, single tests/current ASC, protected archives; exact approved promotion:', approved)
    return 0


class DeliveryPolicyTests(unittest.TestCase):
    def test_exact_mixed_g2_campaign_move_only(self):
        from unittest.mock import patch
        pins={
            'old:tests/current/MIXED_DEPTH_ALPHA34.asc':'889d895df8ae4c1da392f6e9d3ec702e123cc1d9',
            'new:tests/passed/MIXED_DEPTH_ALPHA34.asc':'889d895df8ae4c1da392f6e9d3ec702e123cc1d9',
            'old:tests/proto/m21_g2/M21_G2_PALETTE.asc':'b11eb580eeb988deb94fff120f701d4c5cecde40',
            'new:tests/current/M21_G2_PALETTE.asc':'b11eb580eeb988deb94fff120f701d4c5cecde40',
        }
        def invoke(cmd, **kwargs):
            result=pins.get(cmd[-1])
            return subprocess.CompletedProcess(cmd,0 if result else 1,(result or '')+'\n','')
        with patch.object(subprocess,'run',side_effect=invoke):
            self.assertTrue(exact_mixed_g2_campaign_move('old','new'))
            pins['new:tests/passed/MIXED_DEPTH_ALPHA34.asc']='0'*40
            self.assertFalse(exact_mixed_g2_campaign_move('old','new'))
            pins['new:tests/passed/MIXED_DEPTH_ALPHA34.asc']=pins['old:tests/current/MIXED_DEPTH_ALPHA34.asc']
            pins['old:tests/passed/MIXED_DEPTH_ALPHA34.asc']=pins['old:tests/current/MIXED_DEPTH_ALPHA34.asc']
            self.assertFalse(exact_mixed_g2_campaign_move('old','new'))
        self.assertTrue(path_errors('tests/passed/MIXED_DEPTH_ALPHA34.asc'))

    def test_canonical_delivery_paths(self):
        for path in ('dist/AMOSPro_AGA.Lib', 'tests/current/NEW.asc',
                     'tools/build_m19.py', 'docs/STATUS.md'):
            self.assertEqual(path_errors(path), [], path)

    def test_reject_experimental_library(self):
        self.assertTrue(path_errors('dist/experimental/M19_NEW.Lib'))

    def test_reject_zip_substitute(self):
        self.assertTrue(path_errors('dist/experimental/M19_WINUAE.zip'))
        self.assertTrue(path_errors('dist/M19_WINUAE.zip'))

    def test_only_pinned_promotion_blobs_exist(self):
        self.assertNotEqual(PROMOTION_R84_BLOB, PROMOTION_P0_BLOB)
        self.assertNotEqual(PROMOTION_P0_BLOB, PROMOTION_P1E_BLOB)
        self.assertEqual(len(PROMOTION_P1E_BLOB), 40)
        self.assertEqual(len(PROMOTION_P2D_BLOB), 40)
        self.assertEqual(len(PROMOTION_P2DL2B_BLOB), 40)
        self.assertNotEqual(PROMOTION_P2D_BLOB, PROMOTION_P2DL2B_BLOB)
        self.assertNotEqual(PROMOTION_P1E_BLOB, PROMOTION_P2D_BLOB)
        self.assertNotEqual(PROMOTION_P0_BLOB, PROMOTION_P2D_BLOB)

    def test_exact_alpha27_promotion_only(self):
        from unittest.mock import patch
        pins = {
            'old:'+PROTECTED_LIB: PROMOTION_P2DL2B_BLOB,
            'old:'+CANONICAL_LIB: PROMOTION_ALPHA27_BLOB,
            'new:'+PROTECTED_LIB: PROMOTION_ALPHA27_BLOB,
            'new:'+CANONICAL_LIB: PROMOTION_ALPHA27_BLOB,
        }
        def invoke(cmd, **kwargs):
            result = pins.get(cmd[-1])
            return subprocess.CompletedProcess(cmd, 0 if result else 1,
                                               (result or '')+'\n', '')
        with patch.object(subprocess, 'run', side_effect=invoke):
            self.assertTrue(exact_alpha27_promotion('old', 'new'))
            for key, original in list(pins.items()):
                pins[key] = '0'*40
                self.assertFalse(exact_alpha27_promotion('old', 'new'), key)
                pins[key] = original
            self.assertFalse(exact_alpha27_promotion('new', 'old'))

    def test_exact_alpha28_promotion_only(self):
        from unittest.mock import patch
        pins = {
            'old:'+PROTECTED_LIB: PROMOTION_ALPHA27_BLOB,
            'old:'+CANONICAL_LIB: PROMOTION_ALPHA28_BLOB,
            'new:'+PROTECTED_LIB: PROMOTION_ALPHA28_BLOB,
            'new:'+CANONICAL_LIB: PROMOTION_ALPHA28_BLOB,
        }
        def invoke(cmd, **kwargs):
            result = pins.get(cmd[-1])
            return subprocess.CompletedProcess(cmd, 0 if result else 1,
                                               (result or '')+'\n', '')
        with patch.object(subprocess, 'run', side_effect=invoke):
            self.assertTrue(exact_alpha28_promotion('old', 'new'))
            for key, original in list(pins.items()):
                pins[key] = '0'*40
                self.assertFalse(exact_alpha28_promotion('old', 'new'), key)
                pins[key] = original
            self.assertFalse(exact_alpha28_promotion('new', 'old'))

    def test_protect_last_good(self):
        self.assertTrue(path_errors(PROTECTED_LIB))
        self.assertEqual(path_errors(PROTECTED_LIB, approved_promotion=True), [])
        self.assertTrue(path_errors('dist/experimental/OLD.Lib', approved_promotion=True))

    def test_protect_histories(self):
        for path in ('tests/passed/OLD.asc', 'tests/fixtures/test.abk',
                     'tests/historical/OLD.asc', 'dist/experimental/OLD.Lib'):
            self.assertTrue(path_errors(path), path)

    def test_allow_only_one_s0b_design_probe(self):
        self.assertEqual(path_errors(SPRITE_PROBE_DESIGN), [])
        self.assertTrue(path_errors('tests/design/sprites_aga/ANOTHER_PROBE.asc'))
        self.assertTrue(path_errors('tests/design/sprites_aga/SPRITE_PROBE_V2.asc'))

    def test_reject_test_in_examples(self):
        self.assertTrue(path_errors('examples/m19/new.asc'))
        self.assertTrue(path_errors('examples/m19_p0a_68020/M19_P0A_MC68020_BANK_GET.asc'))
        self.assertTrue(path_errors('tests/design/new.asc'))

    def test_allow_version_free_public_examples_and_old_name_cleanup(self):
        self.assertEqual(path_errors('examples/aga_bob_bank_get/BANK_GET_MULTI.asc'), [])
        self.assertEqual(path_errors('examples/m19_p0a_68020/M19_P0A_MC68020_BANK_GET.asc',
                                     deleted=True), [])
        self.assertTrue(path_errors('tests/passed/OLD.asc', deleted=True))

    def test_prototypes_not_in_shipped_examples(self):
        for p in ('tests/proto/sprite_s0_viewport/VIEWPORT_PROBE.asc',
                  'tests/proto/agtm_prototype/AGTM_TILE_BENCH.asc',
                  'tests/proto/agtm_prototype/AGTM_BANK_ROUNDTRIP.asc',
                  'tests/proto/agsp_bank/AGSP_BANK_SAVELOAD.asc'):
            self.assertEqual(path_errors(p), [], p)
        for p in ('examples/sprite_s0_viewport/VIEWPORT_PROBE.asc',
                  'examples/agsp_bank/AGSP_BANK_SAVELOAD.asc',
                  'examples/agtm_prototype/AGTM_BANK_ROUNDTRIP.asc',
                  'examples/new_prototype/TEST.asc',
                  'examples/sprite_probe/PROBE.asc'):
            self.assertTrue(path_errors(p), p)
            self.assertEqual(path_errors(p, deleted=True), [], p)

    def test_cleanup_of_misplaced_unprotected_asc(self):
        misplaced = 'tests/sprite_s0/M19_S0_VIEWPORT_PROBE.asc'
        self.assertTrue(path_errors(misplaced))
        self.assertEqual(path_errors(misplaced, deleted=True), [])
        self.assertEqual(path_errors('tests/proto/sprite_s0_viewport/VIEWPORT_PROBE.asc'), [])
        self.assertTrue(path_errors('tests/passed/OLD.asc', deleted=True))
        self.assertTrue(path_errors('tests/historical/OLD.asc', deleted=True))

    def test_reject_renamed_library(self):
        self.assertTrue(path_errors('dist/AMOSPro_AGA_M20.Lib'))

    def test_read_only_workflow_accepted(self):
        self.assertEqual(workflow_errors('.github/workflows/m19-p0a-publish-github.yml',
                                         'permissions:\n  contents: read\n# dist/AMOSPro_AGA.Lib\n'), [])

    def test_self_publishing_workflow_rejected(self):
        raw = 'permissions:\n  contents: write\nrun: git push origin HEAD:main\n# dist/experimental/FILE.Lib'
        self.assertTrue(workflow_errors('.github/workflows/test.yml', raw))

    def test_reject_library_artifact(self):
        raw = ('jobs:\n  a:\n    steps:\n'
               '      - name: Bad binary publication\n'
               '        uses: actions/upload-artifact@v4\n'
               '        with:\n'
               '          path: m19_p0c_uninstalled/AMOSPro_AGA.Lib\n')
        self.assertTrue(workflow_errors('.github/workflows/test.yml', raw))

    def test_reject_zip_artifact(self):
        raw = ('      - name: Bad ZIP\n'
               '        uses: actions/upload-artifact@v4\n'
               '        with:\n'
               '          path: m19_p0c_uninstalled/install.zip\n')
        self.assertTrue(workflow_errors('.github/workflows/test.yml', raw))

    def test_allow_log_artifact(self):
        raw = ('      - name: Gate A logs\n'
               '        uses: actions/upload-artifact@v4\n'
               '        with:\n'
               '          path: results/*.txt\n')
        self.assertEqual(workflow_errors('.github/workflows/test.yml', raw), [])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--base')
    parser.add_argument('--head')
    parser.add_argument('--self-test', action='store_true')
    args = parser.parse_args()
    if args.self_test:
        result = unittest.TextTestRunner(verbosity=2).run(
            unittest.defaultTestLoader.loadTestsFromTestCase(DeliveryPolicyTests))
        sys.exit(0 if result.wasSuccessful() else 1)
    if not args.base or not args.head:
        parser.error('--base and --head required, or --self-test')
    try:
        sys.exit(run_check(args.base, args.head))
    except (OSError, RuntimeError, UnicodeError) as exc:
        print('FAIL delivery policy:', exc)
        sys.exit(2)
