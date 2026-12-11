# Copyright (c) 2026 Timothy Charles Holborn
# CC BY-NC-ND 4.0 https://creativecommons.org/licenses/by-nc-nd/4.0/
"""R07 native configuration and release qualification authoring."""
from pathlib import Path
import importlib.util
import sys
import json
import os
from concurrent.futures import ThreadPoolExecutor
from math import cos, sin, exp, pi, sqrt
sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location("native_golden_support","C:/github/synth/production/anatomy-wave70/dev-variants-congenital-r2/author.py")
w=importlib.util.module_from_spec(spec)
spec.loader.exec_module(w)
a=w.a
b=w.b
w.HERE=HERE
ASSET="urn:qualia:anatomy:medical-atlas:release:runtime:r07-visitor-runtime-sectioning-lod-streaming-budget-and-accessibility-qualification-envelope-skl2:r5"
SLUG=ASSET.split(":")[-2]
JOB="RT-RELEASE"
PRODUCER="w84-p3-rt-release-visitor-envelope"
FRAGMENTS=("runtime-qualification-vascular-lumen","runtime-qualification-bronchial-lumen")
CAVITIES=tuple(ASSET+"#"+k for k in FRAGMENTS)
WALLS=tuple(ASSET+"#"+k for k in ("runtime-test-tissue","registered-bronchial-tissue"))
PLANES=(
 ("coronal-runtime-lod-gate",[0,0,1,-.01205],1),
 ("axial-picking-aperture-gate",[0,1,0,.041],0),
 ("sagittal-streaming-budget-gate",[1,0,0,-.039],0),
)
RUN=HERE/os.environ.get("W84_P3_NATIVE","native-a")
CANON=HERE/"canonical"
FITTED_SCALE=32
HIST=Path("C:/github/anatomy/working/medical-atlas")
P6=Path("C:/github/synth/production/anatomy-wave68/rt-field-holo-apertures-r2/author.py")
import re
prefix=P6.read_text(encoding="utf-8")
AIR_SOURCE=Path("C:/github/synth/production/anatomy-wave28/respiratory/bronchus-intermedius/r1/src/intermedius.vibe")
def waveform():
 return [a.HEADER.replace("# ","// "),'requires [capability("capability.invoke")];']
def lo(name,points,caps=False):
 return a.loft_invoke(name,a.vibe_sections(points),interpolation="linear",caps=caps,samples=2)
def airway(rows,scale=1):
 raw=AIR_SOURCE.read_text(encoding="utf-8")
 source=json.loads(re.search(r"sections:\s*(\[.*?\]),\s*interpolation",raw,re.S).group(1))
 rings=[[(scale*(-z-.020),scale*y,scale*x) for x,y,z in ring] for ring in source]
 rows.append(lo("bronchial_native_sleeve",rings))
 rows.append(f'let bronchial=capability.invoke("hypermedia.manifold.solidify",{{mesh:bronchial_native_sleeve,thickness:{.00125*scale},offset:0.0}});')
def vessel_map(x,y,z,scale=1):
 t=2**-.5
 return (scale*(.039+t*(x+y)*.001),scale*(-.041+t*(y-x)*.001),scale*(-.027+z*.001))
def vein(rows,scale=1):
 frames={}
 for inner in (False,True):
  transit=[]
  for y in [-33,-28,-23,-18,-13,-9,-6,-4,-2.4,-1,0.2,1.6,3.0,4.6,6.5,9,13,18,23,28,33]:
   crest=exp(-(y/9)**2)
   rx=(5.6+1.05*crest if inner else 8.7+1.50*crest)
   rz=(6.2+1.17*crest if inner else 9.8+1.42*crest)
   ring=[]
   for k in range(72):
    u=-pi/2+2*pi*k/72
    fold=0
    if inner:
     fold=2.15*max(0,sin(u))**4*exp(-((y-1.9)/2.7)**2)+2.17*max(0,-sin(u))**4*exp(-((y+.4)/2.9)**2)
    ring.append((rx*cos(u)+.65*sin(y*.09),y,-(rz-fold)*sin(u)+.6*sin(y*.068)))
   transit.append(ring)
  frames[inner]=transit
  rows.append(lo("vein_inner" if inner else "vein_outer",
    [[vessel_map(*p,scale) for p in (ring if inner else reversed(ring))] for ring in transit]))
 for i,k in ((0,"entry"),(-1,"exit")):
  aa=frames[False][i]
  bb=frames[True][i]
  rows.append(lo(k+"_lip",[[vessel_map(*p,scale) for p in reversed(ring)] for ring in ((bb,aa) if i==0 else (aa,bb))]))
 rows.extend(a.as_mesh("venous",("vein_outer","vein_inner","entry_lip","exit_lip")))
