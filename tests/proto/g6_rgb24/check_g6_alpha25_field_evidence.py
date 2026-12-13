# AGA_NATIVE_MIN_CPU: MC68020
"""Verify normalized G6 alpha.25 real WinUAE Runtime/Compiler evidence.

This does not run WinUAE or AMOS Compiler. The six Runtime D25 LOF fields
are captured observations. The Compiler log does not contain Copper dumps.
"""
from hashlib import sha256
from pathlib import Path
import re

BASE = Path(__file__).resolve().parents[3]  # repository root
EVIDENCE = BASE / 'docs' / 'evidence'
RUNTIME = EVIDENCE / 'M19_G6_ALPHA25_RUNTIME_2026-12-13.TXT'
COMPILED = EVIDENCE / 'M19_G6_ALPHA25_COMPILED_2026-12-13.TXT'
SHA = {
    'RUNTIME': '8a7b8e96e9d61bf7440fca590167ec28d556b599b679206ccf494c9df08be126',
    'COMPILED': '0a7ca4ec5fac47d46955a11f1e1e013ca4af8ddc07e5a5fd5a99bca4b3ecafa3',
}
LIB_SHA = '20ba7330a281884f5022d6f3bd87ae84e88c52578f3153814c858a85eee47e12'
END = 0xfffffffe
WRAP = 0xffd9fffe
BANDS = ((20,0xe72539), (80,0x36d872), (140,0x274beb),
         (200,0xff9a27), (230,0x9835d2), (255,0xfefcea), (256,0x16cade))
FIELD = re.compile(r'^D25 FIELD MODE\s+(\d+) PHASE\s+(\d+)\n'
                   r'D25 LOF CAP\s+(\d+) CEND\s+(\d+)\n'
                   r'((?:D25 LOF\s+\d+\s+-?\d+\n)+)'
                   r'D25 FIELD END\s+(\d+)\n', re.M)
ROW = re.compile(r'^D25 LOF\s+(\d+)\s+(-?\d+)$', re.M)


def require(value, message):
    if not value:
        raise AssertionError(message)


def fields(text):
    blocks = {}
    matches = list(FIELD.finditer(text))
    require(len(matches) == 6 and text.count('D25 FIELD MODE') == 6,
            'missing/extra D25 phase fields')
    for match in matches:
        mode, phase, cap, cend, body, end_phase = match.groups()
        mode, phase, cap, cend, end_phase = map(int,(mode,phase,cap,cend,end_phase))
        rows = [(int(i),int(v)&0xffffffff) for i,v in ROW.findall(body)]
        require(end_phase == phase and (mode,phase) not in blocks,'D25 field duplicate/mismatched phase')
        require([i for i,v in rows] == list(range(cend+1)), 'D25 missing/reordered LOF long')
        require(0 < cend < cap <= 8192 and rows[-1][1] == END, 'invalid CEND/capacity')
        require(all(v != END for i,v in rows[:-1]), 'premature CEND')
        blocks[mode,phase] = (cap,cend,[v for i,v in rows])
    require(set(blocks) == {(m,p) for m in (1,2) for p in (0,1,2)},
            'unexpected mode/phase grid')
    return blocks


def color_group(rgb,bpl3):
    r,g,b = (rgb>>16)&255,(rgb>>8)&255,rgb&255
    high = ((r>>4)<<8) | (g&0xf0) | (b>>4)
    low = ((r&15)<<8) | ((g&15)<<4) | (b&15)
    select = bpl3 & 0x1dff
    return [0x01060000|select, 0x01800000|high,
            0x01060000|(select|0x200), 0x01800000|low,
            0x01060000|bpl3]


def check_runtime(text):
    require('SOURCE_TAG G6_ALPHA25_RGB24_V1\n' in text and
            'PRG_STATE  1 RUN_MODE RUNTIME\n' in text, 'Runtime identity/state')
    grid = fields(text)
    for mode in (1,2):
        width,height=(320,256) if mode==1 else (352,288)
        require(f'MODE  {mode} WIDTH  {width} HEIGHT  {height}\n' in text,
                f'Runtime mode {mode} geometry')
        require(f'MODE PASS  {mode}\n' in text, f'Runtime mode {mode} PASS')
        cap0,cend0,pre = grid[mode,0]
        require((cap0,cend0,len(pre)) == (571,558,559), 'D25 pre-On prefix')
        require((pre[-1],pre[0]) == (END,0x2201fffe), 'D25 expected prefix boundaries')
        bpl3s = [x&0xffff for x in pre[:-1] if x>>16 == 0x0106]
        bpl4s = [x&0xffff for x in pre[:-1] if x>>16 == 0x010c]
        require(bpl3s and bpl3s[-1] == 0x0c40 and bpl4s and bpl4s[-1]==0x0011,
                f'D25 BPLCON3/4 context mode {mode}')
        bands = BANDS[:6 if mode==1 else 7]
        expected = []
        previous = -1
        for y,rgb in bands:
            physical = y+44
            if previous < 256 <= physical:
                expected.append(WRAP)
            expected.append(((physical&255)<<24)|0x0001fffe)
            expected.extend(color_group(rgb, bpl3s[-1]))
            previous = physical
        require(len(expected)==(37 if mode==1 else 43), f'D25 expected group length {mode}')
        suffixes=[]
        for phase in (1,2):
            cap,cend,words=grid[mode,phase]
            require((cap,cend) == ((608,595) if mode==1 else (614,601)),
                    f'D25 mode {mode} phase {phase} cap/cend')
            require(len(words)==cend+1, 'D25 field length')
            require(words[558:-1] == expected,
                    f'RGB24 full BPLCON3/high+low/restoration or WAIT mismatch: mode {mode} phase {phase}')
            require(words[582] == WRAP and words.count(WRAP)==1,
                    f'RGB24 exact physical 255->256 crossing mode {mode} phase {phase}')
            suffixes.append(words[558:-1])
        require(suffixes[0] == suffixes[1], f'RGB24 changed after Swaps mode {mode}')
    check_common(text,'RUNTIME')
    print('G6_ALPHA25_REAL_COPPER_PASS 6 bounded LOF fields, 4 exact wraps, '+
          '24-bit RGB for 6+7 bands across On/Swaps')


