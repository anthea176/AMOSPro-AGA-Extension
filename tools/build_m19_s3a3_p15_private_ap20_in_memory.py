#!/usr/bin/env python3
# AGA_NATIVE_MIN_CPU: MC68020
"""P15: append tested P8/P7/P5/P4/P2 helper as INERT private LIFE code.

The real P14 source-linked AP20 builder assembles the v15 ROOT, REG,
CHECK and LIFE. This variant adds the existing P8 wrapper source and
its nested tested includes to LIFE without a CORE jump or public token.
Proves embedded machine bytes equal an INDEPENDENT standalone assembly
of the exact source. No installation or DMA retirement authorization.
"""
import argparse
import json
import shutil
import tempfile
from pathlib import Path
from hashlib import sha1,sha256
from subprocess import run
from compiler_relocation import unpack_ap20
import m19_s3a3_v14_checkpoint as checkpoint
import m19_s3a3_slot0_source as v14
import build_m19_s3a3_v15_ap20_in_memory as p14

P8="M19_S3A3_FIRST_LOW_LOF_WITNESS_MC68020.s"
NAMES={
    P8:"aceef72bf673ecd052fc984bd72a213834f564db",
    "M19_S3A3_FIRST_LOW_UCL_CANCEL_MC68020.s":"cffe141671baef6ae2ee16d6f959a6061d1eb490",
    "M19_S3A3_FIRST_LOW_UCL_OWNER_MC68020.s":"17586aad81bbb61469372b53ff2b52c1556165e9",
    "M19_S3A3_FIRST_LOW_OS_BRIDGE_MC68020.s":"4a7c8d9264ab1951828ac7dde8ed5882324bcc71",
    "M19_S3A3_HANDOFF_P2_MC68020.s":"9f832fdec3d25b79dd1e5baf8c0f9981cdd88ed6",
}
LABELS=("P2_RETIRE","P4_BIND","P5_PREPARE","P5_REQUEST",
        "P5_RETIRE","P7_CANCEL","P8_VERIFY")
P8_SHA="34afa392d7976411a926a95c4f7c1b40018a0e70da81051c9ebc8d2b35b2a116"

def git_blob(data):
    return sha1(b"blob "+str(len(data)).encode()+b"\x00"+data).hexdigest()

def verified_private_sources(source):
    source=Path(source)
    raw={}
    for name,expected in NAMES.items():
        data=(source/name).read_bytes()
        assert git_blob(data)==expected,("private native source changed",name)
        assert b"AGA_NATIVE_MIN_CPU: MC68020" in data
        raw[name]=data
    assert raw[P8].count(b'    include "M19_S3A3_FIRST_LOW_UCL_CANCEL_MC68020.s"')==1
    assert raw["M19_S3A3_FIRST_LOW_UCL_CANCEL_MC68020.s"].count(
        b'    include "M19_S3A3_FIRST_LOW_UCL_OWNER_MC68020.s"')==1
    assert raw["M19_S3A3_FIRST_LOW_UCL_OWNER_MC68020.s"].count(
        b'    include "M19_S3A3_FIRST_LOW_OS_BRIDGE_MC68020.s"')==1
    assert raw["M19_S3A3_FIRST_LOW_OS_BRIDGE_MC68020.s"].count(
        b'    include "M19_S3A3_HANDOFF_P2_MC68020.s"')==1
    assert b"P5_TAG      equ $000f0858" in raw["M19_S3A3_FIRST_LOW_UCL_OWNER_MC68020.s"]
    assert b"P5_SLOT     equ 2076" in raw["M19_S3A3_FIRST_LOW_UCL_OWNER_MC68020.s"]
    return raw

