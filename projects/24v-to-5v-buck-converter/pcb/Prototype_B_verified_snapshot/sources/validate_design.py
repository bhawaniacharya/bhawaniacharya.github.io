import json,hashlib,math,csv,xml.etree.ElementTree as ET
from pathlib import Path
import pcbnew as pcb
out=Path(__file__).resolve().parent.parent;stem='Power_Module_Prototype_B';r=ET.parse(out/'netlist.xml').getroot();actual={};nodes={};tests=[]
for n in r.findall('nets/net'):
 name=n.get('name').lstrip('/');nodes[name]=set()
 for p in n.findall('node'):k=p.get('ref')+'.'+p.get('pin');actual[k]=name;nodes[name].add(k)
def check(name,ok,details=''):tests.append(dict(check=name,passed=bool(ok),details=details))
contract={1:'VIN_FILTERED',2:'VIN_FILTERED',3:'VIN_FILTERED',4:'CBOOT',5:'SW_BOOT',6:'AGND',8:'AGND',9:'VIN_FILTERED',11:'ISNS',12:'VOUT_5V1',13:'CONFIG',14:'RT',15:'COMP',16:'FB',17:'AGND',18:'VDDA',19:'VCC',20:'SW',21:'SW',22:'SW',23:'PGND',24:'PGND',25:'PGND',26:'PGND',27:'VIN_FILTERED',28:'VIN_FILTERED',29:'VIN_FILTERED',30:'PGND'}
for pin,net in contract.items():check(f'LM70880 pin {pin}: {net}',actual.get('U1.'+str(pin))==net)
for p in ['U1.7','U1.10','D2.3']:
 n=actual.get(p,'');check(p+' isolated NC',n.startswith('unconnected-') and nodes.get(n)=={p})
check('Series diode A=1 at fused input, K=2/tab at protected rail',actual.get('D2.1')=='VIN_FUSED' and actual.get('D2.2')=='VIN_PROTECTED')
check('MOSFET and gate network removed',not any(k.split('.')[0] in {'Q1','D1','R9','R10'} for k in actual))
check('Internal compensation 100k connection',nodes.get('COMP')=={'U1.15','R1.2'} and actual.get('R1.1')=='VDDA')
check('Quiet analog return membership',nodes.get('AGND')=={'U1.6','U1.8','U1.17','C7.2','R2.1','R3.1','R6.1','NT1.1'})
check('Feedback divider has no 47uF capacitor',nodes.get('FB')=={'U1.16','R5.1','R6.2'})
check('All output capacitors to output and PGND',all(actual.get(c+'.1')=='VOUT_5V1' and actual.get(c+'.2')=='PGND' for c in ['C9','C13','C14','C15','C19']))
check('Kelvin current sense contract',nodes.get('ISNS')=={'L1.2','R4.1','U1.11'} and actual.get('U1.12')=='VOUT_5V1')
check('Bootstrap has 1R series and dedicated SW4 return',nodes.get('CBOOT')=={'U1.4','R11.1'} and nodes.get('BOOT_R')=={'R11.2','C8.1'} and nodes.get('SW_BOOT')=={'U1.5','C8.2'})
check('Connectors have correct polarity',all(actual.get(p)==n for p,n in {'J1.1':'VIN_IN','J1.2':'PGND','J2.1':'VOUT_5V1','J2.2':'PGND'}.items()))
values={c.get('ref'):c.findtext('value') for c in r.findall('components/comp')}
expected={'L2':'1uH','L1':'3.3uH','C12':'47u / 100V','C10':'47u / 100V','C1':'10u / 100V','C3':'10u / 100V','C2':'100n / 100V','C4':'4.7u / 16V','C7':'100n / 16V','C8':'47n / 25V','C9':'47u / 10V','C13':'100n / 10V','C14':'4.7u / 10V','C15':'47u / 10V','C19':'47u / 10V','R7':'0R / 1W','R1':'100k / 1%','R2':'29.4k / 1%','R3':'54.9k / 1%','R5':'54.9k / 0.1%','R6':'10.2k / 0.1%','F1':'T2A / 125VDC','CR1':'SM8S33CA-Q','D2':'STPS5H100B'}
for ref,val in expected.items():check('Revised value '+ref,values.get(ref)==val,str(values.get(ref)))
b=pcb.LoadBoard(str(out/(stem+'.kicad_pcb')));fps={f.GetReference():f for f in b.GetFootprints()};errors=[];mpnerrors=[]
parts={p['ref']:p for p in json.loads((out/'sources/parts.json').read_text())}
for ref,f in fps.items():
 if ref.startswith('H'):continue
 for p in f.Pads():
  if not p.GetNumber():continue
  k=ref+'.'+p.GetNumber();got=p.GetNetname().lstrip('/')
  if actual.get(k)!=got:errors.append([k,actual.get(k),got])
 for field in f.GetFields():
  if field.GetName()=='MPN' and field.GetText()!=parts[ref]['mpn']:mpnerrors.append([ref,field.GetText(),parts[ref]['mpn']])
