# Copyright (c) 2026 Timothy Charles Holborn
# CC BY-NC-ND 4.0 https://creativecommons.org/licenses/by-nc-nd/4.0/
"""Emit the R07 selection and flat producer handoff after native verification."""
from pathlib import Path
import json
import complete as p
m=p.m
A=m.a
C=p.C
def read(path): return json.loads(path.read_text(encoding="utf-8"))
def handoff():
 g=read(C/"geometry-qualification.json")
 preview=read(p.PREVIEW/"review-receipt.json")
 assert preview["source"]["sha256"]==A.sha(p.LEAF)
 assert preview["textures"]["hmc_sha256"]==A.sha(p.PRIMARY)
 l=read(C/"lod-qualification.json")
 k=read(C/"visitor-accessibility-qualification.json")
 b=read(C/"qualified-runtime-bytes/inventory-and-budget.json")
 t=read(C/"semantic-parity.json")
 assert len(t["vaults"])==2 and t["parity"]
 assert all(len(r["active"])==105 and len(r["historic"])==len(r["indexesJob"])==15 and r["dagStatements"]==622
            and r["rights"][0]["?rights"]==A.RIGHTS for r in t["vaults"])
 validation=read(C/"model-validation.json")["response"]["result"]
 model=validation.get("structuredContent") or json.loads(validation["content"][0]["text"])
 assert model["status"]=="pass" and read(C/"verify-native.json")["overall_technical_status"]=="pass"
 assert b["runtimeIndexJobCount"]==15 and b["negativeControls"]["ringOneByteOverRejected"]
 assert len(g["sections"])==3 and len(g["routeEvidence"])==2
 eq=A.sha(p.PRIMARY)==A.sha(p.STRICT)
 assert eq
 files={"leaf":A.pin(p.LEAF),"field":A.pin(p.FIELD),"bundle":A.pin(p.PRIMARY),
   "structureVault":A.pin(C/(m.SLUG+".q42")),"elementVault":A.pin(C/"element.q42")}
 views={j:A.pin(p.PREVIEW/(name+"-view-assumed.png"))
     for j,name in (("front","front"),("side","side"),("threeQuarter","three-quarter"))}
 review=[A.pin(C/name) for name in ("geometry-qualification.json","lod-qualification.json","model-validation.json",
   "visitor-accessibility-qualification.json","visitor-controls.html","semantic-parity.json","source-register.json",
   "hmc-member-evidence.json","verify-native.json","qualified-runtime-bytes/inventory-and-budget.json","preview/review-receipt.json")]
 review.extend((A.pin(p.s.PROJECTED),A.pin(m.RUN/"final-index/index-commitment-proof.json")))
 row={"job":m.JOB,"assetId":m.ASSET,"producer":m.PRODUCER,"scope":p.s.SCOPE,"openScope":p.s.OPEN,"mode":"repaired",
     "packageRoot":str(m.HERE),"files":files,"threeViews":views,"strictHmc":A.pin(p.STRICT),"reviewEvidence":review}
 sel=A.write_json(m.HERE/"selection.json",{**A.RIGHTS_JSON,"licenseUrl":A.LICENSE_IRI,
      "schema":"qualia.anatomy.wave84.selection/v1","rows":[row]})
 paths={Path(x["path"]) for x in (*files.values(),*views.values(),*review,sel,row["strictHmc"])}
 paths.update(x for x in p.X.rglob("*") if x.is_file())
 paths.update(x for x in (C/"supplementary").rglob("*") if x.suffix in (".png",".json"))
 paths.update({Path(__file__),C/"source.vibe",C/"repack.vibe",C/"parameter-ledger.json",
   m.HERE/"qualification/native-input-v2.json",m.HERE/"qualification/inventory-and-budget.json",m.HERE/"native-component-precommit.json"})
 doc={**A.RIGHTS_JSON,"licenseUrl":A.LICENSE_IRI,"schema":"qualia.anatomy.producer-handoff/v1","job":m.JOB,
  "assetId":m.ASSET,"producer":m.PRODUCER,"candidateRun":"canonical","geometryAttempt":m.RUN.name,"hmc":str(p.PRIMARY),
  "candidateMember":"outputs/"+p.LEAF.name,"fieldMember":"outputs/"+p.FIELD.name,
  "meshTriangleCount":g["primaryTopology"]["triangles"],"reopenMatch":eq,"sections":g["sections"],
  "scope":p.s.SCOPE,"openScope":p.s.OPEN,
  "nativeHistoricalJobs":b["runtimeIndexJobCount"],"verifiedActiveIdentityCount":len(t["vaults"][0]["active"]),
  "budgetQualification":{"actualDistinctHistoricalBundles":b["actualDistinctBundleCount"],
    "maximumActualNativeRingBytes":b["actualMaxNativeRingBytes"],"aggregateActualAllocationBytes":b["actualAllocationBytes"],
    "maximumNativeRingBytes":p.q.RING,"maximumAggregateBytes":p.q.AGGREGATE,"verifiedNegativeControls":b["negativeControls"]},
  "nativeHarmonicCutoffs":p.lod.ORDERS,"keyboardSequenceLength":len(k["keyboardAndTextRehearsal"]),
  "observations":[
   "Native model, SHACL and both canonical Q42s passed. The exact 105-job release identity and digest graph agrees with native CBLD. The domain retains 15 historically indexed runtime jobs.",
   "The same-chart registered bronchial source isolates its real coronal air lumen; the two orthogonal venous views bind to the final rigged primary leaf.",
   "The native graph witnesses follow open and physically distinct vascular and bronchial passageways to the specimen cut ends.",
   "All three native views and supporting isolated sections were inspected. Actual archive member bytes, order-sensitive native HOLO coefficients and native hardware-action dispatch were exercised.",
  ],
  "artifacts":[A.pin(x) for x in sorted(paths)]}
 out=A.write_json(m.HERE/"producer-handoff.json",doc)
 assert out["bytes"]>2000
 print({"handoff":out,"selection":sel,"bundle":A.pin(p.PRIMARY)},flush=True)
if __name__=="__main__":
 handoff()

