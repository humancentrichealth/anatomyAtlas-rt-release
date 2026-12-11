# Copyright (c) 2026 Timothy Charles Holborn
# CC BY-NC-ND 4.0 https://creativecommons.org/licenses/by-nc-nd/4.0/
"""Seal the projected 105-job release graph and regenerate the true native cut references."""
from pathlib import Path
import author as m
from precommit import ANATOMY,DISPATCH,filesystem_path,native_components,read,sha256,write
from index_field_author import add_index_dictionary
from q42_sparql import run_sparql
from release_indexes import BASE,COMPONENTS,INDEXES
from release_shapes import DIGEST_PREDICATES

INPUT=DISPATCH/(m.JOB+"-dag-input.json")
ROOT=m.ASSET+"#release-index"
MEMBERSHIP=BASE+"indexesJob"
FINAL=m.RUN/"final-index"


def commitments():
    packet=read(INPUT)
    assert packet["job"]==m.JOB and packet["assetId"]==m.ASSET
    assert packet["identities"]==105 and packet["outerFileSets"]==101 and packet["sealedIndexDependencies"]==[]
    native={tuple(t) for t in packet["indexStatements"]}
    assert len(native)==len(packet["indexStatements"])==622
    active={s:o for s,p,o in native if p==BASE+"activeReleaseAsset"}
    assert len(active)==len(set(active.values()))==105 and active["urn:qualia:anatomy:medical-atlas:job:RT-RELEASE"]==m.ASSET
    for fields,targets in ((DIGEST_PREDICATES,101),(COMPONENTS,4)):
        expected={BASE+obj for obj in fields.values()}
        subjects={s for s,p,o in native if p in expected}
        assert len(subjects)==targets
        for subject in subjects:
            assert {p for s,p,o in native if s==subject and p in expected}==expected
    return native


def historical_membership():
    baseline=read(m.HIST/"production-wave-83/active-release.json")["jobs"]
    selected=next(j for j in baseline if j["job"]==m.JOB)
    ref=selected["files"]["elementVault"]
    vault=filesystem_path(ANATOMY/ref["path"])
    assert sha256(vault)==ref["sha256"]
    queried=run_sparql(vault,f"SELECT ?job WHERE {{ ?s <{MEMBERSHIP}> ?job }}",1024)["bindings"]
    members={r["?job"].strip("<>") for r in queried}
    assert len(members)==15
    return {(ROOT,MEMBERSHIP,j) for j in members}


def prepare():
    graph=commitments()|historical_membership()
    seed=read(m.HERE/"native-component-precommit.json")
    source=filesystem_path(Path(seed["leaf"]["path"]))
    assert sha256(source)==seed["leaf"]["sha256"]
    FINAL.mkdir(exist_ok=True)
    leaf=FINAL/(m.SLUG+".10d")
    native=add_index_dictionary(source.read_bytes(),ROOT+"-dag",graph)
    if leaf.exists():
        assert leaf.read_bytes()==native
    else:
        with leaf.open("xb") as stream:
            stream.write(native)
    components,decoded=native_components(leaf)
    assert components==seed["components"] and graph in decoded
    rows=m.waveform()
    files={}
    for i,(name,plane,_) in enumerate(row for row in m.PLANES if row[2]==0):
        rows.append(f'let cut_{i}=capability.invoke("hypermedia.manifold.configure_interactive_cutaway",{{source:"final-index-leaf",plane_abcd:{plane}}});')
        files[f"sections/{name}.json"]=f"cut_{i}.descriptor"
    cuts=FINAL/"native-cuts"
    cuts.mkdir(exist_ok=True)
    m.a.write_text(cuts/"source.vibe",m.a.file_bank(rows,files))
    if not (cuts/"cuts.hmc").exists():
        m.w.native(cuts,["produce","--profile","files","--quality-profile","production16","--source",cuts/"source.vibe",
            "--input","final-index-leaf","10d",leaf,"--out",cuts/"cuts.hmc","--export-dir",cuts/"export"],cuts/"produce.log")
    for file in (cuts/"export/sections").glob("*.json"):
        assert read(file)["source_sha256"]==sha256(leaf)
    write(FINAL/"index-commitment-proof.json",{**m.a.RIGHTS_JSON,"exactNativeComponentDigests":components,
        "selectedLeaf":m.a.pin(leaf),"dagInput":m.a.pin(INPUT),"dagStatements":len(graph)-15,"historicalMembershipCount":15})
    return leaf


if __name__=="__main__":
    print(prepare(),flush=True)
