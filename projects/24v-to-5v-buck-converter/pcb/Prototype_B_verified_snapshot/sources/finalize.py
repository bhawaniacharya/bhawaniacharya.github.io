import pcbnew as pcb,json,xml.etree.ElementTree as ET,csv
from pathlib import Path
from cadutil import *
out=Path(__file__).resolve().parent.parent;stem='Power_Module_Prototype_B';path=out/f'{stem}.kicad_pcb';pro=out/f'{stem}.kicad_pro';saved=pro.read_text();b=pcb.LoadBoard(str(path))
N={n.GetNetname().lstrip('/'):n for n in b.GetNetsByNetcode().values()}
def v(x,y):return pcb.VECTOR2I(pcb.FromMM(x),pcb.FromMM(y))
def text(t,x,y,size=.8):
 q=pcb.PCB_TEXT(b);q.SetText(t);q.SetPosition(v(x,y));q.SetTextSize(v(size,size));q.SetTextThickness(pcb.FromMM(.12));q.SetLayer(pcb.F_SilkS);b.Add(q)
for args in [('F1',12,5.3),('D2 A',20.5,14.2),('D2 K / TAB',27.5,23.8),('CR1',10,39),('C12 +',30,6),('C10 +',27,43),('L2',37,24.5),('L1',57.6,15.8),('R4',66,18),('R7',39,34.5),('C9',69,26.5),('C13',69,36),('C14',75,28),('C15',75,37.5),('C19',75,42.1),('TP1 IN',7,31),('TP2',39.5,9),('TP3 OUT',82,36),('TP4 GND',82,41),('U1',46,30.5)]:text(*args)

# Procurement specifications remain explicit for commodity resistors. Capacitor operating ratings are concrete.
updates={'C4':'GRM21BR71C475KA73L','C7':'C0402C104K4RACTU','C8':'GRM155R71E473KA88D'}
parts=json.loads((out/'sources/parts.json').read_text());sch=parse((out/f'{stem}.kicad_sch').read_text())
for p in parts:
 if p['ref'] in updates:p['mpn']=updates[p['ref']];p['note']=p['note'].replace('Select exact supplier before assembly','100 V, 0402 X7R; verify purchased ordering code')
for f in b.GetFootprints():
 if f.GetReference() in updates:
  for field in f.GetFields():
   if field.GetName()=='MPN':field.SetText(updates[f.GetReference()])
for symbol in kids(sch,'symbol'):
 props={p[1]:p for p in kids(symbol,'property')};ref=props['Reference'][2]
 if ref in updates:props['MPN'][2]=Q(updates[ref])
(out/f'{stem}.kicad_sch').write_text(dump(sch));(out/'sources/parts.json').write_text(json.dumps(parts,indent=2))
with (out/'BOM.csv').open('w') as f:
 w=csv.writer(f);w.writerow(['Reference','Value','MPN or purchase specification','Footprint','Notes'])
 for p in parts:
  if not p['ref'].startswith('#'):w.writerow([p['ref'],p['value'],p['mpn'],p['footprint'],p['note']])
pcb.SaveBoard(str(path),b);pro.write_text(saved)
# Explicit 4-layer stackup: 2 oz outer / 1 oz inner, 1.6 mm copper + dielectric nominal.
a=parse(path.read_text()); tops=[z for z in kids(a,'zone') if get(z,'layer') and get(z,'layer')[1]=='F.Cu' and get(z,'net') and get(z,'net')[1]=='/PGND']
for z in tops[1:]:a.remove(z)
z=tops[0];get(z,'polygon')[:]=['polygon',['pts']+[['xy',str(x),str(y)] for x,y in [(.5,.5),(87.5,.5),(87.5,55.5),(.5,55.5)]]]
for z in kids(a,'zone'):
 for oldpoly in kids(z,'filled_polygon'):z.remove(oldpoly)
setup=get(a,'setup');old=get(setup,'stackup')
if old:setup.remove(old)
stack=['stackup']
for name,typ,th in [('F.Cu','copper',.07),('dielectric 1','prepreg',.17),('In1.Cu','copper',.035),('dielectric 2','core',1.05),('In2.Cu','copper',.035),('dielectric 3','prepreg',.17),('B.Cu','copper',.07)]:
 l=['layer',Q(name),['type',Q(typ)],['thickness',str(th)]]
 if typ!='copper':l += [['material',Q('FR4')],['epsilon_r','4.5'],['loss_tangent','0.02']]
 stack.append(l)
stack += [['copper_finish',Q('ENIG')],['dielectric_constraints','yes']];setup.insert(1,stack);path.write_text(dump(a))
print('Added stackup, probing labels and full top PGND area')

# Remove duplicate board annotations if this script is run again.
a=parse(path.read_text());seen=set()
for t in reversed(kids(a,'gr_text')):
 if t[1] in seen:a.remove(t)
 else:seen.add(t[1])
path.write_text(dump(a))
