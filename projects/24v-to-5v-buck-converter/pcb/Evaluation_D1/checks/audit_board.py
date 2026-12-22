from pathlib import Path
import sys,csv,json,xml.etree.ElementTree as ET
import pcbnew as p
B=Path(__file__).parents[1];sys.path.insert(0,str(B));from cadutil import *
b=p.LoadBoard(str(B/'Power_Evaluation.kicad_pcb'));fs={f.GetReference():f for f in b.GetFootprints()};nl=ET.parse(B/'checks/netlist.xml').getroot();node_net={}
for n in nl.find('nets'):
 for q in n.findall('node'):node_net[(q.get('ref'),q.get('pin'))]=n.get('name')
rows=[]
def ck(name,ok,evidence):rows.append((name,'PASS' if ok else 'FAIL',str(evidence)))
def n(r,pin):return next(q for q in fs[r].Pads() if q.GetNumber()==str(pin)).GetNetname()
comps={c.get('ref'):c for c in nl.find('components')}
ck('Schematic components all present',set(comps)=={r for r in fs if not r.startswith('H')},str(len(comps))+' electrical components')
for ref,c in comps.items():
 f=fs[ref];ck(ref+' footprint identity',f.GetFPIDAsString()==c.findtext('footprint'),f.GetFPIDAsString())
 for q in f.Pads():
  if (ref,q.GetNumber()) in node_net:ck(ref+'.'+q.GetNumber()+' pad net',q.GetNetname()==node_net[(ref,q.GetNumber())],q.GetNetname())
ck('Four copper layers',b.GetCopperLayerCount()==4,b.GetCopperLayerCount())
ck('Board width/height',all(abs(a-e)<.1 for a,e in zip([p.ToMM(b.GetBoardEdgesBoundingBox().GetWidth()),p.ToMM(b.GetBoardEdgesBoundingBox().GetHeight())],[80,55])),'80 x 55 mm nominal')
ck('MOS default link fitted',not fs['R114'].IsDNP(),'R114 fit')
ck('Diode link DNP',fs['R115'].IsDNP(),'R115 do not populate')
ck('Two selector outputs common',n('R114',2)==n('R115',2)==n('L101',1),'VIN_PROTECTED')
ck('Selector inputs distinct',n('R114',1)!=n('R115',1),str((n('R114',1),n('R115',1))))
ck('Diode anodes tied',n('D102',1)==n('D102',2)==n('F101',2),n('D102',1))
ck('Diode cathode to its selector',n('D102','K')==n('R115',1),n('D102','K'))
ck('Damping capacitor in series with R103',n('R103',1)==n('U101',1) and n('R103',2)==n('C102',1) and n('C102',2)=='GND','R103 installed 0 ohm; ESR unqualified')
ck('SW4 bootstrap local',n('U101',5)==n('C108',2) and n('U101',5)!=n('L102',1),n('U101',5))
ck('Three SW power pins common',len({n('U101',q) for q in [20,21,22]}|{n('L102',1)})==1,n('L102',1))
ck('All VIN pins common',len({n('U101',q) for q in [1,2,3,27,28,29]})==1,n('U101',1))
ck('PGND pads on main GND',all(n('U101',q)=='GND' for q in [23,24,25,26,30]),'GND')
ck('AGND ties once via NT101',n('U101',17)==n('NT101',1)=='AGND' and n('NT101',2)=='GND','One intentional copper net tie')
ck('Kelvin positive sense shunt input',n('U101',11)==n('R111',1),n('U101',11))
ck('Kelvin negative sense shunt output',n('U101',12)==n('R111',2)==n('J102',1),n('U101',12))
ck('Output capacitor bank',all(n(r,1)==n('J102',1) and n(r,2)=='GND' for r in ['C109','C110','C111','C112','C113']),'4 x 47 uF plus 100 nF')
ck('Feedback tap and quiet return',n('R112',1)==n('J102',1) and n('R112',2)==n('R113',1)==n('U101',16) and n('R113',2)=='AGND','54.9k / 10.2k -> 5.105882 V nominal')
ck('Forced PWM',n('U101',8)==n('R105',2) and n('R105',1)=='AGND','R105 0 ohm to AGND')
ck('Internal compensation pullup',n('U101',15)==n('R106',2) and n('R106',1)==n('U101',18),'100k to VDDA')
ck('GND reference plane on In1',any(z.GetLayer()==p.In1_Cu and z.GetNetname()=='GND' for z in b.Zones()),'Layer 2 GND zone')
ck('Thermal via-in-pad holes specified',len(list(csv.DictReader(open(B/'fabrication/VIA_IN_PAD_COORDINATES.csv'))))==12,'12 filled/capped 0.2 mm drill vias')
pro=json.load(open(B/'Power_Evaluation.kicad_pro'));ck('No DRC exclusions',not pro['board']['design_settings']['drc_exclusions'],pro['board']['design_settings']['drc_exclusions'])
d=json.load(open(B/'checks/DRC_final.json'));ck('Native DRC',not d['violations'] and not d['unconnected_items'] and not d['schematic_parity'],'0 violations / 0 unrouted / 0 parity issues')
e=json.load(open(B/'checks/ERC_final.json'));ck('Native ERC',not any(s.get('violations',[]) for s in e['sheets']),'0 violations')
with open(B/'checks/board_audit.csv','w') as f:
 w=csv.writer(f);w.writerow(['Check','Result','Evidence']);w.writerows(rows)
summary={'checks':len(rows),'passed':sum(r[1]=='PASS' for r in rows),'failed':[r for r in rows if r[1]=='FAIL'],'footprints':len(fs),'tracks':sum(not isinstance(t,p.PCB_VIA) for t in b.GetTracks()),'vias':sum(isinstance(t,p.PCB_VIA) for t in b.GetTracks()),'voltage_nominal':.8*(1+54.9/10.2)}
(B/'checks/board_audit_summary.json').write_text(json.dumps(summary,indent=2));print(summary);assert not summary['failed']
# BOM retains unresolved purchasing choices explicitly. Copper-only features are identified.
s=parse((B/'Power_Evaluation.kicad_sch').read_text());ss={next(z[2] for z in kids(x,'property') if z[1]=='Reference'):x for x in kids(s,'symbol')}
with open(B/'fabrication/BOM.csv','w') as f:
 w=csv.writer(f);w.writerow(['Reference','Value','Footprint','Assembly','Manufacturer_part_number','Purchasing_note'])
 for ref,c in comps.items():
  props={z[1]:z[2] for z in kids(ss[ref],'property')};mpn=props.get('MPN') or props.get('MP') or (c.findtext('value') if ref in ['U101','Q101','CR101'] else '')
  copper=ref.startswith('TP') or ref.startswith('NT');dnp=fs[ref].IsDNP()
  note='PCB copper feature; no component' if copper else 'Exact manufacturer part, rating and package remain to be selected/verified' if not mpn else 'Verify procurement suffix, package and ratings before assembly'
  if ref in ['R114','R115']:note+='; mutually exclusive current-rated 2512 jumpers'
  if ref in ['C101','C102']:note+='; POLARIZED, positive pin 1, diameter <=10 mm, pitch 5 mm; ESR/ripple require review'
  w.writerow([ref,c.findtext('value'),c.findtext('footprint'),'COPPER ONLY' if copper else 'DNP DEFAULT' if dnp else 'FIT',mpn,note])
print('Wrote engineering BOM and independent pad/net audit')
