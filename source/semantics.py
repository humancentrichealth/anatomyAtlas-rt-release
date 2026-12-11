# Copyright (c) 2026 Timothy Charles Holborn
# CC BY-NC-ND 4.0 https://creativecommons.org/licenses/by-nc-nd/4.0/
"""Native historical index, projected identities, and canonical R07 assertions."""
from pathlib import Path
import json
import author as m
import qualification as q
from index_commit import INPUT,commitments,historical_membership,BASE
A=m.a
ROOT=m.ASSET+"#release-index"
PROJECTED=INPUT
N3=q.INDEX/"release-index.n3"
LABELS=("Bronchus intermedius air space","Venous lumen at the axial aperture","Venous lumen at the sagittal aperture")
SCOPE="Engineering release qualification with the historical 15-job runtime domain, the 105-job active release index, and the same-frame vascular and bronchial sectioning fixture. The global graph binds 101 complete outer filesets and four native index component sets."
OPEN=(
 "The Wave 69 runtime byte replay and accessibility rehearsal retain their historic resource inputs. The Wave 84 global digest commitments describe the selected release inventory. Live deployment and current 105-job residency remain open.",
 "The specimen uses the registered bronchus intermedius profile and a separately authored venous valve sinus in a synthetic comparison chart. Native signed checks are specific to these sections and cut-end routes.",
 "CPU mode evaluation tests stored HOLO coefficients. Strict GPU appearance, device performance and aperture guarantees across GPU cutoffs remain open.",
 "The 128 MiB ring and 2 GiB aggregate are offline allocator policy tests. Live QualiaPortal host, hardware memory measurements and visitor deployment remain open.",
 "Keyboard, label, focus and status semantics are engineering rehearsal evidence. Qualified clinical release, accessibility conformance, assistive technology certification and cross-device acceptance remain open.",
)
WCAG={
 "keyboard":"https://www.w3.org/TR/WCAG22/#keyboard",
 "focus-order":"https://www.w3.org/TR/WCAG22/#focus-order",
 "name-role-value":"https://www.w3.org/TR/WCAG22/#name-role-value",
 "status-messages":"https://www.w3.org/TR/WCAG22/#status-messages",
}
TERMS=(
 ("http://purl.org/sig/ont/fma/fma21376","Great saphenous vein","FMA"),
 ("http://purl.obolibrary.org/obo/UBERON_0001363","great saphenous vein","uberon"),
 ("http://purl.org/sig/ont/fma/fma7394","Trachea","FMA"),
 ("http://purl.obolibrary.org/obo/UBERON_0003126","trachea","uberon"),
)
REFERENCE_LINKS={
 "venousValveMorphologyReference":(m.CAVITIES[0],TERMS[:2]),
 "proximalAirwayPartonomyReference":(m.CAVITIES[1],TERMS[2:]),
}
def expected_live():
 return {s:o for s,p,o in commitments() if p==BASE+"activeReleaseAsset"}
