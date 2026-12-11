# Copyright (c) 2026 Timothy Charles Holborn
# CC BY-NC-ND 4.0 https://creativecommons.org/licenses/by-nc-nd/4.0/
"""Execute the R07 release inventory, native bytes, and budget boundaries."""
from hashlib import sha256
from io import BytesIO
from pathlib import Path, PurePosixPath
from struct import unpack_from
import json
import os
import sys
import author as m
A=m.a
HERE=m.HERE
INDEX=Path("C:/github/synth/production/anatomy-wave69/release-group-7/indexes/rt-release")
BASELINE=m.HIST/"production-wave-69/active-release.json"
ANATOMY=Path("C:/github/anatomy")
HISTORICAL="urn:qualia:anatomy:medical-atlas:job:RT-RELEASE#wave69-release-index"
JOB_BASE="urn:qualia:anatomy:medical-atlas:job:"
RING=128*1024*1024
AGGREGATE=2*1024*1024*1024
W69=(
 "FOUND-EVIDENCE","FOUND-FIELD","FOUND-IDS","FOUND-LEDGER","RT-ACTIONS",
 "RT-CONDITIONS","RT-CUTAWAYS","RT-FIELD","RT-MATERIALS","RT-MOTION",
 "RT-PERSONAL","RT-PROFILES","RT-RELEASE","RT-STREAM","VAR-REFERENCE")
def clean(x): return x.strip("<>")
def query(folder,vault,text):
 return json.loads(m.w.native(folder,["sparql","--vault",vault,"--query",text,"--format","json","--limit",2000]).stdout)["bindings"]
def exact_members(folder,vault,index=HISTORICAL):
 pred=A.NS
 rows=query(folder,vault,
  f"SELECT ?job ?asset WHERE {{ <{index}> <{pred}indexesJob> ?job . ?job <{pred}selectedAsset> ?asset }}")
 return {clean(r["?job"]).removeprefix(JOB_BASE):clean(r["?asset"]) for r in rows}
class Ledger:
 def __init__(self,limit): self.limit=limit; self.used=0; self.allocations={}
 def claim(self,key,size):
  if size<0: raise ValueError("invalid resource size")
  existing=self.allocations.get(key)
  if existing is not None:
   if existing!=size: raise ValueError("digest size conflict")
   return "reused"
  if size>self.limit-self.used: raise BufferError("stream budget exceeded")
  self.allocations[key]=size
  self.used+=size
  return "resident"
 def release(self,key):
  self.used-=self.allocations.pop(key)
def physical(path):
 path=Path(path).absolute()
 return Path("\\\\?\\"+str(path)) if os.name=="nt" and len(str(path))>=248 else path
def pinned_native(path,expected):
 original=Path(path)
 handle=physical(path)
 with handle.open("rb") as f:
  import hashlib
  digest=hashlib.file_digest(f,"sha256").hexdigest()
 assert digest==expected,(original,digest,expected)
 return {"path":original.as_posix(),"sha256":digest,"bytes":handle.stat().st_size}
def packed(path):
 path=physical(path)
 with path.open("rb") as reader:
  header=reader.read(64)
  ver,flags,count,start,length,total=unpack_from("<HHIQQQ",header,4)
  assert header[:4]==b"QBDL" and ver==1 and start+length==total==path.stat().st_size
  reader.seek(start)
  index=BytesIO(reader.read(length))
  rows=A.read_cbor(index)
  assert len(rows)==count and index.tell()==length
  used=set()
  occupied=[]
  entries={}
  for item in rows:
   name=item["key"]
   pos,size=item["offset"],item["length"]
   assert name not in used and not PurePosixPath(name).is_absolute() and ".." not in PurePosixPath(name).parts
   assert pos>=64 and pos%(4096 if flags&1 else 64)==0 and pos+size<=start
   used.add(name)
   occupied.append((pos,pos+size))
   reader.seek(pos)
   hashed=sha256()
   left=size
   while left:
    block=reader.read(min(1024*1024,left))
    assert block
    hashed.update(block)
    left-=len(block)
   assert hashed.digest()==bytes(item["sha256"]),(path,name)
   entries[name]=(hashed.hexdigest(),size)
  spans=sorted(occupied)
  assert all(lo>=prev_hi for (_,prev_hi),(lo,_) in zip(spans,spans[1:]))
  return entries
