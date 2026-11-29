#!/usr/bin/env python3
"""Verify the two original alpha.5 B/C logs and their exact active pair."""
from hashlib import sha256,sha1
from pathlib import Path
import re
from verify_m19_s2g_playfield_delivery import verify_library,verify_asc

ROOT=Path(__file__).resolve().parents[1]
EVIDENCE=ROOT/'docs/evidence'
LOGS=(
 ('RUNTIME',1,7643,'2b2f3af04a946731855e86a38675ccbfac9c28fe6311f5e4c62e05823507aa46','8075a33e5115aa4018020fac83930c9c1f80765e',1793432,138077680),
 ('COMPILED',-1,7650,'7161d6b2a6ac0b0fd22799f12b3447437277c405ed5dc3d51ca45c006472e054','3b7ec701cf6ce6533d36feca0f1fed579f7fcab4',1757680,137770904),
)
def main():
    verify_library((ROOT/'dist/AMOSPro_AGA.Lib').read_bytes(),(ROOT/'dist/AMOSPro_AGA_LAST_GOOD.Lib').read_bytes())
    verify_asc((ROOT/'tests/current/SPRITE_PUBLIC.asc').read_bytes())
    for mode,state,size,digest,blob,chip,fast in LOGS:
        raw=(EVIDENCE/f'M19_S2GPF_NATIVE_{mode}.TXT').read_bytes()
        assert len(raw)==size and sha256(raw).hexdigest()==digest
        assert sha1(f'blob {len(raw)}'.encode()+b'\0'+raw).hexdigest()==blob
        assert raw.count(b'\r\n')==214 and len(raw.splitlines())==214
        s=raw.decode('ascii')
        assert re.search(rf'^PRG_STATE +{state} RUN_MODE {mode}\r?
        assert s.startswith('SOURCE_TAG M19_PLAYFIELD_NATIVE_V1\r\n')
        lines=s.splitlines()
        assert lines.count('LOAD_ERRTRAP  0 BANK_LENGTH  6816')==1
        assert lines.count('GFX_VERSION  40 REV  24 MODEID $00021000 DISPLAY_BYTES  48')==4
        assert lines.count('COP_WHY  0 FOUND  1 END_SEEN  1')==16
        assert lines.count('HIDDEN_VP  2 OTHER_VISIBLE  0 SCOPE_OK  1')==16
        assert lines.count('BASE PF1  4 PF2  4 VP_PRI $24 BPLCON2 $0224 COP_OK  1')==4
        for value in range(4):
            assert lines.count(f'PLAYFIELD MODE  {value} RC  1')==1
            pri=4+8*(value+1)
            for phase in ('AFTER_NATIVE','AFTER_DB_SWAP','AFTER_SHOW'):
                assert lines.count(f'{phase} PF1  4 PF2  {value+1} VP_PRI ${pri:02X} BPLCON2 ${0x200+pri:04X} COP_OK  1')==1
        for layer in (1,2,3):
            assert lines.count(f'SHOW LAYER  {layer} RC  1')==4
        assert lines[-6:]==[
            'TRIALS  4 APPLIED  4 COP_TRIALS  4 POST_GET  4',
            'OPENED  4 CLOSED  4 SHOWN  12 MOVED  624 OFF  12',
            'DISPLAYS  4 SWAPS  4 BANK_OWN  0 CLOSE_RETURNED  1',
            f'CHIP_BEFORE  {chip} CHIP_AFTER  {chip}',
            f'FAST_BEFORE  {fast} FAST_AFTER  {fast-7280}',
            'RESULT  1 ERR  0 CLEAN_ERR  0 VERDICT VISUAL_CONFIRMATION_REQUIRED',
        ]
        print('S2GPF ORIGINAL EVIDENCE PASS',mode,size,digest)
    print('S2GPF B/C log verification PASS; actual visual confirmation supplied by author.')
if __name__=='__main__':main()
,s,re.M)
        assert s.startswith('SOURCE_TAG M19_PLAYFIELD_NATIVE_V1\r\n')
        lines=s.splitlines()
        assert lines.count('LOAD_ERRTRAP  0 BANK_LENGTH  6816')==1
        assert lines.count('GFX_VERSION  40 REV  24 MODEID $00021000 DISPLAY_BYTES  48')==4
        assert lines.count('COP_WHY  0 FOUND  1 END_SEEN  1')==16
        assert lines.count('HIDDEN_VP  2 OTHER_VISIBLE  0 SCOPE_OK  1')==16
        assert lines.count('BASE PF1  4 PF2  4 VP_PRI $24 BPLCON2 $0224 COP_OK  1')==4
        for value in range(4):
            assert lines.count(f'PLAYFIELD MODE  {value} RC  1')==1
            pri=4+8*(value+1)
            for phase in ('AFTER_NATIVE','AFTER_DB_SWAP','AFTER_SHOW'):
                assert lines.count(f'{phase} PF1  4 PF2  {value+1} VP_PRI ${pri:02X} BPLCON2 ${0x200+pri:04X} COP_OK  1')==1
        for layer in (1,2,3):
            assert lines.count(f'SHOW LAYER  {layer} RC  1')==4
        assert lines[-6:]==[
            'TRIALS  4 APPLIED  4 COP_TRIALS  4 POST_GET  4',
            'OPENED  4 CLOSED  4 SHOWN  12 MOVED  624 OFF  12',
            'DISPLAYS  4 SWAPS  4 BANK_OWN  0 CLOSE_RETURNED  1',
            f'CHIP_BEFORE  {chip} CHIP_AFTER  {chip}',
            f'FAST_BEFORE  {fast} FAST_AFTER  {fast-7280}',
            'RESULT  1 ERR  0 CLEAN_ERR  0 VERDICT VISUAL_CONFIRMATION_REQUIRED',
        ]
        print('S2GPF ORIGINAL EVIDENCE PASS',mode,size,digest)
    print('S2GPF B/C log verification PASS; actual visual confirmation supplied by author.')
if __name__=='__main__':main()