def prepare():
 d=m.CANON
 d.mkdir(exist_ok=True)
 p=f"""@prefix a: <{A.NS}> .
@prefix dct: <http://purl.org/dc/terms/> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix sh: <http://www.w3.org/ns/shacl#> .
"""
 rights=f"""<{m.ASSET}> dct:license <{A.LICENSE_IRI}> .
<{m.ASSET}> dct:rights "{A.RIGHTS}" .
<{ROOT}> dct:license <{A.LICENSE_IRI}> .
<{ROOT}> dct:rights "{A.RIGHTS}" .
"""
 graph=p+rights+f'''<{m.ASSET}> a a:HumanAnatomy ; rdfs:label "R07 visitor runtime qualification fixture" .
<{ROOT}> a a:VisitorRuntimeReleaseIndex ; a:qualifies <{m.ASSET}> .
<{ROOT}> a:derivedFrom <{q.HISTORICAL}> .
<{ROOT}> a:maximumNativeRingBytes {q.RING} ; a:maximumAggregateResourceBytes {q.AGGREGATE} .
<{ROOT}> a:harmonicCutoff 0, 2, 4, 8, 12 .
<{ROOT}> a:liveVisitorHostStatus "open" ; a:accessibilityCertification "open" ; a:clinicalRelease "held-pending-qualified-review" .
'''
 graph+="".join(f'<{s}> <{p}> <{o}> .\n' for s,p,o in sorted(commitments()))
 graph+="".join(f'<{s}> a:indexesJob <{o}> .\n' for s,_,o in sorted(historical_membership()))
 for slug,url in WCAG.items():
  graph+=f'<{ROOT}> a:accessibilityTarget <{url}> .\n'
 for i,iri in enumerate(m.CAVITIES):
  graph+=f'<{iri}> a a:AnatomicalCavity ; a:partOf <{m.WALLS[i]}> .\n'
  graph+=f'<{m.WALLS[i]}> a a:NativeTissueWall ; a:partOf <{m.ASSET}> .\n'
 graph+=f'<{m.CAVITIES[0]}> a:medium "venous-blood-space" .\n'
 graph+=f'<{m.CAVITIES[1]}> a:medium "bronchial-air-space" .\n'
 for predicate,(subject,items) in REFERENCE_LINKS.items():
  graph+="".join(f'<{subject}> a:{predicate} <{iri}> .\n' for iri,_,_ in items)
 for tab,((key,plane,index),label) in enumerate(zip(m.PLANES,LABELS),1):
  uri=m.ASSET+"#"+key
  graph+=f'''<{uri}> a a:RuntimePickControl ; a:sectionKey "{key}" ; a:sectionLumen <{m.CAVITIES[index]}> .
<{uri}> rdfs:label "{label}" ; a:widgetRole "button" ; a:focusOrder {tab} .
<{uri}> a:statusAnnouncement "polite" ; a:keyboardActivation "Enter or Space" .
<{uri}> a:plane "{",".join(A.fmt(num) for num in plane)}" .
'''
 graph+="\n"+N3.read_text(encoding="utf-8")
 shape=p+f'''a:R07Cardinality a sh:NodeShape ; sh:targetClass a:VisitorRuntimeReleaseIndex ;
 sh:property a:R07Members .
a:R07Members sh:path a:indexesJob ; sh:minCount 15 ; sh:maxCount 15 ; sh:nodeKind sh:IRI .
a:R07Cavity a sh:NodeShape ; sh:targetClass a:AnatomicalCavity ; sh:property a:R07Wall .
a:R07Wall sh:path a:partOf ; sh:minCount 1 ; sh:maxCount 1 ; sh:nodeKind sh:IRI .
a:R07Control a sh:NodeShape ; sh:targetClass a:RuntimePickControl ; sh:property a:R07NamedLumen .
a:R07NamedLumen sh:path a:sectionLumen ; sh:minCount 1 ; sh:maxCount 1 ; sh:nodeKind sh:IRI .
'''
 manifest=f'''schema: yaml-ld-q42/v2
id: "{m.ASSET}"
license: "{A.LICENSE}"
license_iri: "{A.LICENSE_IRI}"
copyright: "{A.RIGHTS}"
geometry: export/{m.SLUG}.10d
signed_field: export/{m.SLUG}.sdfb
coordinate_unit: metre
multiscale_strata_l0_l6:
  L0: Native continuous fields and tested aperture picking
  L1: Static SKL2 chart registration
  L2: Gross venous and bronchial wall context
  L3: Outside fixture scope
  L4: Outside fixture scope
  L5: Outside fixture scope
  L6QuantumPhysics: Outside fixture scope
qualification:
  historic_member_count: 15
  native_ring_bytes: {q.RING}
  aggregate_resource_bytes: {q.AGGREGATE}
  cpu_mode_cutoffs: [0,2,4,8,12]
  certified_accessibility: open
  visitor_host_acceptance: open
'''
 docs={"element.n3":graph,"element.shacl.ttl":shape,
  "element.shex":f"PREFIX a: <{A.NS}>\n<R07Index> {{ a:indexesJob IRI {{15}} }}\n",
  "rights/authorship.n3":p+rights,"manifest.q42.yaml":manifest,
  "partonomy-rules.n3":p+"{ ?c a:partOf ?w . ?w a:partOf ?s . } => { ?c a:registeredIn ?s . } .\n",
  "species.md":"# R07 visitor runtime qualification\n\n"+SCOPE+"\n\n"+"\n\n".join(OPEN)+"\n"}
 for key,value in docs.items(): A.write_text(d/key,A.HEADER+value)
 ontology=[]
 for iri,expected,provider in TERMS:
  path=Path("C:/github/ontology/biomedical")/provider/("fma.q42" if provider=="FMA" else "uberon.q42")
  rows=q.query(d,path,f"SELECT ?name WHERE {{ <{iri}> <http://www.w3.org/2000/01/rdf-schema#label> ?name }}")
  assert any(row["?name"].removesuffix("@en").strip('"').lower()==expected.lower() for row in rows),(iri,rows)
  subject,predicate=next((subject,predicate) for predicate,(subject,items) in REFERENCE_LINKS.items() if (iri,expected,provider) in items)
  relation=("Side-neutral comparator for the authored venous valve sinus." if subject==m.CAVITIES[0] else
            "Proximal airway ancestor of the right bronchus intermedius in the registered authoring profile.")
  ontology.append({"iri":iri,"label":expected,"vault":A.pin(path),"rows":rows,
                   "subject":subject,"predicate":A.NS+predicate,"relationship":relation})
 A.write_json(d/"source-register.json",{**A.RIGHTS_JSON,"synth":A.pin(A.SYNTH),"projected":A.pin(PROJECTED),
   "historicalNativeVault":A.pin(q.INDEX/"release-index.q42"),"historicalGraph":A.pin(N3),
   "bronchialAuthoringSource":A.pin(m.AIR_SOURCE),"ontology":ontology,"hardwareAndCertificationScope":OPEN})
 reports=[]
 for stem in ("element",m.SLUG):
  dest=d/(stem+".q42")
  if not dest.exists(): m.w.native(d,["compile","--source",d/"element.n3","--out",dest,"--format","n3"],d/(stem+"-compile.log"))
  reports.append(readback(dest))
 assert reports[0]["active"]==reports[1]["active"] and reports[0]["historic"]==reports[1]["historic"]
 A.write_json(d/"semantic-parity.json",{**A.RIGHTS_JSON,"parity":True,"vaults":reports})
 return d
