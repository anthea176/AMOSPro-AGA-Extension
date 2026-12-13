# AGA_NATIVE_MIN_CPU: MC68020
"""Build a RGB24 AMOS test in memory. Never installs the test or Lib."""
from hashlib import sha256
from pathlib import Path
from subprocess import check_output
from compiler_relocation import unpack_ap20
from prepare_g6_test_campaign import preflight

PARENT='35d9c82f256bc56da29789c48e64350206ad5aa4'
SHA23='755e4bd57488c0b60c8557743b38245941d120e9475da80460f45c82ef06843e'
SHA25='20ba7330a281884f5022d6f3bd87ae84e88c52578f3153814c858a85eee47e12'

def campaign(image):
    assert sha256(image).hexdigest()==SHA25
    _,parts,_=unpack_ap20(image)
    signature=parts[145][64042+44:64042+56].hex().upper()
    assert signature=='48E7C0E245FAFFCE4AAAFD3C'
    base=check_output(['git','show',PARENT+':tests/current/G6_TRANSVERSAL.asc'])
    assert sha256(base).hexdigest()=='8fe949a91604d442c2314be46e7e64184ec64c149105805c4a13e66613e06034'
    s=base.decode('ascii').replace(SHA23,SHA25)
    for a,b in [('alpha.23','alpha.25'),('ALPHA23','ALPHA25'),('A23_','A25_'),('D23 ','D25 ')]:
        s=s.replace(a,b)
    assert '45FAFFCE' in s and '45FAFFC2' not in s and '_DREPORT' not in s
    raw=s.encode('ascii')
    preflight(raw)
    return raw


if __name__=='__main__':
    raw=campaign(Path('dist/AMOSPro_AGA.Lib').read_bytes())
    # V1 is an immutable B/C-qualified reference; V2 instruments only memory.
    expected=check_output(["git","show","d281c8d5da41870752109589ad6252dbc54cc17d:tests/current/G6_TRANSVERSAL.asc"])
    assert raw==expected
    print('G6_ALPHA25_V1_ASC_REFERENCE',len(raw),sha256(raw).hexdigest())
