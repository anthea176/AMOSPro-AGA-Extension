# AGA_NATIVE_MIN_CPU: MC68020
"""Build a diagnostic AMOS test in memory. Never installs the test or Lib."""
from hashlib import sha256
from pathlib import Path
from subprocess import check_output
from compiler_relocation import unpack_ap20
from prepare_g6_test_campaign import preflight
import re

PARENT='35d9c82f256bc56da29789c48e64350206ad5aa4'
SHA23='755e4bd57488c0b60c8557743b38245941d120e9475da80460f45c82ef06843e'
SHA24='ef8600ae2475fc6433084aa150355f9613a25960d49d17cd2b65b4ae7a39f460'

REPORT="""_DREPORT:
' Read only the private snapshot, never the released LOF or CopIns.
If Leek(_DA5+456)<>_DST or Leek(_DST)<>_DSC
   Return
End If
_DP=_DPIN : _DN=68 : Gosub _DIAG_SPAN
If _DM=0
   Return
End If
_DWHY=Deek(_DPIN+52) and $FFFF
_DPOS=Deek(_DPIN+54) and $FFFF
_DBUF=Leek(_DPIN+44) : _DBSIZE=Leek(_DPIN+48)
Print #1,"D24 REASON ";_DWHY;" CURSOR_BYTES ";_DPOS;" CAP_BYTES ";_DBSIZE
If _DWHY<10 or _DWHY>55 or _DBSIZE<4 or _DBSIZE>32768
   Return
End If
If _DBSIZE Mod 4<>0 or _DPOS>_DBSIZE
   Return
End If
_DP=_DBUF : _DN=_DBSIZE : Gosub _DIAG_SPAN
If _DM=0 or _DBUF<>Leek(_DPIN+44) or _DBSIZE<>Leek(_DPIN+48)
   Return
End If
_DWORDS=_DBSIZE/4 : _DLAST=-1
For _DWORD=1 To _DWORDS
   If _DLAST=-1
      _DI=_DWORD-1
      _DLOG(_DI)=Leek(_DBUF+4*_DI)
      If _DLOG(_DI)=$FFFFFFFE
         _DLAST=_DI
      End If
   End If
Next _DWORD
If _DBUF<>Leek(_DPIN+44) or _DBSIZE<>Leek(_DPIN+48)
   Return
End If
Print #1,"D24 SNAPSHOT CEND ";_DLAST
If _DLAST=-1
   _DLAST=_DWORDS-1
End If
For _DI=0 To _DLAST
   Print #1,"D24 SNAP ";_DI;" ";_DLOG(_DI)
Next _DI
Print #1,"D24 SNAP END ";_DLAST
Return
"""


def campaign(image):
    assert sha256(image).hexdigest()==SHA24
    _,parts,_=unpack_ap20(image)
    signature=parts[145][64042+56:64042+68].hex().upper()
    assert signature=='48E7C0E245FAFFC24AAAFD3C'
    base=check_output(['git','show',PARENT+':tests/current/G6_TRANSVERSAL.asc'])
    assert sha256(base).hexdigest()=='8fe949a91604d442c2314be46e7e64184ec64c149105805c4a13e66613e06034'
    s=base.decode('ascii').replace(SHA23,SHA24)
    for a,b in [('alpha.23','alpha.24'),('ALPHA23','ALPHA24'),('A23_','A24_'),('D23 ','D24 ')]:
        s=s.replace(a,b)
    s=s.replace('_DP=_DPIN : _DN=56','_DP=_DPIN : _DN=68')
    s=s.replace('If Leek(_DPIN+44)<>$48E7C0E2 or Leek(_DPIN+48)<>$45FAFFCE or Leek(_DPIN+52)<>$4AAAFD3C',
                'If Leek(_DPIN+56)<>$48E7C0E2 or Leek(_DPIN+60)<>$45FAFFC2 or Leek(_DPIN+64)<>$4AAAFD3C')
    s=s.replace('      Print #1,"D24 ON REFUSED', '      Gosub _DREPORT\n      Print #1,"D24 ON REFUSED')
    s=s.replace('_DIAG_SPAN:\n',REPORT+'_DIAG_SPAN:\n')
    assert s.count('Gosub _DREPORT')==s.count('_DREPORT:')==1
    assert s.index('_RC=Aga Copper On\n')<s.index('Gosub _DREPORT')<s.index('_ERR=50+_GEOM')
    assert '45FAFFC2' in s and '45FAFFCE' not in s
    raw=s.encode('ascii')
    preflight(raw)
    return raw


def decode(raw):
    """Read the first complete failure receipt, including truncated/CEND-less LOF."""
    lines=[' '.join(l.split()) for l in raw.decode('ascii').splitlines()]
    assert lines[:2]==['SOURCE_TAG G6_ALPHA24_RGB24_V1','PRG_STATE 1 RUN_MODE RUNTIME']
    assert 'EXPECTED LIB SHA256 '+SHA24 in lines
    pos=next(i for i,l in enumerate(lines) if l.startswith('D24 REASON '))
    assert lines[pos-2:pos]==['STAGE 305 _RC=Aga Copper On','RC 0']
    m=re.fullmatch(r'D24 REASON (\d+) CURSOR_BYTES (\d+) CAP_BYTES (\d+)',lines[pos])
    code,cursor,size=map(int,m.groups())
    assert code in {*range(7),*range(10,20),*range(30,56)}
    assert 0<=cursor<=32768 and 0<=size<=32768 and size%4==0
    if not size:
        assert not any(l.startswith('D24 SNAP') for l in lines)
        return code,cursor,[]
    assert code>=10 and cursor<=size
    start=pos+1
    last=int(re.fullmatch(r'D24 SNAPSHOT CEND (-?\d+)',lines[start]).group(1))
    assert -1<=last<size//4
    n=size//4 if last<0 else last+1
    words=[]
    for i in range(n):
        line=lines[start+1+i]
        v=int(re.fullmatch(f'D24 SNAP {i} (-?\\d+)',line).group(1))
        assert -2**31<=v<2**31
        words.append(v & 0xffffffff)
    assert lines[start+n+1]==f'D24 SNAP END {n-1}'
    assert 0xfffffffe not in words[:-1] and (words[-1]==0xfffffffe)==(last>=0)
    return code,cursor,words


if __name__=='__main__':
    import sys
    if len(sys.argv)==2:
        code,cursor,words=decode(Path(sys.argv[1]).read_bytes())
        print('D24 reason',code,'cursor bytes',cursor,'LONGs',len(words))
        for i in range(max(0,cursor//4-3),min(len(words),cursor//4+3)):
            print(i,f'{words[i]:08X}')
    else:
        raw=campaign(Path('dist/AMOSPro_AGA.Lib').read_bytes())
        assert raw==Path("tests/current/G6_TRANSVERSAL.asc").read_bytes()
        print('D24 ASC',len(raw),sha256(raw).hexdigest())
