# Copyright (c) 2026 Timothy Charles Holborn
# CC BY-NC-ND 4.0 https://creativecommons.org/licenses/by-nc-nd/4.0/
"""Freeze the new native component identities against the sealed R07 mesh."""
import sys

import author as m

DISPATCH=m.HIST/"production-wave-84-dispatch"
sys.path.insert(0,str(DISPATCH))
from stage_wave84 import ANATOMY,MASTER,filesystem_path,read,sha256,write
sys.path.insert(0,str(MASTER))
from release_indexes import native_components


def main():
    active=read(m.HIST/"production-wave-83/active-release.json")["jobs"]
    predecessor=next(row for row in active if row["job"]==m.JOB)
    prior=filesystem_path(ANATOMY/predecessor["files"]["leaf"]["path"])
    assert sha256(prior)==predecessor["files"]["leaf"]["sha256"]
    leaf=filesystem_path((m.stage_dir(0)/"export"/(m.SLUG+".10d")).resolve())
    native,_=native_components(leaf)
    assert m.a.section_bytes(leaf,1)==m.a.section_bytes(prior,1)
    assert m.a.section_bytes(leaf,16)!=m.a.section_bytes(prior,16)
    assert all(iri.encode() in m.a.section_bytes(leaf,8) for iri in m.CAVITIES)
    receipt={**m.a.RIGHTS_JSON,"assetId":m.ASSET,"leaf":{"path":str(leaf),"sha256":sha256(leaf)},
             "components":native,"priorNativeMeshSource":{"path":str(prior),"sha256":sha256(prior)}}
    path=m.HERE/"native-component-precommit.json"
    write(path,receipt)
    print(path,sha256(path),native,flush=True)


if __name__=="__main__":
    main()
