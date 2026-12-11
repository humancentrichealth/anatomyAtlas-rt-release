# Copyright (c) 2026 Timothy Charles Holborn
# CC BY-NC-ND 4.0 https://creativecommons.org/licenses/by-nc-nd/4.0/
"""Native input router execution and independent accessible control rehearsal."""
from html import escape
from html.parser import HTMLParser
from pathlib import Path
import json
import re
import author as m
import semantics as s
A=m.a
EVENTS=(
 ("tab",{"event_type":"key_chord","action_binding":"r07:focus-next"},"stage_4_semantic_input_map","r07:focus-next"),
 ("shift-tab",{"event_type":"key_chord","action_binding":"r07:focus-previous"},"stage_4_semantic_input_map","r07:focus-previous"),
 ("enter",{"event_type":"key_chord","action_binding":"r07:activate-aperture"},"stage_4_semantic_input_map","r07:activate-aperture"),
 ("space",{"event_type":"key_chord","action_binding":"r07:activate-aperture"},"stage_4_semantic_input_map","r07:activate-aperture"),
 ("toggle",{"event_type":"key_chord","action_binding":"r07:toggle-tissue-lumen"},"stage_4_semantic_input_map","r07:toggle-tissue-lumen"),
 ("escape",{"event_type":"key_chord","action_binding":"Escape"},"stage_1_system_shortcut","Escape"),
 ("hud-stop",{"event_type":"pointer_down","pointer_xy":[120,109],"hud_rects":[{"id":"aperture-button","x":100,"y":90,"width":70,"height":50,"filter":"stop"}],
   "action_binding":"r07:activate-aperture"},"aperture-button","aperture-button:r07:activate-aperture"),
 ("diegetic",{"event_type":"pointer_down","pointer_xy":[184,133],"diegetic_quad_bounds":[80,60,200,150],
   "action_binding":"r07:inspect-section"},"stage_3_diegetic_surface","r07:inspect-section"),
 ("gamepad",{"event_type":"gamepad_axis","axis_value":.08,"deadzone":.15,
   "action_binding":"r07:move-focus"},"stage_4_semantic_input_map","r07:move-focus"),
)
def native_inputs():
 rows=m.waveform(); files=[]
 for i,(case,args,_,_) in enumerate(EVENTS):
  vibe=re.sub(r'"([a-z_]+)":',r'\1:',json.dumps(args,separators=(",",":")))
  var="route_"+str(i)
  rows.append(f'let {var}=capability.invoke("hypermedia.layout.route_input_action",{vibe});')
  for part in ("consumed_by_id","dispatched_action"):
   files.append(f'{{key:"input/{case}-{part}.txt",kind:"text",text:{var}.{part}}}')
  rows.append(f'let propagates_{i}=if {var}.propagated_to_3d {{ "yes" }} else {{ "no" }};')
  files.append(f'{{key:"input/{case}-propagates.txt",kind:"text",text:propagates_{i}}}')
 text="\n".join(rows)+"\nlet mut asset={files:[\n"+",\n".join(files)+"\n]};\n"
 out=m.w.produce(m.RUN/"native-input-controls",text)
 result={}
 for name,args,stage,action in EVENTS:
  actual=[]
  for f in ("consumed_by_id","dispatched_action","propagates"):
   actual.append((out/"input"/(name+"-"+f+".txt")).read_text(encoding="utf-8"))
  assert actual==[stage,action,"yes" if name=="diegetic" else "no"],(name,actual)
  result[name]={"event":args,"consumedBy":actual[0],"action":actual[1],"propagatedTo3D":actual[2]=="yes"}
 A.write_json(m.HERE/"qualification/native-input-v2.json",{**A.RIGHTS_JSON,"morphism":"hypermedia.layout.route_input_action","results":result})
 return out,result
class Markup(HTMLParser):
 def __init__(self):
  super().__init__()
  self.buttons=[]
  self.status=None
 def handle_starttag(self,tag,attrs):
  a=dict(attrs)
  if tag=="button": self.buttons.append(a)
  if a.get("role")=="status": self.status=a
def descriptor(path,iri,known_sha):
 d=json.loads(path.read_text(encoding="utf-8"))
 assert d["source_sha256"]==known_sha
 groups=d["pick_groups"]
 lumen,=[g for g in groups if g["surface_region"]==2]
 tissue,=[g for g in groups if g["surface_region"]==1]
 assert lumen["iri"]==iri and tissue["iri"]!=iri
 assert lumen["index_count"]>=1050 and tissue["index_count"]>=600
 assert lumen["first_index"]>=tissue["first_index"]+tissue["index_count"]
 return lumen,tissue,d
