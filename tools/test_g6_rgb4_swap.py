"""Static ASC checks and synthetic G6 log regressions."""
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import re
import unittest

from amos_preflight import analyze_source
from test_amos_copper_syntax import BARE_COPPER_FUNC
from test_current_ram_log import verify
from check_g6_rgb4_swap import END, PHASES, read_log, report

ROOT=Path(__file__).resolve().parents[1]


def fixture():
    prefix=[0x2201fffe]
    for b in range(8):
        for lo in (0,512):
            prefix.append(0x01060c40 | b<<13 | lo)
            prefix.extend(r<<16 for r in range(384,448,2))
    prefix += [0x010c0011,0x008e2c81,0x01000210,0x01040224,0x01060c40]
    prefix += [r<<16 for r in [144,146,148,258,264,266,*range(224,256,2),484]]
    return prefix+[0x01fc0003,0x4001fffe,0x01800f00,0x7c01fffe,0x018000f0,
                   0xb801fffe,0x0180000f,0xf401fffe,0x01800000,END]


def make_log(active):
    lines=['SOURCE_TAG G6_SWAP_V1','PRG_STATE  1','GRAPHICS  40 SIZE  500']
    for phase in PHASES:
        if phase=='OFF':
            lines.append('OFF_RC  1')
        user=0 if phase in ('BASE','OFF') else 1000
        data=active[:] if phase not in ('BASE','CLEAR','OFF') else active[:-9]+[END]
        if phase in ('SWAP1','SWAP3'):
            data[541]^=1
        lines.extend(['PHASE '+phase,f'VIEW  2 VP  4 USER  {user}',
                      f'CPR  6 LOF  8 COUNT  {len(data)}',f'USED  {len(data)} DIFF  0'])
        lines.extend('W  '+str(w if w<2**31 else w-2**32) for w in data)
    return '\r\n'.join(lines+['CLOSE_RETURNED  1','RESULT ERR  0 SAMPLES  8'])


class TestSwap(unittest.TestCase):
    def test_source(self):
        path=ROOT/'tests/proto/g6_rgb4/G6_SWAP.asc'
        source=path.read_text(encoding='ascii')
        self.assertEqual(analyze_source(path,strict_target=True),[])
        verify(source)
        self.assertIn('Set Buffer 200',source.splitlines())
        self.assertFalse(any(BARE_COPPER_FUNC.match(s) for s in source.splitlines()))
        self.assertEqual(re.findall(r'_PHASE\$="(\w+)"',source),PHASES)
        self.assertEqual(source.count('=Aga Swap'),3)
        self.assertNotRegex(source.lower(),r'\b(?:poke|doke|loke|aga sprite)\b')
        example=(ROOT/'examples/copper.asc').read_text(encoding='ascii')
        self.assertIn(example[example.index('_W1='):example.index('If _C<>')],source)

    def test_log(self):
        log=make_log(fixture())
        with redirect_stdout(StringIO()):
            self.assertEqual(report(read_log(log)),[])
            padded=log.replace('COUNT  567','COUNT  580').replace('COUNT  559','COUNT  571')
            self.assertEqual(report(read_log(padded)),[])
            for size in (566,8193):
                with self.assertRaises(ValueError):
                    read_log(log.replace('COUNT  567','COUNT  '+str(size)))
            for old,new in [('COUNT  567','COUNT  577'),('DIFF  0','DIFF  1'),
                            ('LOF  8 COUNT  567','LOF  10 COUNT  567'),
                            ('W  25169664','W  25169665')]:
                self.assertIn(old,log)
                changed=log.rsplit(old,1)
                self.assertTrue(report(read_log(new.join(changed))))
        for bad in (log[:-2],log.replace('W  -2\r','W  0\r'),log.replace('SWAP2','SWAP1')):
            with self.assertRaises(ValueError):
                read_log(bad)


if __name__=='__main__':
    unittest.main()