def readback(vault):
 d=m.CANON
 pred=A.NS
 active=q.query(d,vault,f"SELECT ?job ?asset WHERE {{ ?job <{pred}activeReleaseAsset> ?asset }}")
 active={q.clean(x["?job"]):q.clean(x["?asset"]) for x in active}
 assert active==expected_live()
 domain=q.query(d,vault,f"SELECT ?job WHERE {{ <{ROOT}> <{pred}indexesJob> ?job }}")
 assert {q.clean(r["?job"]) for r in domain}=={o for _,_,o in historical_membership()}
 required=commitments()
 verified=set()
 for predicate in sorted({p for _,p,_ in required}):
  bindings=q.query(d,vault,f"SELECT ?s ?o WHERE {{ ?s <{predicate}> ?o }}")
  verified.update((q.clean(r["?s"]),predicate,q.clean(r["?o"])) for r in bindings)
 assert required==verified
 hist=q.exact_members(d,vault)
 assert hist==q.exact_members(d,q.INDEX/"release-index.q42")
 rights=q.query(d,vault,f"SELECT ?license ?rights WHERE {{ <{m.ASSET}> <http://purl.org/dc/terms/license> ?license . <{m.ASSET}> <http://purl.org/dc/terms/rights> ?rights }}")
 assert [(q.clean(row["?license"]),row["?rights"]) for row in rights]==[(A.LICENSE_IRI,A.RIGHTS)],rights
 cuts=q.query(d,vault,f"SELECT ?key ?lumen WHERE {{ ?s <{pred}sectionKey> ?key . ?s <{pred}sectionLumen> ?lumen }}")
 assert {r["?key"]:q.clean(r["?lumen"]) for r in cuts}=={k:m.CAVITIES[i] for k,p,i in m.PLANES}
 references={}
 for predicate,(subject,items) in REFERENCE_LINKS.items():
  res=q.query(d,vault,f"SELECT ?s ?o WHERE {{ ?s <{pred}{predicate}> ?o }}")
  actual={(q.clean(r["?s"]),q.clean(r["?o"])) for r in res}
  assert actual=={(subject,iri) for iri,_,_ in items}
  references[predicate]=sorted(actual)
 return {"vault":A.pin(vault),"active":active,"historic":hist,"indexesJob":domain,"dagStatements":len(verified),"rights":rights,"cutawayRoles":cuts,"verifiedOntologyReferences":references}
if __name__=="__main__":
 print(prepare(),flush=True)