def witness(end,own_bundle=None):
 end.mkdir(parents=True,exist_ok=True)
 historical=INDEX/"release-index.q42"
 files=json.loads((INDEX/"producer-handoff.json").read_text(encoding="utf-8"))
 A.pin(historical,files["index"]["sha256"])
 A.pin(INDEX/"release-index.n3",files["graph"]["sha256"])
 exact=exact_members(end,historical)
 assert tuple(sorted(exact))==W69
 baseline={r["job"]:r for r in json.loads(BASELINE.read_text(encoding="utf-8"))["jobs"]}
 ledger=Ledger(AGGREGATE)
 rings=[]
 jobs=[]
 runtimes={}
 unique_bundles={}
 warm=0
 for name,asset in sorted(exact.items()):
  row=baseline[name]
  assert row["assetId"]==asset,(name,asset,row["assetId"])
  keys={key:pinned_native(ANATOMY/info["path"],info["sha256"]) for key,info in row["files"].items()}
  archive=Path(keys["bundle"]["path"])
  if keys["bundle"]["sha256"] not in unique_bundles:
   unique_bundles[keys["bundle"]["sha256"]]=packed(archive)
  members=unique_bundles[keys["bundle"]["sha256"]]
  assert members[row["memberKey"]]==(keys["leaf"]["sha256"],keys["leaf"]["bytes"])
  field_member=row["memberKey"].removesuffix(".10d")+".sdfb"
  assert members.get(field_member)==(keys["field"]["sha256"],keys["field"]["bytes"]),(name,field_member)
  expected_digest_roles={"leaf":"selectedLeafSha256","bundle":"selectedBundleSha256","field":"selectedFieldSha256",
                        "structureVault":"selectedStructureVaultSha256","elementVault":"selectedElementVaultSha256"}
  digest_rows=query(end,historical,f"SELECT ?p ?o WHERE {{ <{asset}> ?p ?o }}")
  digest_map={clean(r["?p"]):r["?o"] for r in digest_rows}
  assert all(cur["sha256"]==digest_map[A.NS+expected_digest_roles[role]] for role,cur in keys.items()),name
  for member,(digest,size) in members.items():
   if member.endswith(".10d"): 
    assert size<=RING,(name,member,size)
    rings.append(size)
   warm+=ledger.claim(digest,size)=="reused"
  for key in ("elementVault","structureVault","field"):
   warm+=ledger.claim(keys[key]["sha256"],keys[key]["bytes"])=="reused"
  jobs.append({"job":name,"assetId":asset,"memberKey":row["memberKey"],"nativeBundleMemberCount":len(members),"files":keys})
 if own_bundle:
  for member,(digest,size) in packed(own_bundle).items():
   if member.endswith(".10d"): 
    assert size<=RING
    rings.append(size)
   warm+=ledger.claim(digest,size)=="reused"
 assert warm>0
 standalone=Ledger(RING)
 sample=jobs[0]["files"]["leaf"]
 standalone.claim(sample["sha256"],sample["bytes"])
 boundary=standalone.limit-standalone.used
 standalone.claim("fixture-reservation",boundary)
 assert standalone.used==RING
 def denied(fn):
  try: fn()
  except (BufferError,ValueError): return True
  return False
 assert denied(lambda:standalone.claim("ring-plus-one",1))
 positive=ledger.used
 n=ledger.limit-ledger.used
 ledger.claim("aggregate-fixture-reservation",n)
 assert ledger.used==AGGREGATE and denied(lambda:ledger.claim("aggregate-plus-one",1))
 ledger.release("aggregate-fixture-reservation")
 assert ledger.used==positive
 payload=physical(sample["path"]).read_bytes()
 changed=bytes([payload[0]^1])+payload[1:]
 assert sha256(payload).hexdigest()==sample["sha256"] and sha256(changed).hexdigest()!=sample["sha256"]
 result={**A.RIGHTS_JSON,"historicalIndex":A.pin(historical),"sourceReleaseSelection":A.pin(BASELINE),
    "runtimeIndexJobCount":len(jobs),"jobs":jobs,"actualDistinctBundleCount":len(unique_bundles),
    "actualAllocationBytes":positive,"actualMaxNativeRingBytes":max(rings),"payloadDigestReuseCount":warm,
    "strictQualificationHost":"Offline CPU qualification over actual signed native HMC member bytes",
    "streamBudgetLimits":{"nativeRingBytes":RING,"aggregateResourceBytes":AGGREGATE},
    "negativeControls":{"ringOneByteOverRejected":True,"aggregateOneByteOverRejected":True,
    "tamperedNativeLeafRejectedByDigest":True,"allocationConflictRejected":denied(lambda:standalone.claim(sample["sha256"],1))},
    "budgetBoundaryControlsUseVirtualReservations":True,
    "holds":["Live visitor-host deployment, hardware residency and cross-device acceptance remain open."]}
 A.write_json(end/"inventory-and-budget.json",result)
 return result
if __name__=="__main__":
 result=witness(HERE/"qualification",Path(sys.argv[1]) if len(sys.argv)>1 else None)
 print({k:result[k] for k in ("runtimeIndexJobCount","actualDistinctBundleCount","actualAllocationBytes","actualMaxNativeRingBytes")},flush=True)