def check_common(text,mode):
    state=' 1 RUN_MODE RUNTIME' if mode=='RUNTIME' else '-1 RUN_MODE COMPILED'
    require('SOURCE_TAG G6_ALPHA25_RGB24_V1\n' in text and
            f'PRG_STATE {state}\n' in text, f'{mode} source state')
    require(f'EXPECTED LIB SHA256 {LIB_SHA}\n' in text, f'{mode} expected Lib ID')
    require('CPU 68030 CPU_ATTNFLAGS  32823\n' in text, f'{mode} observed CPU')
    require('MODE PASS  1\n' in text and 'MODE PASS  2\n' in text,
            f'{mode} two mode PASS')
    for m in (1,2):
        width,height=(320,256) if m==1 else (352,288)
        require(f'MODE  {m} WIDTH  {width} HEIGHT  {height}\n' in text,
                f'{mode} expected geometry')
    require('OPENED  2 CLOSED  2 CLOSE_RETURNED  2\n' in text, f'{mode} open/close summary')
    require('SWAPS  6 OFF_REFUSED  2\n' in text, f'{mode} swap/refusal summary')
    require('RESULT  1 ERR  0 CLEAN_ERR  0\n' in text, f'{mode} result/error summary')
    require('VERDICT PASS' in text and text.rstrip().endswith('VERDICT PASS'),
            f'{mode} verdict')
    require(len(re.findall(r'^FRAME\s+[123] SWAP\s+1$',text,re.M))==6,
            f'{mode} six successful Swaps')
    require(len(re.findall(r'^MODE PASS\s+[12]$',text,re.M))==2,
            f'{mode} two successful mode passes')
    # The Compiler log has no direct Copper dump; both modes do log RGB24 API calls.
    for m in (1,2):
        beg=text.index(f'MODE  {m} WIDTH  ')
        end=text.index(f'MODE PASS  {m}',beg)
        segment=text[beg:end]
        pairs = [(int(y),int(v)) for y,v in re.findall(
            r'STAGE\s+\d+ WAIT\s+(\d+)\nRC\s+1\nSTAGE\s+\d+ RGB24 PEN 0 VALUE\s+(\d+)\nRC\s+1',
            segment)]
        require(pairs==list(BANDS[:6 if m==1 else 7]),
                f'{mode} RGB24 call sequence mode {m}: {pairs}')
        require('STAGE  305 _RC=Aga Copper On\nRC  1' in segment,
                f'{mode} Copper On success mode {m}')
        require('OFF WHILE SPRITES ACTIVE  0' in segment,
                f'{mode} expected Off refusal mode {m}')
        require('STAGE  417 Aga Screen Close\n' in segment,
                f'{mode} close mode {m}')
    mem = re.findall(r'^CHIP\s+(\d+) TO\s+(\d+) FAST\s+(\d+) TO\s+(\d+)$',text,re.M)
    require(len(mem)==1,f'{mode} memory line')
    chip0,chip1,fast0,fast1 = map(int,mem[0])
    require(chip0==chip1,f'{mode} Chip nonzero net delta')
    expected_fast=90704 if mode=='RUNTIME' else 5448
    require(fast0-fast1==expected_fast,f'{mode} FAST delta {fast0-fast1}')
    print(f'G6_ALPHA25_{mode}_PASS Chip delta 0, Fast delta -{expected_fast}, two modes and six Swaps')


def check_compiled(text):
    require('PRG_STATE -1 RUN_MODE COMPILED\n' in text,'real Compiler PRG_STATE -1')
    require('D25 FIELD MODE' not in text,'Compiled log unexpectedly has Runtime-only Copper dump')
    check_common(text,'COMPILED')


def tamper_check(runtime,compiled):
    needle='D25 LOF  582 -2490370'
    require(needle in runtime,'missing target for negative Copper test')
    changed=runtime.replace(needle,'D25 LOF  582 -2490371',1)
    try:
        check_runtime(changed)
    except AssertionError:
        pass
    else:
        raise AssertionError('mutated wrap not rejected')
    needle='RGB24 PEN 0 VALUE  1493726'
    require(needle in compiled,'missing Compiler RGB24 test target')
    changed=compiled.replace(needle,'RGB24 PEN 0 VALUE  1493727',1)
    try:
        check_compiled(changed)
    except AssertionError:
        pass
    else:
        raise AssertionError('mutated Compiler RGB24 not rejected')
    print('G6_ALPHA25_NEGATIVE_PASS 2 corrupted traces rejected')


def main():
    runtime=RUNTIME.read_bytes()
    compiled=COMPILED.read_bytes()
    for mode,raw in (('RUNTIME',runtime),('COMPILED',compiled)):
        require(sha256(raw).hexdigest()==SHA[mode], f'{mode} normalized evidence SHA')
        require(raw.endswith(b'\n') and b'\r' not in raw and raw.isascii(),
                f'{mode} evidence must be normalized ASCII/LF')
    a,b=runtime.decode('ascii'),compiled.decode('ascii')
    check_runtime(a)
    check_compiled(b)
    tamper_check(a,b)
    print('G6_ALPHA25_BC_EVIDENCE_PASS: field observations + Runtime/Compiler logs, no new WinUAE run')

if __name__=='__main__':
    main()