def geometry(scope=None,scale=1):
 rows=waveform()
 if scope in (None,"vein"): vein(rows,scale)
 if scope in (None,"bronchial"): airway(rows,scale)
 if scope is None:
  rows.extend(a.as_mesh("composite",("venous","bronchial")))
 return rows
def raw():
 rows=geometry()
 entries={}
 for key in ("venous","bronchial","composite"):
  rows.append(a.compile_mesh(key+"_asset",key,ASSET+"#"+key))
  entries[key+".10d"]=key+"_asset"
 return w.produce(RUN/"geometry",a.file_bank(rows,entries))
if __name__=="__main__" and "probe" in sys.argv:
 print(raw(),flush=True)

def rig():
 records=[]
 labels=(ASSET+"#release-test-fixture",ASSET+"#vascular-chart",ASSET+"#bronchial-chart",*CAVITIES)
 for role,parent in zip(labels,(None,0,0,1,2)):
  link=f"parent:{parent}," if parent is not None else ""
  records.append(f'{{iri:"{role}",{link}swing_twist_rad:[0,0,0,0],solver_regime:0,cortical_bmd_mg_cm3:0,trabecular_bv_tv:0,bone_length_m:0,segment_mass_kg:0,epistemic_tier:6,observation_method:0,confidence_q8:170,flags:0,provenance_assertion_idx:0}}')
 return 'let rigged=capability.invoke("hypermedia.kinetics.compile_skl2_rig",{source:sealed.asset,joints:['+",".join(records)+']});'
def stage_dir(i): return RUN/("field-"+str(i))
def field(i):
 rows=geometry(None if i==0 else "bronchial")
 mesh="composite" if i==0 else "bronchial"
 rows.append(f'''let sealed=capability.invoke("hypermedia.manifold.seal_sdf_brick_10d",{{
  mesh:{mesh},entity_iri:"{ASSET}",wall_iri:"{WALLS[i]}",lumen_iri:"{CAVITIES[i]}",
  resolution:{56 if i==0 else 48},padding:0.003,narrow_band_voxels:4.0
 }});''')
 target="sealed.asset"
 if i==0:
  rows.append(rig())
  target="rigged.container_10d"
 stem=SLUG if i==0 else FRAGMENTS[1]
 entries={stem+".10d":target,stem+".sdfb":"sealed.field"}
 for j,(name,plane,index) in enumerate(PLANES):
  if i==index:
   rows.append(f'let cut_{j}=capability.invoke("hypermedia.manifold.configure_interactive_cutaway",{{source:{target},plane_abcd:{plane}}});')
   entries["sections/"+name+".json"]=f"cut_{j}.descriptor"
   chart="venous" if i==0 else "bronchial"
   origin=[-float(plane[3])*v for v in plane[:3]]
   rows.append(a.cut_vibe(f"control_{j}",chart,origin,plane[:3]))
   rows.append(a.compile_mesh(f"control_asset_{j}",f"control_{j}",ASSET+"#"+name))
   entries["controls/"+name+".10d"]=f"control_asset_{j}"
 return w.produce(stage_dir(i),a.file_bank(rows,entries))
def fit_dir(): return RUN/"native-harmonic-fit"
def fit():
 rows=geometry(scale=FITTED_SCALE)
 entries={}
 for part in ("venous","bronchial"):
  rows.append(f'let fitted_{part}=capability.invoke("hypermedia.manifold.fit_holographic_v2",{{mesh:{part},entity_iri:"{ASSET}#normalized-{part}-harmonic-fit"}});')
  entries["harmonic/"+part+".10d"]="fitted_"+part
 return w.produce(fit_dir(),a.file_bank(rows,entries))
if __name__=="__main__" and "fields" in sys.argv:
 with ThreadPoolExecutor(max_workers=3) as pool:
  calls=[pool.submit(field,i) for i in (0,1)]+[pool.submit(fit)]
  for task in calls: print(task.result(),flush=True)