check('Every numbered physical pad matches schematic',not errors,str(errors))
check('Schematic/BOM/PCB MPN fields agree',not mpnerrors,str(mpnerrors))
check('DPAK physical pads A=1 K/tab=2 NC=3', {p.GetNumber() for p in fps['D2'].Pads() if p.GetNumber()}=={'1','2','3'})
check('Four copper layers and continuous PGND reference on In1',b.GetCopperLayerCount()==4 and any(z.GetLayer()==pcb.In1_Cu and z.GetNetname()=='/PGND' for z in b.Zones()))
check('Only intended ground net tie',sorted(f.GetReference() for f in b.GetFootprints() if f.IsNetTie())==['NT1'])
check('Diode cathode copper area present',any(z.GetLayer()==pcb.F_Cu and z.GetNetname()=='/VIN_PROTECTED' for z in b.Zones()))
check('Routing planner no failed connections',json.loads((out/'routing_failures.json').read_text())==[])
e=json.loads((out/'ERC_final.json').read_text());d=json.loads((out/'DRC_final.json').read_text())
check('ERC no reported errors or warnings',not any(s['violations'] for s in e['sheets']))
for k in ['violations','unconnected_items','schematic_parity']:check('DRC '+k+' empty',d[k]==[])
presentation_ref=json.loads((out/'sources/connected_reference.json').read_text())
check('Connected presentation preserves every named net and pin', {k:sorted(v) for k,v in nodes.items()}==presentation_ref['nets'])
check('PCB file unchanged by schematic presentation edit',hashlib.sha256((out/(stem+'.kicad_pcb')).read_bytes()).hexdigest()==presentation_ref['pcb_sha256'])
calc={'output_voltage_nominal_V':.8*(1+54.9/10.2),'switching_frequency_nominal_Hz':1e9/(45*54.9+53),'input_ceramic_nominal_uF':20.1,'post_filter_bulk_nominal_uF':47,'output_capacitance_nominal_uF':3*47+4.7+.1,'input_current_at_18V_5A_90pct_eff_A':5.106*5/(18*.9),'diode_loss_model_1p65A_W':.51*1.65+.02*1.65**2}
res={'scope':'Static CAD verification only; no powered hardware or measured stability/thermal/EMI validation','passed':sum(t['passed'] for t in tests),'failed':sum(not t['passed'] for t in tests),'checks':tests,'nominal_estimates_not_measurements':calc,'sha256':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in [out/(stem+'.kicad_sch'),out/(stem+'.kicad_pcb'),out/'BOM.csv']}}
(out/'Final_verification.json').write_text(json.dumps(res,indent=2))
print(f"{res['passed']} checks passed; {res['failed']} failed")
for t in tests:
 if not t['passed']:print(t)
raise SystemExit(bool(res['failed']))
