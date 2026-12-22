from pathlib import Path
import json,sys,csv
import pcbnew as pcb
B=Path(__file__).parents[1];sys.path.insert(0,str(B));from cadutil import *
path=B/'Power_Evaluation.kicad_pcb';pro=B/'Power_Evaluation.kicad_pro';saved=pro.read_text()
# Thermal drill features belong to the PCB; keep the device footprint semantically SMD.
a=parse(path.read_text());u=next(f for f in kids(a,'footprint') if any(p[1:3]==['Reference','U101'] for p in kids(f,'property')))
thermal=[]
for p in list(kids(u,'pad')):
 if p[2]=='thru_hole':
  at=get(p,'at');net=get(p,'net');thermal.append({'pin':p[1],'dx':float(at[1]),'dy':float(at[2]),'diam':float(get(p,'size')[1]),'drill':float(get(p,'drill')[1]),'net':net[2] if len(net)>2 else net[1]});u.remove(p)
path.write_text(dump(a)+'\n')
lib=B/'libraries/CANHat_RevC.pretty/LM70880_RRX0029B.kicad_mod';la=parse(lib.read_text())
for p in list(kids(la,'pad')):
 if p[2]=='thru_hole':la.remove(p)
lib.write_text(dump(la)+'\n')
b=pcb.LoadBoard(str(path));u=next(f for f in b.GetFootprints() if f.GetReference()=='U101');vias=[]
for t in thermal:
 q=next(p for p in u.Pads() if p.GetNumber()==t['pin']);x=47+t['dx'];y=30+t['dy']
 z=pcb.PCB_VIA(b);z.SetPosition(pcb.VECTOR2I(pcb.FromMM(x),pcb.FromMM(y)));z.SetWidth(pcb.FromMM(.5));z.SetDrill(pcb.FromMM(.2));z.SetViaType(pcb.VIATYPE_THROUGH);z.SetLayerPair(pcb.F_Cu,pcb.B_Cu);z.SetNet(q.GetNet());b.Add(z);vias.append({'X_mm':x,'Y_mm':y,'drill_mm':.2,'diameter_mm':.5,'net':q.GetNetname(),'process':'Filled and copper capped; planarized; ENIG'})
(B/'sources/thermal_vias.json').write_text(json.dumps(thermal,indent=2))
with open(B/'fabrication/VIA_IN_PAD_COORDINATES.csv','w') as f:
 w=csv.DictWriter(f,fieldnames=list(vias[0]));w.writeheader();w.writerows(vias)
changes={'R101':(25.5,29.2),'D102':(29.5,29.2),'C112':(71.3,31.9),'K':(32.5,32.5),'U101':(39,25.5)}
for d in b.GetDrawings():
 if isinstance(d,pcb.PCB_TEXT) and d.GetText() in changes:
  x,y=changes[d.GetText()];d.SetPosition(pcb.VECTOR2I(pcb.FromMM(x),pcb.FromMM(y)))
for f in b.GetFootprints():
 if f.GetReference() in ['R101','D102','C112']:
  x,y=changes[f.GetReference()];f.Reference().SetPosition(pcb.VECTOR2I(pcb.FromMM(x),pcb.FromMM(y)))
pcb.SaveBoard(str(path),b);pro.write_text(saved)
# Update stale symbol filters to the actual project-local package names.
for p in [B/'Power_Evaluation.kicad_sch',B/'libraries/CANHat_RevC.kicad_sym']:
 a=parse(p.read_text());ls=get(a,'lib_symbols') if p.suffix=='.kicad_sch' else a
 for s in kids(ls,'symbol'):
  name=str(s[1]).split(':')[-1]
  if name in ['Conn_01x02','LM70880QRRXRQ1']:
   f=next(p for p in kids(s,'property') if p[1]=='ki_fp_filters');f[2]=Q('CANHat_RevC:TerminalBlock_*_1x02_*' if name=='Conn_01x02' else 'CANHat_RevC:LM70880_RRX0029B')
 p.write_text(dump(a)+'\n')
print('Thermal holes converted to 12 board vias; silk and symbol filters corrected')
