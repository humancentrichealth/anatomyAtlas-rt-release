# Copyright (c) 2026 Timothy Charles Holborn
# CC BY-NC-ND 4.0 https://creativecommons.org/licenses/by-nc-nd/4.0/
"""Build and independently verify the R07 native deliverables."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from struct import unpack_from
import json
import os
import sys
import author as m
import qualification as q
import semantics as s
import visitor as v
import lod
import native_cap_audit as physical
from index_commit import FINAL,INPUT
A=m.a
C=m.CANON
H=m.HERE
X=C/"export"
PRIMARY=C/(m.SLUG+".hmc")
LEAF=X/(m.SLUG+".10d")
FIELD=X/(m.SLUG+".sdfb")
STRICT=C/"strict"/PRIMARY.name
PREVIEW=C/"preview"
def run(path,args,log=None): return m.w.native(path,args,log)
def pack():
 bank={}
 for folder in (m.stage_dir(0),m.stage_dir(1),m.fit_dir(),m.RUN/"native-input-controls"):
  for p in sorted((folder/"export").rglob("*")):
   if p.is_file():
    k=p.relative_to(folder/"export").as_posix()
    assert k not in bank,k
    bank[k]=p
  bank[f"authoring/{folder.name}.vibe"]=folder/"source.vibe"
 bank[m.SLUG+".10d"]=FINAL/(m.SLUG+".10d")
 for descriptor in (FINAL/"native-cuts/export/sections").glob("*.json"):
  bank["sections/"+descriptor.name]=descriptor
 bank["authoring/final-index-cuts.vibe"]=FINAL/"native-cuts/source.vibe"
 bank["qualification/index-commitment-proof.json"]=FINAL/"index-commitment-proof.json"
 bank["qualification/dag-input.json"]=INPUT
 for part in ("venous","bronchial"):
  bank["specimens/"+part+".10d"]=m.RUN/"geometry/export"/(part+".10d")
 bank["authoring/geometry.vibe"]=m.RUN/"geometry/source.vibe"
 bank["authoring/historical-bronchial-profile.vibe"]=m.AIR_SOURCE
 for key in ("element.n3","element.q42",m.SLUG+".q42","element.shacl.ttl","element.shex","partonomy-rules.n3",
             "rights/authorship.n3","manifest.q42.yaml","species.md","source-register.json","semantic-parity.json"):
  bank[key]=C/key
 bank["qualification/historical-budget.json"]=H/"qualification/inventory-and-budget.json"
 bank["qualification/native-input.json"]=H/"qualification/native-input-v2.json"
 for key in ("author.py","qualification.py","semantics.py","lod.py","visitor.py","complete.py","index_commit.py","precommit.py","native_cap_audit.py"):
  bank["qualification/"+key]=H/key
 bank["qualification/historical-runtime-index.q42"]=q.INDEX/"release-index.q42"
 bank["qualification/historical-runtime-index.n3"]=q.INDEX/"release-index.n3"
 inputs=[]; manifest=[]
 for i,(key,path) in enumerate(bank.items()):
  suffix=path.suffix[1:]
  kind="text" if suffix in ("shex","md","py","txt") else suffix
  inputs.extend(["--input",f"source-{i}",kind,path])
  manifest.append(f'{{key:"{key}",kind:"{kind}",input:"source-{i}"}}')
 source=A.HEADER.replace("# ","// ")+"let mut asset={files:[\n"+",\n".join(manifest)+"\n]};\n"
 A.write_text(C/"repack.vibe",source)
 A.write_text(C/"source.vibe",(m.stage_dir(0)/"source.vibe").read_text(encoding="utf-8"))
 if not PRIMARY.exists():
  run(C,["produce","--profile","files","--quality-profile","production16","--source",C/"repack.vibe",
     "--out",PRIMARY,"--export-dir",X,*inputs],C/"produce.log")
 A.write_json(C/"hmc-member-evidence.json",{**A.RIGHTS_JSON,"members":A.verify_hmc_members(PRIMARY,X,bank)})
def cutaway():
 assert A.section_bytes(LEAF,24)==FIELD.read_bytes()
 raw=A.identity_from_10d(LEAF)
 assert all(raw["has_"+t] for t in ("holo","cbld","sdfb","skl2"))
 topology=A.topology_probe(LEAF)
 crossings=A.proper_intersections(LEAF)
 assert A.no_edge_faults(topology) and not crossings["properCrossings"] and len(topology["components"])==2,topology
 topology.pop("pass",None)
 rig=A.section_bytes(LEAF,16)
 cbld=A.section_bytes(LEAF,8)
 count=unpack_from("<H",rig,8)[0]
 assert rig[:4]==b"SKL2" and cbld[:4]==b"CBLD" and count==5
 joint=[]
 for idx,iri in enumerate(m.CAVITIES):
  hashkey=0xcbf29ce484222325
  for byte in iri.encode(): hashkey=((hashkey^byte)*0x100000001b3)&0xffffffffffffffff
  word=(hashkey&0x0fffffffffffffff).to_bytes(8,"little")
  loci=[i for i in range(32,len(rig)-8) if rig[i:i+8]==word]
  assert len(loci)==1 and iri.encode() in cbld and unpack_from("<H",rig,loci[0]+8)[0]==idx+1
  joint.append({"iri":iri,"parent":idx+1,"offset":loci[0]})
 scoped=X/(m.FRAGMENTS[1]+".10d")
 auxiliary=X/(m.FRAGMENTS[1]+".sdfb")
 assert A.section_bytes(scoped,24)==auxiliary.read_bytes()
 pair=m.w.registration(LEAF,scoped)
 picks=[]
 for key,plane,idx in m.PLANES:
  source=LEAF if idx==0 else scoped
  path=X/"sections"/(key+".json")
  lumen,tissue,desc=v.descriptor(path,m.CAVITIES[idx],A.sha(source))
  source_shape=A.cut_contours(A.mesh_surface(source),plane,include_tissue=True)
  full_shape=A.cut_contours(A.mesh_surface(LEAF),plane,include_tissue=True)
  assert all(len(shape["cavities"])==1 and not shape["openVertices"] for shape in (source_shape,full_shape))
  assert all(abs(x-y)<1e-9 for x,y in zip(plane,desc["plane_abcd"]))
  assert abs(source_shape["cavities"][0]["areaMm2"]-full_shape["cavities"][0]["areaMm2"])<.05
  signed_source=FIELD if idx==0 else auxiliary
  measurement=physical.exact_centroid_filter(signed_source,source,plane)
  assert measurement["rawRendererTriangles"]==desc["lumen_triangles"]
  assert measurement["centroidsInsideNativeContour"]>=350 and measurement["offTargetComponents"]==0,measurement
  picks.append({"sectionKey":key,"plane_abcd":plane,"lumenIri":m.CAVITIES[idx],"source":A.pin(source),
    "descriptor":A.pin(path),"lumen_triangles":desc["lumen_triangles"],"wall_triangles":desc["cut_wall_triangles"],
    "nativeContour":source_shape,"primaryContour":full_shape,"verifiedGroups":[lumen,tissue],"physicalCentroidTest":measurement})
 vein_line=tuple(m.vessel_map(.5*__import__("math").sin(t*.09),t,.6*__import__("math").sin(t*.068))
  for t in (-34.4,-29,-23,-14,-6,0,5,14,23,29,34.4))
 bronchial_path=tuple((-.020-z,y,x) for x,y,z in (r["seedM"] for r in json.loads(
  m.AIR_SOURCE.with_name("section-controls.json").read_text(encoding="utf-8"))))
 assert len(bronchial_path)>5
 bronchial_path=((bronchial_path[0][0],bronchial_path[0][1],-.001),*bronchial_path,
   (bronchial_path[-1][0],bronchial_path[-1][1],bronchial_path[-1][2]+.001))
 signed=[
    {"iri":m.CAVITIES[0],"nativeOpenRoute":m.w.trace(FIELD,vein_line,.0032)},
    {"iri":m.CAVITIES[1],"nativeOpenRoute":m.w.trace(auxiliary,bronchial_path,.0029)}]
 negative=m.vessel_map(8.25,0,0)
 o,h,_,_,distance=A.read_field(FIELD)
 d=A.tetra_sample(negative,o,h,distance)
 assert d<0
 receipt={**A.RIGHTS_JSON,"identity":raw,"primaryTopology":topology,"properCrossings":crossings,
   "sourceRegistration":pair,"cavitySkl2":joint,"sections":picks,"routeEvidence":signed,
   "vascularWallSignControl":{"positionM":negative,"signedMetres":d}}
 A.write_json(C/"geometry-qualification.json",receipt)
 return receipt

def model():
 fields={"height_or_length_m":(.079,"Derived"),
   "body_mass_kg":(None,"Unknown"),"cortical_bmd_g_cm3":(None,"Unknown"),
   "kinematic_solver_regime":("Static section qualification","ModelAssumption"),
   "joint_swing_twist_limits":([0,0,0,0],"ModelAssumption"),
   "musculotendon_actuation_pathways":(None,"Unknown"),
   "multiscale_strata_l0_l6":(["L0","L1","L2","L3","L4","L5","L6QuantumPhysics"],"Derived")}
 _,_,lo,hi=A.mesh_sections(LEAF)
 fields["height_or_length_m"]=(hi[1]-lo[1],"Derived")
 parameter=[{"name":k,"value":e,"claim_basis":b} for k,(e,b) in fields.items()]
 loci=[]
 for i,iri in enumerate(m.CAVITIES):
  asset=LEAF if i==0 else X/(m.FRAGMENTS[1]+".10d")
  data=asset.read_bytes()
  table,count=unpack_from("<II",data,56)
  offset=next(unpack_from("<I",data,table+24*n+4)[0] for n in range(count) if data[table+24*n]==24)
  loci.append({"node_id":iri,"shape":"AnatomicalCavity","did":iri,"ontology_ref":s.TERMS[i*2+1][0],
    "stream_state":"LoadedHmcPayload","sdf_buffer_offset":offset,"ten_d_vector_ref":"outputs/"+asset.name})
 parameter.append({"name":"histological_boundary_description","value":"Source-derived bronchus intermedius and valve sinus gross contours",
    "claim_basis":"Described","references":[{"source_id":x[0],"kind":"bookmark_iri","observation_method":"Pinned BioPortal anatomical reference"} for x in s.TERMS]})
 request={"subject_class":"HumanAnatomy","asset_10d_path":str(LEAF),"fields":parameter,"shex_nodes":loci,
   "data_ttl":(C/"element.n3").read_text(encoding="utf-8"),"shapes_ttl":(C/"element.shacl.ttl").read_text(encoding="utf-8")}
 calls=[{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2024-11-05","capabilities":{},"clientInfo":{"name":m.PRODUCER,"version":"1"}}},
        {"jsonrpc":"2.0","method":"notifications/initialized"},
        {"jsonrpc":"2.0","id":2,"method":"tools/call","params":{"name":"synth_validate_model","arguments":request}}]
 plain=A.subprocess.run([str(A.SYNTH),"mcp"],cwd=H,env=dict(os.environ,SYNTH_INPUT_ROOT="C:/github",SYNTH_OUTPUT_ROOT=str(H)),
     input="\n".join(map(json.dumps,calls))+"\n",capture_output=True,encoding="utf-8",check=True,timeout=180)
 answer=next(r for line in plain.stdout.splitlines() if line.startswith("{") and (r:=json.loads(line)).get("id")==2)
 out=answer["result"]
 payload=out.get("structuredContent") or json.loads(out["content"][0]["text"])
 A.write_json(C/"model-validation.json",{**A.RIGHTS_JSON,"response":answer})
 A.write_json(C/"parameter-ledger.json",{**A.RIGHTS_JSON,"fields":parameter,"shexSamples":loci})
 assert payload["status"]=="pass",payload.get("qudt_and_citation_violations")

def output_checks():
 def preview():
  if not PREVIEW.exists():
   run(C,["preview","--asset",LEAF,"--out",PREVIEW,"--hmc",PRIMARY,"--asset-key","outputs/"+LEAF.name],C/"preview.log")
 def strict():
  STRICT.parent.mkdir(exist_ok=True)
  if not STRICT.exists():
   run(C,["produce","--reopen",PRIMARY,"--out",STRICT,"--export-dir",STRICT.parent/"export"],C/"reopen.log")
  assert A.sha(STRICT)==A.sha(PRIMARY)
 def native_files():
  result=json.loads(run(C,["verify-outputs",X]).stdout)
  assert result["overall_technical_status"]=="pass",result
  A.write_json(C/"verify-native.json",{**A.RIGHTS_JSON,**result})
 def supplementary():
  root=C/"supplementary"
  root.mkdir(exist_ok=True)
  for asset in sorted((X/"controls").glob("*.10d")):
   target=root/asset.stem
   if not target.exists(): run(C,["preview","--asset",asset,"--out",target],root/(asset.stem+".log"))
 with ThreadPoolExecutor(max_workers=7) as pool:
  tasks=[pool.submit(x) for x in (preview,strict,native_files,cutaway,model,supplementary,lambda:lod.inspect(LEAF,X),lambda:v.verify_controls(X))]
  for job in tasks: job.result()
 q.witness(C/"qualified-runtime-bytes",PRIMARY)
if __name__=="__main__":
 if "pack" in sys.argv:
  pack()
 if "checks" in sys.argv:
  output_checks()