def verify_controls(export):
 root=m.CANON
 buttons=[]
 for order,((key,plane,owner),label) in enumerate(zip(m.PLANES,s.LABELS),1):
  path=export/"sections"/(key+".json")
  name=m.SLUG if owner==0 else m.FRAGMENTS[1]
  source=export/(name+".10d")
  lumen,tissue,data=descriptor(path,m.CAVITIES[owner],A.sha(source))
  buttons.append({"id":key,"role":"button","name":label,"focusOrder":order,"planeAbcd":plane,
    "section":A.pin(path),"source":A.pin(source),"lumenIri":lumen["iri"],"tissueIri":tissue["iri"]})
 # The visible lab fixture uses native HTML button keyboard activation and a polite status region.
 content=f'''<!doctype html>
<html lang="en"><meta charset="utf-8"><title>R07 section controls qualification</title>
<!-- {A.RIGHTS} | {A.LICENSE} {A.LICENSE_IRI} -->
<style>body{{font:1rem system-ui;margin:2rem;max-width:48rem}}button{{display:block;margin:.75rem 0;min-height:44px}}button:focus-visible{{outline:3px solid #075c9e;outline-offset:3px}}</style>
<h1>Runtime section controls</h1>
<p id="instructions">Use Tab or Shift+Tab to move between sections. Press Enter or Space to select. Press T to switch between lumen and wall tissue. Escape clears the selection.</p>
<section aria-label="Section selection">
'''
 for row in buttons:
  content+=f'<button type="button" id="{row["id"]}" aria-label="{escape(row["name"])}" aria-describedby="instructions" aria-pressed="false">{escape(row["name"])}</button>\n'
 content+='''</section>
<p role="status" aria-live="polite" aria-atomic="true" id="selection-status">No section selected.</p>
<script>
const buttons = [...document.querySelectorAll("button")];
const status = document.getElementById("selection-status");
let selected = null;
let region = "Lumen.";
function announce() {
 status.textContent = selected ? selected.textContent + " selected. " + region : "No section selected.";
}
for (const button of buttons) button.addEventListener("click", () => {
 for (const control of buttons) control.setAttribute("aria-pressed", String(control === button));
 selected = button;
 announce();
});
document.addEventListener("keydown", (event) => {
 if (selected && event.key.toLowerCase() === "t") {
  region = region === "Lumen." ? "Wall tissue." : "Lumen.";
  announce();
 }
 if (event.key === "Escape") {
  for (const button of buttons) button.setAttribute("aria-pressed", "false");
  selected = null;
  announce();
 }
});
</script></html>
'''
 html=root/"visitor-controls.html"
 A.write_text(html,content)
 parser=Markup()
 parser.feed(html.read_text(encoding="utf-8"))
 assert [x["id"] for x in parser.buttons]==[x["id"] for x in buttons]
 assert [x["aria-label"] for x in parser.buttons]==[x["name"] for x in buttons]
 assert all(x["type"]=="button" and x["aria-describedby"]=="instructions" and x["aria-pressed"]=="false" for x in parser.buttons)
 assert parser.status["aria-live"]=="polite" and parser.status["aria-atomic"]=="true"
 input_report=json.loads((m.HERE/"qualification/native-input-v2.json").read_text(encoding="utf-8"))["results"]
 cursor=-1
 active=None
 mode="lumen"
 replay=[]
 def route(case):
  nonlocal cursor,active,mode
  action=input_report[case]["action"]
  if action=="r07:focus-next":
   cursor=(cursor+1)%len(buttons)
  if action=="r07:focus-previous":
   cursor=(cursor-1)%len(buttons)
  if action=="r07:activate-aperture" and cursor>=0:
   active=buttons[cursor]
  if action=="r07:toggle-tissue-lumen" and active:
   mode="tissue" if mode=="lumen" else "lumen"
  if action=="Escape":
   active=None
  if active:
   status=active["name"]+" selected. "+("Lumen." if mode=="lumen" else "Wall tissue.")
  else:
   status="No section selected."
  replay.append({"nativeEvent":case,"focus":buttons[cursor]["id"] if cursor>=0 else None,
    "selection":active["id"] if active else None,
    "chosenIri":active[mode+"Iri"] if active else None,"statusText":status})
 for case in ("tab","enter","toggle","tab","space","shift-tab","escape","gamepad"):
  route(case)
 assert replay[1]["chosenIri"]==buttons[0]["lumenIri"]
 assert replay[2]["chosenIri"]==buttons[0]["tissueIri"]
 assert replay[4]["selection"]==buttons[1]["id"]
 assert replay[5]["focus"]==buttons[0]["id"] and replay[6]["selection"] is None
 assert replay[6]["focus"]==replay[7]["focus"] and replay[7]["selection"] is None
 receipt={**A.RIGHTS_JSON,"nativeRouter":A.pin(m.HERE/"qualification/native-input-v2.json"),"html":A.pin(html),
   "controls":buttons,"keyboardAndTextRehearsal":replay,"WCAGTargets":s.WCAG,
   "scope":"Offline native action routing plus parsed HTML controls and simulated selection state. Browser, screen reader and accessibility conformance remain open."}
 A.write_json(root/"visitor-accessibility-qualification.json",receipt)
 return receipt
if __name__=="__main__":
 print(native_inputs()[0],flush=True)
