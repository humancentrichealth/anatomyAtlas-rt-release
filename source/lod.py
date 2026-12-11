# Copyright (c) 2026 Timothy Charles Holborn
# CC BY-NC-ND 4.0 https://creativecommons.org/licenses/by-nc-nd/4.0/
"""Inspect actual native HOLO coefficients and test deterministic cutoff routing."""
from math import sin, cos
from hashlib import sha256
from struct import unpack_from
import json
import author as m
A=m.a
ORDERS=(0,2,4,8,12)
def type_payload(path,target):
 mid=A.section_bytes(path,15)
 assert mid[:4]==b"MID2"
 matches=[]
 for at in range(112,len(mid),48):
  if unpack_from("<H",mid,at+8)[0]==target:
   section=unpack_from("<I",mid,at+20)[0]
   start,size=unpack_from("<QQ",mid,at+28)
   matches.append(A.section_bytes(path,section)[start:start+size])
 assert len(matches)==1
 return matches[0]
def crc(data):
 total=0xffffffff
 for byte in data:
  total^=byte
  for _ in range(8):
   total=(total>>1)^(0x82f63b78 if total&1 else 0)
 return total^0xffffffff
def decode(path):
 holo=type_payload(path,0x306)
 magic,ver,flags,segment_count,wave_count,order,steps,material,proxy=unpack_from("<4sHHHH4B",holo,0)
 assert magic==b"HOLO" and ver==1 and len(holo)==64*(1+segment_count+wave_count)
 assert crc(holo[:60])==unpack_from("<I",holo,60)[0] and crc(holo[64:])==unpack_from("<I",holo,56)[0]
 segments=[]
 for i in range(segment_count):
  at=64*(i+1)
  segments.append({"position":unpack_from("<3e",holo,at),"xz":unpack_from("<2e",holo,at+10),
     "extent":unpack_from("<e",holo,at+24)[0],"coefficients":unpack_from("<12b",holo,at+32)})
 return {"path":A.pin(path),"holoSha256":sha256(holo).hexdigest(),"headerAndPayloadCrc32cPass":True,
   "maxOrder":order,"segments":segments,"recordCount":segment_count,"proxy":proxy,"headerRaymarchStepLimit":steps}
def evaluate(segments,cutoff):
 # Evaluate the pinned kernel's zero-growth, time-zero harmonic term on a shared angular/radial probe grid.
 return tuple(
   sum((v/127)*.08*sin((i+1)*r)/(1+(i+1)*r)*cos((i+1)*theta-2.3999632*h)
    for i,v in enumerate(row["coefficients"][:cutoff]))
   for row in segments
   for r,theta,h in ((.031,.2,.004),(.12,.61,.012),(.18,1.1,.006),(.24,1.95,.015)))
def inspect(primary,out):
 model=decode(primary)
 tested=[]
 for part in ("venous","bronchial"):
  path=out/"harmonic"/(part+".10d")
  fitted=decode(path)
  coefficients=fitted.pop("segments")
  nonzero=sum(1 for row in coefficients for k in row["coefficients"] if k)
  assert nonzero>0 and any(any(x for x in r["coefficients"][2:]) for r in coefficients)
  values={k:evaluate(coefficients,k) for k in ORDERS}
  response=[]
  for k,v in values.items():
   response.append({"cutoff":k,"evaluationSamples":len(v),
      "sampleDigest":sha256(json.dumps(v,separators=(',',':')).encode()).hexdigest(),
      "maxAbsoluteDisplacementSourceMetres":max(map(abs,v))/m.FITTED_SCALE,
      "maxDeltaFromK2SourceMetres":max(abs(x-y) for x,y in zip(values[2],v))/m.FITTED_SCALE})
  assert len({p["sampleDigest"] for p in response})>=4
  tested.append({**fitted,"name":part,"fitToSpecimenScale":1/m.FITTED_SCALE,"nonzeroNativeCoefficients":nonzero,
                 "cutoffTests":response})
 public={**A.RIGHTS_JSON,"primaryNativeHeader":{k:v for k,v in model.items() if k!="segments"},"fittedControls":tested,
         "scope":"CPU evaluation of the actual native HOLO mode records in registered normalized frames. Strict GPU raymarch appearance and physical aperture preservation across GPU LODs remain open."}
 A.write_json(m.CANON/"lod-qualification.json",public)
 return public