class PrivateSource(p14.V15Source):
    STAGE="M19_P15_V15_INERT_PRIVATE_LIFE"
    CORE_LABELS=v14.CORE_LABELS
    LIFE_LABELS=v14.LIFE_LABELS+LABELS

    def prepare(self,work,source,glue):
        verified_private_sources(source)
        super().prepare(work,source,glue)
        for name in NAMES:
            shutil.copyfile(Path(source)/name,Path(work)/name)

    def life_source(self,source):
        verified_private_sources(source)
        return super().life_source(source)+'\n; P15 private, no CORE/public caller\n    include "'+P8+'"\n'

    def relocate(self,core,child,labels,life_index,dispatcher_size):
        core,info=super().relocate(core,child,labels,life_index,dispatcher_size)
        assert all(k in labels for k in LABELS)
        offsets={k:labels[k] for k in LABELS}
        assert len(set(offsets.values()))==len(offsets)
        assert all(dispatcher_size<=i<len(child) for i in offsets.values())
        assert all(i>labels["s3x_plan_start"] for i in offsets.values())
        # Exact source layout: nested includes are placed after the
        # calling source body, not before it. This order was observed
        # from the real VASM LIFE label table in CI 47650324260.
        expected=("P5_PREPARE","P5_REQUEST","P5_RETIRE",
                  "P4_BIND","P2_RETIRE","P7_CANCEL","P8_VERIFY")
        assert tuple(sorted(offsets,key=offsets.get))==expected,offsets
        info.update(
            private_helper_labels=offsets,
            private_helper_source=P8,
            private_helper_compiled_in_life=True,
            private_helper_referenced_by_core=False,
            public_p5_integrated=False)
        return core,info

def standalone(vasm,source):
    with tempfile.TemporaryDirectory(prefix="m19_p15_p8_standalone_") as tmp:
        images=[]
        for i in range(2):
            out=Path(tmp)/("p8_%d.bin"%i)
            run([str(vasm),"-I",str(source),"-m68020",
                 "-Fbin","-no-opt","-quiet","-o",str(out),
                 str(source/P8)],check=True)
            images.append(out.read_bytes())
        assert images[0]==images[1]
        assert sha256(images[0]).hexdigest()==P8_SHA
        assert len(images[0])==3486
        return images[0]

def build(vasm,alpha10,exact,source_root,cache):
    import build_m19_s3a2_in_memory as parent
    vasm,alpha10,exact,source_root,cache=map(
        lambda p:Path(p).resolve(),(vasm,alpha10,exact,source_root,cache))
    assert verified_private_sources(source_root/"src/native/m19_s3")
    old,old_meta=p14._baseline(
        vasm,alpha10,exact.read_bytes(),source_root,cache,parent)
    prior=p14.EXT
    p14.EXT=PrivateSource()
    try:
        image,meta=p14._v15(vasm,alpha10,exact.read_bytes(),source_root,parent)
    finally:
        p14.EXT=prior
    report=p14.audit(old,old_meta,image,meta)
    assert meta["private_helper_compiled_in_life"]
    assert meta["private_helper_referenced_by_core"] is False
    expected=standalone(vasm,source_root/"src/native/m19_s3")
    _,parts,_=unpack_ap20(image)
    life=parts[143]
    assert life.endswith(expected),"embedded P8 instruction sequence differs"
    offsets=meta["private_helper_labels"]
    assert all(0<=v<len(life) for v in offsets.values())
    assert report["safe_to_free_any_stream"] is False
    assert report["installable"] is False
    report.update(
        stage="M19_S3A3_P15_PRIVATE_HELPER_AP20_MEMORY",
        private_source_blob_provenance=NAMES,
        standalone_p8_bytes=len(expected),
        standalone_p8_sha256=P8_SHA,
        embedded_p8_bytes_match_standalone=True,
        private_offsets=offsets,
        helper_in_life_only=True,helper_not_public=True,
        safe_to_link_public_ap20=False,
    )
    return report

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--vasm",required=True,type=Path)
    parser.add_argument("--historical-alpha10",required=True,type=Path)
    parser.add_argument("--exact-alpha14",required=True,type=Path)
    parser.add_argument("--source-root",required=True,type=Path)
    parser.add_argument("--cache",required=True,type=Path)
    a=parser.parse_args()
    print(json.dumps(build(a.vasm,a.historical_alpha10,a.exact_alpha14,
                           a.source_root,a.cache),indent=2,sort_keys=True))
    print("M19_P15_AP20_PRIVATE_HELPERS_MATCH_STANDALONE_NO_PUBLIC_ACTIVATION")

if __name__=="__main__":
    main()
